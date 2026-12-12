# Phase 2 · Shared Blender tools

Run these from the repository root after [setup](DEVELOPMENT.md). The tests use Python and NumPy. The second command also needs Blender and hydrated source assets.

```sh
python3 -m unittest discover -s tests
python3 tools/build.py all --glb
```

The batch builds Ridge first and passes its new scene to Canyon. Shakedown and Kestrel run independently. Each job prints its own directory under `build/`. The runner reopens the saved scene, inspects each exported GLB and stops on the first failed check. Nothing is promoted into the archive automatically.

| Single target with `--glb` | Interchange files | Expected motion |
| --- | --- | --- |
| `kestrel` | Kestrel.glb, Kestrel_LOD1.glb | 18 named actions per rig |
| `ford-bronco-dr` | Bronco-DR.glb | Eight seconds in place |
| `ridge` | Stage.glb | 780 frames along the track with a chase camera |
| `red-canyon` | Red-Canyon.glb | 780 frames along the wash with the Overlook camera |

## Where to make changes

- [Geometry](../shared/geometry.py) emits ordered vertex and face buffers. Preserve winding, seam closure and the two separate cap buffers for rods. Kestrel uses its own modelling scale before assembly. Canyon keeps its vectorized terrain mesh path.
- [Shading](../shared/shading.py) creates Principled surfaces and light data from scene-linear colors. Recipes own texture networks, light placement, linking and exposure.
- [Suspension](../shared/suspension.py) advances one wheel per call. Keep four independent Corner instances. Each recipe supplies chassis height and velocity at each hub, terrain height, step length in seconds and static load in newtons. It applies the returned forces to the body and uses the clipped travel for the linkage. The Ridge preset includes ground velocity in tire damping.
- [Road](../shared/ridge.py) supplies the same centerline and terrain height to Ridge physics and Canyon scenery. Regenerate both together after editing it.
- [Export](../shared/export.py) handles selection, geometry conversion, terrain UVs and Blender glTF settings. Its edits are temporary. Kestrel adds its own material packing and clip metadata.

To try a different spring rate in Python, make a new immutable preset and initialize a fresh wheel at static equilibrium.

```python
from dataclasses import replace
from shared.suspension import Corner, RIDGE

front = Corner(replace(RIDGE, front_rate=65000), front=True)
response = front.step(dt=1/480, ground=.01, chassis=0,
                      chassis_velocity=0, static_load=6900)
print(response.travel, response.load)
```

Keep the vehicle mass calculation consistent with any wheel mass change. Both recipes currently assume 79 kg per wheel. These simplified contact and spring models are intended for animation.

## Regression checks

Use the printed job directories for the following examples. The telemetry comparison checks every column against the archive with an absolute tolerance of 0.000001 in the recorded units. Intentional tuning changes require reviewing the resulting differences.

```sh
bronco=experiments/vehicles/ford-bronco-dr
python3 tools/telemetry.py "$bronco/exports/Drive.csv" "$SHAKEDOWN_JOB/Drive.csv"
python3 tools/telemetry.py "$bronco/ridge/exports/Drive.csv" "$RIDGE_JOB/Drive.csv"
python3 tools/glb.py "$CANYON_JOB/Red-Canyon.glb"
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/check_import.py -- "$CANYON_JOB/Red-Canyon.glb"
```

The GLB checker targets Blender's embedded indexed triangle exports. It reads binary accessors, checks bounds and finite data, verifies vertex counts and indices, checks animation time ordering and quaternion lengths, and requires movement. The route checks expect 780 root translations over 190 metres and a moving camera. The optional import check opens each supplied GLB in a new empty scene and verifies that the route survives conversion back into Blender. Run it only in a disposable background process. Use a viewer for visual review.

## Verification and limits

All five GLBs imported back into Blender on Linux. With Blender 4.3.2 the two Kestrel exports contained 125,008 and 50,468 triangles. Shakedown contained 473,024, Ridge 939,179 and Canyon 2,488,954. Maximum absolute telemetry differences were below 0.000000001 across all 481 Shakedown and 781 Ridge samples. The archived and rebuilt Ridge frame 436 had identical decoded pixels at 480 × 270, three Cycles samples and motion blur off.

The Canyon GLB uses one camera and approximates terrain shading with UV-mapped images. Cycles volume dust, procedural details and the other five views remain in Blender. Exporter warnings about multiple texture nodes can occur on Kestrel. Inspect materials in the destination viewer. External engine playback, full movie rendering and rights clearance are outside this check.
