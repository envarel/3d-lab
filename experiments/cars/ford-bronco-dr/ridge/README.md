# Bronco DR · Ridge Run variant

[Ford Bronco DR and Ridge Run rights notice](../LICENSE.md)

This is the baked vehicle input to [Red Canyon](../../../environments/red-canyon/). Open [Bronco-Ridge.blend](blender/Bronco-Ridge.blend) or use `python3 tools/build.py ridge` from the root. The steps are build.py, fix.py, extract.py and finish.py. The generated film directory supplies frame matrices and tire loads to the final assembly.

The solver runs at 480 Hz and records at 60 Hz. Drive.csv includes a final endpoint at 13 seconds. Stage.glb travels with its course. Suspension.mp4 shows a half-speed second jump. Check frames 211, 436 and 464. See src/README.txt for the original distribution notes. Vehicle rights and motion limitations follow the [parent experiment](../).
