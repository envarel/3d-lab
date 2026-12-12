"""Stage a full-resolution copy of the tracked scenes without changing timing."""
import subprocess
import sys
from pathlib import Path

import bpy as b

root = Path.cwd()
b.context.preferences.filepaths.save_version = 0
names = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for path in subprocess.check_output(['git','ls-files','*.blend'],text=True).splitlines():
    if names and Path(path).stem not in names:
        continue
    out = root/'build/hq'/path
    out.parent.mkdir(parents=True, exist_ok=True)
    b.ops.wm.open_mainfile(filepath=str(root/path), load_ui=False, use_scripts=False)
    for image in b.data.images:
        if image.packed_file and not image.users:
            image.use_fake_user = True
    for s in b.data.scenes:
        s.render.engine = 'CYCLES'
        s.cycles.samples = 256
        s.cycles.use_adaptive_sampling = True
        s.cycles.adaptive_threshold = .02
        s.cycles.adaptive_min_samples = 16
        s.cycles.use_denoising = True
        s.cycles.max_bounces = max(s.cycles.max_bounces, 6)
        r = s.render
        scale = 3840/max(r.resolution_x,r.resolution_y)
        r.resolution_x = round(r.resolution_x*scale/2)*2
        r.resolution_y = round(r.resolution_y*scale/2)*2
        r.resolution_percentage = 100
    b.ops.wm.save_as_mainfile(filepath=str(out), compress=True, relative_remap=False)
