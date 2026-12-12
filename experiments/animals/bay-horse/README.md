# Bay Horse · experimental

[Private studio ZIP](../../../packages/bay-horse.zip) · [Credit](CREDITS.md) · [Third-party notices](THIRD_PARTY.md)

The ZIP includes the packed scene and selected renders. The repository adds build scripts, tests, walk video and the offline gallery.

## Bay III · 0.3.0

Open **Angles.html** locally in a browser to inspect the horse. Select Body or Head, then swipe, press the arrow keys or select a thumbnail. The stills are embedded, so the viewer works offline. **exports/Views.jpg** shows all twelve renders together.

## What changed

**exports/Hero.png** is a higher-sample portrait from an additional angle. The four head views and the saved scene use the close-range grooming pass. The eight full-body images and motion preview use the earlier, lighter coat shader on the same mesh.

Open **exports/Comparison.jpg** to compare the same poses with the preceding model. The focal length and framing of the head cameras were adjusted slightly to accommodate the new head angle. The images are actual Cycles renders.

| Area | What looked artificial | Changes in this scene |
| --- | --- | --- |
| Eyes | Uniform black ovals with two static highlights | Shaped corners, a convex eye surface with brown iris and horizontal pupil regions, a lower tear margin, finer lashes and reflections from the scene lights |
| Muzzle | A flat black oval, a rigid mouth line and little contour around the nose | Deeper nasal recess, asymmetric alar rim, curved lip crease and more volume around the nose and chin |
| Head and ears | Abrupt head angle and solid triangular ears | Skull tilted forward around the poll, sculpted cheek planes, longer ear tips and recessed ear cups |
| Skin and coat | Broad colour bands with uniform highlights | Rest-space pigment variation, local roughness, region-specific hair orientation, more mane and forelock strands |
| Body | Little distinction between thigh, shoulder and lower leg surfaces | Additional muscle contours, tendon grooves, subtle shoulder and hindquarter movement and ear motion |
| Lighting | Fill lights hid contact shadows | A directional sun, softer fill and an area light reflected in the eyes |

## Comparing views

The eight full-body cameras show frame 8. All four portraits show frame 7. Left and right refer to camera positions as seen from the front, with the horse facing the viewer. Left is the negative Y side in Blender. For the horse's anatomical left, choose the Right camera.

| Camera | Position |
| --- | --- |
| 00 Orbit | Full turn while tracking the walk |
| 01 Left, 05 Right | Opposite profiles |
| 02 Near, 04 Far | Front three-quarter views |
| 03 Front, 07 Rear | Straight along the line of travel |
| 06 Quarter, 08 Back | Rear three-quarter views |
| 09 Profile, 10 Portrait, 11 Blaze, 12 Cheek | Head studies |

**exports/Orbit.mp4** is a 768 × 480 motion preview at 30 fps. The PNGs in previews/Views have more detail. All were rendered in Blender Cycles and denoised with Open Image Denoise. The motion preview omits the short guard-hair modifier, retains the animated mane and tail, uses three samples per pixel and has some flicker and smoothing, especially in the grass and hair.

## Blender

Open **blender/Bay-III.blend** with Blender 4.3.2. All three environment maps are packed. Choose a camera under Scene Properties → Camera, then use View → Cameras → Active Camera (Numpad 0). Press Space for playback or F12 to render. The saved scene uses 1600 × 1000 and 64 samples. Short coat detail appears at render time.

The root moves forward along X by 3.72 m over three 40-frame strides. Frames 1–120 play for four seconds. Frame 121 marks the next stride boundary, so the walk repeats with a forward offset. The fixed cameras follow the root. The orbit camera also rotates three degrees per frame.

This is a procedural walk stored in shape keys, with no skeletal rig or motion capture. The scene is an editable visual study. The eye surfaces, muzzle, muscle deformation and coat are simplified. Ground contact checks measure planted hoof displacement on the flat path and do not establish biomechanical accuracy.

## Rebuild and validation

From the experiment folder in a hydrated checkout, with Blender on your path, run

```sh
blender -b --factory-startup --python-exit-code 1 -P src/Build.py
blender -b blender/Bay-III.blend --python-exit-code 1 -P src/Check.py
```

Build creates a fresh Bay-III-… directory under the working directory and writes the scene there. It does not overwrite the supplied file or regenerate the media. Check tests the supplied file. Substitute the newly generated path to check a rebuild. It checks camera count, orbit closure, timeline, packed images, travel, planted hoof drift and muzzle deformation over the 40 walk poses.

Render the high-resolution portrait with `blender -b blender/Bay-III.blend --python-exit-code 1 -P src/RenderPortrait.py`. The raw PNG is saved beside the scene.
