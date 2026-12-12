# Vesper

Four-armed automaton with 16 articulated digits, graphite panels and a luminous visor. Try Signal to see the upper arms move.

[![Vesper in the studio](exports/Hero.png)](exports/Detail.png)

[Complete kit](../../../packages/vesper.zip) · [Blender](blender/Vesper.blend) · [LOD 0](exports/Vesper-LOD0.glb) · [LOD 1](exports/Vesper-LOD1.glb) · [Playback](exports/Motion.mp4)

[Detail](exports/Detail.png) · [Side](exports/Side.png) · [Rear](exports/Rear.png)

## Working with the model

The 82-bone rig drives four arms with four three-joint digits per hand. Select a bone collection in Pose Mode to isolate one assembly. The Blender timeline opens on the 291-frame studio reel. The four GLB clips exclude the studio camera and assembly poses. Clearance tests sample the supplied poses. Adjacent parts meet at joints and extreme custom poses can intersect.

The rest bounds measure approximately 1.63 × 0.48 × 2.46 m in Blender axis order. Use LOD 0 at 130,519 triangles or LOD 1 at 63,716 triangles. The Blender source retains the studio setup. GLBs use simplified real-time materials.

| Loop | Frames at 30 fps | Seconds |
| --- | ---: | ---: |
| Idle | 60 | 2 |
| Run | 24 | 0.8 |
| Signal | 72 | 2.4 |
| Walk | 36 | 1.2 |

The last key repeats the first. Play frames zero through the frame count minus one. All actions are in place. Supply world translation separately.

See [rebuild instructions](../../../docs/CAST.md), [studio metadata](studio.json), [credits](CREDITS.md) and [source notes](THIRD_PARTY.md). Original asset content uses [CC BY 4.0](../../../ASSET-LICENSE.md) to the extent of rights held.
