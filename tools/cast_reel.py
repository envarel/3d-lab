"""Compatibility entry point. Review the staged film before replacing Motion.mp4."""
import sys
from pathlib import Path
from studio_playback import OUT, render, source

if __name__ == '__main__':
    path = Path(sys.argv[1]).resolve()
    label = path.stem.split('-')[0]
    if label not in ('Nova','Orbit','Vesper') or path != source(label).resolve():
        raise ValueError('Pass the active LOD0 GLB from this checkout')
    render(label)
    print(OUT/(label+'.mp4'))
