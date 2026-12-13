# F-22 Afterrain

[Download kit](https://github.com/envarel/3d-lab/releases/download/f22-afterrain-v1.0.0/f22-afterrain.zip) · [Silent film](exports/Motion.mp4) · [Blender scene](blender/Afterrain.blend) · [Credits](CREDITS.md) · [Third-party notices](THIRD_PARTY.md)

![Aircraft lifting off over a rain-darkened runway](exports/Liftoff.png)

The 24-second camera sequence follows a fictional flight over a mountain airfield. The aircraft banks over the trees and returns to the wet runway. The full Blender scene includes the set and lighting. Use the aircraft-only GLBs for interactive playback.

| Export | Triangles | Suggested use |
| --- | ---: | --- |
| [LOD 0](exports/Afterrain-LOD0.glb) | 268,347 | Close views |
| [LOD 1](exports/Afterrain-LOD1.glb) | 114,757 | Interactive preview |

Both exports include **In Place** and **Flight**. The second clip moves the root through the scene. Play each clip once. The materials are simplified for glTF. Test the mesh budget on target hardware.

| [Bank](exports/Bank.png) | [Rollout](exports/Rollout.png) |
| --- | --- |
| ![Bank over mountain forest](exports/Bank.png) | ![Late light on the wet runway](exports/Rollout.png) |

The supplied 1080p stills used Cycles at 24 samples followed by external denoising and a small amount of the original image blended back in. The supplied 1080p60 preview uses a separate renderer. The editable scene has higher final render settings. See [playback and rendering](Readme.txt) and [metadata](studio.json).
