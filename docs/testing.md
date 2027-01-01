[← Reading Lamp](../README.md) · [Settings](settings.md) · [Designs](designs.md) · [Decorate](decorate.md)

# Testing and battery use

## How it's tested

| Where | What's tested |
|---|---|
| **Automatic checks** | 23 checks run on a PC before each release, using the skins site's own engine. They cover every setting, choosing and keeping rooms, turning the screen, and layouts at different sizes. See [checks](../checks/README.md). |
| **Windows** | Used day to day in Plexamp for Windows. |
| **Android emulator** | Used to catch problems that only happen on Android. For 1.1.0, that meant going through nearly every design in Decorate, all eight contents pages, turning the screen, and restarting Plexamp, with no drawing errors. For 1.2.0, that meant all 34 bookmarks and all 12 page edges, several bookmarks again two thirds of the way through a book, turning the screen, and updating from 1.1.1 with a kept room, again with no drawing errors. For 1.2.1, which only moves buttons, that meant the player upright, sideways and on a much smaller screen. For 1.2.2, it meant tapping and swiping over the covered page bar in Decorate and the Rooms list, which moved the place in 1.2.1 and no longer does. |
| **Real phone** | Used day to day on a Pixel 7. Before 1.0.0, it opened ten books by six authors without a crash. Speed and battery use were measured there too. |

The Android and Windows tests used Plexamp 5.0.2.

**Not tested:** iPhone, iPad, Mac, Linux, TVs and Android tablets. It should work on them, but nobody has checked. If you try one, [tell us how it went](https://github.com/hyrulianwhovian-cell/reading-lamp/issues/new/choose).

## Battery use

**In short:** while it's on screen, Reading Lamp uses about as much power as Cassette, one of Plexamp's own skins. That's roughly 4 to 5% of the battery an hour more than the default player.

These were measured on the Pixel 7 with the screen on, using a build from just before 1.0.0.

### Listening

| | Battery draw | Battery an hour | Processor | Frames a second |
|---|---|---|---|---|
| Default player | about 295 mA | about 7% | 17% | 3 |
| Cassette | 435 to 522 mA | about 10 to 12% | 91 to 94% | 56 |
| **Reading Lamp** | about 500 mA | about 11 to 12% | 80 to 100% | 35 |

### Paused

| | Battery draw | Processor | Frames a second |
|---|---|---|---|
| Default player | about 195 mA | 5% | 0 |
| Cassette | about 384 mA | 81 to 83% | 60 |
| **Reading Lamp**, first ten minutes | 283 to 352 mA | 53 to 56% | 15 |
| **Reading Lamp**, after ten minutes | about 243 mA | not measured | 0 |

About 1% of frames were slow while listening, and the battery didn't warm up over four minutes.

### How to read these

- Battery draw is for the whole phone, including the screen and Wi-Fi.
- Battery an hour is an estimate, based on the capacity of a new Pixel 7 battery.
- Processor is a share of one of the phone's eight cores, not of the whole phone.
- They're rough. It was one phone, the runs were four minutes or less, and the books and screen brightness weren't matched. Small differences don't mean much.
- Use with the screen off wasn't measured. A skin has nothing to draw then, so it should cost little or nothing.

## Using less

Reading Lamp already saves power by itself:

- Below 20% battery, the dust, moth, cat and page turns hold still until the phone is charging or back above 25%.
- After ten minutes paused, it stops drawing until you come back.

To save more, set **Hold still to save battery** to **Always**, or turn on **Gentler movement**. Both are under [Movement and battery](settings.md#movement-and-battery).
