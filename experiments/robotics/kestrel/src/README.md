# Kestrel  /  Hover robot

A 3D interpretation of the four supplied views. The scale, internal forms, joints and motion timing were designed for this version. The robot measures about 2.49 m across and 2.23 m high at rest.

## Playback

Open Kestrel.blend in Blender 4.3.2 or later. Press Space to play Hover. For other clips, select the Kestrel armature and open the Dope Sheet in Action Editor mode. Choose an action from the dropdown. Set the timeline end to the number in the table for loops. Add one frame for the final pose of a one-shot. The first frame is 1.

Import Kestrel.glb as a skinned glTF 2.0 scene in a compatible viewer or engine. Choose Hover for the default loop. Some viewers start with animation paused. The GLB carries the skeleton, animations and embedded materials. The studio setting is in Blender only.

Kestrel.mp4 shows Hover, Scan, Grasp, Sweep, Iris_Pulse, Stagger and Shutdown in sequence. The preview uses the GLB skeleton and mesh with a separate turntable camera and lighting. The PNGs are Blender Cycles renders.

## Animation library

| Clip | Seconds | Frames at 60 fps | Playback |
|---|---:|---:|---|
| Hover | 3 | 180 | Idle loop with suspended arms and opposite rotor spins |
| Rotors | 1 | 60 | Only the two impellers, two revolutions each |
| Startup | 2 | 120 | Lift from standby into hover |
| Shutdown | 2 | 120 | Slow the rotors and fold into standby |
| Scan | 3 | 180 | Look across both sides and return |
| Cruise | 2 | 120 | Forward flight loop |
| Reverse | 2 | 120 | Backward flight loop |
| Bank_L / Bank_R | 2 | 120 | Sustained bank loops |
| Boost | 1.5 | 90 | Faster flight loop |
| Dodge_L / Dodge_R | 1 | 60 | Lateral excursion and recovery |
| Guard | 2 | 120 | Raised forearms loop |
| Grasp | 2 | 120 | Reach, flex the fingers and release |
| Sweep | 1.2 | 72 | Wind up, sweep and recover |
| Iris_Pulse | 1.5 | 90 | Raise the cyan arm, rotate the iris and recover |
| Stagger | 1 | 60 | Hull deflection and recovery |
| Power_Loss | 2 | 120 | Unsteady descent ending in a slumped pose |

Startup, Shutdown and Power_Loss change pose between endpoints. The other clips have matching endpoints. Use short crossfades when switching poses. Rotors is a partial action. Start it from a neutral pose or mask it to Impeller.L and Impeller.R. Full-body clips already include fan motion.

The scene stays in place. Move its parent for world travel. The Hover bone adds local bobbing and dodge offsets. L and R follow the front reference as viewed on screen. The claw is on the left.

## Technical notes

- One mesh, 125,008 triangles, 13 material sections and 19 joints. Each vertex follows a single joint to preserve rigid surfaces.
- Blender uses Z up and faces the robot toward negative Y. The GLB uses Y up and faces positive Z. The GLB samples keys at 30 Hz with linear interpolation for playback at arbitrary rates.
- The three 1024 px maps use repeating, overlapping surface UVs. Wear contains color variation, Finish uses green for roughness and blue for metallic, and Etch supplies tangent-space normals. Use environment reflections and bloom for the illuminated surfaces.
- The separate Kestrel_LOD1.glb has 50,468 triangles. It simplifies the fans, rings and fasteners while preserving the same bind matrices and all 18 clips. Set your own distance threshold to switch models. Choose engine-specific collision shapes, animation transitions and effects for the intended runtime. No audio, gameplay controller or lightmap UV set is included.

## Rebuild

The Blender file has its images packed. To regenerate both model files, open a terminal in Source and run the following using Blender 4.3.2. This writes Kestrel.blend and Kestrel.glb in that working directory.

    blender -b --python-exit-code 1 -P Build.py

Use Build_LOD1.py in place of Build.py to generate the reduced mesh in the same folder. Keep both Python files together.

The included PNG maps are ready to use. The optional finish_maps.py script regenerates them with NumPy and Pillow.
