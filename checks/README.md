# Checks

Run them all before a release:

```
node checks/run.mjs
```

It takes about half a minute and needs Node 18 or later. Build the skin first.

The checks run on the skins site's own engine, which isn't ours to share. To get it, download `skin-lint.mjs` from the [skins site's guide](https://caldera.homes/music/skins/docs) and put it in `checks/engine/`. It fetches the rest the first time.

| Check | What it looks for |
|---|---|
| `linter` | What the skins site checks at upload |
| `unread` | Unused values in the drawings, which stop some Android phones drawing anything |
| `old-rooms` | Rooms kept with 1.0.0 still look the same |
| `stars` | Tapping and sliding to rate a chapter |
| `decorate`, `trimmings`, `lamp-colors`, `room-list`, `quick-tap` | Choosing, keeping, clearing and listing rooms |
| `turning` | Turning the phone doesn't lose anything (`old` acts like Plexamp before 5.1) |
| `book-returns` | A book that comes back gets the same room |
| `settings`, `shares` | Every setting, the packs and matching by author |
| `layouts`, `panel-sizes` | Nothing overlaps or goes off the screen |
| `moth` | The moth flies about half the time |

`speed.mjs <old skin> <new skin>` compares how long two versions take to think, for changes that might slow it down.

These run on a PC, so they can't show everything a phone does. All the book titles are made up or old test words.
