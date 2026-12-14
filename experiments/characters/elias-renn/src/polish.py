import bpy as b, numpy as np
from math import *
s = b.context.scene
d = b.data
cams = {m.name: m.camera for m in s.timeline_markers}
s.timeline_markers.clear()
s.camera = cams['Front']
s.cycles.samples = 512
s.cycles.adaptive_threshold = 0.06
s.cycles.adaptive_min_samples = 8
s.cycles.use_denoising = False
s.render.image_settings.color_depth = '16'
s.render.resolution_x = 2160
s.render.resolution_y = 3840
s.render.fps = 60

def coords(seq, prop='co'):
    a = np.empty(len(seq) * 3, 'f')
    seq.foreach_get(prop, a)
    return a.reshape(-1, 3)
for o in d.objects:
    n = o.name
    if o.type == 'CURVES' and n[:2] in ['02', '03', '04', '05', '06', '07']:
        data = o.data
        p = coords(data.points, 'position')
        x, y, z = p.T
        t = np.arange(len(x)) % len(data.curves[0].points) / max(1, len(data.curves[0].points) - 1) if len(data.curves[0].points) * len(data.curves) == len(x) else np.clip((z - 1.7) * 10, 0, 1)
        amp = np.sin(1.65 * t) * (0.005 if n[:2] == '02' else 0.003)
        phase = 145 * y + 60 * x + 40 * z
        z += amp * (np.sin(phase) + 0.55 * np.cos(157 * x - 55 * y))
        x += amp * np.cos(phase + z * 65)
        data.points.foreach_set('position', p.ravel())
        if n[:2] == '05':
            r = np.empty(len(x), 'f')
            data.points.foreach_get('radius', r)
            data.points.foreach_set('radius', r * 0.65)
    if n.startswith('Eye '):
        p = o.active_material.node_tree.nodes['Principled BSDF']
        p.inputs['Coat Weight'].default_value = 0.38
        p.inputs['Coat Roughness'].default_value = 0.065
    if n.startswith('Elias | Cranial'):
        p = coords(o.data.vertices)
        x, y, z = p.T
        z += 0.0013 * np.exp(-((x - 0.031) / 0.032) ** 2 - ((z - 1.715) / 0.017) ** 2 - ((y + 0.085) / 0.05) ** 2)
        z -= 0.00065 * np.exp(-((x + 0.023) / 0.018) ** 2 - ((z - 1.605) / 0.015) ** 2 - ((y + 0.1) / 0.03) ** 2)
        o.data.vertices.foreach_set('co', p.ravel())
        for a in o.active_material.node_tree.nodes:
            if a.type == 'BUMP' and (not a.inputs[0].is_linked):
                a.inputs[0].default_value *= 0.67
    if n.startswith(('Collar | tab', 'Collar | asymmetrical')):
        for v in o.data.vertices if o.type == 'MESH' else [v for sp in o.data.splines for v in sp.points]:
            v.co.z += 0.095 * v.co.x
