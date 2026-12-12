# Nova

Flight crew member with a swept-back bun, orange shoulder panel and three facial controls. Signal uses the right arm.

[![Nova in the studio](exports/Hero.png)](exports/Detail.png)

[Complete kit](../../../packages/nova.zip) · [Blender](blender/Nova.blend) · [LOD 0](exports/Nova-LOD0.glb) · [LOD 1](exports/Nova-LOD1.glb) · [Playback](exports/Motion.mp4)

[Detail](exports/Detail.png) · [Side](exports/Side.png) · [Rear](exports/Rear.png)

## Working with the model

The 52-bone rig opens on Idle. Use the Action Editor to switch clips. Select the head mesh and open Object Data Properties to mix BrowLift, Smile and NarrowEyes. These three shape keys also export as manual morph targets. The eyes and hair use a baked portrait atlas. This model suits medium shots. It has no speech rig or independent gaze. Styling and side details are inferred from the supplied views.

The rest bounds measure approximately 0.56 × 0.35 × 1.77 m in Blender axis order. Use LOD 0 at 86,084 triangles or LOD 1 at 27,602 triangles. The Blender source retains the studio setup. GLBs use simplified real-time materials.

| Loop | Frames at 30 fps | Seconds |
| --- | ---: | ---: |
| Idle | 120 | 4 |
| Run | 24 | 0.8 |
| Signal | 90 | 3 |
| Walk | 36 | 1.2 |

The last key repeats the first. Play frames zero through the frame count minus one. All actions are in place. Supply world translation separately.

See [rebuild instructions](../../../docs/CAST.md), [studio metadata](studio.json), [credits](CREDITS.md) and [source notes](THIRD_PARTY.md). Original asset content uses [CC BY 4.0](../../../ASSET-LICENSE.md) to the extent of rights held.
