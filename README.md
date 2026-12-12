# Envarel 3D Lab

Private development archive for Blender assets organized by [category](experiments/). Models, generation scripts, rendered previews and validation tools live together. No public release has been approved.

**[Animals](experiments/animals/)** · **[Cars](experiments/cars/)** · **[Environments](experiments/environments/)** · **[Props](experiments/props/)** · **[Robots](experiments/robots/)**

| Cars · Ford Bronco DR | Environments · Red Canyon |
| --- | --- |
| [![Bronco](gallery/ford-bronco-dr.webp)](experiments/cars/ford-bronco-dr/) | [![Canyon](gallery/red-canyon.webp)](experiments/environments/red-canyon/) |
| Suspension, steering and drivetrain studies | 13-second desert sequence with six camera views |
| **Props · M4 Studio** | **Robots · Kestrel** |
| [![M4 Studio](gallery/m4-studio.webp)](experiments/props/m4-studio/) | [![Kestrel](gallery/kestrel.webp)](experiments/robots/kestrel/) |
| Eight-second camera study with three looks | 18 clips, four packaged mesh resolutions |

**[Bay Horse](experiments/animals/bay-horse/)** · Animals · [Seven-clip preview](experiments/animals/bay-horse/exports/Actions.mp4) · [Rigged horse kit](packages/bay-horse.zip) · [LOD 1 GLB](experiments/animals/bay-horse/exports/Bay-LOD1.glb) · [Metadata](experiments/animals/bay-horse/studio.json)

**[Strider 06](experiments/robots/strider-06/)** · Robots · [Motion preview](experiments/robots/strider-06/exports/Motion.mp4) · [Blender kit](packages/strider-06.zip) · [Animated GLB](experiments/robots/strider-06/exports/Strider06.glb) · [Metadata](experiments/robots/strider-06/studio.json)

## Browse the 3D catalog

Search assets, play animations, switch detail levels and inspect components in the [local viewer](docs/PHASE-4.md). Run these commands from the repository root.

```sh
git lfs pull --include="packages/*.zip"
npm ci --prefix catalog --ignore-scripts
python3 catalog/server.py
```

Open [127.0.0.1:4310](http://127.0.0.1:4310) on the same computer. The catalog stays private and runs locally.

## Download an asset

**[M4 Studio](experiments/props/m4-studio/)** · Props · [Blender scene and both renders](packages/m4-studio.zip) · [Metadata](experiments/props/m4-studio/studio.json)

Each multi-format kit includes the editable Blender scene, four animated GLBs, static FBX and OBJ snapshots, textures, collision meshes, separate parts and previews. See the [asset guide](docs/PHASE-3.md) for triangle budgets, map channels and animation timing.

| Kestrel | Ford Bronco DR | Red Canyon |
| --- | --- | --- |
| [Download ZIP](packages/kestrel.zip) · [Metadata](packages/kestrel.json) | [Download ZIP](packages/ford-bronco-dr.zip) · [Metadata](packages/ford-bronco-dr.json) | [Download ZIP](packages/red-canyon.zip) · [Metadata](packages/red-canyon.json) |

## Start here

Install Git LFS before cloning. If already cloned, run the following from the root.

```sh
git lfs install --local
git lfs pull
python3 tools/validate.py
```

Select an image above to open its project guide. Open a scene under `blender/` in Blender 4.3.2 and press Space. Videos and game interchange files live under `exports/`. Ridge Run is an off-road configuration inside the Bronco experiment. Red Canyon reuses its baked motion.

- [Developer setup and rebuilds](docs/DEVELOPMENT.md)
- [Instructions for AI coding agents](AGENTS.md)
- [Architecture and data flow](docs/ARCHITECTURE.md)
- [Phase 2 shared tools and automated GLB builds](docs/PHASE-2.md)
- [Phase 1 review](docs/PHASE-1.md)
- [Feedback and maintenance](CONTRIBUTING.md) · [Credits](CREDITS.md) · [Asset terms](ASSET-LICENSE.md)

The vehicle and landscape are visual studies. Telemetry describes a simulation with estimated parameters. The results do not establish actual vehicle performance.

Original software and associated developer documentation use [MIT](LICENSE). Original assets use [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Credit Envarel 3D Lab and indicate changes. See the [machine-readable license](asset-license.json) for scope and exclusions. See [ASSET-LICENSE.md](ASSET-LICENSE.md).

## Generate a private variant

Run `python3 tools/lab.py check kestrel --variant arctic` to inspect a preset. Follow the [Phase 5 guide](docs/PHASE-5.md) to build a kit, reuse components or create an editable project. Successful builds appear in your local viewer after a refresh.
