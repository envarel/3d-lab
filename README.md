# Envarel 3D Lab

Thirteen Blender asset studies for developers and artists. Download a single kit, open a scene in Blender 4.3.2 or inspect the animated GLBs in the local catalog. The viewer works without an engine. Each asset guide covers its own formats and limitations.

**v1.0.0 candidate** · [Release review](docs/RELEASE.md) · [Changes](CHANGELOG.md) · [Security](SECURITY.md) · [Asset rights](ASSET-LICENSE.md)

| Robots · Kestrel | Robots · Strider 06 |
| --- | --- |
| [![Kestrel](gallery/kestrel.webp)](experiments/robots/kestrel/) | [![Strider 06](gallery/strider-06.webp)](experiments/robots/strider-06/) |
| [Kestrel kit](packages/kestrel.zip) · 18 clips and four detail levels | [Strider kit](packages/strider-06.zip) · 17 clips and one dense mesh |
| **Animals · Bay Horse** | **Environments · Red Canyon** |
| [![Bay Horse](gallery/bay-horse.webp)](experiments/animals/bay-horse/) | [![Red Canyon](gallery/red-canyon.webp)](experiments/environments/red-canyon/) |
| [Bay Horse kit](packages/bay-horse.zip) · Seven clips and four detail levels | [Canyon kit](packages/red-canyon.zip) · 13-second sequence and six views |
| **Cars · Ford Bronco DR** | **Props · M4 Studio** |
| [![Bronco](gallery/ford-bronco-dr.webp)](experiments/cars/ford-bronco-dr/) | [![M4 Studio](gallery/m4-studio.webp)](experiments/props/m4-studio/) |
| [Bronco kit](packages/ford-bronco-dr.zip) · Vehicle simulation and Ridge variant in the repository | [Studio kit](packages/m4-studio.zip) · Blender scene and still renders |

## Flight crew and automaton

| [Nova](experiments/characters/nova/) | [Orbit](experiments/characters/orbit/) | [Vesper](experiments/robots/vesper/) |
| --- | --- | --- |
| [![Nova](gallery/nova.webp)](packages/nova.zip) | [![Orbit](gallery/orbit.webp)](packages/orbit.zip) | [![Vesper](gallery/vesper.webp)](packages/vesper.zip) |
| [Nova kit](packages/nova.zip) | [Orbit kit](packages/orbit.zip) | [Vesper kit](packages/vesper.zip) |

Each kit includes a Blender scene, two animated GLBs, four stills and a motion preview. See [character and robot development notes](docs/CAST.md).

## Animated Blender scenes

| Robots · Iris | Aircraft · Cobra Alpine |
| --- | --- |
| [![Iris](gallery/iris.webp)](experiments/robots/iris/) | [![Cobra Alpine](gallery/cobra-alpine.webp)](experiments/aircraft/cobra-alpine/) |
| [Iris kit](packages/iris.zip) · Hover rig and two motion studies | [Cobra Alpine kit](packages/cobra-alpine.zip) · 24-second mountain flight |

Both kits include two animated GLB levels, an editable Blender scene, stills and silent 1080p60 video. See [runtime exports](docs/FLIGHT.md). See [rendering and validation](docs/RENDERING.md) and the [aircraft rights notes](experiments/aircraft/cobra-alpine/THIRD_PARTY.md).

## Elias Renn

[![Elias Renn in a wrap uniform](gallery/elias-renn.webp)](experiments/characters/elias-renn/)

[Download 1.0.0](https://github.com/envarel/3d-lab/releases/download/elias-renn-v1.0.0/elias-renn.zip) · [Character guide](experiments/characters/elias-renn/) · [60 fps preview](experiments/characters/elias-renn/exports/Motion.mp4)

Research scientist with 11 original actions, two animated GLBs and a packed Blender scene.

## F-22 Afterrain

[![Afterrain runway scene](gallery/f22-afterrain.webp)](experiments/aircraft/f22-afterrain/)

[Kit](https://github.com/envarel/3d-lab/releases/download/f22-afterrain-v1.0.0/f22-afterrain.zip) · [Scene and credits](experiments/aircraft/f22-afterrain/) · [24-second film](experiments/aircraft/f22-afterrain/exports/Motion.mp4)

The new aircraft kit includes two animated GLBs and a Blender airfield scene. It is separate from the eleven-kit RC 1 release.

## Rights and attribution

Original Envarel content is available under CC BY 4.0 to the extent of rights held. Review the [Ford Bronco DR and Ridge Run](experiments/cars/ford-bronco-dr/LICENSE.md), [Red Canyon](experiments/environments/red-canyon/LICENSE.md) and [M4 Studio](experiments/props/m4-studio/LICENSE.md) notices for third-party exclusions. See [trademarks](TRADEMARKS.md) and the [disclaimer](DISCLAIMER.md).

## Download one kit

Select the ZIP above and use GitHub’s Download raw file button. For a selective checkout, install Git LFS first and run the following in a POSIX shell.

```sh
GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/envarel/3d-lab.git
cd 3d-lab
git lfs pull --include="packages/kestrel.zip"
grep '  packages/kestrel.zip$' assets.sha256 | sha256sum -c -
```

Extract the archive with its directory structure intact. Read its credit and third-party notices before distribution. For full source rebuilds, fetch the remaining LFS files. See the [category index](experiments/) and [developer kit guide](docs/PHASE-3.md).

## Browse the 3D catalog

Search assets, play animations, switch detail levels and inspect components in the [local viewer](docs/PHASE-4.md). Run these commands from the repository root.

```sh
git lfs pull --include="packages/*.zip"
npm ci --prefix catalog --ignore-scripts
python3 catalog/server.py
```

Open [127.0.0.1:4310](http://127.0.0.1:4310) on the same computer. The catalog binds to loopback. Keep it off the public internet.

## Verify the full checkout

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
