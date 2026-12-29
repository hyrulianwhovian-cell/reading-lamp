# Skins site: live preview sends clicks to the bottom control when controls overlap

On a skin's page, the live preview gives a click to the bottom control when two overlap, so buttons on top of another control can't be pressed. The same skin works fine in Plexamp on Windows and Android.

**To see it**
1. Open https://caldera.homes/music/skins/s/reading-lamp
2. In the live preview, click the wand (bottom right of the player). The Decorate panel opens.
3. Click any arrow, or Done.

**Expected:** the button responds, as it does in Plexamp.

**What happens:** nothing. The skin looks frozen, though it's still animating and there are no console errors. The panel behind the buttons is itself a button, to stop clicks reaching the player underneath, and it takes every click.

**Likely cause:** in the site's player script, `controlAt` uses `controls().find(...)`, which returns the first match, and that's the bottom one. `dialUnder` and `sliderUnder` both call `.reverse()` before `.find(...)`, so doing the same in `controlAt` should fix it. I ran the skin in the site's engine with clicks going to the last match instead, and the buttons worked.

It only affects the preview, so it's not urgent, but it could make other skins with layered buttons look broken too.

Thanks for the skins site, it's been great to build for!
