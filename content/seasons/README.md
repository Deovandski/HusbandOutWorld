# The seasons of the world map

**Copied from [Vraki Atlas](https://github.com/Deovandski/vraki-atlas/tree/main/seasons), never edited here.** Its README explains every file and every step. `tools/seasons.py` copies them, checks them and publishes them at [/data/seasons/](https://www.husbandoutworld.com/data/seasons/index.json).

The original world map was drawn by Mitsukiven and Feiourm. On top of it, AI was used to change the map's own layers, for the seasons and above all for the transition between them. No image model was used. Deovandski approved the result on 2026-12-26.

| File | What it is |
|---|---|
| `spring.webp`, `fall.webp`, `winter.webp` | The whole map, 2400 x 1200, without names. Summer is the official map itself |
| `snow.webp` | The whole map on a day when everything is white |
| `turn.webp` | A number for every tree, which says when it turns. Lossless, and only for code |
| `seasons.json` | The days on which the seasons turn, and how snow falls and melts |
| `greens.json` | What colour the greens of the map have in each season, for the towns' pictures |
| `examples.json` | 180 days worked out, to check another version of the steps |
| `seasons.gd`, `season_map.gdshader` | The steps and the drawing for Godot |

For a website, the same steps are in [site/js/season-map.js](../../site/js/season-map.js).
