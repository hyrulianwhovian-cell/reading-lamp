# Contributing

You're welcome to fork Reading Lamp, change it for yourself, or send a change back. For anything big, such as new artwork or a new feature, please [open an issue](https://github.com/hyrulianwhovian-cell/reading-lamp/issues/new/choose) first, so nobody's work is wasted.

## Sending a change

1. Fork the repo. Untick **Copy the `main` branch only**, so you get `develop` too.
2. Make a branch from `develop`, such as `feature/new-teapot`.
3. Make your change in `Audiobook Skin Source`.
4. Build the skin with `python build.py --package`, and try it in Plexamp.
5. Run `node checks/run.mjs`. It needs one download first: see [checks/README.md](checks/README.md).
6. Open a pull request to `develop`. Say what changed, and add a picture if it's something you can see.

Every change is reviewed before it's merged. Only send art that you made or have permission to share. The skin is under [CC BY-NC 4.0](LICENSE.md), and your change will be too.

## Branches

This project follows gitflow.

| Branch | What it's for |
|---|---|
| `main` | Releases only, each with a version tag |
| `develop` | The next version |
| `feature/…` | One change, from `develop` and merged back into it |
| `release/…` | Last checks before a release; merged into `main` and `develop` |
| `hotfix/…` | An urgent fix, from `main`; merged into `main` and `develop` |

Add a line to [CHANGELOG.md](CHANGELOG.md) for anything a listener would notice.

## Rules that protect people's rooms and settings

- Never rename or renumber a setting.
- The Decorate format can't change: `KINDS` and `SLOTS` in `decorate.py` stay as they are, and new kinds go at the end of `TRIMS`.
- Everything that varies from book to book can be chosen in Decorate.

## Before merging

Build the skin and run `node checks/run.mjs`. See [checks/README.md](checks/README.md).

## Where things are

- `Audiobook Skin Source/build.py` builds the skin; `decorate.py` is the Decorate feature.
- `drawings/` and `glass/` hold the drawings. `build.py` makes a small file for each design from them, so change these and not the built ones.
- `room/` makes the wallpaper and wood picture.
