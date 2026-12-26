# Fact sheets

What is true about the places that change, such as Bahyum Castle, whose rooms are different every day: the facts, the limits every game keeps, and what each game decides for itself. A game builds its own version, in its own engine, inside those limits.

**Never edit this folder.** It is a copy of the `facts/` folder of [Vraki Atlas](https://github.com/Deovandski/vraki-atlas), where Deovandski changes the facts on the [Facts page](https://deovandski.github.io/vraki-atlas/facts/). [The City views workflow](../../.github/workflows/city-views.yml) brings a change here in a pull request.

- `<place>.json`: the fact sheet. `<place>` is an id that never changes. Points and zones are ids in [content/world-map.json](../world-map.json) and [content/zones.json](../zones.json).
- `facts.schema.json`: the shape of a fact sheet. `made.schema.json`: the shape of the file a game writes to have its version checked.
- `examples/<place>/`: `good.json` keeps every limit, and each `broken-<limit>.json` breaks that one. They test a game's own check.

The format, and how a game uses a sheet, is in Vraki Atlas's [facts/README.md](https://github.com/Deovandski/vraki-atlas/blob/main/facts/README.md). Every line says whose word it is: `written` in the lore, `ruled` by Deovandski, or `proposed`, which waits for Deovandski's word. A fact with `"layer": "bts"` is a Behind The Scenes one, a spoiler.

The website publishes the folder at `/data/facts/`, with the list of places in `index.json`, beside `/data/castle-mood.json`, which says how moody Bahyum Castle is on any day.
