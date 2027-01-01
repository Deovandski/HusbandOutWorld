# The world map every website of the project shares

**Copied from [Vraki Atlas](https://github.com/Deovandski/vraki-atlas), never edited here.** The Atlas's build makes these files from its own map (`src/shared-map/` there), without the editor, and publishes them on its website. `tools/shared_map.py` copies them from there, checks them and publishes them at `/data/shared-map/`. A need of this website is an option there, never a change here.

The world map in it was drawn by Mitsukiven and Feiourm.

| Folder | What it is |
|---|---|
| `map/` | The scripts: `vraki-map.js` (the map), `vraki-travel.js` (the trip planner) and the parts they load. `words.json` has every word and name they show, in English, by key |
| `data/` | What the map shows, as data and pictures. Only what is official: 1039 A.G., no drafts. The one exception is the pictures of the towns (`data/details/`), which the page marks as drafts |

The Atlas's weather and animals are left out, because [this website's map](https://www.husbandoutworld.com/lore/map/) doesn't show them (`GROUPS` in [tools/shared_map.py](../../tools/shared_map.py)). It does show the seasons, and their pictures are put beside `data/` at each build, from [content/seasons/](../seasons). What the page shows, and in which words, is [tools/map_page.py](../../tools/map_page.py).
