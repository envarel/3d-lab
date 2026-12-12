"""Render the original studio cameras to 16-bit frames for external denoising."""
import bpy as b
from pathlib import Path
from math import radians,sin,cos
from mathutils import Vector

src = Path(b.data.filepath)
out = Path('build/hq/raw')/src.stem
out.mkdir(exist_ok=True,parents=True)
s = b.context.scene
c = s.camera
s.render.engine = 'CYCLES'
s.render.resolution_percentage = 100
s.render.image_settings.file_format = 'PNG'
s.render.image_settings.color_depth = '16'
s.render.image_settings.color_mode = 'RGB'
s.render.use_persistent_data = True
s.render.use_motion_blur = False
s.cycles.samples = 256
s.cycles.use_denoising = False
s.cycles.use_adaptive_sampling = True
s.cycles.adaptive_threshold = .055
s.cycles.adaptive_min_samples = 8
s.cycles.max_bounces = max(4,s.cycles.max_bounces)


def shot(name, frame, width, height):
    path = out/(name+'.png')
    if path.exists():
        return
    s.frame_set(frame)
    s.render.resolution_x,s.render.resolution_y = width,height
    s.render.filepath = str(path.resolve())
    b.ops.render.render(write_still=True)


if src.stem=='Strider06':
    b.data.objects['STRIDER'].data.pose_position='REST'
    for name,angle,e,h,size in [('Hero',33,.15,1.42,5.66),('Optics',-24,.083,2.687,1.40),
                                 ('Front',0,.057,1.42,5.12),('Rear',180,.057,1.42,5.12),('Side',90,.057,1.42,5.12)]:
        a=radians(angle)
        c.location=(12*sin(a),-12*cos(a),h+12*e)
        c.rotation_euler=(Vector((0,0,h))-c.location).to_track_quat('-Z','Y').to_euler()
        c.data.ortho_scale=size
        shot(name,1,3072,2048)
elif src.stem in ('Iris','Cobra-Alpine'):
    shots = ([('Drift',32),('Interface',496),('Orbit',178)] if src.stem=='Iris'
             else [('Apron',1),('Bank',937),('Liftoff',319)])
    for name,frame in shots:
        shot(name,frame,2560,1440)
elif src.stem=='M4':
    for marker in s.timeline_markers:
        if marker.name in ('Classic','Glass'):
            shot(marker.name,marker.frame,3840,1920)
elif src.stem=='Bay-II':
    for cam in (o for o in s.objects if o.type=='CAMERA'):
        name=cam.name.split('|')[-1].strip()
        if name in ('Profile','Portrait','Left'):
            s.camera=cam
            shot(name,7 if name in ('Profile','Portrait','Blaze','Cheek') else 8,2560,1600)
elif src.stem=='Bay-III':
    for cam in sorted((o for o in s.objects if o.type=='CAMERA'),key=lambda o:o.name):
        name=cam.name.split('|')[-1].strip()
        if name=='Orbit':
            continue
        if name in ('Front','Rear'):
            cam.data.lens=70
        s.camera=cam
        shot(name,7 if name in ('Profile','Portrait','Blaze','Cheek') else 8,2560,1600)
    s.camera=next(o for o in s.objects if o.name.endswith('|   Portrait'))
    camera=s.camera
    focus=Vector((1.421,0,1.727))
    a=radians(-63)
    camera.location=focus+Vector((4.74*cos(a),4.74*sin(a),.04))
    camera.rotation_euler=(focus-camera.location).to_track_quat('-Z','Y').to_euler()
    camera.data.lens=99
    camera.data.dof.focus_distance=4.64
    camera.data.dof.aperture_fstop=4.5
    shot('Hero',8,3072,2048)
elif src.stem=='Bay-IV':
    shot('Walk',7,2560,1600)
    shot('Run',133,2560,1600)
elif src.stem=='Bronco-Red-Canyon':
    shot('Canyon-431',431,3840,2160)
elif src.stem in ('Kestrel','Final'):
    shot('Cover',1,2560 if src.stem=='Kestrel' else 3840,2560 if src.stem=='Kestrel' else 2160)
else:
    raise ValueError(src.stem)
