# Red Canyon CPU preview

From the root run `bash renderers/red-canyon/rebuild.sh` with Blender 4.3.2, g++, OpenMP, ImageMagick 6 and FFmpeg with libx264. The first printed directory receives the MP4. Expect several GB of scratch storage. For the standard Cycles scene open the [packed environment](../../experiments/environments/red-canyon/blender/Bronco-Red-Canyon.blend).

The bridge combines regenerated Bronco motion with the stored landscape and camera. It assumes exactly 780 frames, specific mesh ordering, known texture sizes and trusted native binary buffers. Revisit the hardcoded indices in render.cpp when geometry changes. Never run it on arbitrary caches. Shadow, dust and blur are approximations. Lighting differs from Cycles.

Copy Telemetry.html beside Red-Canyon-1080p60.mp4 and Canyon-431.png to view the simulated telemetry locally. VIDEO.txt describes the earlier standalone package. The script here regenerates caches instead of storing them in Git.
