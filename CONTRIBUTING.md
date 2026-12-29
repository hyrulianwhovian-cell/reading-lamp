# How changes are made

This project follows gitflow.

| Branch | What it's for |
|---|---|
| `main` | Releases only, each with a version tag |
| `develop` | The next version |
| `feature/…` | One change, from `develop` and merged back into it |
| `release/…` | Last checks before a release; merged into `main` and `develop` |
| `hotfix/…` | An urgent fix, from `main`; merged into `main` and `develop` |

Pull requests go to `develop`. Add a line to [CHANGELOG.md](CHANGELOG.md) for anything a listener would notice.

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
