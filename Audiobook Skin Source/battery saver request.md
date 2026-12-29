# Skin request: let skins see battery saver mode

Could skins read whether the phone is in battery saver (Android) or Low Power Mode (iOS)? For example, a `powerSaver` flag alongside `battery`, `charging` and `hasBattery`.

**Why:** my skin has idle animations that rest below 20% battery, as the skin docs suggest. But the percentage is only a guess at what the listener wants. Some people turn battery saver on at 60%, and others are happy to run down to 5% with everything moving. When it kicked in on my own phone, I thought the skin was broken.

With a flag, a skin could rest when the listener has asked their phone to save power, and keep moving when they haven't.

If it could also change while the skin is running, as `charging` does, the animations could stop and start as soon as battery saver is switched on or off.

Thanks for all the work on skins!
