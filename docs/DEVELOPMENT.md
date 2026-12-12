# Development guide

The reference workstation runs Linux, Blender 4.3.2, Python 3.12, Git LFS and FFmpeg with ffprobe. The Bronco and Canyon scripts use DejaVu Sans Bold under /usr/share/fonts/truetype/dejavu and its system license. Blender supplies its own NumPy. Optional Kestrel texture regeneration requires Pillow and NumPy.

## Reproduce

Run from the repository root after git lfs pull. Each command creates a new directory under build and prints its location. No tracked output is overwritten.

```sh
python3 tools/build.py kestrel
python3 tools/build.py ford-bronco-dr
python3 tools/build.py ridge
python3 tools/build.py red-canyon
```

The Kestrel build also writes a GLB. For reduced detail, copy the robot's src directory into a new empty working folder and run Blender there with `blender -b --factory-startup --python-exit-code 1 -P Build_LOD1.py`. It transforms the full generator by exact string matches. Recheck those matches after any source edit.

The Canyon command starts from the tracked Ridge scene. To test a newly rebuilt Ridge, copy the new file into a temporary checkout at the same path before building Canyon. Check its SHA-256 before deciding whether to replace the archived version. Export scripts and pre-rendered movies are separate deliverables. Source package notes under src describe earlier distributions. Use these root instructions for this repository.

## Verify

```sh
python3 tools/validate.py
git lfs fsck
python3 tools/validate.py --full
```

Catalog checks cover manifest scope, local Markdown links, generator presence and Python syntax. Full checks verify recorded hashes, GLB headers and animation presence, video metadata and scene readability in Blender with embedded auto-execution disabled. They do not prove visual equivalence. A missing LFS object usually requires git lfs pull. A changed asset requires review before updating assets.sha256.

## Render a frame

```sh
mkdir -p build/stills
blender -b --disable-autoexec experiments/environments/red-canyon/blender/Bronco-Red-Canyon.blend -o "$PWD/build/stills/canyon-####" -F PNG -f 431
```

For the software-rendered movie see [CPU preview](../renderers/red-canyon/README.md). The checked-in movie has different lighting and dust from Cycles.
