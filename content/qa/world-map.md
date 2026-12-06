# World Map: how the map file was read (proof of work)

`content/world-map.json` was put together on 2026-12-06 for issues #171 and #176, at Deovandski's direction: *"We should create a bigger feature to track all Metadata within the World Map itself as we can build from there and stop using a Gimp file to track locations and instead build the tool for that."* (#176) and *"an official 'World Map' page where the user can interact with the entire world map, see all points that I made available and click through for more information. All points on the world map are public, nothing is Behind the Scenes. But if a point only has information that is BTS, then a small warning with the dialog appears. Also the Water Regions, would be folded into this as well."* (his message of 2026-12-06).

## What was read

| Source | What came out of it |
|---|---|
| `World Map Metadata.xcf` from his computer (GIMP, 4000 x 2000, 410 layers, SHA-256 `cb98e3a0e87b8069c632af6f7d1d7e4c284506fd19768e9cbd7ad783c2c4209b`). Not committed: art source files never are. | 45 named villages, 60 unnamed village markers, 3 points of interest, 119 city landmarks in 18 cities, 20 population labels, 16 height labels, 38 road distance labels, the 4 economic regions, the grid and its legend |
| `World Map with Road circles but no city name or kingdom banner.jpg` from his computer (8000 x 4000) | 262 road circles: their centres and colours |
| The Vraki West March route table (`Maps/README.md`) and Sinoi the Fisherman's `places.json` and `routes.json` | 23 city points, 35 roads and sea lanes with their circle counts, 5 lanes off the map |
| `World Map (No Names).png` and `World Map (Final).png` (already in Legacy) | The two pictures the page draws over |

## How

- **Text layers** ("(X) Winga Beak", "pop 45,000", "957km", "Δ2km") were read from the GIMP file with their own text and position. A marker's point is the middle of the X in "(X)".
- **Landmarks** are the small picture layers inside each city's group; the point is the middle of the picture, and "(#2)" in the layer's name is its number on the city map. Road, ground and "symbolical point" layers were left out.
- **Road circles** were found by their flat fill colours on the circles picture (each circle has a black outline, so each fill is its own shape). All 262 were checked by eye against the picture.
- **Roads:** each road in the route table was matched to a chain of touching circles of its colours, starting and ending next to its two cities. All 35 came out with exactly the table's count. Three circles are on no road (see the questions).
- **Economic regions:** the four hand-drawn outlines were filled from a point inside and turned into shapes. They overlap around Forway, as drawn.
- **Scale:** the grid layer's squares are 20 px, and the legend says one is "15x15 Km", so 1 px of the 4000-wide map is 0.75 Km and the whole map is about 3,000 by 1,500 Km.
- **City points** are the ones Sinoi the Fisherman and the roads already use, so the three projects agree.

## Water regions: his changes of 2026-12-06 (his comment on #171, word for word)

> Claude we need to merge #176 into this for a fully feature map feature with roads, places, zones and everything else into layers. A few changes to the proposal. F10 Edge Ponds will become Midridge ponds. F9 have the area extend into the roads near Blood city. F8 Blook Lakes are missing some lakes to the southwest of it. F7 Ganyrami water will become Freeish Bay. F2: Highwater will become Tolerideme Sea (Not really a sea, but sea in the name). Also add Hifuna Lakes and covers the greenish lakes around the Hifuna area, touching upwards F1 and extending to Badwater S9

- F10 is Midridge Ponds, F7 is Freeish Bay, F2 is Tolerideme Sea.
- F9 Sweetlake now takes in the streams along the roads toward Blood. F8 Blood Lakes takes in the lakes to the south-west.
- F12 Hifuna Lakes is new: a zone over the greenish lakes from the top of Lukewarm Lake (F1) to Badwater (S9). It is a zone, not traced water, because the lakes are small and scattered. Its Hash band (1, the most) is the AI's guess from his ruling that Hifuna's radiation leeched into the water.
- The other names, the borders and the bands are still proposals.

## Questions for the author

They are also in the data file, under `"questions"`.

1. A population label "pop 22,000" sits off the top right of the GIMP canvas, next to no city. Which place is it for?
2. The label next to Tolerideme reads "pop 70,000", but its layer is named "pop 65,000". Which is right? (The page shows 70,000, what is written.)
3. Three road circles are on no road in the route table: two white ones east of Sanbi and one grey one south of Freeish.
4. Spelling on the layers, kept as written: "Blacksmithign School", "Volumptous Sex House" (the World Lore has Voluptuous).
5. Names that differ between the map and the World Lore: the four Lonllow Guilds (Lonllow Harvest in City.md), White Bell Homestead (White Bell), Whiteleaf Inn (WhiteLeaf Hotel/Tavern), Tastyleaf Port (Tastyleaf Docking), DeltaCross Crossing Bd (Crossing Buildings), Mining Entrypoints (Mining Entry Points). The map shows his map's names and links to the lore's entry.
6. On the map but not in the World Lore: Blue Wozen Den, Magina Farm, Bagarisa Hut, Lishin Ruins, Two Hearts Guild, Flatland Bathhouses, Blood City Fireplaces, Red Winga Statue, Waterfall's Upper and Lower Docks.
7. The GIMP file has a "Sunpathing" group with no point of its own. What is it?
8. "Economic Regions" and the grid are hidden layers in the GIMP file. The page has the economic regions as a layer that starts off. Should it be there at all?
9. Places to sleep (#176): by their names, the map has Broken Beak Hotel (Sanbi), The Floating Egua Hotel, The Sunken Egua Hotel and Calm Water Resort (Deltacross), Above The Clouds Hotel, Longing for Sun Hotel and Halfway Inn (Waterfall), Whiteleaf Inn (Tastyleaf) and Life 'n' Oasis Resort (Flatland). Which of the other towns still need one, and what are they called?
