# Elias Renn · Research scientist

[Download Elias Renn 1.0.0](https://github.com/envarel/3d-lab/releases/download/elias-renn-v1.0.0/elias-renn.zip)

[Portrait](exports/Portrait.png) · [Three-quarter view](exports/Turn.png) · [Motion preview](exports/Motion.mp4)

Version 1.0.0 for Envarel 3D Lab. Start with the packed Blender 4.3.2 scene or import one GLB at a time. Both levels share 29 joints and 11 actions. The character faces −Y in Blender and +Z in glTF. Units are meters.

## Playback

Select the Elias Renn armature and switch actions in the Action Editor. The timeline opens on Idle. Set the end frame to the desired action length minus one for loops. Both runtime files contain independent clips.

| Action | Seconds | Use |
| --- | ---: | --- |
| Idle | 4 | Quiet posture and breathing |
| Walk | 1.2 | In place, start near 0.71 m/s |
| Run | 0.8 | In place, start near 1.46 m/s |
| LookAround | 3 | Head and torso scan |
| Examine | 3.5 | Right hand inspects a small imaginary object |
| Terminal | 3 | Left hand reaches to an imaginary terminal |
| Sit | 1.5 | One shot, ends seated |
| Stand | 1.5 | One shot, begins seated |
| Talk | 3 | Jaw, head and arm gesture |
| Concern | 1.5 | Brow and head motion |
| Surprise | 1.5 | Brow lift and recoil |

Place a seat behind the character for Sit, hold the last frame, then play Stand. Blend between action states. Tune movement speed to your controller. The feet have no runtime ground solver. Check the coat at the hips and the elbows at extreme angles. The finger controls curl each digit as a unit. There is no prop, eye tracking, blink control, mouth interior or phoneme rig. Talk is a body performance.

## Appearance and review

The editable master uses hair curves, layered materials and procedural microdetail. The runtime versions use opaque hair strips, reduced meshes and simpler materials. Texture projections retain some lighting. Use Blender for portraits. Expect differences in hair, seams, eye response and skin in real time.

The neutral studio stills use the polished geometry before posing. Cycles CPU, adaptive sampling with a 512 sample ceiling, 0.06 threshold and 8 minimum samples, 16-bit intermediate PNG and external Intel Open Image Denoise. The shipped scene enables Cycles denoising with a 0.02 adaptive threshold and 16 minimum samples. For Blender builds without a denoiser use the external workflow. The motion preview shows the detailed runtime asset at 1920 × 1080, 60 fps with 4× MSAA.

## Validation

From the extracted release directory run `sha256sum -c SHA256SUMS`. The studio manifest lists exact clip durations and triangle counts. Both GLBs passed the lab's geometry and motion checks and reimported into Blender. See [credits](CREDITS.md), [rights](THIRD_PARTY.md) and [rebuild instructions](src/README.md).
