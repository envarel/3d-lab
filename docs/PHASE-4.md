# Phase 4 · Local asset catalog

Browse the multi-format kits without extracting the [Phase 3 kits](PHASE-3.md). The catalog runs on your machine. Python serves files from the private checkout. Three.js renders them in your browser. No engine, Blender installation or public hosting is required.

## Start

Use Python 3.12, Node.js with npm and a Git LFS checkout. From the repository root run the following once after cloning.

```sh
git lfs pull --include="packages/*.zip"
npm ci --prefix catalog --ignore-scripts
```

Start the catalog with `python3 catalog/server.py` and open [the local viewer](http://127.0.0.1:4310). Use `--port 4311` if the default port is taken. Press Ctrl+C to stop. Once the packages and dependencies are installed, browsing works offline. The dependencies are pinned in the catalog lockfile. Fonts, icons, textures and previews are served locally.

The server binds to IPv4 loopback and serves explicit file routes for the tracked kits and [local builds](PHASE-5.md). It has no login system. Keep it local. Do not expose it through a tunnel or deploy it to a public host. Original assets use CC BY 4.0. Third-party rights remain separate. See [asset terms](../ASSET-LICENSE.md).

## Browse and inspect

- Search by name, category, component or clip. Try `impeller`, `cars` or `mesa`. The address fragment identifies the selected asset.
- Drag to orbit, right-drag to pan and scroll to zoom. On a touchscreen, use one finger to rotate and two to zoom or pan. Dragging in Canyon leaves the tracking camera. Reset to follow the vehicle again.
- Choose a detail level to inspect that GLB. Start with LOD 1 for Kestrel and Bronco, LOD 2 for Canyon. LOD 0 is the largest and can be slow on integrated GPUs. Canyon lists both unique and instanced triangle counts.
- Play or pause, scrub, change speed or toggle looping. Kestrel has 18 clips. Bronco runs in place and Canyon follows the course. Open a component or collision proxy to inspect it separately. Select a level to return to the animated assembly.
- Download a full ZIP, use the GLB size link to save just the selected model, or use a component's download arrow. Metadata provides the measured package JSON.
- The **Preview** tab plays the recorded animation or turntable. Use it on slower devices or if WebGL 2 is unavailable. If a ZIP is missing, fetch it with Git LFS and restart the server.

Press `/` to search, `Space` for playback, `W` for wireframe and `R` to reset when focus is outside the controls. The question mark opens the guide.

## Rendering differences

The viewer uses studio lights and a soft ground shadow. Canyon uses atmospheric haze and batches repeated scenery by region. The recorded films include additional effects. As with any large scene, geometry counts alone do not guarantee a frame rate.

The original vehicle GLBs omit the base colors of four procedural materials. In 3D view, untextured white surfaces with the following names receive the Blender values in linear RGB. Downloads preserve the original bytes. If a separate viewer shows white tires, apply these values there.

| Material | Linear RGB | Roughness |
| --- | --- | ---: |
| Vulcanised rubber | 0.022, 0.023, 0.026 | 0.69 |
| Lugs | 0.033, 0.034, 0.035 | 0.64 |
| Carbon composite | 0.026, 0.029, 0.035 | 0.32 |
| Ballistic textile | 0.016, 0.018, 0.021 | 0.84 |

## Developer checks

Run `python3 -m unittest discover -s tests` and `python3 tools/validate.py --full`. The optional browser test needs Python Playwright and Chromium on PATH or Playwright's Chromium installation. Run `python3 catalog/smoke.py` from the root. It starts a temporary loopback server, checks category filtering, studio previews, interactive models and video fallback, writes review screenshots under build and stops the server.

The server reads package metadata at startup. Keep its explicit project list and file routes narrow. When updating kits, review them first with the [packaging guide](PHASE-3.md), restart the viewer and check every affected model. Dependencies used by the catalog are Three.js (MIT), Lucide (ISC with Feather portions under MIT) and Inter (OFL 1.1).

Select Animals → Bay Horse for a skinned model with seven clips and four detail levels. Preview plays the action reel. The GLB links read from the private ZIP.

Use the category filter to browse by folder. Standalone Blender entries such as M4 Studio show selectable renders and a ZIP download. Open the scene in Blender to play the animation.
