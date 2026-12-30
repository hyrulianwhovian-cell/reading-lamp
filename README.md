# Reading Lamp

A cozy reading-room player for audiobooks: a skin for [Plexamp](https://www.plex.tv/plexamp/).

**[See it on the Plexamp skins site](https://caldera.homes/music/skins/s/reading-lamp)**

<p align="center">
  <a href="docs/overview/1-reading-lamp.webp"><img src="docs/overview/1-reading-lamp.webp" width="48%" alt="Reading Lamp, a cozy reading-room skin for audiobooks in Plexamp: three books on their shelves, each under a stained-glass lamp with a cat on top"></a>
  <a href="docs/overview/2-unique-rooms.webp"><img src="docs/overview/2-unique-rooms.webp" width="48%" alt="Unique rooms per book: six books, each with its own wallpaper, lamp, shelf, cat and bookmark"></a>
  <a href="docs/overview/3-themed-authors.webp"><img src="docs/overview/3-themed-authors.webp" width="48%" alt="Themed variants for specific authors: rooms for Matt Dinniman, Alexandre Dumas, Arthur Conan Doyle and Brandon Sanderson"></a>
  <a href="docs/overview/4-customization.webp"><img src="docs/overview/4-customization.webp" width="48%" alt="Complete customization: decorating a room, two styles of contents page, the lamp switched off, and the desktop layout"></a>
</p>

Your book stands on a shelf under a stained-glass lamp, with its whole cover showing. Each book gets a room of its own, with a cat, a mouse and a moth, and you can decorate any of them yourself.

## Install

1. Download the `.plexampskin` file from the [skins site](https://caldera.homes/music/skins/s/reading-lamp) or the [latest release](https://github.com/hyrulianwhovian-cell/reading-lamp/releases/latest).
2. In Plexamp, open the menu, then **Skin…**, then **…**, then **Open Skin…**, and choose the file.
3. If you're updating, close Plexamp completely and open it again. Until then it may go on showing the old version.

## Guide

- **[Settings](docs/settings.md):** what every setting does
- **[Designs](docs/designs.md):** pictures of every wallpaper, lamp, cat and the rest
- **[Decorate](docs/decorate.md):** choose the room for one book
- **[Testing and battery use](docs/testing.md):** what it has been tested on, and what it costs in power

## Something wrong, or an idea?

[Open an issue](https://github.com/hyrulianwhovian-cell/reading-lamp/issues/new/choose). There's a form for problems and one for suggestions.

## Build it

Needs Python 3. In `Audiobook Skin Source`:

```
python build.py --package
```

That makes the skin in `Audiobook Skin`. See [CONTRIBUTING.md](CONTRIBUTING.md) for how changes are made.

## License

[CC BY-NC 4.0](LICENSE.md). The Cosmere and Dungeon Crawler Carl designs are unofficial fan art, inspired by the books of Brandon Sanderson and Matt Dinniman. Book covers shown in the pictures belong to their owners and aren't covered by this license.

By Hyrulianwhovian & Claude
