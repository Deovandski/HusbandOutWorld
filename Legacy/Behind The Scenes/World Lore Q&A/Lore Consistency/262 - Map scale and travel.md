# #262 Map scale, road circles and travel times

Asked and answered 2026-12-17, in the chat. Issue: https://github.com/Deovandski/HusbandOutWorld/issues/262

| # | Asked | His answer | Applied |
|---|---|---|---|
| 1 | The tracking map's legend (15x15 Km squares, 0.75 Km a pixel) gives about half the distances its own km labels and Economy's distance table give (Forway to Sanbi: about 520 km measured, 957 km labelled). | Keep the labels and Economy's distances; the legend becomes about 30x30 km squares (a map of about 6,000 x 3,000 km). | content/world-map.json › scale (1.5 Km a pixel), with a note on the map page; content/qa/world-map.md. |
| 2 | Road circles cover 67 to 166 km each, so "a day per circle" can't hold. | He first asked for a table of old against new, and a picture: "If we re-space the circles, give me a table showing old vs new. Want to see that visually before deciding that or if \"a circle is a stage\"". After seeing all 39 roads measured (97 to 240 km a circle at the labels' scale; even spacing would give about 110 km, or 65 km at a day's ride): a circle is a stage. A circle is a stop or a day's stage, not a fixed distance; the Winga line goes in km per day; the Vraki route table and Sinoi the Fisherman's per-circle fares stay. | content/world-map.json › _about (circles); Fauna › Winga (about 130 km a day). |
| 3 | Arukia's 8 days from near Dead Fish to Forway South is about 990 km, twice the 65 km/day ride limit. | 65 km/day is a merchant's pace, and relays or a boat: a forced march on fresh eguas changed at relays, or a river boat for part of it, goes much farther. | Characters › Arukia. |
| 4 | Sunpathing: "seeing the next one very far off", but the towers are 213 to 657 km apart. | Signal fire or mirror: keep the seven towers; you see the next one's signal fire or mirror flash, and the long last leg is the dangerous one. | Land › Sunpathing. |

The Winga line was Sinoi the Fisherman's Q15 ("about two road circles a day"); the game can keep its two circles a day as a game's approximation.
