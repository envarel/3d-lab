# Library renders

Keep working frames in `build/hq` and review them before updating a kit. Use a fresh staging directory for each revision. Existing PNGs can be reused when resuming the same render. Do not reuse them after a change to lighting, geometry, camera, sampling or materials.

## Blender scenes and stills

Run from the hydrated repository root with Blender 4.3.2. The first command stages packed copies under `build/hq/experiments`. It preserves scene timing and sets Cycles to 100% resolution with a 3840 px long edge, 256 adaptive samples, a 16-sample minimum, a 0.02 noise threshold, at least six bounces and final denoising. Use a Blender build with a denoiser for F12 renders.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/final_scenes.py
blender -b --disable-autoexec experiments/robots/strider-06/blender/Strider06.blend --python-exit-code 1 -P tools/studio_stills.py
python3 tools/finish_stills.py build/hq/raw/Strider06/*.png
```

The preview stills use separate camera presets. This CPU build runs Cycles with up to 256 adaptive samples, a minimum of eight and a 0.055 noise threshold. It writes 16-bit PNG intermediates. The external Open Image Denoise RT filter operates on the display-referred RGB values before the final 8-bit PNG conversion. The host Blender build lacks integrated denoising. Use Python with NumPy, Pillow, the oidn binding and FFmpeg for this step.

| Subject | Finished still sizes in pixels |
| --- | --- |
| Nova, Orbit, Vesper | 2160 × 2592 and 2048 × 2048 details |
| Strider 06 | 3072 × 2048 |
| M4 Studio | 3840 × 1920 |
| Bay III and IV | 2560 × 1600 and a 3072 × 2048 portrait |
| Iris and Cobra Alpine | 2560 × 1440 |
| Kestrel | 2560 × 2560 cover source |
| Bronco and Red Canyon | 3840 × 2160 cover sources |

Use [the cast workflow](CAST.md) for Nova, Orbit and Vesper. The remaining stills use `studio_stills.py` with the corresponding Blender file. Bay II comparison images require the separate historical Bay II scene. Gallery cards are web derivatives. Bay V stills come from the detailed runtime mesh at 1920 × 1080.

## Animation

Use ModernGL, glcontext, EGL, NumPy, Pillow and FFmpeg with libx264. The player reads the GLB in the checkout or a staged GLB of the same name directly inside `build/hq`. Extract Red Canyon LOD0 from its verified kit for the terrain view. The player is specific to these assets and their authored transforms and clips.

```sh
unzip -p packages/red-canyon.zip red-canyon/LOD0.glb >build/hq/Red-Canyon.glb
for film in Nova Orbit Vesper Strider Actions Gallop OrbitHorse Kestrel Bronco_Spin Kestrel_Spin Canyon_Spin
do
  python3 tools/studio_playback.py "$film"
done
```

The studio reels sample motion at 60 Hz with 4× MSAA and encode H.264 at CRF 14. Nova and Orbit resolve 1728 × 2160 to 1080 × 1350 with Lanczos filtering. Vesper renders at 1080 × 1350. Kestrel and the three turntables use 1440 × 1440. Strider and the Bay V reels use 1920 × 1080. Studio lighting and simplified GLB surfaces differ from the Cycles stills. The turntables show model topology and scale in a separate viewer.

The four driving films use their original offline rasterizers and camera caches with a 3840 × 2160 visibility buffer resolved to 1920 × 1080 at 60 fps, BT.709 and H.264 CRF 13. The Bronco shakedown uses a softened horizon and full four-sample surface evaluation. The historical Bronco and Ridge film caches are external build inputs. See [the canyon renderer](../renderers/red-canyon) for the canyon workflow. Place the finished films in `build/hq/video` using the filenames in the asset exports.

## Additional Blender studies

Run `studio_stills.py` with Iris.blend or Cobra-Alpine.blend for the new studio images. Use the same external denoising step. The original 60 Hz offline films are retained with video streams intact. The Alpine package omits all audio, including the Blender sound strip. See each asset guide for differences between the supplied films and the editable scenes. Copy reviewed PNGs into the respective exports directories and run `python3 tools/studio.py iris` or `python3 tools/studio.py cobra-alpine`.

## Review and install

Inspect the actual pixels, including shadow edges, faces, reflections and moving details. Compare multiple points in every film. Check for texture seams separately from sampling noise. Keep the independent private variant builds outside the library.

`python3 tools/refresh_media.py strider-06` installs the staged masters for one of the initial nine slugs and rebuilds its kit. The command overwrites working files. For the three multi-format kits it verifies the previous archive, preserves its reviewed exports and replaces the scene and previews. For the other kits it uses the studio packager. Review the diff, refresh changed checksums in `assets.sha256`, run `python3 tools/validate.py --full` and follow the [release checklist](RELEASE.md). The validator checks saved scene settings and movie dimensions and frame rates. Visual review is still required.
