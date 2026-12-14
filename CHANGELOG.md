# Changelog

## Elias Renn 1.0.0

[Download the standalone kit](https://github.com/envarel/3d-lab/releases/download/elias-renn-v1.0.0/elias-renn.zip). Includes a 29-joint rig, 11 original actions, two GLBs, five studio stills and a 1080p60 preview. See the [character guide](experiments/characters/elias-renn/) for motion limits. Rebuild with `python3 tools/release.py --tag elias-renn-v1.0.0`.

## F-22 Afterrain 1.0.0

[Download the standalone kit](https://github.com/envarel/3d-lab/releases/download/f22-afterrain-v1.0.0/f22-afterrain.zip). The owner confirmed authorship of the model and animations and approved public distribution. CC BY 4.0 covers original contributions to the extent of rights held. The soundtrack is omitted. See the [source and design exclusions](experiments/aircraft/f22-afterrain/THIRD_PARTY.md).

Rebuild with `python3 tools/release.py --tag f22-afterrain-v1.0.0`. Append `--verify` to check the staged ZIP and checksum. The original eleven-kit release stays unchanged.

## v1.0.0-rc.1

- Prepared a [private eleven-kit candidate](docs/PHASE-7.md) from `c030514cdcd0fc3c43c0c64bb06ec2158c6b2c20` with source hash pins, distribution manifests and a separate integrity check. Third-party designs and trademarks remain excluded from the license grant.
- Rebuilt the original nine kits with denoised stills, full-resolution Blender settings and 60 fps video where applicable. Corrected portrait UV selection for Nova and Orbit. The three multi-format kits include 1440 px turntables.
- Iris and Cobra Alpine 1.1 include animated GLBs at two levels, embedded PBR textures, interactive playback, silent video and three Cycles views each.
- Browse eleven studies by category. Nova, Orbit, Vesper, Kestrel, Bay Horse, Strider 06, Ford Bronco DR, Red Canyon, Iris and Cobra Alpine have animated GLBs. M4 Studio provides a Blender scene and stills.
- Each download includes attribution, rights information and checksums. The owner confirmed using ChatGPT for the Kestrel and Strider concepts.
- Added a local Git check and read-only CI checks for history, file integrity and npm advisories. The last four asset commits were reissued with a no-reply address and identical file trees.
- The library version is independent of individual asset versions. Publication and third-party rights review remain pending.
