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
- **Roads:** each road in the route table was matched to a chain of touching circles of its colours, starting and ending next to its two cities. 32 of the 35 match the table's count as a clean chain. Deovandski recounted the Sanbi to Tastyleaf lane from a numbered picture: 25 circles, not the table's 27. Two more disagree with the table (Sanbi to Endlessfog and Sanbi to Triangle) and are numbered on pull request #173 for him to count, with three that match but were first matched wrongly. (The first report said all 35 matched. That was wrong: the search was told to find a chain of exactly the table's length, and for six roads it bent the chain to get there.)
- **Economic regions:** the four hand-drawn outlines were filled from a point inside and turned into shapes. They overlap around Forway, as drawn.
- **Scale:** the grid layer's squares are 20 px, and the legend says one is "15x15 Km", so 1 px of the 4000-wide map is 0.75 Km and the whole map is about 3,000 by 1,500 Km.
- **City points** are the ones Sinoi the Fisherman and the roads already use, so the three projects agree.

## Water regions: his changes of 2026-12-06 (his comment on #171, word for word)

> Claude we need to merge #176 into this for a fully feature map feature with roads, places, zones and everything else into layers. A few changes to the proposal. F10 Edge Ponds will become Midridge ponds. F9 have the area extend into the roads near Blood city. F8 Blook Lakes are missing some lakes to the southwest of it. F7 Ganyrami water will become Freeish Bay. F2: Highwater will become Tolerideme Sea (Not really a sea, but sea in the name). Also add Hifuna Lakes and covers the greenish lakes around the Hifuna area, touching upwards F1 and extending to Badwater S9

- F10 is Midridge Ponds, F7 is Freeish Bay, F2 is Tolerideme Sea.
- F9 Sweetlake now takes in the streams along the roads toward Blood. F8 Blood Lakes takes in the lakes to the south-west.
- F12 Hifuna Lakes is new: a zone over the greenish lakes from the top of Lukewarm Lake (F1) to Badwater (S9). He confirmed one zone and Hash band 1.
- He then approved the other names, the borders and the bands, with changes: the sea east of Sanbi is Aldemeri Reach (Green Sea is only a village), the Tolerideme Sea is band 3, Fost Run band 5 with no Hash fish at all, Sanbi Bay and Aldemeri Reach band 4, "because of the Fost stones in the water".

## Names: the World Lore's win

By his ruling (World Lore Q&A › World Map, M9), a landmark shows the World Lore's name; the GIMP layer's name is kept in the data as `"was"`. Renamed: Asa, Paulin, Moacir and Adrian Lonllow Guild (Lonllow Harvest); White Bell Homestead (White Bell); Whiteleaf Inn (WhiteLeaf Hotel/Tavern); Tastyleaf Port (Tastyleaf Docking); DeltaCross Crossing Bd #1 to #6 (Crossing Buildings, one number on the city map); Mining Entrypoints (Mining Entry Points); Two Hearts Guild (Two Hearts, #15); The Three Smart Ladies (The Smart Ladies); ForWay Castle (Forway Palace); Waterfall Mill Left and Right (Water Mills); Blood City Fireplaces (Fireplaces); DeltaCross Delta Bar (Delta Bar); and capital letters only: Above the Clouds Hotel, Drunk Step Bar, House of Bruntos, Flatland Darfaries Market, the Flatland, Deltacross and Endlessfog embassies, Forway Waste Grounds. His own two: Blacksmithing School, and Courtesan House for "Volumptous Sex House".

## Answered on 2026-12-06

Every question that stood here was put to the author, and his answers are saved word for word in `Legacy/Behind The Scenes/World Lore Q&A/World Map.md` (W1 to W10, M1 to M11): the water names, borders and bands; the page's name; the stray population label; Tolerideme's 70,000; the spare circles; the spellings and names; the ten places with no notes; Sunpathing.

## Still open

They are also in the data file, under `"questions"`.

1. Two roads wait on his count, from the numbered pictures on pull request #173: Sanbi to Endlessfog (12 by the map, 13 in the table) and Sanbi to Triangle (18 by the map, 17 in the table). Three more are there for a look only, since they match the table as clean chains: Gandew to Sundeath (19), Sundeath to Sweetlake (8), and Freeish to Triangle (15, with the grey circle he ruled in).
2. Wingarest's embassy layer in the GIMP file is named "Red Winga Embassy copy". Is it the Wingarest Embassy?
3. Six Sunpathing towers have a marker in the GIMP file. The map's art shows a seventh tower, by Sundeath, with no marker: is it a way station too?
4. Places to sleep (#176): he names them after the page is live.
