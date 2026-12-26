# Factions and Danger Types: World Lore Q&A

On 2026-12-19 Deovandski asked for a new layer on the Interactive World Map, bandit zones, proposed from the World Lore for him to review and tweak (GitHub issue #426). Reviewing it, he turned it into two layers, Factions and Danger types, and drew and ruled every area and level himself. The AI (Claude) kept the proposal on a private page and posted each round of his answers, word for word, as a comment on #426, with what was changed. This file writes down the rulings that changed the World Lore or the map's data, his answers word for word, and where they went.

He answered in the chat with the AI. Many answers came with a screenshot of the proposal page with an area circled in black; the comments on #426 say what each circled area was.

There are four kinds of entry:

- **F (factions):** where each faction works, and what changed about the factions themselves.
- **D (danger):** the danger levels for travellers: bandits, beasts and nature.
- **R (roads):** a new road on the map.
- **H (Hash):** the Hash danger type, which replaced beasts (GitHub issue #435).

Every World Lore line added from this file ends with "(See World Lore Q&A › Factions and Danger Types, F#.)" (or D#, R#, H#) so it can be traced back here. The website leaves these pointers out.

The layers' data is in `content/world-map.json` (`factions` and `danger`); the World Map page draws them.

## Contents

| # | Topic | Status |
|---|---|---|
| F1 | Two layers: Factions and Danger types | Applied |
| F2 | Moody Castle is Bahyum Castle | Applied |
| F3 | Red Winga is on the Factions layer | Applied |
| F4 | Totame was the Fallen Tree's HQ | Applied |
| F5 | The Bagarisa Brothers take the south | Applied |
| F6 | Black Magina's band of woods | Applied |
| F7 | Red Winga, city by city | Applied |
| F8 | Smaller bandits folded into the factions | Applied |
| F9 | Broken Tip | Applied |
| F10 | The Blue Wozens, Beer Balls, Black Sapphires and PPs areas, and the colours | Applied |
| F11 | No more faction sizes | Applied |
| F12 | Pussy Power is now the PPs | Applied |
| F13 | Who the Lishin Ruins bandits are | Applied |
| F14 | PPs everywhere; Pussy Power only in the back lore | Applied |
| F15 | Fallen Tree grew to a formidable scale | Applied |
| D1 | How the levels are set | Applied |
| D2 | Flatland's nature is 1 | Applied |
| D3 | Triangle's bandits are 1 | Applied |
| D4 | Beasts are 1 around Forway | Applied |
| D5 | Fuhrair's beasts | Applied |
| D6 | Cruros keep the beasts down | Applied |
| D7 | Every other level, as drawn | Applied |
| D8 | Which levels change with the years | Applied |
| R1 | Triangle to Endlessfog by Sandwich | Applied |
| H1 | Hash replaces Beasts | Applied |
| H2 | Land takes its nearest water's band; Tolerideme's cliffs | Applied |
| H3 | The beasts rulings carry over; Fuhrair is band 2 | Applied |
| H4 | The barriers, as drawn | Applied |

---

## F1. Two layers: Factions and Danger types

The first proposal drew "bandit zones" from every bandit the World Lore names.

**Asked:** Are the Lishin Ruins bandits the Blue Wozens, or another group? Is Moody Castle at Bahyum's point on the map? Should the towns run by bandits (Triangle City, Flatland) be on this layer, or on a layer of their own?

**Deovandski's answer** (2026-12-19, word for word)
> 1) Yep, but also smaller factions too, including Black Magina and Bagarisa Brothers. Hidden Sorenos also act out of Forway
> 2) Moody Castle is an alt name for Bahyum Castle.
> 3) This layer, tied to "Black Market activities." Flatland and Triangle are actual cities, but then there is the underbelly side of it.
>
> Also instead of kinda of zones, let's zone out the bandit factions instead. Let's call this layer "Factions" and track just that.
>
> Then we can have another layers for "Danger Types" and that's where we have 3 levels of danger for bandits, 3 levels for beasts, 3 levels for nature. Each city/kingdom will have a round layer around it, and then layers painted alongside the roads. It's a mixture of the economical and fishing zones so to speak.
>
> You can guess the "beast" danger levels as it tracks to Hifuna how the fishing bands do. Nature it's basically a 1 everywhere except Newland (lvl 3), Hifuna (lvl 3), Lukewarm lake (lvl 2), whiteland (lvl 2), sweetlake (lvl 2), gandew desert (lvl 3)

**Applied**
- The map has two new layers, Factions and Danger types, both off at first.
- `Factions.md` › Triangle Lovers › Area of operation: Triangle City's underbelly, on the Factions layer.

---

## F2. Moody Castle is Bahyum Castle

**Deovandski's answer** (2026-12-19, word for word, in F1)
> 2) Moody Castle is an alt name for Bahyum Castle.

His later answer, folding its bandits under the Wood People, is in F8.

**Applied**
- `Land.md` › Bahyum › Moody Castle: it is another name for Bahyum Castle, and its bandits are folded under the Wood People.

---

## F3. Red Winga is on the Factions layer

**Asked:** Should Red Winga, a faction that isn't robbers, be on this layer?

**Deovandski's answer** (2026-12-19, word for word)
> 2) Yes because they are actually an information broker, extracting information from people, and doing shady shit on the background. Not formally a problem, but on everyone's lips as Red Winga has blackmail on a lot of people.

**Applied**
- Red Winga is on the Factions layer; where it works is F7.

---

## F4. Totame was the Fallen Tree's HQ

`Factions.md` says the Fallen Tree's HQ was taken over by Forway, without saying where.

**Asked:** Where was the Fallen Tree HQ that Forway took over?

**Deovandski's answer** (2026-12-19, word for word)
> 1) Totame. Make it official. They are still a presence in Tolerideme region, and Tastyleaf.

**Asked:** "Tolerideme region" is drawn as the Tolerideme economic region, which also takes in Waterfall, Wingarest and Bahyum. Is that right?

**Deovandski's answer** (2026-12-19, word for word)
> 2) Keep it.

**Applied**
- `Villages.md` › Totame: it was the Fallen Tree's HQ until Forway took it over.
- `Factions.md` › Fallen Tree › Area of operation: their old HQ, and where they still are.
- On the map, Totame is hatched as old ground.

---

## F5. The Bagarisa Brothers take the south

**Asked:** Should the Bagarisa Brothers' zone stay at the lands around Forway, or be wider?

**Deovandski's answer** (2026-12-19, word for word)
> 2) Have them spread out Take over the entire south of the map (sundeath included) and into Forway.

**Applied**
- `Factions.md` › Bagarisa Brothers › Area of operation: the whole south of the map, Sundeath included, and into Forway.

---

## F6. Black Magina's band of woods

**Deovandski's ruling** (2026-12-19, word for word)
> Have Black Magina connect freeish to Forway in a band covering the woods and hug the mountains to the west of Forway and to the shares by the river. Have it reach out half-way towards Sanbi as well.

**Applied**
- `Factions.md` › Black Magina › Area of operation: the band of woods from Freeish to Forway.

---

## F7. Red Winga, city by city

**Deovandski's ruling** (2026-12-19, word for word)
> Red Winga will have a presence in the cities and kingdoms. No Gandew presence, heavy on Flatland, some in Sanbi, little in EndlessFog, barely any in Tastyleaf. Medium on Freeish.

**Asked:** Red Winga in the cities he didn't name is drawn at "Some". Is that right?

**Deovandski's answer** (2026-12-19, word for word)
> 1) Red Winga. Remove fuhrair, cruro, ganyrami. Increase in Deltacross.

**Asked:** "Heavy in Forway" was the AI's reading of their entry (their houses are centred on Forway). Is it right?

**Deovandski's answer** (2026-12-19, word for word)
> Red Winga is heavy in Forway.

**Applied**
- `Factions.md` › Red Winga › Area of operation: heavy in Forway and Flatland, medium in Freeish and Deltacross, some in Sanbi and the other cities, little in Endlessfog, barely any in Tastyleaf, none in Gandew, Fuhrair, Cruro or Ganyrami.

---

## F8. Smaller bandits folded into the factions

The World Lore names bandits in Flatland, Aldemeri, Ganyrami and Bahyum Castle without a faction, and the West March campaign has Beer Balls copycats on the Deltacross trails.

**Deovandski's rulings** (2026-12-19, word for word)
> Also just have Beer Balls copycats as Beer Balls (and alike)

> Wood people faction, have the band reach out closer to forway.
>
> Fold Bahyum Castle bandits under Woof People faction.
>
> Fold Flatland bandit guilds under Hidden Soreno. Have them be on Forway as well.
> Fold Aldemeri bandits under Beer Balls.

> Fold Ganyrami bandits under Beer balls.

**Applied**
- `Factions.md` › Hidden Soreno, Wood People and Beer Balls › Area of operation.
- On the map, the Beer Balls and every group using their name are drawn as "Beer Balls (and alike)".

---

## F9. Broken Tip

**Deovandski's ruling** (2026-12-19, word for word)
> Broken tip: Expand to include Flatland, Sundeath, and into the roads of Forway. Also include in their lore they are not even that special or big, but adventurers still gloat about it to this day that it became public knowledge

**Applied**
- `Villages.md` › Broken Tip: the new line.
- On the map, Broken Tip's old ground is hatched, as history.

---

## F10. The Blue Wozens, Beer Balls, Black Sapphires and PPs areas, and the colours

**Deovandski's rulings** (2026-12-19, word for word)
> Beer balls. Add some presence in Tastyleaf too. Nothing in Cruro. South from aldmeri have it reach the paths towards trinagle city, specially covering the upper part of the island but not reaching into trinagle city itself. Also have it reach towards endless fog. They are a nuisance on the sea routes as well.
>
> Blue Wozens: Widen the area in Forway, Sanbi to cover the wildeness more. Have it run alongside deltacros city and the follow the river up. and the shore towards sanbi. North of sanbi have it follow the cliff and the river by waterfall. Also make usre to use the color blue for them when painting the regions as it makes sense to reserve red for red winga. Wood People faction get purple. Black magina gets black
>
> Black Sapphires: Samll presence in Old fuhrair, fuhrair, flatland, small presence in Forway.
>
> Pussy Power: Copy over Black Magina + Blue Wozens + Hidden Soreno + triangle lovers + Wood People, but also have it reach from Forway to Flatland.

> Also for beer balls, have their presence reach more south to complete a band between the current lowest points and endlessfog.

**Asked:** Is it right to draw Pussy Power faint?

**Deovandski's answer** (2026-12-19, word for word)
> 2) ok.

**Applied**
- `Factions.md` › Blue Wozens, Beer Balls, Black Sapphires and PPs › Area of operation.
- The colours: the Blue Wozens blue, Red Winga red, the Wood People purple, Black Magina black. The PPs are drawn faint, as one area over the others.

---

## F11. No more faction sizes

**Deovandski's ruling** (2026-12-19, word for word)
> Also, we will officially remove the "small, medium, large" faction sizes, and just list them alphabetically. The interactive map portrays the info much better + their lore than trying to categorize them

**Applied**
- `Factions.md`: the Large, Medium and Small Factions headings are gone, and the factions are A to Z.

---

## F12. Pussy Power is now the PPs

**Deovandski's ruling** (2026-12-19, word for word, with the new insignia attached)
> Also make it official for them that they are called "PPs" so that I can use it on Sinoi the Game without the name. Attached is the alt PPs log. mark it as the official one, and the existing one is their old logo when they were at their peak size and before the infighting got really big. Pussy Power belongs to the old name. Call it a "rebranding" they went through as a mix of politics, drama.

**Applied**
- `Factions.md`: the entry is "PPs (formerly Pussy Power)", with the new insignia as the official one and the old one kept under it, and the lines on the rebranding.
- The new insignia is `Illustrations/Insignias/Insignia 10 PPs.png`, next to the old one.
- *Sinoi the Fisherman* can use "PPs" and the new insignia without the old name.

---

## D1. How the levels are set

Every city has a round area, sized by its population, and every road circle has its own levels, so a road is painted circle by circle. Each type has three levels: 1 Low, 2 Watch out, 3 High.

**Deovandski's rulings**: F1 (the three types, beasts following the Hash bands, and the nature list), and:
> 4) Yes!

(to "Should the size of a city's area follow its population?") and
> 3) Increase it to watch out if it at low.

(to "The bandit danger levels stay as they were under the wider Bagarisa Brothers and Black Magina areas, since vigilantes and drug farms don't rob travellers. Is that right?").

**Applied**
- Bandits are 1 by default and follow the factions' ground: 2 where the Bagarisa Brothers or Black Magina would leave it at 1, 2 on Beer Balls ground, 3 across the Blue Wozens' wilds, then his rulings (D7).
- Beasts follow the Hash band of the nearest water: bands 1 and 2 are 3, band 3 is 2, bands 4 and 5 are 1; then his rulings (D4 to D7).
- Nature follows his list, then his rulings (D2, D7).

---

## D2. Flatland's nature is 1

Flatland, Old Fuhrair and Fuhrair fall inside the Gandew desert's outline.

**Deovandski's answer** (2026-12-19, word for word)
> 1) Flatland gets a 1 because it is an oasis at the basis of a mountain. You are right on the other two.

---

## D3. Triangle's bandits are 1

**Deovandski's answers** (2026-12-19, word for word)
> 3) Have flatland at 2 and Triangle at 1.

> 1) Yep. the cult like atmosphere keep things in check.

(the second to "Triangle sits inside the Bagarisa Brothers' south but stays at bandit 1. Is that still right?")

---

## D4. Beasts are 1 around Forway

**Deovandski's ruling** (2026-12-19, word for word)
> For beasts there is a band south of Old Fuhrair that is currentlt set to watch out but needs to be 1. Forway is 1. The road between flatland and forway needs to be 1 as well.

**Asked** (in short): why, and does the same go for the Forway to Deltacross road and the Forway to Bahyum road below the cliff?

**Deovandski's answer** (2026-12-19, word for word)
> Yes because of closeness to Forway, so basically at the epicenter of Forway guards and adventurers, so beasts are not really a problem, specially right after the cliff end goign to forway as things are kept in check with close attention from Forway.

---

## D5. Fuhrair's beasts

**Deovandski's ruling** (2026-12-19, word for word)
> Also set Fuhrair beasts to 2 and the road from it to Flatland to 2 as well. Leftover experiments, lack of people make it a strang land where hash develops more. But those beasts don't really seem to leave the cold region, almost as if they are protective of something... Make that part of the official lore.

**Asked:** `Land.md` › Fuhrair says "the frigid cold of Fuhrair but no danger from beasts", which no longer fits. The AI proposed: "the frigid cold of Fuhrair, where the beasts keep to the cold as if guarding something, or nice weather but Hifuna beasts all around", followed by the new lines.

**Deovandski's answer** (2026-12-19, word for word)
> all good

**Applied**
- `Land.md` › Fuhrair: the reworded line and the new one.

---

## D6. Cruros keep the beasts down

**Asked** (in short): Cruro is beasts 3 by its nearest water, while the road out of it is now 2. Should Cruro itself be 2?

**Deovandski's answer** (2026-12-19, word for word)
> Yes. Cruros are very territorial so they definitely make an impact on the amount of beasts in the area. Have aldemeri reduce to a 2 as well.

---

## D7. Every other level, as drawn

Every other ruling on a level was drawn on a screenshot of the proposal page. Each is on GitHub issue #426, word for word, with the circles and areas it changed, from 2026-12-19 17:01 to 19:01 (UTC). The levels in `content/world-map.json` are the result.

---

## D8. Which levels change with the years

Asking for the danger levels to go on Vraki Atlas's timeline, for every game to use.

**Deovandski** (2026-12-26, word for word)
> And some of that information is static and we should pin it to the timeline as well. Hash bands, nature is basically constant since A.G of 0. Bandit threat level does change over time.

Written into Land › Water Regions, under Hash bands. The levels in `content/world-map.json` and `content/zones.json` are those of 1039 A.G. The bandits of the other years are in Vraki Atlas (`danger/`), worked out from the factions' history. They are proposals until Deovandski rules on them, so they are not in the World Lore.

---

## R1. Triangle to Endlessfog by Sandwich

**Deovandski** (2026-12-19, word for word)
> Also there is a missing road to traingle from endless fog (only goes halfway)

The AI proposed the road south past Sandwich, along the existing lane, with one new circle (269) to close the gap to Triangle, and counted 16 circles.

**Deovandski's answer** (2026-12-19, word for word)
> I see what you're saying. Makes sense. Add 269 between 258 and 248

**Asked:** With 269 between 258 and 248, the road is 17 circles. Is 17 the count?

**Deovandski's answer** (2026-12-19, word for word)
> OK.

**Applied**
- `content/world-map.json`: circle 269 at {x:2382;y:1797}, and the road Triangle to Endlessfog by Sandwich: 258, 269, 248, 244, 241, 238, 229, 221, 212, 200, 194, 189, 172, 166, 173, 181, 190 (17 circles).
- The West March route table and *Sinoi the Fisherman* read roads by their two ends, so they keep the northern Triangle to Endlessfog road (15) until they add this one.

---

## H1. Hash replaces Beasts

**Deovandski** (2026-12-19, word for word, GitHub issue #435)
> Hash bands is not appearing on the map, unless you select water regions first. Actually, hash bands should be removed from region and also remove "Danger Types > Beasts" and instead we create a new "Danger Types > Hash" that display the bands on both water and land zones. Make an artifact proposing this change first

The AI proposed it on a private page: Danger types becomes Bandits, Hash and Nature; Hash shows the water's five bands (1 Most to 5 Rarest) on the water and on the land; the Hash bands option leaves Regions; the levels of beasts go.

**Applied**
- `content/world-map.json`: the Danger types layer is Bandits, Hash and Nature; the beasts levels are gone from every place and road circle; the Hash bands option is gone from Regions.

---

## H2. Land takes its nearest water's band; Tolerideme's cliffs

**Asked:** Does land take the band of the water nearest to it, measured over land?

**Deovandski's answer** (2026-12-19, word for word)
> 1) Correct. Only difference here is Tolerideme where its massive cliff right near Hifuna act as a massive wall of so there is no gradual band of Hash but rather a more distinct separation. See attached for the drawing of the cliffs marked in black. Append an internal layer for you to know about it.

**Applied**
- `content/world-map.json` › `danger` › `hash` › `barriers`: Tolerideme's cliffs, traced from his drawing. Hash doesn't cross them, so the Tolerideme plateau takes the Tolerideme Sea's band 3, with a sharp edge against Hifuna. The barriers are an internal layer: never drawn on the website.

---

## H3. The beasts rulings carry over; Fuhrair is band 2

**Asked:** Do the beasts rulings (D4 to D6) carry over into Hash?

**Deovandski's answer** (2026-12-19, word for word)
> 2) Carry over. Fuhrair will be at 2 as it is not directly influenced by Hifuna, but rather it has its own Hash issues. I also attached a "mountain" drawing following the base of the mountains as they act as natural barriers.

**Applied**
- `content/world-map.json` › `danger` › `hash`: the beasts levels he ruled become Hash bands where they differ from the band worked out, Low as band 4 (Rare) and Watch out as band 3 (Sometimes): Forway and its roads, Cruro, Aldemeri, Tastyleaf and 36 road circles.
- A zone (`zones`): Fuhrair and its pass to Flatland are band 2.
- The base of the mountains, from his drawing, is a barrier too.

---

## H4. The barriers, as drawn

He then retraced the barriers over several rounds, each on a screenshot of the proposal page (from 2026-12-19, word for word):

> Mostly correct .SouthEast of Tolerideme the placement is wrong. I added more contours south west of the map.

> Few more tweaks on the tolerideme cliff lines (I drew in yellow)

> Few more tweaks on the face of the cliff. I drew in yellow, but if you look at the raw image you can see the base of the cliff and the differences between green and brows

> Few more tweaking on the west side of the cliff

> I also traced the desert, and semi-arid regions for your awareness

> Mountain by forway I retraced the base of the mountain in yellow

> I also retraced the mountains to the south of the map by freeish

> Now can you go ahead and update the bands to also follow the new internal layers we did?

> Near waterfall we need to correct the band (highlited in green)

> good. Another one for you near Fuhrair

> Also near hifuna there are two bands not fully touching each other

**Deovandski's answer** (2026-12-19, word for word)
> all good. can I merge?

**Applied**
- `content/world-map.json` › `danger` › `hash`: the barriers (Tolerideme's cliffs; the mountains from Fuhrair down by Forway; the mountains between Blood and Freeish, and the hill by Blood; the south-west edge) and the terrain edges (the Gandew desert's and the semi-arid land's), as he traced them. The desert and semi-arid edges stop the bands too.
- A water region shapes only its own side of a closed barrier, the side where most of it lies, so Fost Run, which starts at the falls inside the cliffs, gives its band below them (the fix near Waterfall).
- The website's build works out every band from these and the water regions, and the published `/data/world-map.json` carries each city's and road circle's band for *Sinoi the Fisherman* and the Vraki West March campaign.

---

## F13. Who the Lishin Ruins bandits are

GitHub issue #456. F1's answer ("Yep, but also smaller factions too, including Black Magina and Bagarisa Brothers") had reached `Factions.md` but not Land.md › Lishin › Lishin Ruins.

**Asked** (2026-12-21): "Lishin Ruins (#456): should the line say the bandits are “mostly the Blue Wozens, with smaller factions too, Black Magina and the Bagarisa Brothers among them”?"

**Deovandski's answer** (2026-12-21, word for word)
> yes, but do look up the recent map changes. I think PPs also appears there.

**On the map:** the Lishin Ruins' point (1750, 839, inside Forway) lies inside the PPs' area, which F10 copies from Black Magina, the Blue Wozens, Hidden Soreno, the Triangle Lovers and the Wood People. The Blue Wozens', Black Magina's and the Bagarisa Brothers' areas cover it too (and, since it is in Forway, Hidden Soreno's, Red Winga's and the others that reach into Forway).

**Applied**
- `Land.md` › Lishin › Lishin Ruins: the bandits there are mostly the Blue Wozens, with smaller factions too, Black Magina and the Bagarisa Brothers among them, and the PPs appear there too.
- `Factions.md` › Blue Wozens › Area of operation: the Lishin Ruins around Forway.

---

## F14. PPs everywhere; Pussy Power only in the back lore

GitHub issue #456. After F12, the faction's entry was "PPs (formerly Pussy Power)", but its public text still opened "Pussy Power:".

**Asked** (2026-12-21): "PPs (#456): should the public text open with “The PPs (formerly Pussy Power)”?"

**Deovandski's answer** (2026-12-21, word for word)
> Just have as PPs on world map, mentions etc. In the more info within the faction text then we present the "Pussy Power" back lore.

**Applied**
- `Factions.md`: the entry is "PPs"; its Website Description says "PPs" (the public page, through `content/fixes.json`, too). The Isekai History, the old insignia and the members' numbers keep the Pussy Power back lore.
- The map's Factions layer names them "PPs" (`content/world-map.json`).
- Mentions: `Characters.md` › Perderhora (the caravan the PPs attacked), on the public page too.
- The trivia's wrong answer reads "PPs", and the old insignia's alt text says it is the PPs' old insignia, from when they were called Pussy Power.
- Not changed: the novel drafts (Arc #3), where characters say "Pussy Power" in the story.

---

## F15. Fallen Tree grew to a formidable scale

GitHub issue #456. After F11 dropped the faction sizes, Fallen Tree's Website Description still said "That promise led them to grow their rank into a medium-sized faction."

**Asked** (2026-12-21): "Fallen Tree (#456): keep “grew into a medium-sized faction”, now that factions have no sizes?"

**Deovandski's answer** (2026-12-21, word for word)
> rename to "grew in size to a formidable scale"

**Applied**
- `Factions.md` › Fallen Tree › Website Description (the public page, through `content/fixes.json`, too): "That promise led them to grow in size to a formidable scale."
