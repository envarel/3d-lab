"""External Intel Open Image Denoise pass for CPU-only Blender builds."""
import sys
from pathlib import Path
import subprocess
import numpy as np
from PIL import Image
import oidn

def finish(src):
    dest = src.parents[2]/'clean'/src.parent.name/src.name
    if dest.exists() and dest.stat().st_mtime>src.stat().st_mtime:
        return
    dest.parent.mkdir(exist_ok=True,parents=True)
    with Image.open(src) as image:
        w,h = image.size
    raw = subprocess.check_output(['ffmpeg','-v','error','-threads','1','-i',str(src),
                                   '-f','rawvideo','-pix_fmt','rgb48le','-'])
    source = np.frombuffer(raw,dtype='<u2').reshape(h,w,3).astype('f')/65535.
    output = np.empty_like(source)
    device = oidn.NewDevice()
    oidn.CommitDevice(device)
    f = oidn.NewFilter(device,'RT')
    for name,array in [('color',source),('output',output)]:
        oidn.SetSharedFilterImage(f,name,array,oidn.FORMAT_FLOAT3,w,h)
    oidn.CommitFilter(f)
    oidn.ExecuteFilter(f)
    err = oidn.GetDeviceError(device)
    oidn.ReleaseFilter(f)
    oidn.ReleaseDevice(device)
    if err or not np.isfinite(output).all() or output.std()<.01:
        raise RuntimeError((src,err))
    Image.fromarray(np.clip(output*255+.5,0,255).astype('uint8')).save(dest,compress_level=4)
    print(dest,w,h,flush=True)

if __name__=='__main__':
    for path in sys.argv[1:]:
        finish(Path(path))
