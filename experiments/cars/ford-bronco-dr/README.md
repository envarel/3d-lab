# Ford Bronco DR · Shakedown

[Asset license and third-party rights](LICENSE.md) · [Trademarks](../../../TRADEMARKS.md) · [Disclaimer](../../../DISCLAIMER.md)

![Preview](../../../gallery/ford-bronco-dr.webp)

Eight-second vehicle dynamics study. The GLB stays in place. See src/README.txt for the original package notes. Telemetry is simulated.

Open [the primary Blender file](blender/Final.blend) after pulling Git LFS.
From the repository root run the following to rebuild in an isolated directory.

```sh
python3 tools/build.py ford-bronco-dr
```

The generator sequence is build.py → finish.py. See [setup](../../../docs/DEVELOPMENT.md) for dependencies and output differences.

## Developer kit

[Download ZIP](../../../packages/ford-bronco-dr.zip) · [Inspect metadata](../../../packages/ford-bronco-dr.json) · [Import and rebuild guide](../../../docs/PHASE-3.md)

## Sources and review

[Multimatic](https://www.multimatic.com/what-we-do/vehicle-development/ford-bronco-dr/) and [launch photos](https://www.netcarshow.com/ford/2023-bronco_dr/).

Original work by Envarel 3D Lab uses [CC BY 4.0](../../../ASSET-LICENSE.md). Third-party vehicle designs, trademarks, sponsor graphics and liveries remain excluded.

## Off-road variant

[Ridge Run](ridge/) extends the Bronco with the 13-second rough course that supplies the baked input to Red Canyon. Both versions share a wheel solver with different tuning and integration rates. Both use inferred mechanical values and simplified tire contact. Do not use either for engineering decisions.
