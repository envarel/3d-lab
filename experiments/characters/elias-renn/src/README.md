# Rebuilding the development study

Work from this src folder in an isolated copy with Blender 4.3.2. The supplied static baseline is stored separately from the kit. It has a different mesh layout from the rigged scene. Only use rig.py and turn.py with that baseline. Set BASE to its absolute path. Leave the rigged master untouched.

```sh
mkdir output
blender -b --disable-autoexec "$BASE" --python-exit-code 1 -P rig.py
for i in 0 1
do
    blender -b --disable-autoexec "$PWD/output/Elias-Renn.blend" --python-exit-code 1 -P export.py -- "$i"
    python3 fixuv.py "$i"
done
```

To export directly from the kit without the baseline, start with an empty output folder and replace the scene path in the loop with "$PWD/../blender/Elias-Renn.blend". Run fixuv.py once after each export. The UV order comes from Blender's mesh join and depends on the original object order. Check the uniform after any mesh edits. Changing skeleton names requires corresponding edits in motion.py.

To render a neutral three-quarter comparison use the command below. Other camera names include Front, Profile, Back and Portrait.

```sh
blender -b --disable-autoexec "$BASE" --python-exit-code 1 -P turn.py -- Turn
```

The output is a 16-bit intermediate. Finish with Open Image Denoise as documented in the lab's tools/finish_stills.py. Keep intermediate frames out of the public gallery.
