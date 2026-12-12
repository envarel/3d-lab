# Flight crew and Vesper

Start with a hydrated checkout. The editable sources are the three packed scenes. Nova and Orbit open on Idle. Vesper opens on a studio reel. Each runtime file contains four independent looping actions. Blender uses meters, Z up and negative Y forward. GLB uses Y up and positive Z forward.

The crew motion solver in [flight_motion.py](../tools/flight_motion.py) uses rest bone lengths, phased stance and swing, a two-link sagittal leg solution, torso counter-rotation and a hand gesture. It never samples an action. For a different stride edit the period, reach and hip height together. The shipped movement stays in place. The host application controls forward speed. Check contact on the target surface after retargeting.

For Nova and Orbit the head atlas combines the supplied projection layers. Look for seams at the hairline and collar under side lighting. The eyes have a small curved highlight region. Smile, BrowLift and NarrowEyes are manual shape keys. The uniform still includes lighting from the source artwork. Vesper uses rigid weights, reflective plates, polished chamfers and emissive inserts. Blender microtexture and subsurface shading are simplified in GLB.

## Rebuild a kit

Run from the repository root with Blender 4.3.2, Python, NumPy, Pillow, ModernGL, EGL, FFmpeg and Open Image Denoise. See [rendering](RENDERING.md). No Drive download is needed. Check an asset in a working copy before replacing its exports. Use one of the three assignments below.

```sh
name=Nova; slug=nova; category=characters
# name=Orbit; slug=orbit; category=characters
# name=Vesper; slug=vesper; category=robots
folder="experiments/$category/$slug"
scene="$folder/blender/$name.blend"
blender -b --disable-autoexec "$scene" --python-exit-code 1 -P tools/check_cast.py
for level in 0 1; do
  blender -b --disable-autoexec "$scene" --python-exit-code 1 -P tools/cast_export.py -- "$level"
done
blender -b --disable-autoexec "$scene" --python-exit-code 1 -P tools/cast_stills.py
python3 tools/finish_stills.py build/hq/raw/"$name"/*.png
python3 tools/studio_playback.py "$name"
# Review the staged results before installing them.
cp build/hq/clean/"$name"/*.png "$folder/exports/"
cp "build/hq/video/$name.mp4" "$folder/exports/Motion.mp4"
python3 tools/cast_manifest.py "$name"
python3 tools/studio.py "$slug"
```

The stills come from Cycles. The film uses offscreen OpenGL playback of the detailed GLB with a moving camera. It samples the idle, signal, two walks and two runs. OpenGL implementations and render samples can affect output pixels. The source timeline frame count in studio.json is independent of the preview duration.

For a fresh set of crew actions in a new file, run the following with a unique output name. Use only a crew scene. The command clears all previous actions and markers in memory before generating the replacement.

```sh
mkdir -p build
blender -b --disable-autoexec experiments/characters/nova/blender/Nova.blend --python-exit-code 1 -P tools/flight_motion.py -- build/Nova-motion.blend
```

The migration utility [prepare_cast.py](../tools/prepare_cast.py) documents the initial import from the owner's private working files. It overwrites the target scene and is unnecessary for normal rebuilds. Never run it on the shipped scenes. Original reference archives and historical motion data are excluded.

## Verification

Review all cameras, inspect the four clips at both levels, compare the final pose with frame zero and test the ZIP. The Blender check samples Vesper's separate arm assemblies against each other and the legs and body every fourth frame. It excludes intended joint interfaces. The crew check measures minimum ankle elevation on every frame. Neither test certifies arbitrary poses, collision handling or terrain contact. The manifest tool also checks GLB loop endpoints, skeletons, crew morph names and triangle reductions. After visual review update only changed inventory entries in assets.sha256, then run the repository checks in [development](DEVELOPMENT.md).
