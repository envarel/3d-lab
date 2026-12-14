# Asset categories

| Category | Assets |
| --- | --- |
| [Aircraft](aircraft/) | [Cobra Alpine](aircraft/cobra-alpine/) · [F-22 Afterrain](aircraft/f22-afterrain/) |
| [Animals](animals/) | [Bay Horse](animals/bay-horse/) |
| [Cars](cars/) | [Ford Bronco DR](cars/ford-bronco-dr/) including Ridge |
| [Characters](characters/) | [Nova](characters/nova/) · [Orbit](characters/orbit/) · [Elias Renn](characters/elias-renn/) |
| [Environments](environments/) | [Red Canyon](environments/red-canyon/) |
| [Props](props/) | [M4 Studio](props/m4-studio/) |
| [Robots](robots/) | [Iris](robots/iris/) · [Kestrel](robots/kestrel/) · [Strider 06](robots/strider-06/) · [Vesper](robots/vesper/) |

Use one folder per asset at `experiments/<category>/<asset-id>/`. Use lowercase plural category names and unique asset IDs. Add a category directory when needed. Keep variants beside the original. Link to dependencies instead of copying them. ZIPs and thumbnails use the same ID across categories.

The browser reads the category from the parent folder. A generated kit uses experiment.json. Bay Horse extends the studio format with a list of packaged deliverables, four runtime levels and animation metadata. A standalone Blender scene uses studio.json with a scene path, preview filenames, frame count, frame rate, source credits and licensing. See [M4 Studio](props/m4-studio/) for an example. Include Readme.txt, README.md, CREDITS.md, THIRD_PARTY.md, blender/ and exports/. Add a WebP thumbnail under gallery/ using the asset ID. Run `python3 tools/studio.py m4-studio` with the corresponding ID to package a standalone scene. Update assets.sha256 and run full validation.
