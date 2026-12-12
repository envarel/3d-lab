# Phase 3 · Developer asset kits

Download a ZIP from the private repository with the file's **Download raw file** button, or pull it with Git LFS. The three generated kits below are engine-independent. [Bay Horse](../experiments/animals/bay-horse/) has a separate skinned asset workflow with animated FBX, GLBs and a static OBJ. No engine installation is required. The [CC BY 4.0 scope and exceptions](../ASSET-LICENSE.md) apply.

| Kit | Source and motion | Separate components | Metadata |
| --- | --- | --- | --- |
| [Kestrel](../packages/kestrel.zip) | Kestrel.blend · 19 joints · 18 actions | Hull, impeller, nacelle | [JSON](../packages/kestrel.json) |
| [Bronco DR](../packages/ford-bronco-dr.zip) | Final.blend · eight-second Shakedown | Front wheel, sprung body | [JSON](../packages/ford-bronco-dr.json) |
| [Red Canyon](../packages/red-canyon.zip) | Bronco-Red-Canyon.blend · 13-second Ridge run | Mesa, cactus, yucca | [JSON](../packages/red-canyon.json) |

For example, to retrieve only the robot kit from a checkout with LFS smudging disabled, run the following at the repository root.

```sh
git lfs pull --include="packages/kestrel.zip"
mkdir -p build/review
unzip packages/kestrel.zip -d build/review
(cd build/review/kestrel && sha256sum -c SHA256SUMS)
```

## Pick the right file

Use the GLBs for animation. Each level is a complete file with embedded textures and a matching set of clips. Import one level, select the action listed in CLIPS.md and set your own switching thresholds. LOD0 is the source-quality export. Compare LOD2 and LOD3 at their intended screen size before shipping. Small details and hard edges can change as the mesh simplifies.

| Triangle count | LOD0 | LOD1 | LOD2 | LOD3 |
| --- | ---: | ---: | ---: | ---: |
| Kestrel | 125,008 | 50,468 | 17,101 | 6,989 |
| Bronco DR | 473,024 | 157,996 | 65,124 | 25,589 |
| Red Canyon, unique geometry | 2,488,954 | 813,625 | 329,063 | 130,194 |
| Red Canyon, all instances | 6,223,114 | 3,287,065 | 1,024,476 | 914,788 |

Canyon contains the vehicle and animated camera. It runs independently of the Bronco ZIP. The packed Blender file retains all six views, procedural terrain shading and volume effects. The GLB includes one camera and simplified materials. The separate ground collision mesh omits props and the vehicle. For a reusable road scene, remove the vehicle hierarchy under `Path • metres` and add your own camera.

OBJ and FBX are static snapshots at LOD1 for Kestrel and Bronco, LOD2 for Canyon. Both approximate Blender node graphs. The robot snapshots retain base tints and a normal image. Use the supplied GLB for the full wear and packed surface maps. Some importers drop degenerate faces, so static file polygon counts can differ slightly from the GLB index count.

The collision GLBs contain meshes only. Kestrel uses a coarse bounding box. Bronco has a body and four wheel boxes at the initial pose. Attach those boxes to your own animated nodes. Keep terrain collision static. No physical accuracy or runtime performance is implied.

## Texture and metadata conventions

- The longest edge determines the 1K, 2K and 4K folders. Kestrel has 1K source maps. Canyon rock and gravel images reach 2K. The Bronco livery reaches 4K with its original wide proportions. Native bitmaps are preserved separately. Swap these files manually when preparing platform-specific materials.
- Read color textures as sRGB and data maps as linear. For Kestrel use Wear as a base-color multiplier, Finish green for roughness, Finish blue for metallic and Etch for tangent-space normals. Terrain height maps are scalar data.
- `asset.json` measures bounding dimensions in Blender XYZ metres at the static snapshot level and initial pose. The GLB uses Y up. Material indices resolve through `texture_slots` into `image_names`. The catalog dependency records build provenance.
- Animation duration measures the time between the first and last keys. A 780-frame 60 fps film has a last sample at 12.9833 seconds. CLIPS.md provides the original action names. Shakedown uses `Scene` and Canyon uses `Animation` to preserve existing integrations.
- `previews/` includes the gallery cover, a 240-frame 1440 × 1440 turntable, a wireframe and the full 60 fps film. Stage [reviewed media](RENDERING.md) before packaging. The film can show effects unavailable in real-time formats.

## Rebuild and review

Use [the developer setup](DEVELOPMENT.md), Pillow, Node.js 24 with npm, FFmpeg with libx264 and Blender 4.3.2 with a working Workbench graphics context. The tested Linux machine uses software rendering. The pinned package lock covers glTF Transform and meshoptimizer. Dependencies are build tools only.

```sh
npm ci --prefix tools/library --ignore-scripts
python3 tools/library/package.py all
python3 -m unittest discover -s tests
python3 tools/validate.py --full
```

Use `kestrel`, `ford-bronco-dr` or `red-canyon` instead of `all` to package a single project. The first printed line is the new directory under build. Allow several GB of scratch space. The packager reads the tracked masters, exports Canyon from its packed scene and uses the archived films for animation previews. Changes to a generator first require a reviewed rebuild through [Phase 2](PHASE-2.md). Otherwise packaging will use the previous inputs.

The pipeline simplifies each material section, keeps Kestrel's authored LOD1, checks the GLB buffers and skin weights, compares animation samples across levels and imports the outputs back into Blender. It also reopens the OBJ and FBX snapshots, compares face counts, verifies image sizes, checks preview frame counts and tests each ZIP. The full catalog check verifies archive hashes, embedded file checksums and the JSON beside each ZIP. External runtime importers still require testing.

## Guidance for contributors and AI agents

1. Read [AGENTS.md](../AGENTS.md) and the target experiment README. Choose one experiment per variation. Keep materials, units, pivots and existing action names stable.
2. For a new mesh budget, edit the ratio and error limits in [lods.mjs](../tools/library/lods.mjs). Inspect seams, lettering, small disconnected pieces and deformed poses. For another reusable part, add a selection in [derive.py](../tools/library/derive.py) and a matching entry in [package.py](../tools/library/package.py). Choose a functional pivot.
3. Compare the turntable and wireframe with the existing kit. Check rotor alignment, wheel travel or ground clearance in motion. Preserve the rights notices and record changed dependencies and image sources.
4. Keep outputs in build until reviewed. When promoting a verified kit, copy the ZIP and matching asset.json into packages with the same asset stem, update its assets.sha256 entry and confirm LFS tracking. Re-run validation. Keep all artifacts private.
