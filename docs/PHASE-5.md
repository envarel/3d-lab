# Phase 5 · Private asset generation

Start from Kestrel, Ford Bronco DR or Red Canyon. Each template uses the existing Blender generator, rig and export conventions. A new project begins as an editable copy. The tools run locally and never publish a release. [Asset terms](../ASSET-LICENSE.md) and third-party credits still apply.

## Build a preset

Use the [development setup](DEVELOPMENT.md) and [kit dependencies](PHASE-3.md). Use Python 3.12 with Pillow and NumPy, Blender 4.3.2, Node 24, FFmpeg with libx264, ffprobe and DejaVu fonts. Workbench previews need a working graphics context. Allow disk space for separate scene and package jobs. Run from the repository root.

```sh
git lfs pull
npm ci --prefix tools/library --ignore-scripts
python3 tools/lab.py check kestrel --variant arctic
python3 tools/lab.py generate kestrel --variant arctic
```

The check prints resolved settings without running Blender. Generate runs the full build. Other examples follow.

```sh
python3 tools/lab.py generate ford-bronco-dr --variant trail
python3 tools/lab.py generate red-canyon --variant dusk
```

| Type | Template | Parameters |
| --- | --- | --- |
| robot | kestrel | shell and accent colors, blades (integer 5–12), spin_multiplier (1 or 2) |
| vehicle | ford-bronco-dr | accent color, spring_scale (0.7–1.3) |
| environment | red-canyon | seed (integer 0–2147483647), sun_energy (0.1–12), sun_color |

Colors are linear RGB arrays with three numbers between 0 and 1. Spin scales the animated turns. Spring scale changes the Shakedown spring rates. Red Canyon uses the archived Ridge run. Its seed changes procedural placement. Inspect sunlight in Blender because Workbench and the GLB viewer use their own lighting.

## Edit a project

```sh
python3 tools/lab.py create desert-rover --type vehicle
python3 tools/lab.py check desert-rover
python3 tools/lab.py build desert-rover
```

Edit `projects/desert-rover/project.json` for base settings and `src/` for geometry. Read the generated README and AGENTS files. Run only trusted scripts. Preserve the template's assembly names, clip names and object order used by the adapters. Keep the ID equal to the folder name. Use lowercase letters, digits and single hyphens, starting with a letter. Combined IDs including preset names may be up to 60 characters.

Save `{"spring_scale": 1.2}` in `projects/desert-rover/variants/firm.json`. Run the following to override just that setting for one build.

```sh
python3 tools/lab.py check desert-rover --variant firm
python3 tools/lab.py generate desert-rover --variant firm
```

A preset produces a separate ID such as `desert-rover-firm`. Building an original template directly adds the suffix `-local`. The tracked IDs are reserved.

## Reuse components

```sh
python3 tools/lab.py parts
python3 tools/lab.py extract kestrel/impeller
```

Extract verifies the static GLB and writes `build/components/kestrel-impeller.glb`. Existing files are protected. To stage the same part for an editable build, set `"components": ["kestrel/impeller"]` in project.json. Import it in the Blender generator after scene initialization.

```python
import os
import bpy
bpy.ops.import_scene.gltf(filepath=os.path.abspath("components/kestrel-impeller.glb"))
```

Set placement, parent, materials and export selection in the generator. Staging alone leaves geometry unchanged. Retain the source part's credits.

## Review the result

The printed path points to `build/lab-<job>/<id>.zip` alongside the JSON metadata and expanded kit. Inspect the Blender scene, four animated GLB levels, static snapshots, parts, collision proxy, textures and previews. The motion video is a short Workbench sample. Check actual clip timing and materials in the asset. The archive includes resolved project settings. Back up editable generator sources separately because Git ignores both projects and build jobs.

Package checks cover metadata, clip counts, mesh budgets, required files and checksums. After verification, the latest successful job for that ID replaces the pointer in `build/registry/`. Keep its job directory intact. Refresh the [local viewer](PHASE-4.md) to see it. Remove only that ID's registry JSON to hide a local kit. A failed build leaves the previous pointer intact.

For changes to the tools, run the unit tests, full archive validation and [browser smoke test](PHASE-4.md). Rebuild affected presets and review representative frames. Keep review pending and release false.

## Carry attribution forward

The [license metadata](../asset-license.json) applies to original Envarel content. Each project inherits it, including older projects when loaded. The packager copies it into asset.json and includes the license, credits and third-party notices. Component extraction writes a matching .license.json file beside the GLB. Keep the notices with reused assets, identify modifications and review the terms for any additional inputs. The review and release flags describe repository publication only.
