# Envarel 3D Lab

Private development archive for three Blender experiments. Models, generation scripts, rendered previews and validation tools live together. No public release has been approved.

| Kestrel | Ford Bronco DR | Red Canyon |
| --- | --- | --- |
| [![Kestrel](gallery/kestrel.webp)](experiments/robotics/kestrel/) | [![Bronco](gallery/ford-bronco-dr.webp)](experiments/vehicles/ford-bronco-dr/) | [![Canyon](gallery/red-canyon.webp)](experiments/environments/red-canyon/) |
| 18 clips, two mesh resolutions | Suspension, steering and drivetrain studies | 13-second desert sequence with six camera views |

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
- [Contributing](CONTRIBUTING.md) · [Credits](CREDITS.md) · [Asset terms](ASSET-LICENSE.md)

The vehicle and landscape are visual studies. Telemetry describes a simulation with estimated parameters. The results do not establish actual vehicle performance.

Original software and associated developer documentation use [MIT](LICENSE). Model and media rights remain under review. See [ASSET-LICENSE.md](ASSET-LICENSE.md).
