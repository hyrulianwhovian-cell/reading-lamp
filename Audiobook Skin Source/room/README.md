# The wallpaper and wood picture

`Audiobook Skin/pictures/room.webp` holds every wallpaper and the woods, drawn ahead of time so the skin only looks them up.
To change a pattern: edit `patterns.sksl`, run `node bake.mjs <folder with the skins site's canvaskit.cjs and .wasm>`, which
writes `room.png`, then `python shrink.py`, which saves it as `room.webp`, then `python build.py --package` in the folder above.
