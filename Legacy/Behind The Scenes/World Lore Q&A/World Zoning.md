# World Zoning: World Lore Q&A

On 2026-12-24 Deovandski asked for one zoning of the world map under everything that is drawn on it: "That way, we establish the zoning and all the structural for fauna, beasts, factions, hash, and everything else on top of the same universal zoning and also once we update that, that's going to be pushed to the sinoi the same And this new game that we'll be making..."

The AI (Claude) compared every layer of the map and proposed 53 zones on a page he reviewed. Until then each layer kept outlines of its own, 112 of them: about a tenth of the land lay in two regions at once, and the same place had different edges on different layers. The page ended with seven questions, numbered as he answered them. This file keeps each question and his answer word for word, and where it went.

Every World Lore line added from this file ends with "(See World Lore Q&A › World Zoning, Z#.)" so it can be traced back here. The website leaves these pointers out.

The zones are in `content/zones.json`. Every other map file names zones and keeps no borders of its own.

---

## Z1. The 53 zones are official

**Asked:** Do these 53 zones become the official zoning?

**Deovandski's answer** (2026-12-24, word for word)
> Yes.

**Applied**
- `content/zones.json`: every spot of the map lies in exactly one zone, and neighbours share the same border.
- **Merged**: Hifuna with the Hifuna Lakes (F12), the Cruro Swamps with their water (F4), Flatland's Oasis with the Flatland Lakes (F13). The three waters keep their names, numbers and Hash bands; they are now drawn on their zone.
- **Split**: the Freeish Forests (4), the Gandew desert (3), the plains (3), and in 2 each the Sanbi Forests, the Fuhrair Mountains, the Buhraies Plains, the Cruro Forests, the Triangle Forests, Midwater and Fogwater. The regions keep their names; the pieces are parts of them.
- **Where two regions covered the same ground**: the Nari Mountains win over the Freeish Forests and Woodland, the Fuhrair Mountains over the desert, and the swamps over the Cruro Forests.
- Each zone has its own Hash band, nature level and bandits level. These replace the painted nature areas and the way the Hash was worked out from the nearest water, the cliffs and the mountains (Factions and Danger Types, H2 to H4). A city or a road circle whose level differs from its zone's keeps its own, so his earlier rulings stand: only the four circles in Z4 and Z5 changed.
- Each zone names the encounter table its road circles roll in the Vraki West March campaign, whatever the road's own (M29 and M31 did so for the desert's edge and the water). 13 circles roll another table by it: the first ones out of Forway roll The Plains (99, 111 and 112), the ones that cross the Fuhrair Mountains roll theirs (59, 64, 69, 155 and 266), 169, 176, 184 and 231 roll Freeish Forests, and 164 rolls Delta & Sanbi Forests.
- The factions' areas follow the zones: the ones a faction holds (it covered half or more), and, drawn fainter, the ones it only reaches into. Factions of the cities (Red Winga, Hidden Soreno, Black Sapphires, Triangle Lovers) are in the cities' round areas, one size for every layer.
- Two homes of creatures and plants keep an outline of their own, because no zones say them: the coast, and the desert's fringe.

---

## Z2. The names of the split pieces

**Asked:** What are the 24 split pieces called? "North" and "west" are placeholders.

**Deovandski's answer** (2026-12-24, word for word)
> Have the names also be editable on vraki-atlas for me to tweak as needed.

**Applied**
- The pieces keep their working names ("Freeish Forests, north") until he changes them in the map editor. A zone's `id` never changes with its name, so nothing breaks when he does.

---

## Z3. Endlessboil is its own highland

**Asked:** Is Endlessboil its own highland?

**Deovandski's answer** (2026-12-24, word for word)
> yes

**Applied**
- `Land.md` › Land Regions › Highlands: Endlessboil.
- `content/habitats.json`: Endlessboil is a region of the Highlands, and no longer part of the Endless Forest, the lowlands or the wooded lower land. Its outline is a rough oval by the AI, for him to correct.

---

## Z4. Flatland's Oasis is nature 1

**Asked:** What is the nature level of Flatland's Oasis? (He ruled Flatland 1 because it is an oasis, but the oasis around it was still painted 3 with the desert.)

**Deovandski's answer** (2026-12-24, word for word)
> 1

**Applied**
- The oasis is nature 1, and so are road circles 49 and 50, which stand in it (they were 3).

---

## Z5. The Nari Mountains are nature 2

**Asked:** Are the Nari Mountains nature 1 or 2? (The old border cut them in half.)

**Deovandski's answer** (2026-12-24, word for word)
> 2

**Applied**
- The Nari Mountains are nature 2, and so are road circles 223 and 230, which stand in them (they were 1).

---

## Z6. Where The Deep is

**Asked:** Where is The Deep? The World Lore names mid-Midwater, Otherside Strait and Newland Crossing. The map's art paints Otherside Strait mostly pale, and most of the Whiteland Sea, Stormwater and Badwater dark. Should the list follow the art?

**Deovandski's answer** (2026-12-24, word for word)
> Leave it on the "To place" like the umaned villages and other stuff without x/y for me to decide on the atlas.

**Applied**
- Nothing changes in the World Lore yet: The Deep waits for him in the map editor. The middle of Midwater is called "Midwater, the middle" until then.

---

## Z7. The strip by Bahyum is Tolerideme's

**Asked:** Who owns the strip by Bahyum? A small piece of the Delta Forests sat on Lukewarm Lake's east shore, far from the delta. The AI gave it to the Buhraies Plains.

**Deovandski's answer** (2026-12-24, word for word)
> Tolerideme but that's basically the village by it

**Applied**
- The strip stays with the western Buhraies Plains, in the Tolerideme Region. It is the ground beside the village of Bahyum.
