"""Finish the hairline in UV space, preserving strands from the supplied projection."""
import numpy as np


def hairline(head):
    mesh = head.data
    tex = next(n.image for n in head.active_material.node_tree.nodes if n.type=='TEX_IMAGE')
    w,h = tex.size
    pixels = np.empty(w*h*4, np.float32)
    tex.pixels.foreach_get(pixels)
    rgb = pixels.reshape(h,w,4)[:,:,:3]
    mask = np.zeros((h,w),dtype=np.float32)
    uv = mesh.uv_layers.active.data
    for f in mesh.loop_triangles:
        points = np.array([mesh.vertices[i].co[:] for i in f.vertices])
        if points[:,2].max()<1.795:
            continue
        xy = np.array([uv[i].uv[:] for i in f.loops])*[w,h]-.5
        x,y = np.maximum(0,xy.min(axis=0).astype(int)-1)
        X,Y = np.minimum([w,h],xy.max(axis=0).astype(int)+3)
        ys,xs = np.mgrid[y:Y,x:X]
        a,c,d = xy
        basis = np.array([c-a,d-a])
        if abs(np.linalg.det(basis)) < 1e-7:
            continue
        weights = (np.stack([xs,ys],axis=-1)-a) @ np.linalg.inv(basis)
        inside = (weights.min(axis=2)>-.05) & (weights.sum(axis=2)<1.05)
        p = points[0]+weights @ (points[1:]-points[0])
        # Feather into the darker roots above the temple.
        weight = np.clip((p[:,:,2]-1.798)/.014,0,1)*inside
        mask[y:Y,x:X] = np.maximum(mask[y:Y,x:X],weight)
    for _ in range(3):
        mask = np.maximum.reduce([np.roll(mask,k,axis=a) for a in [0,1] for k in [-1,0,1]])
    strength = mask*np.clip((rgb.mean(axis=2)-.29)/.23,0,1)
    rgb += strength[:,:,None]*(rgb*[.56,.39,.29]-rgb)
    tex.pixels.foreach_set(pixels)
    tex.update()
    tex.pack()
