# World Map: World Lore Q&A

On 2026-12-06 Deovandski asked for an official, interactive World Map page, and for everything he had been tracking in a GIMP file (World Map Metadata.xcf) to move into one data file the website, *Sinoi the Fisherman* and the Vraki West March campaign can all read (GitHub issues #171 and #176). Reading that file, and naming the waters of the map, raised questions only he could answer. This file writes down each question as it was asked, his answer word for word, and what went into the World Lore from it.

He answered in the chat with the AI (Claude), mostly by picking one of the options offered. "(Recommended)" in an answer marks an option the AI had recommended; when it is there, he picked that option as written. The text of the option he picked is given where the answer alone would not say enough.

There are two kinds of entry:

- **W (waters):** the water regions, their names, borders, depth layers and Hash bands.
- **M (map):** the page itself and the points, roads and names read from the GIMP file.

Every World Lore line added from this file ends with "(See World Lore Q&A › World Map, W#.)" (or M#) so it can be traced back here. The website leaves these pointers out.

The map's data is in `content/world-map.json` and `content/water-regions.json`; how the GIMP file was read is in `content/qa/world-map.md`.

## Contents

| # | Topic | Status |
|---|---|---|
| W1 | The names of the water regions | Applied |
| W2 | The sea east of the Sanbi Kingdom: Aldemeri Reach | Applied |
| W3 | The Tolerideme Sea feeds the fall and Fost Run | Applied |
| W4 | Fish in Fost Run | Applied; the game's ticket |
| W5 | Fishing in Badwater | Answered; the game's ticket |
| W6 | The four depth layers | Applied |
| W7 | The Hash bands | Applied, with his changes |
| W8 | Forway's fishing | Applied |
| W9 | The sea borders | Approved as drawn |
| W10 | Hifuna Lakes | Applied |
| W11 | Flatland Lakes | Applied |
| W12 | Woodland Lakes, and how high the lakes lie | Applied |
| W13 | How deep Lukewarm Lake is, and its bottom | Applied |
| M1 | The page's name and where it is linked | Applied |
| M2 | The economic regions layer | Kept, off by default |
| M3 | The "pop 22,000" label | Left out |
| M4 | Tolerideme's population | 70,000 |
| M5 | Three circles on no road, and the Sanbi to Tastyleaf lane | Applied; the lane's count was replaced by M14 |
| M6 | Five more roads to count | Applied; the two counts were replaced by M14, and Sundeath to Sweetlake by M15 |
| M7 | Two spellings on the map | Applied |
| M8 | Courtesan House | Applied |
| M9 | Names that differ between the map and the World Lore | Applied: the World Lore's names |
| M10 | Ten places on the map with no World Lore | Applied |
| M11 | Sunpathing | Applied: seven way stations |
| M12 | Wingarest's embassy | Applied |
| M13 | Banners and city names start off | Applied |
| M14 | Three circles the first reading missed, and the three Sanbi lanes | Applied: 13, 17 and 26; the campaign's ticket |
| M15 | No circle under Sweetlake | Applied: the town itself is not counted |
| M16 | The lanes off the map list every circle | Applied |
| M17 | Places to sleep, and no Fuhrair Embassy | Applied |
| M18 | The Dead Wozen to the east, and the missing Sanbi places | Applied; the X/Y are a first pass |
| M19 | Midridge, a village north-west of Freeish | Applied |
| M20 | Sanbi East, Dead Fish and Green Sea follow Vol 3's signpost | Applied; the X/Y are a first pass |
| M21 | Sweetlake's points: the town is split between the island and the road | Applied; the X/Y are a first pass |
| M22 | The numbered lore places with no point yet | Applied; the X/Y are a first pass |
| M23 | The road south past Sandwich, and where the circles come from | Applied: Triangle to Sandwich, 8 circles; the circles are drawn from world-map.json |
| M24 | Waterways in deep blue, and the boat lanes from Deltacross to Minala to Fork Point | Applied |
| M25 | Sunland, and the Nature levels of Sunland and Woodland | Applied |
| M26 | The lands the lanes off the map lead to, and new lanes to Woodland and Sunland | Applied; the new lanes' circle counts are his to rule |
| M27 | Byblood and Bysun, Sweetlake's two villages by the shore | Applied; Byblood's boat crossing (2 circles) is the AI's drawing, his to rule |
| M28 | Three new roads: Saltwater to circle 193, Ganyrami Bay to Sanbi by sea, and Sundeath to Midridge | Applied; counts confirmed. The follow-up's sea roads from Ganyrami and Cliffbay are the AI's drawing, his to rule |
| M29 | The desert's edge, and the Cliffbay roads confirmed | Applied |
| M30 | A lake route from circle 35 to circle 36 over the Tolerideme Sea | Applied; the circles (324 to 328) and the count are the AI's drawing, his to rule |
| M31 | The southern sea lanes cleaned up, the north coast lane, and sea, lake and swamp routes told apart | Applied; the new circles' spots (329 to 344) and 319's new spot are the AI's drawing, his to move |
| M32 | City layouts: Fish Gut Triage, Forway's badge line, Gandew's #9, Triangle Hall, and the people of Aldemeri and the Lishin Ruins | Applied |
| M33 | The road by the Moody Castle, and where Midridge fishes | Applied |
| M34 | What the cities look like: Aldemeri, Moody Castle, Blood, Gandew, Sundeath, One Way Camp, and Sweetlake's shore | Applied |
| M35 | What is inside: Sanbi Castle, the Moody Castle, the embassies and Sundeath | Applied |
| M36 | The Half-Cruro guild's house in Tastyleaf | Applied; the X/Y are a first pass |
| M37 | Where the world's roads meet a city's streets | Applied |
| M38 | The districts of the Sanbi Kingdom | Applied; the borders are the AI's drawing, his to move |
| M39 | The districts of Forway, Tolerideme and Freeish | Applied; the borders are the AI's drawing, approved by him |
| M40 | Sanbi's sizes in meters: the castle, its towers, the houses and the street lamps | Applied |

---

## W1. The names of the water regions

The World Lore named a few waters (Lukewarm Lake, the Cruro swamps, the Shared Delta, Sweetlake, the boiling lake of Endlessboil). The AI proposed a name for every other lake, river, bay and sea on the map (GitHub issue #171).

**Deovandski's changes** (2026-12-06, word for word, his comment on GitHub issue #171)
> Claude we need to merge #176 into this for a fully feature map feature with roads, places, zones and everything else into layers. A few changes to the proposal. F10 Edge Ponds will become Midridge ponds. F9 have the area extend into the roads near Blood city. F8 Blook Lakes are missing some lakes to the southwest of it. F7 Ganyrami water will become Freeish Bay. F2: Highwater will become Tolerideme Sea (Not really a sea, but sea in the name). Also add Hifuna Lakes and covers the greenish lakes around the Hifuna area, touching upwards F1 and extending to Badwater S9

**Asked:** Do the other 13 water names stand? Fost Run, Forkwaters, Green Sea, Midwater, Deltamouth, Ganyrami Bay, Otherside Strait, Fogwater, Eastreach, Badwater, Newland Crossing, Stormwater, Whiteland Sea.

**Deovandski's answer** (2026-12-06, word for word)
> All stand (Recommended)

**Answer**
- The names are official: Lukewarm Lake, Tolerideme Sea, Fost Run, Cruro Swamps, Forkwaters, Shared Delta, Freeish Bay, Blood Lakes, Sweetlake, Midridge Ponds, Boiling Lake, Hifuna Lakes; Sanbi Bay, Aldemeri Reach (see W2), Midwater, Deltamouth, Ganyrami Bay, Otherside Strait, Fogwater, Eastreach, Badwater, Newland Crossing, Stormwater, Whiteland Sea.
- Green Sea did not stand after all: see W2.

**Applied**
- `Land.md` › Water Regions (a new entry): every region by name, with where it lies.
- Sweetlake's and Blood Lakes' outlines were widened as he asked.

---

## W2. The sea east of the Sanbi Kingdom: Aldemeri Reach

The AI had called this sea "Green Sea", after the village of that name.

**Asked:** The sea east of the Sanbi Kingdom is called the Green Sea, after the village of that name. Is that right?

**Deovandski's answer** (2026-12-06, word for word)
> Give me more context. I might need to joggle my memory to make a decision

**Asked again, with the context** (in the lore Green Sea is only a village east of Sanbi, Chief Tupinamba's; nothing says why it has that name, and no sea is called that): Keep it?

**Deovandski's answer** (2026-12-06, word for word)
> Green Sea is literally is the name of a village, no sea names. Can you show me in the UX and highlight the portion of the sea we are trying to name

**Asked, with a picture of the region highlighted:** Since Green Sea is only a village, what should this water be called? (Offered: Sanbi Sea, fold it into Sanbi Bay, Aldemeri Reach, keep Green Sea.)

**Deovandski's answer** (2026-12-06, word for word)
> Aldemeri Reach

**Answer**
- Green Sea is a village only. No sea has that name.
- The sea between Aldemeri's headland and Endlessfog, east of the Sanbi Kingdom, is the Aldemeri Reach.

**Applied**
- `Land.md` › Water Regions: "Aldemeri Reach: The sea between Aldemeri's headland and Endlessfog, east of the Sanbi Kingdom."

---

## W3. The Tolerideme Sea feeds the fall and Fost Run

**Asked:** Does the Tolerideme Sea feed the fall at Waterfall and the Fost Run river below it?

**Deovandski's answer** (2026-12-06, word for word)
> Yes (Recommended)

**Applied**
- `Land.md` › Water Regions: "The Tolerideme Sea feeds the fall at Waterfall, and Fost Run below it."

---

## W4. Fish in Fost Run

**Asked:** The lore says fauna avoid places where Fost stone lies underwater. What does that mean for fish in Fost Run? (Option 1 was: "Only big things stay away. Small fish live there. Large fish and beasts avoid it, so it is a safe, modest fishing river.")

**Deovandski's answer** (2026-12-06, word for word)
> #1 and there is no Hash fish there at all. Also have fish there develop a shiner version of themselves. Sinoi game will need to account for. It's just a shinier texture but does not affect texture or meat. Some merchants and people like it more purely for the looks.

**Applied**
- `Land.md` › Water Regions: "In Fost Run, only the big things stay away from the Fost stone: small fish live there. There is no Hash fish there at all." and "Fish in Fost Run develop a shinier version of themselves. It's just a shinier texture, but it does not affect texture or meat. Some merchants and people like it more purely for the looks."
- The game follows: Deovandski/Sinoi-the-fisherman#360.

---

## W5. Fishing in Badwater

**Asked:** Badwater is the ocean east of Hifuna, with the most Hash fish. Can Sinoi fish there? (The option he picked read: "Dangerous but reachable by boat: the place for the hardest Hash fish.")

**Deovandski's answer** (2026-12-06, word for word)
> Yes, late in the game (Recommended)

**Answer**
- A decision for the game. Nothing was written into the World Lore docs; the region's note on the map says it is dangerous but reachable by boat.

---

## W6. The four depth layers

**Asked:** The proposal has four depth layers for where a fish lives: Shore, Shallows, Open water and The Deep. Keep them?

**Deovandski's answer** (2026-12-06, word for word)
> Keep all four (Recommended)

**Applied**
- `Land.md` › Water Regions › Depth: Shore (docks, banks, rocks, river mouths), Shallows (bays and near the coast: the pale blue on the map), Open water (away from land: the mid blue), The Deep (the dark blue trenches: mid-Midwater, Otherside Strait, Newland Crossing).

---

## W7. The Hash bands

By his ruling of 2026-12-04, a Hash mutation is rarer the farther from Hifuna (Sinoi the Fisherman Q&A, Q6). The AI put every water in one of five bands by eye: 1 Most, 2 Often, 3 Sometimes, 4 Rare, 5 Rarest.

**Asked:** Do they stand?

**Deovandski's answer** (2026-12-06, word for word)
> Can you render the highlights for me to crosscheck?

**Asked, with a picture of every region coloured by its band:** Do the five bands look right? Fost Run (F3) will come out of the bands: no Hash fish there, by your answer.

**Deovandski's answer** (2026-12-06, word for word)
> All good except F2 goes into Band 3, and F3 goes to band 5. S1 and S2 goes to band 4. This is because of the Fost stones in the water.

**Answer**
- Band 1, Most: Hifuna Lakes, Badwater.
- Band 2, Often: Lukewarm Lake, Cruro Swamps, Eastreach.
- Band 3, Sometimes: Tolerideme Sea, Forkwaters, Newland Crossing.
- Band 4, Rare: Shared Delta, Midridge Ponds, Boiling Lake, Sanbi Bay, Aldemeri Reach, Midwater, Deltamouth, Otherside Strait, Fogwater.
- Band 5, Rarest: Fost Run, Freeish Bay, Blood Lakes, Sweetlake, Ganyrami Bay, Stormwater, Whiteland Sea.
- Fost Run is in band 5 and, by W4, has no Hash fish at all. The Fost stones in the water are why the Tolerideme Sea, Fost Run, Sanbi Bay and Aldemeri Reach sit lower than their distance from Hifuna alone would put them.

**Applied**
- `Land.md` › Water Regions › Hash bands: the five bands and the waters in each.

---

## W8. Forway's fishing

**Asked:** The game lets Sinoi fish "Coast" at Forway, but Forway City sits inland on the map. Where is Forway's fishing?

**Deovandski's answer** (2026-12-06, word for word)
> The shore at Forway's lighthouse (Recommended)

**Applied**
- `Land.md` › Water Regions: "Forway's own fishing is the shore at Forway's lighthouse, on Midwater."

---

## W9. The sea borders

**Asked:** The borders between the seas are straight lines drawn halfway between regions. Are they fine?

**Deovandski's answer** (2026-12-06, word for word)
> Fine as drawn (Recommended)

---

## W10. Hifuna Lakes

He added this region himself (see W1).

**Asked:** Hifuna Lakes: how should it be drawn on the map?

**Deovandski's answer** (2026-12-06, word for word)
> One zone (Recommended)

**Asked:** Which Hash band is Hifuna Lakes in?

**Deovandski's answer** (2026-12-06, word for word)
> Band 1: Most (Recommended)

**Applied**
- `Land.md` › Water Regions: "Hifuna Lakes: The greenish lakes around Hifuna, from the top of Lukewarm Lake across to Badwater."

---

## W11. Flatland Lakes

The Midridge Ponds had three ponds: two where the desert meets the trees toward Sundeath, and one in Flatland's oasis. While tagging where the fauna and flora live (the Fauna, Flora and Beasts proposal), he made the Flatland one its own kind of lake.

**Deovandski** (2026-12-19, word for word)
> The lake area I circled will no longer be Freeish Lakes, but instead "Flatland Lakes"

**Asked:** Should the pond by Flatland become a water region of its own?

**Deovandski's answer** (2026-12-19, word for word)
> Yes. Flatland Lakes

**Applied**
- `content/water-regions.json`: F13 Flatland Lakes, the Midridge Ponds' pond in Flatland's oasis, in Hash band 4 like the Midridge Ponds it came from. F10 Midridge Ponds keeps its two ponds toward Sundeath.
- `Land.md` › Water Regions: "Flatland Lakes: The ponds in Flatland's oasis." Midridge Ponds no longer names Flatland's oasis, and the Hash bands list Flatland Lakes in band 4.

---

## W12. Woodland Lakes, and how high the lakes lie

Vraki Atlas got a map of how high the ground is and how deep the water, at his request (2027-01-01). Blood Lakes had two heights: 1,100 meters on the new map, and 3 to 3.5 km in an older line that an AI had written in `content/water-regions.json`.

**Asked** (2027-01-01, GitHub issue vraki-atlas #157): How high are Blood Lakes and Sweetlake? Option a was 1,100 and 700 meters, because the painted mountains around Blood are 3 to 3.5 km high, so its lakes lie well below their tops. Option b was Blood Lakes at 3 km or more.

**Deovandski's answer** (2027-01-01, word for word, with a picture of the lakes in the far south-west of the map)
> A.
> Also these lakes on the attached picture will shift into Woodland lakes instead, and have a lower elevation around 300-500 meters. Otherwise blood lakes makes sense to be 1100 and 700m

**Applied**
- Vraki Atlas: the lakes in his picture are a zone and a water region of their own, F14 Woodland Lakes, at 400 meters, the middle of what he said. They keep the Hash band (5) and the fish they had as part of Blood Lakes. It reaches `content/` here with the daily copy.
- `Land.md` › Water Regions: Woodland Lakes is new, Blood Lakes no longer names the lakes to its south-west, and Blood Lakes and Sweetlake say how high they lie. The Hash bands list Woodland Lakes in band 5.
- `Fauna.md`: the Nykuma, the Trutawa, the Zanfuku and the chain of the cold mountain lakes name Woodland Lakes beside Blood Lakes, because those fish lived there before the lakes had a name of their own.

---

## W13. How deep Lukewarm Lake is, and its bottom

**Asked** (2027-01-01, GitHub issue vraki-atlas #157): How deep is Lukewarm Lake? It is drawn as deep as Lake Baikal, the deepest lake on Earth: 1,600 meters. The AI's pick: yes.

**Deovandski's answer** (2027-01-01, word for word)
> a! Love it! Add to the official lore that nobody has ever visited the bottom of it and whoever it works, it was something that is related to Bahyum and its construction.

**Applied**
- `Land.md` › Lukewarm: how deep it is, that nobody has ever visited the bottom, and that it is related to Bahyum and its construction. "Whoever it works" was read as "however it works".

---

## M1. The page's name and where it is linked

**Asked:** Where should the World Map page be reached from?

**Deovandski's answer** (2026-12-06, word for word)
> Call it Interactive World Map and have on header and link it on the World Lore as well since it is a page of its own

**Answer**
- The page is the Interactive World Map. It is in the website's main menu and linked from the World Lore page.

---

## M2. The economic regions layer

"Economic Regions" is a hidden layer in the GIMP file: four hand-drawn outlines (Freeish, Gandew, Sanbi, Tolerideme).

**Asked:** Should the page show it?

**Deovandski's answer** (2026-12-06, word for word)
> Keep, off by default (Recommended)

---

## M3. The "pop 22,000" label

**Asked:** A label "pop 22,000" sits off the top right of your GIMP canvas, next to no city (Tastyleaf, the nearest, already has 3,000). What is it for?

**Deovandski's answer** (2026-12-06, word for word)
> Leave it out (Recommended)

---

## M4. Tolerideme's population

**Asked:** The population label by Tolerideme reads "pop 70,000", but its layer is named "pop 65,000". Which is Tolerideme's population?

**Deovandski's answer** (2026-12-06, word for word)
> 70,000, as written (Recommended)

---

## M5. Three circles on no road, and the Sanbi to Tastyleaf lane

The road circles of the Vraki West March travel map are the official road tracking tool (his message of 2026-12-06: "I am officializing that as the road tracking tool"). Matching each road in the campaign's table to its circles on the map left three circles on no road: two white ones east of Sanbi and a grey one south of Freeish.

**Asked:** What are they?

**Deovandski's answer** (2026-12-06, word for word)
> Can you show me in the UI?

**Asked, with a picture:** The two white circles sit in the white stretch of the Sanbi to Tastyleaf sea lane. The West March table says that lane is 27 circles; with these two it is 29. Which is right? (Answer #1 was: "They count: the lane is 29.")

**Deovandski's answer** (2026-12-06, word for word)
> I believe that answer #1 is correct but for crosscheck can you render the route and count the circles for me to crosscheck?

**Asked, with the lane numbered circle by circle:** I count 26 circles: 2 green, 4 grey, 6 white, then 14 grey up the coast. The West March table says 27. How many is it? (Circles 25 and 26 both sit at Tastyleaf; the option "25" read: "circle 25 is another lane's. The lane ends at circle 26 without 25.")

**Deovandski's answer** (2026-12-06, word for word)
> 25. Also create ticket for Vraki West march to sync up to the truth

**Asked:** Is the grey circle under the Freeish banner the first circle of the Freeish to Triangle lane?

**Deovandski's answer** (2026-12-06, word for word)
> Does the circle appear when the banner is hidden? If so, count it. If not, leftover

**Answer**
- The two white circles count. The Sanbi to Tastyleaf lane is 25 circles: 2 green, 4 grey, 6 white, then 13 grey up the coast. (Replaced on 2026-12-09: the picture he counted from was missing a circle hidden under a lighthouse. The lane is 26. See M14.)
- The grey circle is there with the banner hidden, so it counts, on the Freeish to Triangle lane.
- The AI had first reported that all 35 roads matched the table's counts. That was wrong: 29 match as clean chains of circles, and for six the matching had bent the chain to reach the table's number. See M6 for the other five.
- The campaign's table follows the map: Deovandski/Vraki-West-March-Campaign-D-D#47.

---

## M6. Five more roads to count

**Asked:** Five more roads did not match the table as a clean chain: Gandew to Sundeath (19), Sundeath to Sweetlake (8), Sanbi to Endlessfog (13), Sanbi to Triangle (17) and Freeish to Triangle (15). How should I settle them?

**Deovandski's answer** (2026-12-06, word for word)
> Numbered pictures on #173 (Recommended)

**Answer**
- Each road is posted on GitHub pull request #173 numbered circle by circle, with the AI's count next to the table's. Counted cleanly, three of them agree with the table after all (Gandew to Sundeath 19, Sundeath to Sweetlake 8, Freeish to Triangle 15 with the grey circle), and two do not: Sanbi to Endlessfog (12 on the map, 13 in the table) and Sanbi to Triangle (18 on the map, 17 in the table). He rules on those two.

**Asked, with each lane numbered:** Sanbi to Endlessfog: I count 12 circles, the table says 13. Sanbi to Triangle: I count 18, the table says 17.

**Deovandski's answer** (2026-12-06, word for word)
> 1) You're correct.
> 2) You're correct.

**Answer**
- Sanbi to Endlessfog is 12 circles. Sanbi to Triangle is 18 circles. (Replaced on 2026-12-09: both pictures were missing a circle hidden under a lighthouse. They are 13 and 17, the table's own numbers. See M14.)
- The campaign's table follows the map: Deovandski/Vraki-West-March-Campaign-D-D#47.

---

## M7. Two spellings on the map

**Asked:** Two layer names in the GIMP file look like typos: "Blacksmithign School" (Forway) and "Volumptous Sex House" (Tolerideme; the World Lore has Voluptuous). Fix them on the map? (#1 was: "Fix both: Blacksmithing School and Voluptuous Sex House.")

**Deovandski's answer** (2026-12-06, word for word)
> Rename the Sex House to Courtesan House. Otherwise #1 is correct

**Answer**
- The map says Blacksmithing School. For the house, see M8.

---

## M8. Courtesan House

**Asked:** You renamed Tolerideme's "Voluptuous Sex House" to Courtesan House. The World Lore (Kingdoms › Tolerideme) still has the old name. Where does the new name go?

**Deovandski's answer** (2026-12-06, word for word)
> Map and World Lore (Recommended)

**Applied**
- `Kingdoms.md` › Tolerideme › Voluptuous Sex House (#2), one new line: "Renamed: it is the Courtesan House now." The heading is his original and stays; the website's abridged copy shows the new name.

---

## M9. Names that differ between the map and the World Lore

**Asked:** Some landmarks are named differently on the map and in the World Lore: Lonllow Guild / Lonllow Harvest (four of them), White Bell Homestead / White Bell, Whiteleaf Inn / WhiteLeaf Hotel/Tavern, Tastyleaf Port / Tastyleaf Docking, Crossing Bd / Crossing Buildings, Mining Entrypoints / Mining Entry Points. Which name does the map show?

**Deovandski's answer** (2026-12-06, word for word)
> The World Lore's names (Recommended)

**Answer**
- The map shows the World Lore's names. The same rule was used for the other landmarks whose map name differs from City.md or Kingdoms.md only a little (for example Two Hearts Guild / Two Hearts, The Three Smart Ladies / The Smart Ladies, ForWay Castle / Forway Palace). The full list is in `content/qa/world-map.md`.

---

## M10. Ten places on the map with no World Lore

**Asked:** Ten places are on your map but not in the World Lore: Blue Wozen Den, Magina Farm, Bagarisa Hut, Lishin Ruins, Two Hearts Guild, Flatland Bathhouses, Blood City Fireplaces, Red Winga Statue, and Waterfall's Upper and Lower Docks. What happens with them?

**Deovandski's answer** (2026-12-06, word for word)
> Ask me about each now

**His answer for each** (2026-12-06, word for word)

| Place | His answer |
|---|---|
| Blue Wozen Den (a point of interest in the forest just west of Forway) | The main bandit hideout that Blue Wozen live and breath in. They appear on the book series, but this is not the first Den, and will probably won't be their forever home either as Forway pays a good sum to burn this plague off the land |
| Magina Farm (a point of interest south-west of Forway, near Minala and Rebula) | An off the books, clandestine farm that grown Magina that appears on the book series. |
| Bagarisa Hut (a point of interest north-west of Forway, toward the mountains) | A simple, forgotten place in the wilds that Harry will stumble upon in the novel series. |
| Lishin Ruins (a landmark on Forway's city map) | The leftover of the Lishies ancient cities, with barely anything left to see, now just a landmark location people use to navigate around, and usually be wary of bandits hiding in the tryign to pounce on travelers. Mostly ancient stuff spread around the ands around Forway. People see it in the way in/out |
| Two Hearts Guild (a landmark on Freeish's city map) | A local famous guild HQ |
| Flatland Bathhouses (the World Lore has the OutBalls and InBalls Spring Resorts there) | Those two bathhouses, the most famous ones, but there's a few more around |
| Blood City Fireplaces (the World Lore lists "Fireplaces" with no description) | The main fireplaces on the city center where the fire goes non-stop |
| Red Winga Statue (a landmark on Wingarest's city map) | The only thing to see on Wingarest if you're a tourist, other than the small waterfall and weird rocky formation Wingas love... |
| Waterfall's Upper Docks | The upper half of the Waterfall city. Connecting Tolerideme by boat. A famous fact is that if you miss the docks you will have the longest thrill ride of your life as your boat will go down the nearby waterfall and splat a long ways down. |
| Waterfall's Lower Docks | The lower half of the city connecting to Sanbi Kingdom. Wet, if 1000% humidity was a thing, this place would be it. Also, the background noise of the waterfalls if something you either get used to, or it will drive you insane |

**Applied**
- `Villages.md` › Freeish Region: new entries for Bagarisa Hut, Blue Wozen Den and Magina Farm, each marked "A point of interest on the World Map, not a village." They have no Website Description, so they are Behind The Scenes only: they speak of what happens in the novels.
- `Land.md` › Lishin › Points Of Interests › Lishin Ruins (two typing slips fixed in the line: "hiding in the tryign" reads "hiding in there trying", "the ands" reads "the lands"; "in the way" reads "on the way").
- `Kingdoms.md` › Freeish › Two Hearts (#15): "A local famous guild HQ." The World Lore already had this guild as Two Hearts.
- `City.md` › Flatland › Flatland Bathhouses (new); Blood › Fireplaces (one line); Wingarest › Red Winga Statue (new); Waterfall › Upper Docks and Lower Docks (new; "if something" reads "is something").

---

## M11. Sunpathing

The GIMP file has a "Sunpathing" group: seven small towers along the desert roads between Gandew, Flatland and Sundeath, each beside an unnamed "(X) ?" marker.

**Asked:** What are they?

**Deovandski's answer** (2026-12-06, word for word)
> Way stations on the desert road (Recommended)

**Asked:** What should the lore say about them?

**Deovandski's answer** (2026-12-06, word for word)
> Getting to one, and then seeing the next one very far off in the distance and deciding to push forward one by ne until you arrive at your destination in truly a test of one's willpower... Or brave stupidity.

**Applied**
- `Land.md` › Sunpathing (a new entry): "The way stations on the desert roads between Gandew, Flatland and Sundeath: seven towers." and his line ("one by ne" reads "one by one", "in truly" reads "is truly").
- The six towers that have a marker in the GIMP file are on the map as Sunpathing Tower. The map's art shows a seventh tower, by Sundeath, with no marker.

**Asked:** A seventh Sunpathing tower stands by Sundeath on the map's art with no marker in the GIMP file. Is it a way station too?

**Deovandski's answer** (2026-12-06, word for word)
> 3) Show me.

**Asked, with a picture of the tower ringed:** Is it a Sunpathing way station too?

**Deovandski's answer** (2026-12-06, word for word)
> Yes, the seventh way station (Recommended)

**Answer**
- Seven way stations, as the World Lore line says. The seventh is on the map as a Sunpathing Tower too, placed at the tower just above Sundeath.

---

## M12. Wingarest's embassy

**Asked:** Wingarest's embassy layer is named "Red Winga Embassy copy". Is it the Wingarest Embassy?

**Deovandski's answer** (2026-12-06, word for word)
> 4) Yes. Forway Embassy

**Asked:** What name should the map show for it? (The other cities' embassies show as Sanbi Embassy, Flatland Embassy, Blood Embassy and so on.)

**Deovandski's answer** (2026-12-06, word for word)
> Wingarest Embassy (Recommended)

**Answer**
- The map shows Wingarest Embassy. It is Forway's embassy in Wingarest.

---

## M13. Banners and city names start off

The page first opened with the "Banners and city names" layer on.

**Deovandski's instruction** (2026-12-06, word for word)
> On the interactive map have the banners and city names deactivated by default.

**Answer**
- The layer starts off. The reader can still switch it on. With it off, each city's point shows its name next to it.

---

## M14. Three circles the first reading missed, and the three Sanbi lanes

GitHub issue #192 (2026-12-09) asked for the lanes off the map to list every circle. Checking them against the circles picture, the AI found that its first reading of the picture (2026-12-06) had missed circles: that reading found each circle by its flat colour, and a circle with a lighthouse drawn over it, or cut by the edge of the picture, did not come out as one.

- **Circle 263** (grey): under the lighthouse south-east of Sanbi, between circles 130 and 145. It is on all three sea lanes out of Sanbi.
- **Circle 264** (grey): under the lighthouse south of Freeish, between circles 224 and 239.
- **Circle 265** (grey): cut off by the east edge of the map, after circle 153, on the lane east from Endlessfog.

So the three numbered pictures he had counted from (M5 and M6) were each one circle short, and the AI told him so.

**Asked, with the lane numbered again:** Sanbi to Endlessfog: with the circle under the lighthouse it is 13, which is what the West March table said before I talked you into 12. How many?

**Deovandski's answer** (2026-12-09, word for word)
> 13 and can you add a circle on the interactive map and paint it too?

**Asked, with the lane numbered again:** Sanbi to Triangle: I now count 17, the table's original number. The hidden circle adds one, and the lane ends at the white circle by Triangle (as Triangle to Endlessfog does) instead of running on over two grey circles of the south-coast lane, which my earlier picture wrongly included. How many?

**Deovandski's answer** (2026-12-09, word for word)
> 17 (Recommended)

**Asked, with the lane numbered again:** Sanbi to Tastyleaf: with the hidden circle it is 26. You ruled 25 from a picture without it; the table first said 27, which would also count the second circle at Tastyleaf that you gave to the lane east. How many? (The option "26" read: "Your 25 plus the hidden circle. The second circle at Tastyleaf stays with the lane east.")

**Deovandski's answer** (2026-12-09, word for word)
> 26 (Recommended)

**Answer**
- Sanbi to Endlessfog is 13 circles and Sanbi to Triangle is 17 (2 green, 6 grey, 9 white), as the West March table first had them. Sanbi to Tastyleaf is 26 (2 green, 5 grey, 6 white, then 13 grey up the coast). These replace the 12, 18 and 25 of M5 and M6.
- The three circles are in `content/world-map.json` as 263, 264 and 265, each with a note of how it looks on the art. The Interactive World Map draws its circles from that file, so all three are on the page, painted grey; pressing one says what hides it on the art. The art itself is not changed.
- Freeish to Triangle is still 15 circles. Its chain now runs over circle 264 (224, 264, 239, ...) and no longer starts on the orange circle 225, which the first matching had borrowed to reach 15.
- The first reading's proof of work said all 262 circles "were checked by eye against the picture". That check was not good enough: it looked at what was found, not at what was missing. This time every gap between two circles of a road that is wider than touching was looked at on the art; none hides another circle.
- The campaign's table and the game follow: Deovandski/Vraki-West-March-Campaign-D-D#54 and Deovandski/Sinoi-the-fisherman#360.

---

## M15. No circle under Sweetlake

On the circles picture a fourth shape looked like a missed circle: an orange one under the bee drawn at Sweetlake, on the town's own spot.

**Asked, with Sundeath to Sweetlake numbered 1 to 8, the eighth being that circle:** The circle under Sweetlake's bee sits at the town itself. The table says Sundeath to Sweetlake is 8 and Sweetlake to Blood is 8. Which roads count it?

**Deovandski's answer** (2026-12-09, word for word)
> We don't count the town itself so the 8th circle underneath sweetlake does not exist.

**Answer**
- The town itself is not counted as a circle. There is no circle under Sweetlake in the map file.
- Sundeath to Sweetlake is the seven circles between the two towns (154, 162, 175, 183, 191, 195, 201). The table says 8; the file had reached 8 by adding circle 215, which is west of the town, on the far side from Sundeath (the first circle of the lane west). **The AI's reading of his answer, for him to confirm:** with no eighth circle, the road is 7.
- Sweetlake to Blood is unchanged: 8 circles, from circle 201.
- **Confirmed 2026-12-17:** 7 circles, Sundeath to Sweetlake. Deovandski's ruling on the lore-consistency issue #308; the campaign table's 8 is the one to change.

---

## M16. The lanes off the map list every circle

GitHub issue #192, posted from his account at his direction: three lanes off the map listed fewer circles than their counts, because they left out the circles they share with a road out of the same town, and circle 18 was on no road and no lane.

**Answer**
- A lane's circles are now listed in full, from its place to the edge of the map, the way a road's are. Each is a chain of touching circles and matches its count:
  - Tastyleaf, east toward Newland: 7 (17, 18, 23, 31, 32, 33, 40). Circle 18 is the lane's second circle, as he ruled in M5.
  - Endlessfog, east toward Newland: 12 (190, 182, 174, 168, 161, 148, 149, 150, 151, 152, 153, 265). The twelfth is circle 265 at the edge; the lane leaves straight from 190 to 182 and does not step back through 181.
  - Freeish, south-west along the coast: 8 (224, 264, 239, 242, 249, 257, 259, 261), over circle 264.
- The counts (7, 12 and 8) are the ones both files already had. Every circle is now on a road or a lane.

---

## M17. Places to sleep, and no Fuhrair Embassy

On 2026-12-10 Deovandski named the places to sleep GitHub issue #176 asked for, and they went on the map with X/Y placed by the AI: 53 inside their towns, nine road inns, plus Broken Knuckle and Falling Rock Tavern, which the World Lore already had. The same day he ruled that there is no Fuhrair Embassy, so that landmark (1494, 184, from the GIMP file) came off the map; Fuhrair keeps its population of 2,500.

His words, the names, the positions and what is still his to confirm are in [Places to Sleep](Places%20to%20Sleep.md) (P4 for the positions, D1 for Fuhrair).

---

## M18. The Dead Wozen to the east, and the missing Sanbi places

GitHub issue #218. The World Lore numbers Sanbi's places on the author's tracking map (World Map Metadata.png), where a freehand copy of Sanbi's streets carries the numbers 1 to 7. The map file had two of them swapped: The Dead Wozen (#5 in Kingdoms.md › Sanbi › Points Of Interests) stood on the 6 by the fountain, and Half-Cruros (#6 in Kingdoms.md › Sanbi › Guilds) on the 5 far east, outside the streets. Five places the World Lore has for Sanbi were not on the map at all: Fish Gut Triage, Shaved Bagarisa (both carry his note "TODO SYNC TO METADATA MAP"), Old Wharf, Ungandy's factory and Miirin's cookery.

**His ruling on the swap** (2026-12-10, word for word, recorded in [Places to Sleep](Places%20to%20Sleep.md) › D3)
> On the mismatch. Put dead women to the east on the sanbi map. It appears on Vol 2.

(The Dead Wozen. Vol 2 agrees: Harry finds "a shared wagon stop towards the eastern edge of the map", nine pearls from Sanbi Castle, on the way to Fishing Tree.)

**Asked:** With The Dead Wozen moved east to the 5, what goes on the 6 by Sanbi's Fountain? The Points Of Interests list runs 1 to 7 (Dockyard 1 … Dead Wozen 5, Miirin's cookery 6, Broken Beak 7), but the Half-Cruros guild is also "#6" under Guilds. Whichever doesn't get the marker gets a first-pass spot nearby to move.

**Deovandski's answer** (2026-12-10, word for word)
> Miirin's cookery (Recommended)

**Asked:** Old Wharf and Ungandy's factory are "#?" in the lore. What numbers do they get on the Sanbi city map?

**Deovandski's answer** (2026-12-10, word for word)
> 8 and 9 (Recommended)

(The option read: "Old Wharf #8, Ungandy's factory #9, next after Broken Beak #7.")

**Asked:** Only Sanbi has a street map. Freeish (villages 1 to 12) and Gandew (High, Mid and Low Gandew) have location pictures that could get the same city-map view. Open a ticket for that now?

**Deovandski's answer** (2026-12-10, word for word)
> Yes, open a ticket

**Answer**
- The Dead Wozen is #5, on the 5 of the tracking map (x 2493, y 969). Miirin's cookery is #6, on the 6 by the fountain (x 2451, y 978). Old Wharf is #8 and Ungandy's factory #9.
- Sanbi's landmarks now carry their numbers on the map, as the other cities' do: Sanbi's Dockyard 1, Main Street Market 2, Fish Drier Factory 3, Fish Oil Extractor 4, The Dead Wozen 5, Miirin's cookery 6, Broken Beak Hotel 7, Old Wharf 8, Ungandy's factory 9.
- Half-Cruros has a spot of its own and, for now, no number on the city map: the lore's #6 is its place in the Guilds list, and the map's 6 is Miirin's cookery. (The AI's reading; his to change.)
- **Confirmed** (Deovandski, 2026-12-26, in the Sinoi the Fisherman project): "Where the guild stands: The house it has now, east of the fountain". Half-Cruros stays at (2462, 980).
- First-pass X/Y, placed by the AI from the lore's words, for him to confirm or move with the X/Y picker: Half-Cruros (2462, 980), east of the fountain; Shaved Bagarisa (2437, 973), north of Sanbi Castle; Old Wharf (2466, 962), on the waterfront east of the dockyard and the river mouth; Ungandy's factory (2472, 967), not far from Old Wharf; Fish Gut Triage (2400, 970), the western outskirts, beside Fish Gut Hostel.
- His two "TODO SYNC TO METADATA MAP" notes are left out of the website's text by a display-only fix (`content/fixes.json`); Kingdoms.md keeps them as written.
- The Freeish and Gandew city-map views have their own ticket: GitHub issue #222.

---

## M19. Midridge, a village north-west of Freeish

GitHub issue #240. On 2026-12-12 Deovandski added a village, with its point picked on the map.

**His words** (2026-12-12, word for word)
> New issue. I need you to create a village called Midridge.
>
> {"id": "", "name": "", "kind": "village", "x": 952, "y": 1239}
>
> It exists north west of Freeish, nothing special about it other being a good place for fishing enthusiasts!

**Applied**
- `content/world-map.json` › places: Midridge, a village, at his X/Y (952, 1239), with the id `midridge`. On the map it sits at the edge of the forest north-west of Freeish, near the small lakes to its west.
- `Villages.md` › Freeish Region: a new entry, Midridge: "A village north-west of Freeish. Nothing special about it, other than being a good place for fishing enthusiasts." Like the other villages there, it has no Website Description, so the map's dialog says its entry is in Behind The Scenes.
- In the same PR, at his word, Cocona Island got its inn, Cocona Inn (amethyst level), with a point on the map: see [Places to Sleep](Places%20to%20Sleep.md) › Q64.

---

## M20. Sanbi East, Dead Fish and Green Sea follow Vol 3's signpost

Lore Consistency, GitHub issue #278 (item 1). Vol 3's signpost (Paulin 83rd, Arukia riding from the hideout near Dead Fish) says: "She would reach Sanbi East in two largeadis if she kept going forward. Turning right would take her to Sanbi in eleven largeadis. Turning back would take her back to Dead Fish, now twenty-five largeadis away. Turning left would take her to Green Sea, a whopping sixteen largeadis away." On the map, Sanbi East was about 112 pixels from Sanbi, and Dead Fish lay north of Sanbi East rather than behind it on one road.

**His answer** (2026-12-17, in the chat): move the points. Vol 3 wins, so the three sit within ~40 km of Sanbi along one road, in the signpost's order. The text stays.

**Applied**
- `content/world-map.json` › places, measured from the signpost's fork just outside Sanbi's east wall, at 1.5 km a pixel: Sanbi East (2500, 977), 2 km ahead; Dead Fish (2500, 957), 25 km back to the north; Green Sea (2511, 974), 16 km to the left (east). Sanbi's wall is about 11 km to the right (west). They were at (2507, 972), (2510, 949) and (2526, 987).
- The X/Y are a first pass by the AI; move them with the X/Y picker if the villages sit elsewhere on the art.

---

## M21. Sweetlake's points: the town is split between the island and the road

Lore Consistency, GitHub issue #298 (item 1). Every landmark and inn marked `"in": "sweetlake"` sat on the lake's eastern shore by road circle 202 (around 372-396, 1408-1440), about 240 px (180+ km) east of the town at (150, 1520).

**His answer** (2026-12-17, in the chat): the town is right. The Sweetlake landmarks and inns move to the town at (150, 1520), with the Places to Sleep positions; the roads, the lane and "no circle under Sweetlake" stay.

**Applied**
- `content/world-map.json` › places, on the island's land just south of the town point (the town point sits on the bee): Sweetlake Embassy (205, 1585), Black Gold Trading (215, 1593), Sticky Floor Hostel (219, 1604), Black Mead Inn (195, 1575), Hive View Hotel (190, 1566), facing the hive. The same layout as before, kept clear of the water.
- Places to Sleep › positions: rows 15 to 17 updated; Sticky Floor's "The road south of Black Gold Trading" became "South of Black Gold Trading", since no road reaches the island.
- The X/Y are a first pass by the AI; move them with the X/Y picker if the town sits elsewhere on the art.

**His follow-up** (2026-12-17, in the chat): "Let's have the town kind of be split between the center point in the island and by the road. It makes sense because there is a connection between the center and the road with lots of boat going back and forth. There are no Bridges because of how big the lake is."

**Applied**
- The town point stays on the island; the Embassy, Black Gold Trading, Sticky Floor Hostel, Black Mead Inn and Hive View Hotel go back to their first spots on the eastern shore, by the road. The Sweetlake Sting Hive (#1) gets its own point on the island (see the first-pass points below).

---

## M22. The numbered lore places with no point yet

Lore Consistency, GitHub issue #308 (follow-up). The lore numbers places that the map file had no point for: Freeish's farms #1 to #14 (three of them already on the map without their numbers), Sundeath's Pharaohs #2, the Sweetlake Sting Hive #1, Tastyleaf's four Grounds and Old Fuhrair's Big Rock #2.

**His answer** (2026-12-17, in the chat): place a first pass.

**Applied**
- `content/world-map.json` › places, each read off the number the author wrote on his tracking map (World Map Metadata.png): Governor State #1, Gyut Farming Guild #13 and Greenbread Farming Guild #14 get their numbers (the points already sat on them); Carbeyland #2 (1141, 1464), Farplace #3 (1094, 1458), Treetop #4 (1130, 1446), The Mill #5 (1178, 1427), Big Gyut #6 (1183, 1386), Sweet Siguash #7 (1241, 1396), Peaceful Life #8 (1219, 1425), Endland #9 (1200, 1454), Crossroads #10 (1291, 1404), Carbeyland #11 (1301, 1428), Lishies Eater #12 (1286, 1460); Tastyleaf's East Ground #1 (3271, 285), South Ground #2 (3259, 295), West Ground #3 (3245, 285); Pharaohs #2 (369, 998); Sweetlake Sting Hive #1 (185, 1533), on the island; Big Rock #2 (1338, 615).
- Tastyleaf's North Ground #4 has no number on the tracking map: placed north of the tree (3258, 273).
- The lore names two Freeish farms "Carbeyland" (#2 and #11). Settled 2026-12-17: both keep the name; see [Lore Consistency › 308](Lore%20Consistency/308%20-%20Map%20records.md), item 5.
- The X/Y are a first pass; move them with the X/Y picker if needed.

---

## M23. The road south past Sandwich, and where the circles come from

GitHub issue #429 (from #426, Vraki-West-March-Campaign-D-D#64 and Sinoi-the-fisherman#987). The second Triangle to Endlessfog road (17 circles, by Sandwich) is longer than the northern one (15), so a trip to Endlessfog never takes it. The question was how a player would choose it.

**His answer** (2026-12-19, in the chat): "Sandwich is a village so players don't pick the road, but the destination"

**The count.** The road from Triangle to Sandwich was put to him as #258 … #229, #221, then #268 into the village (9 circles). **His answer** (2026-12-19, in the chat): "269, 248, 244, 241, 238, 229, 221, 268"

**His follow-up** (2026-12-19, in the chat): "And for circles themselves, it's now all handled by code on #husbandOutWorld repo as the source of truth. We no longer rely on the hand drawn circles on the map."

**Applied**
- `content/world-map.json` › routes: the village road Sandwich to Triangle, **8 circles**, from the village: 268, 221, 229, 238, 241, 244, 248, 269. Circle 258 isn't counted, and 268 is the gap circle into the village, as on Sandwich's other two roads. Each circle touches the next (61 to 71 px apart, as on every other road). Marked "Village roads (2026-12-19)".
- `decided`: the three rulings above.
- Circle 269's `art` note and the `_about`: the circles are drawn by code from `content/world-map.json`, their source of truth; the hand-drawn circles on the map's art are no longer relied on.
- The Vraki West March campaign's route table and Sinoi the Fisherman read the new road from this file.

---

## M24. Waterways in deep blue, and the boat lanes from Deltacross to Minala to Fork Point

GitHub issue #447. Worked out on a proposal page in the chat, with the circles drawn at their real size over the map.

**His request** (2026-12-19, in the chat): "Then afterwards proposing adding the circles from Deltacross to Minala village. I think 4 circles should be it, and it will follow the river. I am asking that so that I can then plug it into Sinoi the game. Then add path from Minala to Banhia (I believe 2 or 3 circles) so that it allows connect to Forway without going through crossroad"

**His change** (2026-12-19, in the chat): "Instead of Minala to Banhia, let's do to Fork Point! And let's focus on water ways instead. In terms of danger, set it to 2 for bandit."

**Colour, nature, Fork Point to Forway, boat or bank** (2026-12-19, in the chat): "1) Make it gray to match the sea lanes. 2) Yep. 3) One circle between 277-111 and it is a road. 4) boat."

**At the real size** (2026-12-19, in the chat): "Actually, can you render the actual circles on the artifact? Maybe we won't need a circle from Forkpoint to Forway"

**His follow-up** (2026-12-19, in the chat): "Shift to 3 circles per route. Also let's go ahead and standardize all waterways with a deep blue color since some roads do use gray as well. And if any roads use deep blue, shift to another color. Have the circle number of sea routes also be in blue instead of black"

**The water parts of roads** (2026-12-19, in the chat): "201, 195, 163 are sea/water routes", then "Also sea/water routes: 36, 54, 61, 37, 38, 28, 56, 55, 88, 93, 103, 107, 116, 104, 94, 89, 83, 79, 74, 75, 70, 66, 57, 44, 29, 22"

**The last three** (2026-12-19, in the chat): "1) Instead of pink, could we do cyan? 2) you are right. 52, 43, 26, 20, 14, 12, 6 are water/ sea as well. 3) Remove 276 and space out the other circles to close the gap", then "Go for it."

**Applied**
- `content/world-map.json` › looks: a new look, **deep blue** (#1c3a9e), for every waterway, and **cyan** (#00e5e5) for Forway to Sanbi, which was the one road in blue (the blue look is gone). `numbers` gives deep blue circles blue numbers (#3f8cff).
- Deep blue: every circle on the sea lanes, the lanes off the edge and the boat lanes to Cocona Island and Sandwich, and the circles he named on roads: the Sanbi to Waterfall, Sanbi to Cruro, Waterfall to Cruro and Cruro to Tastyleaf routes, and Tolerideme to Wingarest, Tolerideme to Waterfall and Waterfall to Wingarest, all on the water; 52, 43, 26, 20, 14, 12 and 6 across Lukewarm Lake (Flatland to Hifuna, as the route table already said: "across the lake"); 195 and 201 across SweetLake; 163 into Deltacross; 22 on Tastyleaf to Hifuna. 164 at Deltacross and 231 at Ganyrami, where a road meets a sea lane, keep their road's colour. Each route's "On the map" words follow its circles.
- New circles 270 to 275, three per lane, evenly spaced along the line he marked on the rivers: **Deltacross to Minala**, 270, 271, 272, and **Minala to Fork Point**, 273, 274, 275 (spread so 275 lands at Fork Point and touches 111, the gaps from Minala to 111 all the same). Bandits 2, nature 1. Marked "Village roads (2026-12-19)".
- **Fork Point to Forway**, a road of 1 circle: 111. No new circle (276 was proposed and removed).
- `decided`: the rulings above. Sinoi the Fisherman and the Vraki West March campaign read the colours and the new lanes from this file.

---

## M25. Sunland, and the Nature levels of Sunland and Woodland

GitHub issue #458. Sunland was on the map past its north-west edge (#439) with no World Lore anywhere, so its dialog said "No notes on the website yet." Sunland and Woodland had no Nature level, while Newland (3) and Whiteland (2) did, from Factions and Danger Types, F1.

**Asked** (2026-12-21): "Sunland (#458): what is it? Do Sunland and Woodland get Nature 1?"

**Deovandski's answer** (2026-12-21, word for word)
> Sunland gets nature 3 for desert. It is basically nothing but desert as far as people have seen. Very harsh to the body. Woodland gets a 2 ok nature by the way.

**Applied**
- `Land.md` › Sunland (a new entry): past the map's north-west edge; basically nothing but desert, as far as people have seen; very harsh to the body. The map's dialog links to it by name.
- `content/world-map.json` › `danger` › `off_map`: Sunland Nature 3, Woodland Nature 2, next to Newland 3 and Whiteland 2; `decided`: this ruling.
## M26. The lands the lanes off the map lead to, and new lanes to Woodland and Sunland

GitHub issue #471, from the Vraki West March campaign's question on the lanes off the map (Vraki-West-March-Campaign-D-D#93): which lanes lead to Whiteland, Woodland and Sunland, and which nature level a trip past the edge takes.

**His answer** (2026-12-21, in the chat): "circle 40 and 265 goes to Newland. 262 and 261 goes to white and. 1 and 3 goes to Hifuna. 214 goes to West of Sweet lake (woodland.) we need to add another towards woodland coming out of 216 going southwest following the lake and going straight south west off the map. We also need another coming out of South West of Gandew (x 177, y 309) and going straight northwest towards Sunland. And use the nature numbers from those places (Sunland, whitepand, etc) to mark the road"

("white and" and "whitepand" are read as Whiteland.) The nature numbers are his answer of the same day on issue #458: "Sunland gets nature 3 for desert. It is basically nothing but desert as far as people have seen. Very harsh to the body. Woodland gets a 2 ok nature by the way." Newland is 3 and Whiteland 2 (`danger` › `off_map`, #439).

**Applied**
- `content/world-map.json` › lanes: each lane names its land with `"to"`. Tastyleaf's lane east (ending at 40) and Endlessfog's (ending at 265) go to **Newland**; Triangle's lane south (262) and Freeish's along the coast (261) to **Whiteland**; Sweetlake's lane west (214) to **Woodland**. Circles 1 and 3 already end the two Hifuna roads (Flatland to Hifuna, Tastyleaf to Hifuna), so nothing changed there.
- A new lane to **Woodland**: out of 216 on the Sweetlake to Blood road, along the lake's south shore (276 to 280), then straight south-west to the edge (281 to 284). That's 10 circles with 216. Orange, like the road it leaves. 276 is a new circle: the 276 proposed in M24 was never added.
- A new lane to **Sunland**: out of Gandew's south-west side at his X 177, Y 309 (285, just outside the south-west gate, as 24 is outside the south-east one), then straight north-west to the edge (286 to 288). That's 4 circles. Yellow, like Gandew's desert roads.
- Each circle touches the next, as on every other road. The counts (10 and 4) are the AI's drawing and are his to rule.
- Marking the roads: the new circles take their land's nature (the Woodland lane's 2, the Sunland lane's 3), with bandits as on the road or town they leave (2 by Sweetlake and Blood, 1 by Gandew). Every lane's line on the map, and each land's dialog, now says which land it leads to and that land's nature.
- `decided`: the rulings above.

---

## M27. Byblood and Bysun, Sweetlake's two villages by the shore

GitHub issue #487, from the Vraki West March campaign's lanes off the map (Vraki-West-March-Campaign-D-D#93). The second lane to Woodland leaves circle 216 on the Sweetlake to Blood road (M26), not a town.

**Asked** (in the chat): "The second Woodland lane starts at circle 216 on the Sweetlake to Blood road, not at a town. Should West March list it from Sweetlake or from Blood?"

**His answer** (2026-12-22, in the chat):

> Let's create a new village by the shore. "Byblood" is the name, and the name came as it was, and still is, another point of connection between the sweetLake islands and blood. Nothing really different here compared to the other side of the village "Bysun"
>
> ByBlood
> {"id": "", "name": "", "kind": "village", "x": 437, "y": 1545}
>
> BySun
> {"id": "", "name": "", "kind": "village", "x": 334, "y": 1368}
>
> These two villages, if you can technically call it villages are basically the connecting points between road the islands, so this is more sparser city, maybe a district of sweetlake if you're being anal about.
>
> Make that official on HusbandOutWorld first, then port it over to Vraki West March

**Applied**
- `content/world-map.json` › places: **Byblood** (437, 1545) and **Bysun** (334, 1368), villages, at his coordinates (spelled as in his quotes, "Byblood" and "Bysun"). Their dialogs link to City › Sweetlake, since he calls them "maybe a district of sweetlake".
- City › Sweetlake › Isekai History: the shore has the two villages, the connecting points between the road and the islands, a sparser city, maybe a district of Sweetlake; Byblood's name is another point of connection between the Sweetlake islands and Blood; Bysun, on the other side, is no different. In his words, with the grammar polished ("between road the islands" reads "between the road and the islands", "more sparser" reads "a sparser").
- The roads: Bysun sits on circle 191, where the boat crossing over the lake (195, 201) meets the land, on the Sundeath to Sweetlake, Sundeath to Blood and Sweetlake to Blood roads. Byblood sits at the edge of circle 216, on the Sweetlake to Blood and Sundeath to Blood roads, where the second lane to Woodland (M26) leaves the road. No road's chain changes: the villages are on roads that already pass them.
- `content/world-map.json` › lanes: M26's second lane to Woodland now leaves from Byblood (`"from": "byblood"`), the village his answer put there, so its dialog and the Vraki West March route table name it by the village.
- `decided`: the ruling above. The Vraki West March campaign lists the second lane to Woodland from Byblood.

**Asked** (2026-12-22, in the chat): "1 Byblood has no boat crossing to the islands, Bysun sits on the existing one (195, 201): should Byblood get its own? 2 Should both villages get short roads of their own, like Sandwich and Midridge? 3 Byblood is named for Blood; where does Bysun's name come from? 4 City.md says most people catch Fihi on the Buhraies Plains: should the Tolerideme Sea be a home water (main, full bite rate) rather than "also"?"

**His answer** (2026-12-22, in the chat):

> 1) Yes!
> 2) No because the villages are right on a circle.
> 3) Bysun is because of being closer to Sundeath.
> 4) Yes for Fihi.

**Applied**
- 1, Byblood's boat crossing: `content/world-map.json` › routes gets **Byblood to Sweetlake**, 2 circles, deep blue across SweetLake, a village road (`"table": "Village roads (2026-12-22)"`), drawn the same way as the crossing by Bysun (195, 201). The new circles are 289 (383, 1526) and 290 (292, 1530), deep blue, west over the open water from Byblood, south of the small island, to the Sweetlake island's east shore, each touching the next; they take the crossing's danger levels (bandits 2, nature 2), and the build works out their Hash band. The count (2) is the AI's drawing and is his to rule. City › Sweetlake › Isekai History: "Byblood has its own boat crossing to the islands, like Bysun."
- Left for him (in `questions`): the Sweetlake to Blood road still crosses by Bysun (201, 195, 191, 202, 207, 216, 217, 222: 8 circles); by Byblood it would be 290, 289, 216, 217, 222 (5). Whether it should cross by Byblood, or keep both as two roads, is his to rule; no road changes until he does.
- 2, no village roads: neither village gets a road of its own on land; both sit right on a circle of the roads that pass them (Bysun on 191, Byblood by 216).
- 3, Bysun's name: City › Sweetlake › Isekai History, in his words with the grammar polished: "at Bysun, which is named so because of being closer to Sundeath".
- 4, the Fihi: not part of this issue (#487); it belongs with the Fihi's habitats, not this branch.
- `decided`: the rulings above.

**Asked** (2026-12-22, in the chat): "1. Crossing length: Byblood's crossing to the island is 2 circles over the water. Is that the right count? 2. Sweetlake to Blood road: it still crosses the lake by Bysun, which takes 8 circles. Going by Byblood would take 5. Should the road go by Byblood?"

**His answer** (2026-12-22, in the chat):

> 1) Yep
> 2) Yes

**Applied**
- 1: the crossing stays 2 circles (289, 290).
- 2: `content/world-map.json` › routes: **Sweetlake to Blood** crosses the lake by Byblood: 290, 289, 216, 217, 222, 5 circles (it was 201, 195, 191, 202, 207, 216, 217, 222 by Bysun, 8). The crossing is now that road's water part, so the separate Byblood to Sweetlake village road above is taken out again, in line with his answer that the villages sit right on a circle. Bysun's crossing (195, 201) stays on the Sundeath to Sweetlake road. The question is out of `questions`.
- `decided`: the rulings above.

---

## M28. Three new roads: Saltwater to circle 193, Ganyrami Bay to Sanbi by sea, and Sundeath to Midridge

GitHub issue #510. On 2026-12-22 Deovandski asked for three roads, with two screenshots of the Interactive World Map: on the first he drew a red line from Ganyrami Bay straight north-east across the open sea to Sanbi's shore by Saltwater, and ringed circle 193 on the Sanbi to Triangle lane in white; on the second he drew a red line from Sundeath east across the grassland to Midridge.

**His words** (2026-12-22, in the chat, word for word)
> On HusbandOutWorld:
> Add circles to connect Saltwater to Circle 193. Also add a more direct connection from Ganyrami bay to sanbi. Also add yellow circles from Sundeath to Midridge.

**Applied**
- `content/world-map.json` › circles: 26 new circles, 291 to 316, each touching the next, the first and last touching the place or circle they join, checked against the plain map picture (the sea lanes on open water, the Sundeath road on land). They are drawn by the map's code from the file, like every circle (M23).
- **Saltwater to circle 193**, deep blue (every waterway is deep blue, M24): 291 (2385, 1132), just off Saltwater's lighthouse on Sanbi's south shore, then 292, 293 and 294 south over Sanbi Bay to circle 193. A road needs a place at each end, so the new road is **Saltwater to Triangle**, going on down the Sanbi to Triangle lane: 291, 292, 293, 294, 193, 205, 211, 228, 234, **9 circles**.
- **Ganyrami Bay to Sanbi**, deep blue, along his line, straight across the open sea: 295 to 300 from Ganyrami Bay's lighthouse to circle 210 on the Deltacross to Triangle lane, 301 to 303 on to circle 187 on the Forway to Triangle lane, and 304 to 308 on to 291, the landing on Sanbi's shore by Saltwater (his line ends there, under Sanbi's walls). Where it crosses the two lanes it goes through their circles (210, 187) rather than over them, so a traveller can change lanes there. **17 circles**: 295, 296, 297, 298, 299, 300, 210, 301, 302, 303, 187, 304, 305, 306, 307, 308, 291.
- **Sundeath to Midridge**, yellow, as he asked, along his line: 309 (420, 1152) sits by Sundeath, in the gap between circles 154 and 141 where his line starts, then 310 to 316 east across the grassland, along the edge of the Gandew Desert and past the small lakes, to Midridge. **8 circles**: 309 to 316.
- `routes`: the three roads, in the table's Village roads (2026-12-22).
- `danger` › circles: each new circle takes the bandits level of the nearest circle of its kind (a waterway's from the nearest waterway, a land road's from the nearest land road) and the nature level of the nature area it sits in; the build works out their Hash band.
- The counts (9, 17 and 8) and the circles' spots are the AI's drawing and are his to rule. They are in `questions` until he does, and his request is in `decided`.

**Asked** (2026-12-22, in the chat):

> 1. **Circle counts:** Saltwater to Triangle 9, Ganyrami Bay to Sanbi 17, Sundeath to Midridge 8. Are those right?
> 2. **Ganyrami lane:** the map now lands it on Sanbi's shore by Saltwater, where your line ends, not at Sanbi's harbour. Keep it there?
> 3. **Sanbi to Triangle:** going by Saltwater makes it 9 circles instead of 17. Should the road go that way?
> 4. **Minala to Forway boat:** with Fork Point gone it's 10 circles instead of 4. Should the boat pass Fork Point without stopping so it stays 4?

**His answer** (2026-12-22, in the chat, word for word):

> 1) confirmed
> 2) yes.
> 3) ok.
> 4) ok
>
> Add one circle from gabyrami to cliffbay. Sea route. Then from there add one road to map to circle 192. Then another road to map to circle 210.
>
> I also found a bug. Gabyrami to Sanbi went to 261, then escaped all the way to the bottom of the map to then meet at circle 262. Completely wrong.

**Applied**
- 1: the three roads stand as drawn: Saltwater to Triangle 9 circles, Ganyrami Bay to Sanbi 17, Sundeath to Midridge 8. Their question is out of `questions`.
- 2: the Ganyrami Bay lane keeps landing on Sanbi's shore by Saltwater, at 291.
- 3: `content/world-map.json` › routes: **Sanbi to Triangle** goes by Saltwater: 291, 292, 293, 294, 193, 205, 211, 228, 234, **9 circles** (it was 116, 107, 108, 117, 130, 263, 145, 158, 165, 171, 180, 188, 193, 205, 211, 228, 234, 17). The old lane's circles stay on the Triangle to Endlessfog road.
- 4: Sinoi the Fisherman's boat from Minala to Forway passes Fork Point without stopping, so it stays 4 circles. Fork Point is only gone from the game's travel options (it stays a village on this map).
- "Gabyrami" reads Ganyrami, the city (its spelling everywhere else).
- **Ganyrami to Cliffbay**, one deep blue circle as he asked: 317 (1476, 1547), between Ganyrami and Cliffbay's lighthouse.
- **Cliffbay to circle 192**, deep blue: 318 (1558, 1457) and 319 (1595, 1410), north-east over the water to circle 192 on the Deltacross to Triangle lane.
- **Cliffbay to circle 210**, deep blue: 320 to 323, east over the water to circle 210, where the Deltacross to Triangle lane and the Ganyrami Bay to Sanbi lane cross. 323 sits between circles 203 and 300, just before 210.
- A road needs a place at each end (as with Saltwater, above), so the two roads from Cliffbay go on along the Deltacross to Triangle lane: **Cliffbay to Deltacross** by 192 (318, 319, 192, 186, 178, 164: **6 circles**) and **Cliffbay to Triangle** by 210 (320, 321, 322, 323, 210, 219, 226, 232, 236, 240: **10 circles**). **Ganyrami to Cliffbay** is **1 circle**. All three are in the table's Village roads (2026-12-22).
- With them, Ganyrami to Sanbi on the travel planner takes the sea: 317 to Cliffbay, 320 to 323, then the Ganyrami Bay lane from 210 to Sanbi's shore, 16 circles.
- The bug: the planner joined the Freeish to Whiteland lane (ending at 261) and the Triangle to Whiteland lane (ending at 262) at Whiteland, past the map's edge, so a trip could leave the map by one lane and come back by the other. Each lane now ends at an edge of its own, so a trip only goes off the map when Whiteland (or another land past the edge) is where it ends.
- `danger` › circles: each new circle takes the bandits and nature levels of the nearest waterway circle (bandits 2; nature 1, and 2 for 323 by 210).
- `decided`: his rulings and his request. The circles' spots and the three new counts (1, 6 and 10), and where the two Cliffbay roads end, are the AI's drawing and his to rule, in `questions`.

---

## M29. The desert's edge, and the Cliffbay roads confirmed

The AI asked (2026-12-22, the project chat):
> 4. **Cliffbay roads:** I placed 2 circles out to circle 192 and 4 out to circle 210. Do those counts look right on the map?
> 5. **Sundeath to Midridge:** West March gives that road the Gandew Desert encounter table, though Sinoi now treats it as a transitional zone, not full desert. Keep the desert table or change it?

**His answer** (2026-12-22, in the chat, word for word):

> 4) confirmed working as expected.
> 5) change it. Sundeath is right on the edge so circles 175, 162, 154, 309, 310, 311, 321, 313, 314, 315, 316 also 58, 48, 49 50 and 51 are on the transition zone. Keep them yellow with the actual dessert circles painted golden.

**Applied**
- 4: the Cliffbay roads stand as drawn (1, 6 and 10 circles). Their question is out of `questions`.
- 321 reads 312: it is the one Sundeath to Midridge circle (309 to 316) the list skips, and 321 is a deep blue sea circle on the Cliffbay to Triangle road.
- `content/world-map.json` › `zones`: **desert-edge**, the transitional zone, is circles 48, 49, 50, 51 and 58 (out of Flatland), 154, 162 and 175 (out of Sundeath, toward Sweetlake and Blood) and 309 to 316 (Sundeath to Midridge). They stay yellow.
- A new look, **golden**: the open desert's circles, 24, 34, 41, 46, 47, 63, 68, 71, 77, 85, 90, 96, 101, 106, 120, 127, 133 and 141 on the Gandew roads, and 285 to 288 on the lane from Gandew to Sunland ("nothing but desert", M25). The routes' looks say so: Flatland to Gandew and to Sundeath are yellow by Flatland, then golden; Gandew to Sundeath is golden, then yellow by Sundeath.
- Circle 183 (Sundeath toward Sweetlake and Blood, after 175) was not in his list, so it stays yellow and out of the zone.
- The encounter table: the Vraki West March campaign gives the desert's edge a table of its own (The Desert's Edge, from the Gandew Desert's and the Freeish Forests' rows that fit the edge) and rolls it on every circle of the zone, whatever the road's own table. Sundeath to Midridge takes it as its table. Sinoi the Fisherman follows the campaign.
- `decided`: his rulings.

---

## M30. A lake route from circle 35 to circle 36

**His words** (2026-12-22, in the chat, word for word):
> Also connect circle 35 to 36 as a new sea route

and right after:
> *lake route.

**Applied**
- Circle 35 is the last circle of the Forway to Bahyum road, by Bahyum, on the Tolerideme Sea's west shore. Circle 36 is the first of the Tolerideme to Waterfall lane, on the islands south of Tolerideme. A straight line between them crosses the island in the middle, so the new circles go round its north side, over open water: 324 (2054, 354), 325 (2101, 318), 326 (2144, 278), 327 (2190, 282) and 328 (2226, 326), each touching the next.
- The Tolerideme Sea is a lake ("Not really a sea, but a sea in name", W1), so this is a lake route. The map file has no lake route type of its own yet: it is a deep blue waterway like every other (M24), and the road's look says it is a lake route.
- A road needs a place at each end (M28), so it is listed as **Bahyum to Waterfall**, going on down the Tolerideme to Waterfall lane: 35, 324, 325, 326, 327, 328, 36, 54, 61, **9 circles**, in the Buhraies Plains table like the other roads of the plateau.
- `danger` › circles: each new circle takes the bandits and nature levels of circles 35 and 36 (bandits 2, nature 1).
- `decided`: his request. The circles' spots, the count and the road's ends are the AI's drawing and his to rule, in `questions`.

---

## M31. The southern sea lanes cleaned up, the north coast lane, and sea and lake routes told apart

**His words** (2026-12-22, in the chat, word for word):
> Actually, more sea routes!
>
> Connect 192 to 144 passing by Winga beak.
>
> Then 144 go to North point that then connects to Sanbi 291. Then from 291 to 145.

and right after, with a picture of the sea between Forway, Deltacross, Ganyrami, Sanbi and Triangle:
> Actually, I have a challenge for you. It's kinda of a rat nest of sea routes here. Your challenge is to clean this up and make it nicer while trying to be efficient navigating around. Make the proposal on an artifact

and a little later:
> Actually, on the challenge, can we make a better distinction between sea and lake routes?

**The AI's proposal** (a page with the lanes before and after, the trips that change and five questions with its picks): the three straight lanes across Midwater (Forway to Triangle, Deltacross to Triangle, Ganyrami Bay to Sanbi) stay, since they are the short way between opposite shores and meet at 187 and 210, where a boat changes lanes. Dropping the Deltacross to Triangle lane would leave one crossing, but make Deltacross to Triangle 17 circles instead of 12. What crowds the sea is the rest:
1. Cliffbay's road to circle 210 (320 to 323) runs beside the Deltacross to Triangle lane and crowds 203, 210 and 300. It goes, and circle 319 moves south-east so that it touches both 192 and 198: Cliffbay's one road out (318, 319) forks there, to Deltacross by 192 and to Triangle by 198, 203 and 210. Every Cliffbay trip keeps its length.
2. Ganyrami Bay's first circle (295) already touches the south coast lane (251). A road from Ganyrami Bay to Triangle along the south lane joins them, with no new circles, so Ganyrami Bay is no longer a dead end with one lane to Sanbi.
3. His north coast lane, 16 new circles: from 192 past Winga Beak to 144, to Northpoint, to Sanbi's shore at 291, and on to 145 by Fastwater, dipping south of the straight line, which would cross Sanbi's south shore.
4. The unnamed lane from 172 to 248 repeats circles the Triangle to Endlessfog road by Sandwich already uses, so its record is dropped.
5. Sea and lake: the water regions already say which water is salt and which is fresh. Sea circles stay deep blue, with blue numbers (M24); lake and river circles turn teal, with teal numbers. Fares and days stay the same by sea and by lake (T1). The West March rolls Sea & Islands on a sea circle and Lakes & Rivers on a lake or river circle, whatever the road's own table, as it does for the desert's edge (M29).

No trip anywhere on the map gets longer, and 51 trips between places get shorter (Ganyrami Bay to Freeish 15 circles to 8, to Cocona Island 19 to 9, to Triangle 12 to 10; Saltwater to Fastwater 8 to 6).

**His answers** (2026-12-22, word for word): to "Should I apply it?":
> Apply it

and to the five picks:
> All of it. Yes

**Applied**
- `content/world-map.json` › circles: 320 to 323 removed. 319 moved from (1595, 1410) to (1622, 1433). New circles, each touching the next: 329 (1660, 1317) and 330 (1688, 1272), from 192 to Winga Beak; 331 (1766, 1200), 332 (1816, 1175) and 333 (1866, 1149), from Winga Beak to 144; 334 (1975, 1100), 335 (2034, 1076), 336 (2093, 1053) and 337 (2152, 1029), from 144 to Northpoint; 338 (2255, 1038), 339 (2298, 1069) and 340 (2342, 1101), from Northpoint to 291; 341 (2446, 1150), 342 (2508, 1158), 343 (2570, 1150) and 344 (2630, 1125), from 291 to 145.
- Routes: Cliffbay to Triangle is 318, 319, 198, 203, 210, 219, 226, 232, 236, 240 (10, as before). New: Winga Beak to Deltacross (330, 329, 192, 186, 178, 164: 6), Winga Beak to Northpoint (331, 332, 333, 144, 334, 335, 336, 337: 8), Northpoint to Sanbi (338, 339, 340, 291: 4), Saltwater to Fastwater (291, 341, 342, 343, 344, 145: 6) and Ganyrami Bay to Triangle (295, 251, 252, 253, 254, 255, 256, 246, 247, 243: 10). A road needs a place at each end (M28), so his lane is listed as those four roads; the trip finder joins them at their shared circles.
- Looks: a new look, teal (#0f8a84, numbers #2bb3a6), on the 55 circles on fresh water (the lakes F1, F2 and F9, and the rivers, swamps and delta F3 to F7); the 159 on salt water, the new ones included, stay deep blue. Circles just outside the regions' shapes were read by the AI: 123, 135 and 235 as river, 139, 317, 130, 263, 158 and 180 as sea, 22 and 56 by their nearest water. Each road's "On the map" words say where it turns teal.
- `zones`: "sea" (every deep blue circle) and "lakes-rivers" (every teal one), next to the desert's edge.
- `danger` › circles: each new circle takes the bandits and nature levels of the road circle it starts from (192, 144, 291 or 145).
- The travel planner says "by sea" or "by lake or river" for each leg and counts the two apart.
- Villages.md: the lane calls at Winga Beak and Northpoint, and ends at Fastwater.
- `decided`: his request and answers. The new circles' spots and 319's new spot are the AI's drawing and his to move, in `questions`.

**Follow-up: the Cruro swamps** (2026-12-22, in the chat). The AI noted that the Cruro swamps are fresh water, so their boat circles would roll Lakes & Rivers instead of the West March's Cruro Swamps & Sanbi Coast table, and asked whether they should keep their own. His answers, word for word:
> Keep the swamp table

and right after:
> I'd say can you paint the swamp circles with its own colors? Like a deep green?

**Applied**
- A new look, deep green (#1d6b34, numbers #3fbf5f), on the 11 boat circles in the Cruro Swamps water region (F4): 29, 44, 57, 66, 70, 74, 75, 79, 83 and 89, and 22 on Tastyleaf to Hifuna, read by its nearest water. Fost Run (F3), from Sanbi up to Waterfall, stays teal.
- `zones`: "swamps" (those 11 circles), whose West March table is Cruro Swamps & Sanbi Coast; they leave "lakes-rivers".
- Each road's "On the map" words say where it turns deep green: Sanbi to Cruro, Waterfall to Cruro, Cruro to Tastyleaf and Tastyleaf to Hifuna.
- The travel planner says "through the swamps" for those circles.

---

## M32. City layouts: Fish Gut Triage, Forway's badge line, Gandew's #9, Triangle Hall, and the people of Aldemeri and the Lishin Ruins

On 2026-12-24 Deovandski asked for a formal layout of every city and kingdom, for the website and an upcoming game. Drafting them from his tracking map (World Map Metadata.png) raised these questions. His answers are of 2026-12-24, word for word.

**Asked:** Is Fish Gut Triage in Sanbi's east or west? (His picture in Kingdoms.md marks it in the east, where the shore roads merge. The map had it in the west, the AI's first pass of M18. Vol 1 also puts the slum in the east.)
> Since the novel put it on the east, then place it on the east side for now..

**Asked:** Which ring of Forway is the badge line?
> Middle line, like the a halfway circle.

**Asked:** Which Gandew place is number 9? (Tough Hammer and Randy's Payupfront both had that number.)
> Randy’s Payupfront

**Asked:** Are Triangle Central and Triangle Hall the same building?
> Yes. Unless World Lore says otherwise

(It doesn't: City.md calls Triangle Central "the central building behind Triangle City", and keeps the original triangle in the Triangle Hall.)

**Asked:** Where do the places go that the lore names but the map has no point for?
> All those names that you have no idea where to put, is going to be things that I have to place on this new website we're gonna build to help with this.

**Asked:** The tracking map writes "pop 6,200" beside the Aldemeri ruins, but the map file has them as ruins with no population. Do 6,200 people live around the ruins today, as bandits, Cruros and small villages?
> Correct. Basically, on the outskirts of Forway there's ruins that are called aldemeri ruins and within that there's going to be villages, etc. And that's where the population estimation comes from. Also because there's bandits etc. so that's actually something we should take into account.

**Asked:** Are the Aldemeri ruins on the outskirts of Forway? (The map and Land.md have Aldemeri east of the Sanbi Kingdom, and the ruins on Forway's edge are the Lishin Ruins.)
> Aldemeri is to the right of Sanbi. I confused it with the Lishin ruins around Forway

**Asked:** You also said the ruins hold villages and bandits, and that Aldemeri's population comes from them. Is that still true for Aldemeri, or did you mean the Lishin Ruins there too?
> Both true, except Aldemeri is bigger and just ruins while Lishin Ruins is around Forway

**Applied**
- `content/world-map.json`: Fish Gut Triage moves from (2400, 970) to (2479, 971), on the dot of his own picture, and Fish Gut Hostel beside it, from (2394, 964) to (2483, 975). On the Sanbi city map they are at (1514, 524) and (1562, 566). The hostel's spot is the AI's, his to move.
- Gandew's #9 on the map is Randy's Payupfront. Tough Hammer has no number and no point until he places it; its heading in Kingdoms.md loses the "(#9)".
- Aldemeri stays where the map has it, east of the Sanbi Kingdom. It has a population of 6,200 again, and is still marked as ruins. This replaces "Ruins, no population." (2026-12-17, Lore Consistency, #276).
- Kingdoms.md, City.md and Land.md: a line each for Fish Gut Triage, the badge line, Triangle Hall, Aldemeri and the Lishin Ruins (villages there too, with no population given).
- The places with no point are listed in the map file's `questions`.

---

## M33. The road by the Moody Castle, and where Midridge fishes

Two questions left from drafting the city and village layouts (M32), GitHub issue #543. One answer to both, 2026-12-24, word for word.

**Asked:** Is the black ring around the Moody Castle a wall or a road? And what water do people in Midridge fish in, since the map shows none beside it?
> Road near moody castle. There are barriers etc put in place like a barrier, warzone protection like the north-south division in Korea. Then there's the nearby village to the east of the castle.
>
> Mid ridge fish on the lakes in the oasis/transition area mostly to the west of it

**Applied**
- `Land.md` › Bahyum: the village is to the east of the castle, and the road near the castle has barriers put in place as warzone protection. The map already has the village's point (1917, 362) east of the castle's (1880, 340), so nothing moved.
- `Villages.md` › Midridge: they fish on the lakes in the transition area, mostly to the west of the village. On the map those lakes are the Midridge Ponds (F10), whose larger group is just west of the village's point (952, 1239).
- The layout drafts in the vraki-atlas repository: the ring around the castle is a road with barriers, and Midridge has a way west to the ponds. Where each barrier stands is the AI's drawing, his to move.

---

## M34. What the cities look like: Aldemeri, Moody Castle, Blood, Gandew, Sundeath, One Way Camp, and Sweetlake's shore

On 2026-12-24 Deovandski went through the city views that the AI had drawn in the vraki-atlas repository, and said what was wrong with each. What he said about the places themselves is here, word for word (he dictates: "word map" is the world map, "rodent stuff" was read as "roads and stuff").

**Aldemeri**
> Aldemeri is an example where there's some blocky gray things those need to be replaced with just ruins. Scattered all over. And some small houses and stuff. And you can actually see and still the vibe of the ruins from the word map itself.. The horizontal cuts in the terrain with water are basically an old leftover irrigation system that is basically still used to this day, so to speak.

**Moody Castle**
> The Bahyum castle is showing a orange-like blob in the middle. But that's wrong. That needs to actually be the castle. That appears on the word map.. Around that castle, there's the fortifications and the other protections. like barricade and palisade. And to the right of it, that's where the village is. which connects to a road going to the east.. In this protection around the castle, there is a road as well, but it's basically a heavy fortified area.

**Blood**
> blood city structure is actually really good. You just need to actually add the mountains to the south and the north of it to appear in the map as well. Also, it's more of a wooded area. around the city.. It currently looks a bit too barren.

**Forway's End Lake**
> 4-way has a lighthouse on the south of it, by a dock, and that's wrong. That's the end lake Which is basically a man-made lake that is just a sewage dump.... So the color is brownish, and we need to make it more visible that it's just an open sewage pit.

**Gandew**
> For Gandew, it shows like 2 roads appearing on the lower level. They do not exist. Gandew has a lot of rodent stuff inside the mountain.. Outside the mountains, the 3 tiers are you could say, almost like a Chinese rice farm, where it's very almost like 90-degree steps. Where it was cut into the mountain, and it's a massive circle around the mountain. And then several 100 feet above, then there's another circle. And then at the top of the mountain, there's the final circle with just a little bit more mountain atop. The Grand Hall uses that last bit of the mountain on top as part of its construction.

**Gandew and Sundeath, inside**
> SunDeath, like Gandew, a lot of it, actually is inside the. mountain... So I think we need to actually propose two views.. Initially, one from the outside in, and then another from the inside.
>
> For gandew, There's basically I believe either a stair or elevator inside the mountain that allows people to go between the levels.... You can actually look up the lore information for this.. And then outside the mountain, that's where I previously mentioned the sharp difference without any way to connect from the outside those three tiers of the mountain....
>
> And then SunDeath, it basically has that main door, so to speak, on the front of the mountain, and it goes inside. With all those roads that I drew inside, is basically inside the mountain.

**Gandew, between the levels** (asked whether it is a stair or an elevator)
> If the world lore does not say have a center nuclei of the mountain be elevators with stairs scattered ( like a shopping mall)

**Hifuna's One Way Camp**
> Also, there's no road. And the encampment there, called one-way camp, also has palisade and stuff around it.

**Sweetlake**
> Also, there's a middle town between By Blood and By Sun that you drew and put everything there. Actually, split that up to move things to either be on By Blood or By Sun.

**Applied**
- `Land.md`: Aldemeri's ruins and irrigation system; the fortifications around the Moody Castle and the village's road to the east; One Way Camp's palisade.
- `City.md`: Blood's mountains and woods; Sundeath inside its mountain, with the main door on the front. The world map's picture shows how that fits `City.md` › Pathway: two massive holes in the front of the mountain, behind a wall with one door. End Lake already said it is man-made and holds Forway's sewage, so nothing changed there.
- `Kingdoms.md`: Gandew's three tiers, that nothing connects them from the outside, the Grand Hall in the last bit of the mountain, and the elevators in the center with stairs scattered around (no World Lore doc or novel said how people go between the levels, so his answer stands).
- `content/world-map.json`: Sweetlake's five places leave the middle of the shore. Black Mead Inn moves from (372, 1408) to (303, 1338) and Sweetlake Embassy from (382, 1418) to (347, 1343), both in Bysun. Black Gold Trading moves from (392, 1426) to (470, 1476), Sticky Floor Hostel from (396, 1440) to (474, 1497) and Hive View Hotel from (376, 1436) to (452, 1512), all in Byblood. No source says which village each one is in, so the split and the spots are the AI's, his to move.

## M35. What is inside: Sanbi Castle, the Moody Castle, the embassies and Sundeath

On 2026-12-25, while planning views of the insides of places for the games, Deovandski answered four questions about what the World Lore did not say, and explained Sanbi Castle. Over the same day he answered the ones still open. His words are here, word for word (he dictates). The fifth and sixth answers are from 2026-12-26.

**1. What are floors 2 and 7 of an embassy, and which floors are open to the public?** (`Embassies & Guilds.md` › Location has a "?" for both.)
> I thought I had lore that explained each floors, so if none is found, then I'll have to figure that out....

Later the same day:
> Floor is 2 is bank and badges. Floor 3 is Administration and Library/documentation/Contract room. Floor 7 is general's room. Floor 1 can be entered by anyone, floors above require badge, and purpose with certain floors being staff only.

Asked which embassy floors are public:
> Only 1

Asked where someone gets their first badge, since badges are on floor 2 and floor 2 needs a badge:
> Really good question.. If there is no law that says how that happens, then what's gonna happen is that if you are a person that have no badge, you go to the front of any four-way embassy, and you talk to a guard about paying for a badge. And you show the money to pay for it, and the guard is going to take you to get the badge created, blood withdrawal, etc., so that they can perform their operation. If there's no law written yet, then I'm going to tell you what actually happens. The reason blood is withdrawn is because it is mixed with nari stoned grounded And that's what's also used in the badge. And four-way. Embassy keeps two copies at least of any given badge that is created so that if anybody brings a contract to confirm if it's signed or not, they can put the badge to confirm that it's actually the person. that created the badge with them...
>
> One of the copies is sent to the Black Castle in Forway where there's going to be a massive storage of all badges... A repository of them, so to speak.

**2. Is Forway's embassy the palace's lower floors, as the lore says, or a building of its own?**
> It is the palace lowest floors. Correct.... There's no separate embassy.

**3. Which kinds of rooms may the Moody Castle (Bahyum Castle) have?**
> This castle The idea is that it came from playing and watching stuff about Castlevania, But also the dungeons of Skyrim... so the idea here is that there's going to be several kinds of rooms that shift over time, with some of it being dedicated for scientific investigation, some of it tied to storage, some of it tied to cattle.. in blood harvesting type of stuff Since this castle was created by an ancient species... There's going to be entertainment rooms, dining rooms, indoor ballet, and a lot more... The idea here is that it's a very complex castle with all kinds of stuff inside, including armor, weapons, etc.... Also, a lot of enemies inside too, With it getting worse the more moody the castle is.

Later the same day, asked when the castle changes its rooms:
> Every day

Asked whether "indoor ballet" was a ballroom:
> Correct..
>
> Also, I'm using voice dictation, So good catch. Part of the idea of having non-combat rooms, so to speak, is to give the castle a lived-in appeal... For your understanding of how it works in my brain, the castle itself that appears on the map and what people can see from the outside is basically the tip of the iceberg with the actual castle and all its mechanics and shit actually is deep inside the earth. Which happens to be part of the entire mechanics behind of this area of the Vraki world being so far lifted from the ground. Part of the idea of this whole thing, in terms of how the ancient species manipulated the terrain and had such advanced science, is that for the people today, it almost seems magical.

Asked "Is Bahyum Castle's deep underground part older than the castle on top?", because `World Timeline.md` has the Buhraies raise the plains before ~5,215 B.G. and build the castle only from ~1,500 B.G. He picked an answer from three (2026-12-25; the words are the AI's, the choice is his):
> Yes, it's older

It came with this line: "The lore says the Buhraies built the deep part when they raised the plains, before 5,215 B.G., and the castle on top from 1,500 B.G." The other two were that both were built together, and leaving it a mystery.

**4. Is Sinoi a non-citizen in Sundeath, and so kept to the Pathway?**
> Yes... We will build the pipeline to allow travel everywhere, but only certain people can go certain places..... For Sinoi the Fisherman, he will be unable to go outside the main roadway That goes inside the castle.

**5. Should the front door of Forway's palace be open to everyone, and should Sundeath's third tunnel, toward Flatland, be removed?** (Asked on 2026-12-26, about the views: the palace's door asked for a badge, and the view of Sundeath had a tunnel more than the lore's two holes.)
> For those two questions,... the Forway palace first floor is open for everybody, Like the embassies.... The caveat is that since there is the badge line in the outskirts of the city, there is no badge check in the doors to the Forway Palace. Embassies do the badge check at the door...
>
> So just like how a person that doesn't have a badge but wants to get one would present themselves to a guard at the door, to get the process done.... somebody would present themselves at the badge check line in the outskirts. And when that happens, they would be guided by the guards to get processed.
>
> For the second question,, yes,. There's only 2 main tunnels.

**6. The height of Forway's palace, and the stairs of the palace and the embassies** (2026-12-26, after seeing the views of their insides):
> One thing that I'm noticing is that the forwarding palace needs to be taller. like Triple the height of sanbi embassy.
>
> In regards to the stairs, and how you lay them out, let's have it so that all the stair systems is right in the middle of the embassy and the tower, and they follow a square shape. that keeps going up and up, up, all the way to the top.... On both the embassy and the palace.... That is unless I said something else already on the novels...
>
> So it's like a spiral shape. But with hard corners.... Because it's part of the forway aesthetics to have hard corners.

"The forwarding palace" is Forway Palace (he dictates). The novels say nothing else: an embassy's stairs come up once (Vol 3, Chapter IV, subchapter 1), with no shape, and nothing gives the palace's height or its stairs. The spiral stairs of Vol 1 are Sanbi Castle's.

**7. Which floors are staff only?** On 2026-12-26 the AI listed what was still its proposal in Vraki Atlas: in every embassy, floors 4 (Administration), 6 (Winga rest) and 7 (the general's room) are staff only, and in Forway Palace the floors from the eighth up are only for Sapphire adventurers and officials.
> everything proposed as is good.

On 2026-12-31 the 3D walk asked again which floors a visitor may enter ([issue 114](https://github.com/Deovandski/Vraki-wanderer/issues/114)):
> I'm fairly certain this has been answered in detail. If it not on the atlas ask the #HusbandOutWorld project to check past chats and to officialize what I had told.

The palace's underground wasn't in that list, so who may go there is still open.

**Sanbi Castle**
> For Sanbi Castle, you can actually see some pictures of it on the volumes 1 through 3 illustrations... To give you a better idea, from the top-down view, I'm going to explain it.
>
> There are 6 doors. Three on each long side of the castle. The shorter side has windows as well, with one side having a chimney... The east side. has a chimney.
>
> The castle is basically divided into 3 sections. On the first floor, the east section is the kitchen. The west section is storage. And also the drinking parlor . And bathrooms.
>
> The middle section is stairs. That goes in a spiral-like manner.
>
> The second floor the east side is subdivided into 2 and that's where the monarchy and the king-maid offices are.. The west side of the second floor is the dining room.

Asked whether the west side has windows too, since the sketch has none there:
> Yes. both sides have windows.

Later the same day, asked where the castle's drinking parlor is:
> West, by the storage

> There are pictures and description. Of the castle's drinking parlor on volume 2, chapter 1, I believe... So you can use that to help with figuring out details.

**Applied**
- `Embassies & Guilds.md` › Location: floors 2, 3 and 7, and who may enter which floor. Floor 4 stays Administration.
- `Embassies & Guilds.md` › Badge: how someone gets a first badge, why blood is taken, the copies, and the repository. `Laws and Treaties.md` has no law on it (it only says that a badge is crafted at an embassy). The doc already said that Wingas fly blood samples mixed with ground nari stone to a central soul repository in Forway; that line stays as it was. The Black Castle is a nickname of Forway Palace (Lore Consistency, #291).
- `Kingdoms.md` › Sanbi's Castle: the doors, windows and chimney, and what is in each section of both floors. The drinking parlor's details are from Vol 2, Chapter I, subchapters 2 to 4.
- `Land.md` › Moody Castle: the kinds of rooms, that they change every day, what is inside, and the enemies. "An ancient species" is the Buhraies, from `World Timeline.md` › Bahyum Castle Period. The rooms include a ballroom. Most of the castle being deep inside the earth is Behind The Scenes only; the public Bahyum text does not say it. The deep part being older than the castle on top is there too, and in `World Timeline.md` › Landscaping Period and Bahyum Castle Period. Where the idea came from, and that the rooms with no combat are there for a lived-in appeal, stays here only.
- `City.md` › Forway Palace: its lowest floors are the embassy, and there is no separate one.
- `City.md` › Forway: the badge check is at the badge line, and what somebody without a badge does there. `City.md` › Forway Palace: the first floor is open to everybody and the doors have no badge check, in place of "Entrance to the palace requires a badge". `Embassies & Guilds.md` › Badge: the embassies check at the door, Forway at its badge line.
- The blog's line "A badge is required to access the Black Castle and the innermost maze of Forway's cityscape" stays as it was: the palace is inside the badge line, so it still takes a badge, or a guard's company, to get to it.
- `Embassies & Guilds.md` › Location: floors 4, 6 and 7 are staff only. `City.md` › Forway Palace already had the upper floors restricted to Sapphire adventurers and officials.
- `City.md` › Pathway: only two main tunnels.
- `City.md` › Forway (hard corners) and Forway Palace (its height and stairs), and `Embassies & Guilds.md` › Location (the stairs). The blog has every embassy seven stories tall. He gave no number of floors for the palace, so none is written.
- Sundeath and Sinoi: nothing changed. `City.md` › Pathway already keeps non-citizens to the two holes that go through the mountain ("the castle" in answer 4 was read as the mountain).

**His description next to the sketches and the novels.** The floor plan sketched in `Kingdoms.md` (image45), Vols 1 to 3 and their pictures agree with him on the doors, the balconies over them, the chimney, the stairs in the middle, storage and the bathrooms on the west side, the kitchen, the dining room, and the two offices.

**The drinking parlor: settled, the southeast corner of the first floor.** His first answer above was the west side, by the storage. Two older sources say otherwise: Vol 2, Chapter I, subchapter 2 opens with "a familiar mix of a parlor and game room located on the southeast corner", and the sketch has its "Parlor" arrow on the right, the chimney's side. Asked to choose between the two, he answered on 2026-12-25, in the Sinoi the Fisherman project:
> Yes on the castle drinking parlor being in the southeast corner of the first floor

`Kingdoms.md` says so now.

**Eiri's office: settled, the northeast half of the second floor.** The sketch of both floors marks Neferteri in the southeast half, which leaves the northeast half to the king-maid. The sketch of Eiri's office alone (image46) has its windows on the left and the bottom, so it only fits there turned upside down. Asked on GitHub (issue #657), he picked "The northeast half, and the sketch is seen from the other side" (2026-12-31):
> a

`Kingdoms.md` says so now.

---

## M36. The Half-Cruro guild's house in Tastyleaf

*City.md* names a "Sanbi/Tastyleaf Half-Cruro guild", but the map only had its house in Sanbi (M18).

**Asked:** Does the guild have a house or a landing in Tastyleaf, and where?

**Deovandski's answer** (2026-12-26, word for word)
> If there's docks written in the lore, then add it near the docks, towards Cruros

**Applied**
- The lore has the docks: *City.md › Tastyleaf › Tastyleaf Docking (#5)*.
- `content/world-map.json`: Half-Cruros in Tastyleaf at (3327, 243), west of the docks, on the water that the boat from Cruro comes in by. The spot is the AI's first pass, his to move with the X/Y picker.
- `City.md` › Tastyleaf › Guilds: a new entry. It has no number, since the map gives it none.

---

## M37. Where the world's roads meet a city's streets

On the world map every road ran to a city's marker, and the streets of a city were drawn apart from it. He asked (2026-12-26) to have them joined:
> Let's formalize a world road to city/kingdom internal roads. Also on Sanbi we need to tweak things to better map the actual roads.

The AI worked out a proposal for every city on one page: 52 gates and docks, Sanbi's streets traced again from his tracking map, and small roads to the villages that no road reached. Four things in it were his to say, and three of them came with the AI's pick:

1. Where are Sanbi West, Sanbi SouthWest and Sanbi SouthEast? (No pick: the AI said that no map shows them. That was wrong: see M38.)
2. Does a road lead from the landing by Saltwater, circle 291, up to Sanbi's south gate? (The AI's pick: yes, and it isn't counted as a day.)
3. Where does somebody from Forway board the boat to Triangle? (The AI's pick: at circle 123, by the south-east gate.)
4. Do the small roads take a traveller days? (The AI's pick: not until he rules how many.)

**Deovandski's answer** (2026-12-26, word for word)
> Definitely in the right direction! Approved

He approved the page as a whole, so 2 to 4 follow the AI's picks. Question 1 is answered in M38.

**Applied**
- A road ends at a gate of the city and a boat at a dock, not at its marker. Roads that arrive together share a gate. A village has none: it is one dot. Wingas don't use them.
- Circles, days and fares are the same as before.
- The gates are drawn in Vraki Atlas (`gates` in its layouts) and come here with the city views. The Interactive World Map shows them in "City gates", and the travel planner's lane goes through them.
- `content/world-map.json`, `small_roads`: 91 ways to the places that no road reached, in "Small roads to villages". The three to Sanbi East, Dead Fish and Green Sea are in the World Lore. The other 88 are the AI's first pass, worked out over the painted ground, his to change.
- Nothing in the World Lore docs changed.

---

## M38. The districts of the Sanbi Kingdom

M37 asked where Sanbi West, Sanbi SouthWest and Sanbi SouthEast are, as if they were villages. Two older pictures have these names at the edges of the city, with Sanbi East: the Sanbi City Map, and the Roads sketch in *Kingdoms.md*.

**Deovandski's answer** (2026-12-26, word for word)
> For this question "Sanbi West, Sanbi SouthWest and Sanbi SouthEast?" I think you are referring to the minimal view detailed map?
>
> If there are no world lore on this, then these are districts of Sanbi Kingdom. Implement that into the map. Sanbi Central would be a new district alongside Sanbi East (which also has a village named Sanbi East)
>
> Propose district layers on other kingdoms as well and forway. There might be some hitting at names on the book series, and world lore.

The minimal view is the Sanbi City Map, as Vraki Atlas used to show it.

**Applied**
- `Kingdoms.md` › Sanbi: the five districts.
- The borders follow Sanbi's streets. They are the AI's drawing in Vraki Atlas (`districts` in its layout of Sanbi), his to move there, and come here with the city views. The Interactive World Map shows them in "Districts".
- The village Sanbi East stays as it is, east of the city.
- Gandew's three levels, and Waterfall's upper and lower city, were already in the World Lore, so they are in the same layer.
- Districts for Forway, Tolerideme and Freeish were proposed in Vraki Atlas. He approved them: see M39.

**Asked:** The public Sanbi page calls Sanbi West a "surrounding village", but it's a district now. Was it a village that the city grew into, or should that line name another village?

**Deovandski's answer** (2027-01-01, word for word)
> was a village that became a district of sanbi.

**Applied**
- `Kingdoms.md` › Sanbi › Districts: Sanbi West was a village that became a district.
- The public Sanbi Kingdom page stays as it is. Its line fits the answer: it is about an earlier time, when the kingdom grew and roads were built "to the surrounding villages like Sanbi West and Sanbi East".

---

## M39. The districts of Forway, Tolerideme and Freeish

In M38 Deovandski asked for districts on the other kingdoms and Forway. The AI proposed these, from hints in the books and the World Lore, and showed them on a picture:

| Place | Districts | What they come from |
|---|---|---|
| Forway | Central, North, NorthEast, SouthEast, South, SouthWest and West | Central is everything inside the badge line. Vol 3 has "Southwest Forway", and *Characters.md* the "southern district". The others are the AI's names. |
| Tolerideme | North, Alcohol District, Harbor, Central and South | *Laws and Treaties.md* has "North Tolerideme", *Kingdoms.md* the Alcohol District and the harbor area. The others are the AI's names. |
| Freeish | West, Central, East and Governor State | Governor State is in *Kingdoms.md*. The other three are the three groups of villages in his own drawing of Freeish, with the AI's names. |

Gandew keeps its three levels.

**Asked:** Do you approve the districts I proposed for Forway, Tolerideme and Freeish?

**Deovandski's answer** (2026-12-26, word for word; he answered this and a question about The Lenders of Vraki together)
> Yes for those questions as well

**Applied**
- `Kingdoms.md` › Freeish and Tolerideme, and `City.md` › Forway: their districts.
- The borders are in Vraki Atlas (`districts` in its layouts), his to move there, and come here with the city views. The Interactive World Map shows them in "Districts".

---

## M40. Sanbi's sizes in meters

On 2026-12-30 and 2026-12-31 Deovandski gave Vraki Atlas the sizes of Sanbi, for the 3D walk through the world. Only the Atlas had them. The words below are as the Atlas keeps them.

| What | Size | How it was settled |
|---|---|---|
| The castle's house, from its west end to its east end | 40 meters | He gave it on 2026-12-30. |
| One floor of the castle | 4 meters | The AI's estimate from the pictures of Vols 1 and 2. His answer: "Makes sense" (2026-12-30) |
| One of the three towers, from outside to outside | 10 meters | 8 meters at first, from the same estimate and answer. He had it made 10 on 2026-12-31, so that there is room around the stairs. |
| Floors of a house | Three near the castle, one or two farther from the center | He gave it on 2026-12-30. |
| The width of a house, and one of its floors | 5 to 10 meters, and 3 meters | The AI's estimate, from his 2020 sketch of a one-room home. His answer: "Yes" (2026-12-30) |
| From one street lamp to the next | 15 meters | "Yes, 15 metres" (2026-12-30). The brick posts with a Fost lamp, equally spaced in the middle of the streets, are Vol 2's (Chapter II, subchapter 2). |

**Asked** (2026-12-31, GitHub issue #657): Should what he told the Atlas about Sanbi also be in the World Lore: all of it, only what a reader would notice, or none of it?

**Deovandski's answer** (2026-12-31, word for word)
> a. Keep it synched.

**Applied**
- `Kingdoms.md` › Sanbi › Roads, Sanbi's Castle and Sanbi's Castle Towers: the sizes above.
- To keep it in sync, `tools/lore_numbers.py` compares these lines with Vraki Atlas's own numbers once a day and warns when they differ.
- How high a floor of a tower is, how deep a house is and how wide the roads are is still the AI's estimate in Vraki Atlas, so it isn't here.
