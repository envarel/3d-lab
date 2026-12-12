# Iris

[Kit](../../../packages/iris.zip) · [Blender scene](blender/Iris.blend) · [Credits](CREDITS.md) · [Third-party notices](THIRD_PARTY.md)

![Iris](exports/Drift.png)

A hovering automaton with a 47-bone rig, articulated fingers, segmented lower body and procedural surfaces.

Frames 1–360 show Drift. Frames 361–660 show Interface. For isolated motion, select the armature in the Action Editor and choose Drift, Interface or Hover. Loop from zero for 360, 300 or 240 frames respectively. The final key repeats the first pose. Rest returns the model to its assembly pose.

The two supplied films use 2 × 2 spatial sampling and studio shading. The Cycles stills use the scene camera and can differ in reflections and exposure.

[Drift](exports/Drift.png) · [Interface](exports/Interface.png) · [Orbit](exports/Orbit.png) · [Drift](exports/Drift.mp4) · [Interface](exports/Interface.mp4)

The packed Blender file is the editable source. Open with Blender 4.3.2. The stills use Cycles and Open Image Denoise. The supplied 1080p60 films use separate offline renderers. All media are silent. See [render notes](../../../docs/RENDERING.md).

## Animated GLBs

[LOD 0](exports/Iris-LOD0.glb) · [LOD 1](exports/Iris-LOD1.glb) · [Build instructions](../../../docs/FLIGHT.md)

The GLBs contain the 47-joint rig with Hover (4 s), Drift (6 s) and Interface (5 s). The duplicate endpoint closes each loop. The floor and shot cameras stay in Blender. Select Hover for an idle pose.

LOD 0 has 221,122 triangles. LOD 1 has 83,466. Both GLBs embed repeating color and roughness/metallic textures over material factors derived from the original shaders. Procedural bump detail and studio lighting differ in Blender. Choose LOD 1 for lighter playback.
