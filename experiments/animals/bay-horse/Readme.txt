BAY HORSE 1.0.0   /   ENVAREL 3D LAB

Start with exports/Bay-LOD1.glb for real-time use. Each GLB includes one skin, all seven actions and embedded textures. LOD 0 is the most detailed. Choose switch distances on the target device. Use exports/Actions.mp4 to review the animations. The preview was captured from the same rig before the final GLB tangent and node hierarchy corrections.

Open blender/Bay-V.blend in Blender 4.3.2 for the editable asset. The Bay armature contains 37 bones. Choose an action in the Action Editor. The default action is Gallop. The leg solver is baked to editable local transforms. Set the playback range to 1 through the frame count below. The following frame is the repeated end key. The file uses meters, +X forward and +Z up. GLBs use +X forward and +Y up.

Action      Frames at 30 fps     Advance per cycle     Travel speed
Idle                  90                   0 m              0 m/s
Walk                  40                1.24 m           0.93 m/s
Trot                  26                2.12 m          2.446 m/s
Canter                23                2.84 m          3.704 m/s
Gallop                20                3.60 m           5.40 m/s
Jump                  42                   0 m              0 m/s
Graze                135                   0 m              0 m/s

The actions are in place. Apply forward motion once in your controller and scale the speed with the animation playback rate. Play Jump once. It includes a vertical arc, so avoid applying that arc twice. Set horizontal jump distance in the controller. Align stride phases when blending gaits.

The animated FBX carries all actions and embeds color, normal and roughness maps. Importers may prefix action names. Bay.obj and Bay.mtl are a static LOD1 snapshot. Keep the textures directory beside the OBJ. BaseColor is sRGB. Normal and ORM use linear data. ORM uses neutral occlusion in R, roughness in G and zero metallic in B. The 2048 folder also contains separate roughness for FBX. The coat color is baked. Surface grain and roughness are procedural approximations. Distant levels simplify individual hair bundles and facial details.

Collision.obj contains seven coarse convex proxies for placement. Collision.json describes corresponding capsules in Blender rest space. Convert their endpoints to bone-local space with the inverse bind transform before attaching. They omit the moving jaw, ears, tail and feet. Tune contacts in your controller.

This private package is intended for Blender and glTF workflows. Animation is artist-authored procedural motion. Device performance and engine-specific configuration must be tested for each project. See studio.json for metadata, SHA256SUMS for integrity and CREDITS.md and THIRD_PARTY.md for terms. Original creative assets use CC BY 4.0 to the extent of rights held. Credit Envarel 3D Lab and indicate changes.
