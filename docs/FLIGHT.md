# Iris and Cobra Alpine runtime exports

Use Blender 4.3.2, Python with NumPy and Pillow, and a hydrated Git LFS checkout. Run from the repository root. Keep `build/flight` for working files. The exporter uses a separate Blender process for each mesh level, reads only the packed source and never saves over it.

```sh
for scene in experiments/robots/iris/blender/Iris.blend experiments/aircraft/cobra-alpine/blender/Cobra-Alpine.blend
do
  for level in 0 1
  do
    blender -b --disable-autoexec "$scene" --python-exit-code 1 -P tools/flight_export.py -- "$level"
  done
done
python3 tools/flight_runtime.py
python3 tools/studio.py iris
python3 tools/studio.py cobra-alpine
```

The second step replaces the tracked GLBs and updates both studio manifests. It verifies joint weights, UVs, motion durations, loop endpoints for Iris, the flight trajectory and equal key samples across levels. It uses tiled microtexture maps with linear material factors. Meshes use dominant-axis UV projection for repeating textures. These UVs overlap and require a separate unwrap for unique painting or lightmaps.

Review both levels in the [catalog](PHASE-4.md) and run Khronos glTF Validator on each export. Refresh affected entries in assets.sha256 before full validation. Run the tests in [development](DEVELOPMENT.md). For a still-only refresh, use [the rendering guide](RENDERING.md) and preserve the animated files in the studio packages.

Iris retains the armature and independent loops. Cobra Alpine is a rigid hierarchy with a sampled world path and a separate in-place take. Both use meters and glTF Y-up axes. The aircraft export excludes the environment. The clips are authored for display and contain no audio.
