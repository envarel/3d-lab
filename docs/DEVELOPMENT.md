# Development guide

The reference workstation runs Linux, Blender 4.3.2, Python 3.12, Git LFS and FFmpeg with ffprobe. The Bronco and Canyon scripts use DejaVu Sans Bold under /usr/share/fonts/truetype/dejavu and its system license. Install NumPy in the host Python environment for tests, telemetry and GLB validation (`python3 -m pip install numpy` in a virtual environment). Blender supplies its own NumPy. Optional Kestrel texture regeneration requires Pillow and NumPy.

See [rendering and media checks](RENDERING.md) before refreshing final previews or packing scenes.

## Reproduce

Run from the repository root after git lfs pull. Each command creates a new directory under build and prints its location. No tracked output is overwritten.

```sh
python3 tools/build.py kestrel
python3 tools/build.py ford-bronco-dr
python3 tools/build.py ridge
python3 tools/build.py red-canyon
```

Add `--glb` for animated exports. Kestrel always produces the primary GLB and adds LOD1 with this option. Its reduced generator still uses exact string replacements. Use the build runner so Blender can import the shared modules.

A standalone Canyon build reads the tracked Ridge scene. Run `python3 tools/build.py all --glb` to use a freshly built Ridge and verify all five GLBs. See [the framework guide](PHASE-2.md) for outputs and telemetry checks. Source package notes under src describe earlier distributions.

## Rebuild Strider 06

Run `python3 tools/build.py strider-06` to build the scene and animated GLB. See [the robot guide](../experiments/robots/strider-06/README.md) for preview and packaging steps. Like the horse, this studio is separate from the shared batch.

## Rebuild the skinned horse

Run `python3 experiments/animals/bay-horse/src/runtime/BuildRuntime.py` from the hydrated repository. See the [horse build and verification notes](../experiments/animals/bay-horse/README.md) for dependencies and animation checks. This standalone pipeline is separate from the shared `all --glb` batch.

## Package an asset

See [Phase 3](PHASE-3.md) for the additional Node.js and Pillow setup, export tiers, validation and review procedure. Downloaded kits need no npm dependencies.

## Inspect the catalog

See [Phase 4](PHASE-4.md) for local setup, browser testing and the differences between the viewer and downloaded GLBs.

## Verify

```sh
python3 -m unittest discover -s tests
python3 tools/validate.py
git lfs fsck
python3 tools/validate.py --full
```

Catalog checks cover manifest scope, local Markdown links, generator presence and Python syntax. Full checks verify recorded hashes, GLB geometry and animation data, video metadata and scene readability in Blender with embedded auto-execution disabled. They do not prove visual equivalence. A missing LFS object usually requires git lfs pull. A changed asset requires review before updating assets.sha256.

## Render a frame

```sh
mkdir -p build/stills
blender -b --disable-autoexec experiments/environments/red-canyon/blender/Bronco-Red-Canyon.blend -o "$PWD/build/stills/canyon-####" -F PNG -f 431
```

For the software-rendered movie see [CPU preview](../renderers/red-canyon/README.md). The checked-in movie has different lighting and dust from Cycles.

## Create a local asset

Follow the [Phase 5 guide](PHASE-5.md) for editable copies, parameter overrides, component extraction and validated local kits. Back up ignored project sources separately.

## Local release checks

Review the scripts in .githooks first. If this clone has no custom hook manager, enable the versioned hooks with `git config --local core.hooksPath .githooks`. This replaces the hook directory for this checkout and forwards LFS events to git-lfs. Merge with existing hooks manually if required. Use your GitHub no-reply email from your email settings. Keep the full Git history for the checks. Hydrate large files for full validation.

After committing, run `python3 tools/preflight.py`. It checks the committed branch tip, including inventory digests for unsmudged LFS pointers. The hook checks outgoing revisions before passing the original ref list to Git LFS. Local hooks can be skipped, so use server protections as well. See [release review](RELEASE.md).

## Rebuild the flight crew or Vesper

See [the studio workflow](CAST.md) for independent clips, facial controls, two runtime levels, preview capture and pose checks.
