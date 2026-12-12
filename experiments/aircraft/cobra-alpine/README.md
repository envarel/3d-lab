# Cobra Alpine

[Kit](../../../packages/cobra-alpine.zip) · [Blender scene](blender/Cobra-Alpine.blend) · [Credits](CREDITS.md) · [Third-party notices](THIRD_PARTY.md)

![Cobra Alpine](exports/Liftoff.png)

An animated helicopter in a modeled mountain valley, with an apron, hangar, moving vegetation and dust.

The 24-second timeline runs at 60 fps. Inspect the apron at frame 1, liftoff at 319 and the riverbank at 937. Camera cuts occur at 571 and 841. The animation is an artistic study. The dense Blender scene has about one million polygons.

Flight.mp4 uses the supplied accelerated camera edit with precomputed environment passes and static background vegetation. Its lighting, effects and timing of cuts differ from the editable scene. The soundtrack and sequence strip were removed.

[Liftoff](exports/Liftoff.png) · [Apron](exports/Apron.png) · [Bank](exports/Bank.png) · [Flight](exports/Flight.mp4)

The packed Blender file is the editable source. Open with Blender 4.3.2. The stills use Cycles and Open Image Denoise. The supplied 1080p60 films use separate offline renderers. All media are silent. See [render notes](../../../docs/RENDERING.md).

## Animated GLBs

[LOD 0](exports/Cobra-Alpine-LOD0.glb) · [LOD 1](exports/Cobra-Alpine-LOD1.glb) · [Build instructions](../../../docs/FLIGHT.md)

The aircraft GLBs contain two synchronized 24-second takes at 60 Hz. In Place keeps the root at its starting position while retaining attitude and spinning rotors. Flight includes the baked world trajectory. Play one take at a time and reset the root before restarting Flight. The viewer tracks the moving root. The valley, camera, lights, dust and vegetation stay in Blender. The runtime mesh uses simplified glazing.

LOD 0 has 265,178 triangles. LOD 1 has 80,938. Both GLBs embed repeating color and roughness/metallic textures over material factors derived from the original shaders. Procedural bump detail and studio lighting differ in Blender. Choose LOD 1 for lighter playback.
