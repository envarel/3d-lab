FORD BRONCO DR    /    22     •     DESERT SHAKEDOWN
Blender 4.3.2     |     metres     |     60 fps     |     frames 1–480

Open Bronco-DR.blend and press Space in the 3D viewport.
Use the scene selector in the top bar for the following views.

01   Shakedown       Complete truck with travelling chase camera
02   Rolling chassis  Shell and bumpers removed, overview of the frame
03   Front travel     Low camera at the front left suspension
04   Cockpit          Camera inside the two-seat safety cell

The scenes share objects and actions. Edits to geometry or animation affect all
views. View-layer exclusions control the shell independently. For the printed
graphics switch to Material Preview or Rendered mode. Use Numpad 0 to leave
the camera, then orbit. At frame 1 the truck is at the origin and faces -X.
If playback is slow, set Playback > Sync > Frame Dropping.

The GLB contains the animated vehicle in place. This keeps it centered in
viewers. It retains the local steering, wheel, chassis and suspension motion,
without the terrain, camera or forward path. Some procedural finishes simplify
during glTF export. Playback resets at the end of the run.
The MP4 uses the evaluated Blender geometry and motion with a separate raster
renderer for the lighting and terrain. The stills are Blender Cycles renders.
Open Telemetry.html beside the MP4 to scrub the test and see wheel travel.

WHAT THE MOTION REPRESENTS
The simulated truck accelerates through a gear change, crosses offset bumps,
changes direction, brakes and settles. Peak speed is 51.4 km/h on this course.
The Drive.csv log includes an endpoint sample at 8.000 s. Travel is measured
from the static position with positive values indicating compression.
The distance column measures progress along the main course axis.

A 240 Hz numerical model drives body heave, pitch and roll and four wheel
heights. It includes estimated torque, gear changes, resistance, different
bump and rebound damping, progressive stops and a tire contact approximation.
The steering follows a prescribed path. The rear beam follows both rear wheel
heights. Front wishbones, tie rods, driveshafts, rear links and telescoping
dampers use animated endpoint transforms. This approach permits small length
changes. The wheels can leave the ground, and rigid tire meshes can pass a
few centimetres into the terrain under load.
Motion is baked to editable keyframes. Moving the terrain alone will not
regenerate it. The optional Python source in the archive can rebuild the run.

REFERENCE AND SCALE
Ford launch photos and specifications, including engine and side views
https://www.netcarshow.com/ford/2023-bronco_dr/
Multimatic development photos, including exposed frame and DSSV components
https://www.multimatic.com/what-we-do/vehicle-development/ford-bronco-dr/

No. 22 launch graphics redrawn from photographs. Published targets used
for scale include 37 x 12.50 R17 tires, 73.7 / 73.3 inch tracks, 15.8 / 17.4
inch total front / rear travel, 4.70 axle gearing and about 6,200 lb mass.
The 116.1 inch wheelbase is an assumption based on the four-door platform.
The composite sides, cage, V8 bay, transmission, underbody, fuel cell,
cooling assembly and cockpit are visual reconstructions. Some details,
surface contours, graphics and hidden mountings are inferred. The vehicle
is unoccupied. The engine and gearbox have exterior detail only. The dash
display is decorative. Spring rates, tire compliance, damping, torque map,
inertia and controls are estimates. No proprietary CAD or measured vehicle
telemetry was available. Use this project for visualization only.

OPTIONAL REBUILD
Run from a writable copy of the Source folder with Blender 4.3.2 on Linux
and DejaVu Sans Bold installed. Keep DR.png next to build.py. This writes
a fresh single-scene project and CSV, replacing files of the same names.

SAVE=1 SIZE=100 SPP=32 SHOTS='' blender -b --python-exit-code 1 -P build.py
blender -b Bronco-DR.blend --python-exit-code 1 -P export.py
blender -b Bronco-DR.blend --python-exit-code 1 -P images.py

The packed project runs without Python. The typeface license is in Source.
