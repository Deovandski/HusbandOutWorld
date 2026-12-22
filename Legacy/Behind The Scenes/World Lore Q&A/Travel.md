# Travel: World Lore Q&A

On 2026-12-22 Deovandski asked for a travel planner on the website, and for the travel costs of *Sinoi the Fisherman* to become official in the World Lore (GitHub issue #519):

> On HusbandOutWorld, I want you to build a travel system like the Sinoi game does (chevron and all.)
>
> The idea is to make it Google Maps like where on the website (and Vraki) the user does a from/to, from anywhere to anywhere, and we calculate how many days, cost, etc.
>
> You will need to synch up some of the cost from the sinoi game for travel here and make official too. Take as far as you can while I go to sleep. In some sense the goal here is to make the complete travel system, then have Sinoi synch up to it (if we need to make any tweaks since this repo holds the source of truth)

The World Lore had no travel rules: only Economy.md's ball tiers (a pearl buys "Travel by wagon, but not as comfortable or protected", an amethyst a "Better Travel experience", an aquamarine "Well protected/guarded travel"), the merchant's pace of 65 km a day (Fauna.md › Winga, Lore Consistency #262) and the Deltacross ferry (City.md). Everything else lived in the game ([Deovandski/Sinoi-the-fisherman](https://github.com/Deovandski/Sinoi-the-fisherman), its white paper chapter 09, at commit `bf7ea28`, PR #1020) and in the Vraki West March campaign's Travel by Circles. This file brings the game's travel rules over, each with where it came from.

There are three kinds of entry:

- **T (travel rule):** a rule the planner uses. Where Deovandski ruled it in the game's issues, his words are copied from there, word for word, with the issue; those lines are written into *Economy.md › Travel*. Where a number is Claude's (the game's data marks it "Claude's first guess"), it is a proposal, and its question follows.
- **Q (question):** something only Deovandski can answer. Each has the AI's suggested answer, which the planner uses until he answers, marked "Proposed" on the page.
- **G (game only):** what the game has that is a game's mechanic, not the world's, and stays out of the World Lore.

The numbers are in `content/travel.json`, which the website's travel planner reads (through `/data/travel.json`, also for the game and the campaign). Change a number there and its line in *Economy.md › Travel* together.

Every World Lore line added from this file ends with "(See World Lore Q&A › Travel, T#.)" so it can be traced back here. The website leaves these pointers out.

## Contents

| # | Topic | Status |
|---|---|---|
| T1 | Fares by the circle: 3 pearls on the main roads, 5 elsewhere | Ruled (the game, #260); applied. The list of main roads is Q1 |
| T2 | A circle is a day's stage and a night on the road | Ruled (#262; the game, #260); applied |
| T3 | Ways to travel: the Shared Wagon and Shared Boat, walking, the Private Wagon | The ways ruled (the game, #282); their numbers are Q2 and Q3 |
| T4 | Eguas on the road | Prices from Economy.md; upkeep ruled (the game, #279); applied. The rider's fare is Q4 |
| T5 | Nights on the road: campfires, the deck and road inns | Ruled (the game, #260, #783, #806); applied. The prices are Q5 |
| T6 | Food on the road | Q6 |
| T7 | Off the roads | Q7 |
| T8 | Ferries | Already in City.md; Q8 |
| G1 | Game-only travel | Stays in the game |
| Q1 to Q11 | Questions | Waiting on Deovandski |

---

## T1. Fares by the circle

**The game says** (white paper 09, `places.json` › `travel`): a seat costs 3 pearls a circle on a main road and 5 on every other road and lane, by land or by boat alike.

**Deovandski's words** (2026-12-04, the game's issue #260, word for word)
> make it 3 pearls for kingdom routes, 5 everything else

Earlier, approved with P1 of World Lore Q&A › Sinoi the Fisherman (2026-12-04): "Travel is paid by the circle, at the Vraki campaign's price of passage on a merchant boat" (5 pearls a circle).

**Which roads are main roads.** The game (#260; the list is Claude's) counts the roads between the kingdoms: Forway–Sanbi, Sanbi–Waterfall, Waterfall–Tolerideme, Forway–Flatland (Gandew's road as far as Flatland), Forway–Deltacross and Deltacross–Freeish. See Q1.

**Applied** (*Economy.md › Travel › Fares by the Circle*)
```
* A seat on the road is paid by the circle, per traveller: 3 Pearls a circle on the kingdom routes, 5 Pearls a circle on everything else, by land or by boat alike. (See World Lore Q&A › Travel, T1.)
```

---

## T2. A circle is a day's stage

**Already in the World Lore:** a road circle is a stop or a day's stage, not a fixed distance (Lore Consistency #262, 2026-12-17). A ride is about 65 km a day, a merchant's pace (Fauna.md › Winga).

**Deovandski's words** (2026-12-04, the game's issue #260)
> 1 circle = 1 day

and then

> 1 circle = 1 night

**What it means for a trip:** a trip of N circles is N days and N nights on the road. A traveller walks from town to the first circle, sleeps there, goes on, and after the last circle's night reaches town (white paper 09). Forway to Sanbi, 6 circles, is 6 days.

**Applied** (*Economy.md › Travel › Days on the Road*)
```
* A trip is counted in road circles: each circle is a day's stage and a night on the road. Forway to Sanbi, 6 circles, is 6 days and 6 nights. (See World Lore Q&A › Travel, T2.)
```

The Vraki West March campaign keeps its pace knob (1, 2 or 3 days a circle, the DM's call) as a table rule: see Q10.

---

## T3. Ways to travel

**Deovandski's words** (2026-12-05, the game's issue #282, word for word)
> Instead of walk, have "Public Wagon" or whatever the name for the public transport the kingdom offers. See Vol 2. Then there's private Wagon that comes with escort.

On walking (#282, when Claude asked whether to keep a free, slower Walk):
> Sure. I like the idea. And increase the odds of random events.

And on the water, from the same issue: use "Shared Boat".

**The series:** Vol 2 calls the kingdom's public wagon a **shared wagon**, with stops along the road. *Economy.md*'s ball tiers already price the three ways: a pearl buys "Travel by wagon, but not as comfortable or protected", an amethyst a "Better Travel experience", an aquamarine "Well protected/guarded travel".

**The game's numbers** (`places.json` › `travel.ways`, Claude's first guesses): the Shared Wagon or Boat is the plain fare. Walking is free, land only, and every other circle takes an extra night. The Private Wagon or Boat is 1.6 times the fare plus 8 pearls a circle for the escort, with a bunk every night. See Q2 and Q3.

**Applied** (*Economy.md › Travel › Ways to Travel*)
```
* The Shared Wagon is the kingdom's public transport on the roads, with stops along the way; out on the water it is the Shared Boat. It is the plain fare. (See World Lore Q&A › Travel, T3.)
* Walking is free, but slower, and more trouble finds you on the way. (See World Lore Q&A › Travel, T3.)
* A Private Wagon comes with an escort. (See World Lore Q&A › Travel, T3.)
```

---

## T4. Eguas on the road

**Already in the World Lore:** a tamed child Egua costs an aquamarine and a tamed adult a sapphire (*Economy.md*). "Hay for a horse" is a pearl.

**Deovandski's words** (2026-12-05, the game's issue #279, word for word)
> egua often also travels on boat with people

> Let have overall maintenance cost per day of one pearl

**The game's numbers:** riding one's own Egua, a child Egua's rider pays half the fare and an adult's rides free; a hired escort is 8 pearls a circle. See Q4.

**Applied** (*Economy.md › Travel › Ways to Travel*)
```
* An Egua often travels on boats with people. Keeping one costs about a Pearl a day. (See World Lore Q&A › Travel, T4.)
```

---

## T5. Nights on the road

**Deovandski's words**, the game's issues (word for word):
- 2026-12-04, #260: "add campfires and more inns on main roads … On other routes have inns every other circle. Also on the road only a few inns are of higher quality and they are a bit more expensive compared to city ones"
- 2026-12-13, #783: "Let's standardize campfire always available and remove Rough as option."
- 2026-12-13, #806: "remove the inns as an option if there is no name attached to them (as in they are not in the world lore)"

His answers on #282 (2026-12-05) also said the water paths have no inns.

**What it means:** a night on the road is by a campfire on land or on deck on the water, both free. The road inns are the ones the World Lore names (World Lore Q&A › Places to Sleep, P4): Long Bridge Rest and North Light Inn (Forway–Sanbi), Glowing Harbor Inn (Sanbi–Waterfall), To Bed Inn (Waterfall–Tolerideme), Shore Cast Inn and First Steam Inn (Forway–Flatland), Banhia Traveler's Inn and Blocked Road Inn (Forway–Deltacross), and Dry Wagon Inn (Deltacross–Freeish). The planner finds them on the map by their road circle, so a new one in `content/world-map.json` joins by itself.

**The game's numbers:** a night costs 10 pearls at a pearl inn, an amethyst, an aquamarine or a sapphire at the better ones; a better road inn costs 1.5 times the town price. See Q5.

**Applied** (*Economy.md › Travel › Nights on the Road*)
```
* There is a campfire along every road on land, free for anyone; on the water, travellers sleep on deck. (See World Lore Q&A › Travel, T5.)
* The road inns are the ones named in the World Lore. Only a few are of higher quality, and they are a bit more expensive than the city's. (See World Lore Q&A › Travel, T5.)
```

---

## T6. Food on the road

The World Lore prices "Common Food & beer" at a pearl (*Economy.md › Pearl*), with no daily amount. The Vraki West March campaign: "1 ration per person per day (~2–5 pearls in town)". The planner counts **3 pearls a day per traveller** (a switch on the form leaves it out). See Q6.

---

## T7. Off the roads

The planner goes from anywhere: a spot pressed on the map, or a place with no road of its own (a landmark goes from its city). A spot walks to the nearest road circles, measured on the map at 1.5 Km a pixel (Lore Consistency #262), at **30 Km a day** (half the 65 Km of a ride on the road: no road, no wagon), free and slept outside. A place within **45 Km** of a road circle sits on it (Byblood on circle 216, World Lore Q&A › World Map). See Q7.

---

## T8. Ferries

**Already in the World Lore** (*City.md › Deltacross*): 15 Pearls per wagon per passage, 2 Pearls per person per passage. The planner names the ferry when a trip passes through Deltacross, but leaves it out of the total, because the map does not say which bank each road leaves from. See Q8.

---

## G1. Game-only travel

These stay in *Sinoi the Fisherman*, not in the World Lore: the road's energy (half a bar a circle), the odds of encounters and how each way and an Egua change them, the Merchant's Wagon and the merchant hearts, Danger sense, grilling a fish, the roads Sinoi himself never takes (#777) and Fork Point left off his map (#1019). The planner shows the danger of the land on the way from the map's Danger types instead (bandits, nature and the Hash band).

---

## Questions for Deovandski

Each answer the planner uses until you answer is marked "Proposed" on the page (with the question's number), and is the game's number where the game has one.

**Q1. The main roads.** Are the main roads (3 pearls a circle) the six the game uses: Forway–Sanbi, Sanbi–Waterfall, Waterfall–Tolerideme, Forway–Flatland, Forway–Deltacross and Deltacross–Freeish? *Suggested: yes. Forway–Bahyum–Tolerideme would be the seventh if Bahyum counts as a kingdom route; the game leaves it out because Sinoi doesn't go there.*

**Q2. Walking.** Is walking free with an extra night every other circle (Forway to Sanbi, 6 circles: 9 days on foot)? *Suggested: yes, the game's numbers. Across water a walker takes the Shared Boat at its fare.*

**Q3. The Private Wagon.** 1.6 times the Shared Wagon's fare per traveller, plus 8 pearls a circle for the party's escort, with a bunk every night? *Suggested: yes. On the main road from Forway to Sanbi that is about 29 pearls a traveller plus 48 for the escort, between the pearl tier and Economy.md's aquamarine "well protected/guarded travel" on a long trip.*

**Q4. Riding one's own Egua.** The game halves the fare for a child Egua's rider and charges an adult's nothing. *Suggested: in the lore, riding your own Egua on land is free (no seat to buy) and the rider pays the boat on water circles; but keeping the game's numbers is simpler for the two to match. Which?*

**Q5. A night's price.** Pearl tier: the game charges 10 pearls a night, the Vraki campaign about 5, and Deltacross's Two Pearl Hostel 2. The better tiers cost one ball of their tier (an amethyst, an aquamarine, a sapphire), and a better road inn 1.5 times the town price. *Suggested: 10 pearls for the pearl tier, as in the game, and the rest as written.*

**Q6. Food.** 3 pearls a day per traveller on the road? *Suggested: yes, the middle of the campaign's 2 to 5.*

**Q7. Off the roads.** 30 Km a day off the roads, free, and a place within 45 Km of a road circle sits on it? *Suggested: yes.*

**Q8. The Deltacross ferry.** Which roads cross the river at Deltacross (and pay the ferry)? *Suggested: the roads from the north bank (Forway, Minala) to the south (Freeish, Triangle), so the ferry is added on those trips.*

**Q9. Changing roads at a shared circle.** Where two roads share circles (like the two deep blue circles north of Sanbi), may a traveller change from one road to the other there, without going into town? *Suggested: yes, but only when it saves a day; otherwise the planner keeps to one road, as the route table does.*

**Q10. The campaign's pace knob.** The lore now counts a circle as a day. Should the Vraki West March campaign keep its 1, 2 or 3 days a circle as a DM's table rule on top? *Suggested: yes: the lore's day is its "Fast"; the planner there offers the knob.*

**Q11. Public or Behind The Scenes.** The planner sits on the Interactive World Map, which is public, while *Economy.md* (and so its Travel section) is Behind The Scenes. *Suggested: keep the rules in Behind The Scenes and the planner public, like the map's road circles.*
