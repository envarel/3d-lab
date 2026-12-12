BRONCO DR   /   RIDGE RUN     •     22
Blender 4.3.2    |    13 s    |    780 frames    |    60 fps

Open Bronco-Ridge.blend, click the 3D viewport and press Space.
For normal speed the project uses frame dropping. To inspect impacts, pause
and scrub the timeline with the arrow keys. Numpad 0 leaves camera view.
The upper right scene selector changes the inspection angle.
01  Shakedown         Full truck in a tight chase shot
02  Rolling chassis   Body panels removed, shared suspension animation
03  Front travel      Axle-height camera following the sprung body
04  Cockpit           Race cell and steering movement
05  Ridge profile     Wider side tracking shot with smoothed vertical travel

The views share objects and animation. For materials use Rendered view.
Cycles motion blur is on. Collection 16 contains animated volumetric dust,
hidden in the solid viewport to avoid drawing particle bounds. Toggle its
render icon for a clean pass. The export and video have separate shading.
Suspension.mp4 shows a second pass without the shell at half speed. The
animated transforms are sampled at 120 Hz for 60 fps playback.
Stage.glb includes a Chase camera for viewers that support imported cameras.
Ridge.mp4 uses a custom raster renderer, projected velocity blur and dust
sprites driven by the simulated contact loads. The GLB includes the entire
route, simplified materials and the travelling truck. It omits volumetric
effects. Viewers that frame the full landscape will initially show a small
truck. Use the Blender cameras for close inspection.

COURSE NOTES
Rolling start, offset ridges, climb, jump, crossed ruts, summit jump,
descending washboard and brake to rest. Approximately 193 m along the
course axis with a peak surface height of 11.2 m above the starting level.
Frame 211   First jump, about 0.53 m minimum wheel clearance
Frame 436   Summit jump, about 0.81 m minimum wheel clearance
Frame 464   Deep front compression on the second landing
Frame 780   Stopped
Open Telemetry.html alongside Ridge.mp4 after extracting the ZIP. The
charts track the film. Drive.csv includes one extra end sample at 13 s.
Column heave_m records vertical chassis origin displacement from the start.
Wheel travel is positive in compression. Clearance is the lowest modeled
tire over the enveloped road profile. total_load_g is summed vertical tire
force divided by static vehicle weight. It is not occupant acceleration.

SIMULATION
Motion was generated at 480 Hz and baked at 60 Hz. A prescribed route with
curvature-based steering drives a sprung platform with pitch and roll,
four wheel heights, separate compression and rebound damping, progressive
travel stops, tire stiffness, unilateral road forces and tire enveloping.
Acceleration uses estimated torque, automatic gear changes, speed control,
slope, drag and brake input. The jumps emerge from the road profile and
loss of tire load. There are no manually placed airborne poses.
The rear axle follows both rear hubs. Link alignment and length are solved
from endpoints. Tire meshes are rigid with small visual ground penetration
allowed at compression. The simplified vertical contact and steering model
does not solve complete tire slip, powertrain or rigid joint constraints.
Spring, damping and mass distribution values are estimates. Results are
illustrative and do not predict real Ford performance. The unoccupied
truck uses the earlier No. 22 visual reconstruction, with inferred internals.
Changing the mesh alone does not recalculate baked motion.

ASSETS AND REFERENCES
https://www.multimatic.com/what-we-do/vehicle-development/ford-bronco-dr/
https://www.netcarshow.com/ford/2023-bronco_dr/
CC0 environment and terrain from Poly Haven
Rocky Ridge by Greg Zaal and Gravel Road by Amal Kumar
https://polyhaven.com/a/rocky_ridge
https://polyhaven.com/a/gravel_road
Packed DejaVu Sans Bold license in Source.

REBUILD
In a writable copy of Source on Linux, run bash rebuild.sh with Blender
4.3.2, DejaVu Sans Bold, ImageMagick, g++ with OpenMP and FFmpeg installed.
The Blender file needs no scripts or external assets for playback.
