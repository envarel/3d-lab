# STRIDER 06

A Blender 4.3.2 reconstruction based on the supplied front, side and rear concepts. Approximate scale is 3.06 m tall. The robot faces Blender −Y. Its left hand appears on the viewer's right from the front.

## Playback

Open Strider06.blend and press Space. The 12-second Showcase action runs at 30 fps. Markers locate the scan, walk, compression, grasp and wave. To switch actions, select STRIDER in the Outliner, open Dope Sheet → Action Editor, pick a clip and use the frame ranges below. Turn overlays on for bones. The procedural material wear is visible in Cycles. The GLB uses the same rigid skin with simplified metallic and roughness materials. Give it an environment light.

| Action | Blender frames including endpoint | Use |
| --- | --- | --- |
| Showcase | 1–361 | Sequence, play 1–360 to loop |
| Idle | 1–151 | Stand and look |
| Survey | 1–133 | Rotate the waist and scan |
| Walk | 1–37 | Move the actor forward at 0.567 m/s |
| Walk.Travel | 1–145 | Four cycles with 2.72 m of forward travel on the Travel bone |
| Hustle | 1–24 | 1.164 m/s forward |
| Reverse | 1–43 | 0.417 m/s backward |
| Strafe.L, Strafe.R | 1–43 | 0.409 m/s sideways |
| Turn.L, Turn.R | 1–46 | Rotate the actor 22.35 degrees per cycle |
| Compress | 1–97 | Lower the chassis and recover |
| Standby | 1–136 | Fold down and reactivate |
| Wave | 1–115 | Raise the left wrist and spread fingers |
| Reach.L, Reach.R | 1–103 | Reach, close, release and withdraw |
| Grasp | 1–79 | Two-handed closing motion |

The last key is the loop boundary. Use the in-place cycles with the indicated actor movement. Showcase demonstrates stepping in place. Walk.Travel carries its own displacement. Extract that motion when repeating the clip over distance.

## Rig and materials

77 bones. Each metal part follows one bone with full weight. The leg solver computes the joint angles and aligns both halves of each hydraulic actuator before keyframing. These are baked poses. A live terrain solver, collisions and object contacts are outside the file. Small hoses are rigid decorative parts. Extreme poses can intersect. The Blender scene uses procedural paint and edge wear without external dependencies. The GLB is a dense inspection mesh with no UV atlas or LODs.

Find the scene in blender/ and the animated model, video and stills in exports/. See CREDITS.md and THIRD_PARTY.md for attribution and rights. This private review package contains one detail level. Source scripts are in experiments/robots/strider-06/src in the repository.
