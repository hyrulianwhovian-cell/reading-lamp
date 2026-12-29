# Skin request: `artistAlbums`, a repeat over the playing artist's albums

I'm making an audiobook skin for Plexamp. The playing book stands cover-out on a shelf under a reading lamp, and I'd like the other books by its author to stand beside it as spines you can tap. Skins are great fun to make, and nearly everything I wanted was possible. The one thing I couldn't do is find out which other albums the listener has by the playing artist.

## What I'd love

A new source for `repeat`, next to `relatedTracks`:

```json
{ "type": "repeat", "of": "artistAlbums",
  "item": { "type": "button", "action": "showAlbum",
            "children": [ { "type": "art", "image": "item" },
                          { "type": "text", "text": "{item.album}" } ] } }
```

- **What's in it:** the albums by the playing track's album artist in the listener's own library, the same ones the artist page lists.
- **Order:** by the library's sort title, or a choice of `sort`: `title` or `year`. Sort titles are how many audiobook libraries keep a series in order.
- **In an item:** `{item.album}`, `{item.artist}`, `{item.year}`, `image: "item"`, and a flag for the playing album, such as `item.current`.
- **On a tap:** an action that opens that album's page. `showAlbum` does this for the playing track today.
- **For the program:** `artistAlbums.length`, and if possible the entries by position, as `queue[i].album` works now. Then a skin can find the playing album's place and show its neighbours.

It would only need fetching while a skin that uses it is worn, and only when the artist changes.

## Why `relatedTracks` doesn't cover it

Its first row is the artist's ten most popular tracks. For music that usually touches several albums. An audiobook split into chapters can fill all ten places by itself: with one book playing, I got ten chapters of a single other book, though the library has ten books filed under that author.

## What I tried instead

I built a list of about 14,500 books into the skin and matched the playing title against it. It worked, but it showed books the listener may not own, missed anything not on the list, and would go out of date, so I took it out. The spines are waiting for a real source.

## Not only for audiobooks

- a record shelf or crate of the artist's albums around the one playing
- a discography strip or timeline by year
- "more by this artist" in any skin, with real covers

Thanks for making skins so open. If a different shape fits the engine better, anything that lists the artist's albums would do the job.
