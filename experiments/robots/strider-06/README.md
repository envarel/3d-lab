# Strider 06

![Strider front view](exports/Front.png)

[Blender](blender/Strider06.blend) · [GLB](exports/Strider06.glb) · [Video](exports/Motion.mp4) · [Kit](../../../packages/strider-06.zip) · [Clip guide](Readme.txt) · [Metadata](studio.json)

[Optics](exports/Optics.png) · [Profile](exports/Side.png) · [Rear](exports/Rear.png) · [Three-quarter view](exports/Hero.png)

This six-legged robot uses an alternating tripod gait with independent toe pads and telescoping actuators. The upper body rotates at the waist. The head, shoulders, elbows, wrists and fingers have separate joints. The first library edition refines the helmet bands, lens assemblies, chest latches, rear hoses and surface wear.

Open the scene and press Space for the twelve-second Showcase. Walk.Travel moves forward 2.72 m. The other locomotion actions need matching actor movement. The baked rig has no terrain sensing or grasp constraints. The GLB includes one dense mesh level with simplified materials. Use the Blender scene for procedural paint wear.

## Rebuild

Run `python3 tools/build.py strider-06` from the repository root in Blender 4.3.2 with Python 3.12 and NumPy installed. Use the [render workflow](../../../docs/RENDERING.md) for the reviewed scene and runtime file. The motion reel uses the GLB Showcase at 60 fps.

The supplied stills were denoised with Open Image Denoise. Compare the eye barrels and helmet seams in Optics, the silhouette in Side and the spine in Rear. Verify all 17 clips and the ground contacts before updating the library. Keep the action and bone names stable. Update studio.json and checksums alongside changed binaries. Run `python3 tools/studio.py strider-06` from the root to refresh the package.

Private review pending. See [credits](CREDITS.md) and [rights](THIRD_PARTY.md).
