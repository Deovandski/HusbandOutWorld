# Fauna, Flora and Beasts: World Lore Q&A

On 2026-12-19 Deovandski asked for a new section of the Interactive World Map showing where the fauna, flora and beasts live (GitHub issue #445). The AI (Claude) proposed every entry's areas on a private page, from each entry's Habitat line, and he corrected them over the evening, often on a screenshot with an area circled or a line drawn in black. This file keeps his answers word for word and where they went.

The data is `content/habitats.json`; the World Map page draws it (Fauna, Flora and Beasts, and Regions › Forests, Highlands, Lowlands, Open Land and Swamps).

## Contents

| # | Topic | Status |
|---|---|---|
| L1 | A new section: Fauna, Flora and Beasts | Applied |
| L2 | The lower region and heights | Applied |
| L3 | The desert, tags, one at a time, no Hash | Applied |
| L4 | Legunia and the plains | Applied |
| L5 | Winga and Pink Winga | Applied |
| L6 | Lakes, Lukewarm Lake, the waters around | Applied |
| L7 | Two strips are mountain | Applied |
| L8 | Flatland Lakes | Applied |
| L9 | Egua | Applied |
| L10 | Magina, Nica, Yabuca, Culuim, Wooly, Barina, Sweetlake | Applied |
| L11 | Wozen | Applied |
| L12 | The seven forests | Applied |
| L13 | Tags cover their whole area | Applied |
| L14 | Monica Swarm, Flinga, White Roundies | Applied |
| L15 | Yuyta, the Sanbi fish, Midridge, the edge | Applied |
| L16 | Regions | Applied |
| L17 | Names and outlines | Applied |
| L18 | Built | Applied |
| L19 | Tenderthrough, Lonllow and Buzeta | Applied |
| L20 | Koalin and Big Wingas | Applied |
| L21 | Piratu only at the Delta's mouth | Applied |
| L22 | Rakili in the Flatland Lakes too | Applied |
| L23 | Land regions in the World Lore | Applied |
| L24 | Domar Carbey through the year | Applied |
| L25 | A new bird, the Benti | Applied; the rest of it is still open |
| L26 | What the creatures sound like | Applied |

---

## L1. A new section: Fauna, Flora and Beasts

**Deovandski** (2026-12-19, word for word)
> Actually, just realized that we do still have beasts. We should create a new Major section (like Travel, Place) for Fauna, Flora and Beasts.
> That we are showing their inhabit in the world. Create an artifact for us to work on that

**Applied**
- A new group in the layer tree, Fauna, Flora and Beasts, drawn from each entry's Habitat line in the World Lore (`content/habitats.json`).

---

## L2. The lower region and heights

**Deovandski** (2026-12-19, word for word)
> Lower region: is "lower" everything below Tolerideme's cliffs, as opposed to the plateau? below Tolerideme cliffs.
> Heights: many plants give only a height, like "~0 to ~1 km". Is the Gandew desert under 1 km too? Yes, but not every plant will be there.

**Applied**
- The lowlands are all the land below Tolerideme's cliffs, the desert included (not the mountains or Hifuna).

---

## L3. The desert, tags, one at a time, no Hash

**Deovandski** (2026-12-19, word for word)
> Bagarisas for sure would stay out of the desert. I believe I give enough hints as to what is on the desert vs not. Crawl through and decide and let me know the list for things you are unsure. Also use chips on the fauna, flora, beast name for "Desert", "Florest", or "Multi" etc
> Let's do one at time on the layer picker.
> move all of those behind the scenes new fish into public. there's no reason to keep any of them hidden.
> No hash on this view.

**Applied**
- Each entry's desert, decided from its whole entry; the ones the AI was unsure of went back to him (L11, L10).
- Tags beside every name; one entry at a time; Hash {X} is left out (Danger types › Hash shows it).
- The new fish were already public (each has a Website Description).

---

## L4. Legunia and the plains

**Deovandski** (2026-12-19, word for word)
> 1) Just desert but does expand a bit towards Forway and down to sweet lake. Like it also lives in the open plains near forway and towards Sanbi.
> Monica is also tagged plains. Attached is the definition of the plains region

**Applied**
- Legunia: the desert, also found on its fringe and the plains.
- The plains are his outline.

---

## L5. Winga and Pink Winga

**Deovandski** (2026-12-19, word for word)
> Pink winga is Plateau only. Winga spreads into plains, and wooded areas

**Applied**
- Winga/Pink Winga is drawn as two entries.

---

## L6. Lakes, Lukewarm Lake, the waters around

**Deovandski** (2026-12-19, word for word)
> Sweetlake is also a lake. Also, let's separate two distinctons.
> "Freeish Lakes" and "Lukewarm Lake" as Lukewarm Lake is more of its own biome.
> Also for all sea creatures, let's have a "Where it lives" which is the current data, and surrounding water will get the "Also found fewer, sometimes" tags

**Applied**
- Lukewarm Lake and the Freeish Lakes are tags of their own; a water creature is also found in the waters touching its own (sea fish only in the sea, lake and river fish only in fresh water).

---

## L7. Two strips are mountain

**Deovandski** (2026-12-19, word for word)
> For lowlands, remove the two regions I crossed with X as they are mountain region (Fuhrair and Old Fuhrair)

**Applied**
- The strips by Fuhrair and Old Fuhrair are part of the Fuhrair Mountains.

---

## L8. Flatland Lakes

**Deovandski** (2026-12-19, word for word)
> The lake area I circled will no longer be Freeish Lakes, but instead "Flatland Lakes"

**Applied**
- See World Map W11: Flatland Lakes became a water region of its own.

---

## L9. Egua

**Deovandski** (2026-12-19, word for word)
> For eguas, remove the desert as that is not their natural habitat

**Applied**
- Egua's also found leaves the desert out.

---

## L10. Magina, Nica, Yabuca, Culuim, Wooly, Barina, Sweetlake

**Deovandski** (2026-12-19, word for word)
> * Magina and Nica: their entries only give a height. Do they grow in the desert? No.
> * Yabuca: do wild breeds grow in the desert? Yes! One with tough shell and sour taste, but it has tons of water inside.
> Also remove Culuim from Flatland lakes.
> Wooly. Tag Gandew as a location and remove them from the desert.
> Barina also add in coastal areas.
> Luchuka, it's tagged Freeish Lakes but it is not on sweet lake. Have SweetLake be its own tag, and let's have all current freeish Lakes also tag Sweet Lake.

**Applied**
- Yabuca is also found in the desert. The wild breed was written into Flora › Yabuca › Isekai History on 2026-12-21 (GitHub #462).
- Wooly: the Fuhrair Mountains and Gandew itself; Barina: also the coast; Sweetlake is its own tag.

---

## L11. Wozen

**Deovandski** (2026-12-19, word for word)
> Also for Wozens, have it expand as "also found" on plains, and other forests. It is also common on forests all the way to bottom left of the map

**Applied**
- Wozen: the Freeish Forests and Woodland, also found on the plains and in the other forests.

---

## L12. The seven forests

**Deovandski** (2026-12-19, word for word)
> I see "Forest" meaning a lot of different areas. I think we need to define better the Forest regions. There's Freeish Forests, Woodland, Triangle Forests, Delta Forests, Sanbi Forests, Cruro Forests, and Endless Forest. Retag Appropriately
> Also remove Multi. Let's be explicit and allow more tagging.

**Applied**
- The wooded lowlands split into his seven forests; every tag is shown.

---

## L13. Tags cover their whole area

**Deovandski** (2026-12-19, word for word)
> Have winga "also found" on woodland and freeish forest and plains.
> On Piratu, on the "Where it lives" right by the deltacross, let's tweak that area to "Delta" or another appropriate name for fresh/salty water mix. Piratu is not found upstream at all.
> Also instead of "Sea" tag use the corresponding sea area tags.
> See attached. For Freeish forest, there is a slinky small band near sundeath appearing. No. Deatach from the tag.
> Fanchaki: Set it to "Also found" on freeish forest.
> For "Desert" tag we need to separate actual desert from the transitional oasis like section near Sundeath and west of Flatland.
> Black Sapphire Tree has Plains tagged but it does not cover the same area as Cinika. Fix the tag to cover properly.
> Shapeshifter has Freeish Forest tag but its coverage is not correct. fix the tag

**Applied**
- A tag covers its whole area; the Shared Delta is tagged Delta, and Piratu lives only at its mouth by Deltacross; seas are tagged by name.

---

## L14. Monica Swarm, Flinga, White Roundies

**Deovandski** (2026-12-19, word for word)
> Have Monica Swarm no longer be BTS.
> Flinga, set it to Hifuna as that's where they come from, but they never seen to land anywhere.
> Set tag of "Whiteland" for White roundies as well

**Applied**
- Monica Swarm and Buzeta got Website Descriptions (GitHub #441).
- Flinga: Hifuna, also found everywhere; White Roundies light up Whiteland at the map's edge.

---

## L15. Yuyta, the Sanbi fish, Midridge, the edge

**Deovandski** (2026-12-19, word for word)
> Check Yuyta tag. It says Sanbi Forest but its mappings seems off, mostly mapping towards Tastyleaf instead.
> * Which waters do the Sanbi fish and Sabala live in? Check the lore or Sinoi game. Should be defined there.
> Two tags it is. And yes for the lands past the edge.

**Applied**
- The Sanbi fish and Sabala live in the waters Sinoi the Fisherman fishes them from (Sanbi, Tastyleaf, Triangle and Endlessfog).
- The in-between land is two tags: Midridge (by Sundeath) and Flatland's Oasis.

---

## L16. Regions

**Deovandski** (2026-12-19, word for word)
> Also, Under Regions, Can you propose a way to show the tags there? Like, Maybe have a "Forest" region that then highlight with names all the different forest regions.
> Something akin to the water regions but for the new areas we tagged
> For your question: (Forests, Open land, Highlands.) Those will be the 3 new regions within the Region Dropdown.
> Also remove the "regions" from Water and Economic. That way it will be, Forest, Open Land, Highlands, Water & Economic (do alphabetize for me.)
> Also we are missing Swamp on the regions.
> And replace coastal forest with the proper forest tags we did.
> Also let's have a region option for "Lowlands" that shows how extensive it is.

**Applied**
- Regions: Economic, Forests, Highlands, Lowlands, Open Land, Swamps and Water, A to Z.

---

## L17. Names and outlines

**Deovandski** (2026-12-19, word for word)
> Let's rename "Highlands > The mountains by the desert" to "Fuhrair Mountains" and "mountains of Blood" to "Nari Mountains"
> Attached. In black this is now going to be Sanbi Forests.
> Plains is going to lose its "south" chunk as I drew a black line through it
> In Cruro forest there's two small isolated circles. remove them.
> Open Land > Flatland Pass. Remove it. That is part of the Fuhrair Mountains.
> Open Land > The grasslands to the east. Remove it. The small highlighted piece will become part of Sanbi forest.
> Fuhrair mountains end its south marking on the black contour I placed
> Koalin: Sanbi and Cruro Forest.
> Revised the swamp

**Applied**
- Every outline he drew is in `content/habitats.json` (marked drawn by him, or by Claude and corrected by him).

---

## L18. Built

**Deovandski** (2026-12-19, word for word)
> Approved. Build it.

**Applied**
- GitHub issue #445.

---

## L19. Tenderthrough, Lonllow and Buzeta

Asked on 2026-12-21 (GitHub #450), after the map's Fauna, Flora and Beasts layer showed the three fruit trees' Habitat lines as "See above."

**Questions** (numbered as in that day's batch)
2. Tenderthrough: are "both islands" Endlessfog's and Triangle's? Does it also grow in the coastal forests?
3. Lonllow: Endlessfog's island, the southern forests, or both?
4. Buzeta: should its Habitat say "the forests in the south", from its own description?

**Deovandski** (2026-12-21, word for word)
> 2. yes, yes. Although it tastes far better on Endlessfog, so people pay extra for them. There is official comparative advantage set for them as well  for mass production of tender through.
> 3. Endlessfog primarily. Similar case to #2.
> 4. yes

**Applied**
- Flora › Tenderthrough: Habitat "On both islands, Endlessfog's and Triangle's, and in the coastal forests."; its Isekai History adds the price people pay for Endlessfog's and the comparative advantage for mass production (see Economy › Comparative Advantage). Map: lives in the Endless Forest and the Triangle Forests (each island's land), also found in the Delta, Freeish and Sanbi Forests and Woodland.
- Flora › Lonllow: Habitat "Endlessfog primarily."; its Isekai History says it is the same case as Tenderthrough. Map: lives in the Endless Forest, also found in the Freeish Forests and Woodland, as before.
- Flora › Buzeta: Habitat "The forests in the south." (the map already had the Freeish Forests and Woodland).

---

## L20. Koalin and Big Wingas

Asked on 2026-12-21 (GitHub #451), after the map's Fauna, Flora and Beasts layer showed Koalin's Habitat line still naming the grasslands to the East (removed in L17) and Big Wingas' stopping at "Forway uses them for".

**Questions** (numbered as in that day's batch)
5. Koalin: keep "throughout the lower lands" as where it's also found?
6. Big Wingas: does "Forway uses them for" end with "guards"?

**Deovandski** (2026-12-21, word for word)
> 5. yes
> 6. yes. Often as a bird for guards to mount on and fly around.

**Applied**
- Beasts › Koalin: Habitat "Lives in the Sanbi and Cruro Forests, and is also found throughout the lower lands." (his L17: "Koalin: Sanbi and Cruro Forest."; the grasslands to the East are gone). The map already had this.
- Beasts › Big Wingas: the half bullet now reads "Forway uses them for guards: often as a bird for guards to mount on and fly around, without the guards themselves having to use a nari gel to achieve flight. They are used for quick transportation of goods, scouting and flyovers." The second half is his earlier answer B1 (2026-11-22, in `content/bts/qa/World Lore/Beasts.md`: "Big winga are used by Forway guard to fly around withoit the forest guard themselves having to use nari gel to achieve flight. They are used for quick transportation of goods, scout, fly overs."), which a display fix in `content/fixes.json` used to add; the fix is gone now that the doc says it.
- Beasts › Flinga: his L14 words were added to the Habitat bullet: "They come from Hifuna, but they are never seen landing anywhere." (Behind The Scenes; the public Website Description still says nobody knows where they nest.)

---

## L21. Piratu only at the Delta's mouth

After the map was built, the Habitat lines in Fauna.md still said what they said before it (GitHub issue #449). Piratu's read "Cruro Swamps and the Shared Delta. Shallows.", while L13 put it only at the Delta's mouth by Deltacross.

**Asked** (2026-12-21): Piratu: add "only at its mouth by Deltacross, never upstream" to its Habitat line?

**Deovandski's answer** (2026-12-21, word for word)
> yes

**Applied**
- Fauna.md › Piratu › Habitat: "Cruro Swamps and the Shared Delta, only at its mouth by Deltacross, never upstream. Shallows."
- The same issue brought the Habitat lines of Winga and Pink Winga (L5, L12, L13), Legunia (L4), Barina (L8, L10), Wozen (L11) and the Sanbi fish (L15) in line with his rulings above, so the map's dialogs quote lines that agree with the map.

---

## L22. Rakili in the Flatland Lakes too

When the Flatland Lakes became a water region of its own (World Map W11), Fauna's Food Chains still gave one chain for the desert ponds, under the Midridge Ponds alone, and Rakili's Habitat named only the Midridge Ponds (GitHub issue #455). Sinoi the Fisherman then put the Rakili in the Flatland Lakes as well (Deovandski/Sinoi-the-fisherman#995).

**Asked** (2026-12-21): Rakili: the game now has it in the Flatland Lakes too, but the lore says only the Midridge Ponds. Should the lore follow the game? Does its food chain (Rakili to Sayna and the desert birds) live there too?

**Deovandski's answer** (2026-12-21, word for word)
> husbandOutWorld or sets of officially, all other sources derive from it. Make the change. Adjust food chain of needed.

**Applied**
- Fauna.md › Rakili › Habitat: "Midridge Ponds and the Flatland Lakes."
- Fauna.md › Food Chains › Desert ponds now names both, the Midridge Ponds and the Flatland Lakes: the Rakili chain (to the Sayna and the desert birds) and Barina eating insects in both; Culuim only in the Midridge Ponds (L10).
- `content/habitats.json`: Rakili lives in the Flatland Lakes too. `content/water-regions.json`: the Flatland Lakes' line names the Rakili beside the Barina.

---

## L23. Land regions in the World Lore

GitHub issue #452. The land regions of L12, L16 and L17 were only in `content/habitats.json` and this file; the World Lore named none of them.

**Asked** (2026-12-21): "Land regions (#452): add a Land Regions part to Land.md with each region's name and where it lies?"

**Deovandski** (2026-12-21, word for word)
> yes

**Asked** (2026-12-21, for the translations, GitHub issue #459): '"Endless Forest" (#459): coined name or plain words?'

**Deovandski** (2026-12-21, word for word)
> coinamed name. It refers to the endlessFog forest.

**Applied**
- `Land.md` › Land Regions (a new entry): every land region by name, in the Water Regions' shape, each with where it lies, from its outline in `content/habitats.json` and his rulings above (L2, L4, L7, L12, L13, L15, L16, L17). Endless Forest says it refers to the Endlessfog forest.
- `content/habitats.json` and Land.md › Land Regions name the same regions: change both together.

---

## L24. Domar Carbey through the year

Vraki Atlas shows the towns in every season. The World Lore didn't say how the Domar Carbey fields around Tolerideme look over the year, so the AI (Claude) proposed it there.

**Asked** (2026-12-27): "Tolerideme's carbey: is green in spring, pink in summer and fall, and stubble in winter right?"

**Deovandski** (2026-12-30, word for word)
> Yes and make it official unless something else in the world lore contradicts

**Checked**
- Nothing contradicts the seasons, and one line agrees with them: Tolerideme's Harvest Festival is "held in the Moacir right before Adrian" (Kingdoms.md › Tolerideme › Festivals), so the fields are cut by the end of the fall.
- The color has two words. The public Tolerideme page says "the purple Domar Carbey fields". The picture by Mitsukiven and Feiourm (`Illustrations/Flora/Domar Carbey.png`) has pink grains on purple stalks, so both words are true of it. "On purple stalks" in the line below comes from that picture, and the public page stays as it is.

**Applied**
- Flora.md › Domar Carbey › Growth: "The fields are green in the spring, pink on purple stalks in the summer and fall, and stubble in the winter."
- Vraki Atlas's pictures of Tolerideme already show it.

---

## L25. A new bird, the Benti

Vraki Atlas had the call of the bem-te-vi (the great kiskadee, a bird of Brazil that calls its own name) among the calls of the Winga. Deovandski gave the call a bird of its own, which is new to Vraki.

**Deovandski** (2026-12-31, word for word)
> Makes sense. Also can you make the bem-te-vi call closer to the actual bird?
>
> It's such a specific signature. That alongside the parrot calls from wingas.
>
> Actually make it official. Associate bem-te-vi to the small bird Benti in the world lore. Have it be a puffy black and blue bird like it looks nearly perfect round with a small beak (it has weird shaped feathers like it's normal feathers inside but outside it has this wool like thing coming out.
>
> That way when you hear the bem-te-vi call it's from an actual bird. Like the winga one.

**Deovandski** (2026-12-31, two minutes later, word for word)
> Benti does not exist. Just came up with it

**Applied**
- Fauna.md › Benti (a new entry): how it looks, its feathers and its call, and nothing else.
- Its group is new too, "Food Not Known Yet", because Fauna.md sorts by what a creature eats. The entry moves once Deovandski says what that is.
- Vraki Atlas's sound library gives the bem-te-vi's call to the Benti. The Winga keeps the calls of a parrot.

**Not said yet**
- Its size, what it eats, where it lives, when one hears it, how common it is, its Soul Energy interface and skills, and whether people eat it or keep it. The entry leaves these out. They are asked on Vraki Atlas's GitHub ([issue 145](https://github.com/Deovandski/vraki-atlas/issues/145)).

---

## L26. What the creatures sound like

Vraki Atlas has a sound library, with the facts about who is heard where. The novels and the World Lore left some of it open, so the AI (Claude) asked it on Vraki Atlas's GitHub ([issue 141](https://github.com/Deovandski/vraki-atlas/issues/141)). Its question 7, about the roads, is in *Travel.md*, T24, and its question 8 is about the licences of sound files, which isn't lore.

**Asked** (2026-12-31)
1. "Which real birds does a Winga sound like?" (a: "A choir", of a macaw, a bem-te-vi, a parrot and a screaming piha; b: "Only a macaw or parrot"; c: "Other birds. Name them.")
2. "Are the birds that chirp over Sanbi in volumes 1 and 2 small birds, or Wingas?" (a: "Small birds, a kind of their own that lives almost everywhere.")
3. "Do Wingas sleep at night?" (the AI's pick: "yes, they are quiet at night unless somebody startles them.")
4. "What does a Big Winga sound like?"
5. "What does a Flinga sound like?" (a: "One long, hoarse cry from very high up, seldom.")
6. "What do these sound like? The Crazed Muckman, the Sand Worms, the Shapeshifter, the Sucker Lady, the Teefyro, the Walking Flathead and the Wood People."

**Deovandski** (2026-12-31, word for word)
> 1) parrot. Brazilian parrots is the basis. Check with Claude duet as it is doing some of this work and may have notified this project already to make it official. Brazilian parrots the green ones that are quite intelligent
>
> 2) a. I also just made Benti an official small bird.
>
> 3) by default yes, but they can be trained to fly and do stuff at night. Depends if wild or tamed.
>
> 4) same as winga but deeper sounding due to the diaphragm and tórax differences
>
> 5) a. Dinosaur like. Hoarse. Shrill.
>
> 6) crazed Muckman makes wet sloppy gurgles. Sand worms make none (they vibrate in the sand to communicate) shape shifter mimicks like a raven. Sucker lady sounds like a woman with real bad cramps. Teefyro is like weird puff of air like Ohhh or ahh with wide open mouth and throat. Walking flathead is a snake like hiss, but deeper and meaner. Wood people has no sound other than the sound of wood moving about.

**Applied**
- Fauna.md › Winga/Pink Winga: what it sounds like, and when it is quiet. Its Scientific History stays "Macaw", because the question was only about its sound.
- Beasts.md › Big Wingas, Flinga, Crazed Muckman, Sand Worms, Shapeshifter, Sucker Lady, Teefyro, Walking Flathead and Wood People: a line each. The Crazed Muckman, the Sucker Lady and the Teefyro had only a "?" there.
- Vraki Atlas's sound library has the same.
- Answer 2 has no line in the World Lore: it has no entry for small birds, only the Benti's (L25).
