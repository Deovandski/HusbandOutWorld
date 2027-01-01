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
| T1 | Fares by the circle: 3 pearls on the main roads, 5 elsewhere | Ruled (the game, #260; the main roads, Q1); applied |
| T2 | A circle is a day's stage and a night on the road | Ruled (#262; the game, #260; changing roads, Q9); applied |
| T3 | Ways to travel: the Shared Wagon and Shared Boat, walking, the Private Wagon | Ruled (the game, #282; the numbers, Q2 and Q3); applied |
| T4 | Eguas on the road | Prices from Economy.md; upkeep ruled (the game, #279); the rider's fare ruled (Q4); applied |
| T5 | Nights on the road: campfires, the deck and road inns | Ruled (the game, #260, #783, #806; the prices, Q5); applied |
| T6 | Food on the road | Ruled (Q6); applied |
| T7 | Off the roads | Ruled (Q7); applied |
| T8 | The Deltacross ferry | Already in City.md; which trips pay ruled (Q8); applied |
| T9 | Waterfall's elevators and the Cliff Walk | Already in City.md; which trips pay ruled (Q12); applied |
| T10 | No Shared Boat to Aldemeri or Cruro | Ruled (2026-12-26); applied |
| T11 | The Half-Cruro guild's boats | Ruled (2026-12-26); applied |
| T12 | No shared travel to Hifuna, or through it | Ruled (2026-12-26); applied |
| T13 | How long Winga mail takes | Ruled (the game, #680; every game, 2026-12-26); applied |
| T14 | Fares are updated about every 100 years | Ruled (2026-12-26); applied from Prices, P2 |
| T15 | Where Wingas fly | Ruled (2026-12-26); applied |
| T16 | The Wingas' own ways, and their rest stops | Ruled (2026-12-26); applied |
| T17 | One list of paths, for travellers and Wingas | Ruled (2026-12-26); applied |
| T18 | Winga mail to Tastyleaf through Cruro, and to Endlessfog | Ruled (2026-12-26); applied |
| T19 | Winga mail by Tofame, and the castle's mood to Tolerideme | Ruled (2026-12-26); applied |
| T20 | The Half-Cruro Guest Hut moves, and is the Winga rest stop | Ruled (2026-12-26); applied |
| T21 | From Sanbi and Forway down to the boats by land | Approved with the gates (2026-12-26); applied |
| T22 | Letters fly on at night, and the Wingas' pouch | Ruled (2026-12-26); applied |
| T23 | The bunk on a Shared Boat, and who is protected | Ruled (2026-12-27); applied |
| T24 | What the roads are made of | Ruled (2026-12-31); applied |
| G1 | Game-only travel | Stays in the game |
| Q1 to Q11 | Questions | Answered 2026-12-22: as suggested |
| Q12 | Which trips pay Waterfall's elevators | Answered 2026-12-22: as suggested, the stairs slower |
| Q13 | Shared Wagons to Aldemeri and Cruro | Answered (2026-12-26); applied |
| Q14 | Walkers and the water to Aldemeri and Cruro | Answered (2026-12-26); applied |
| Q15 | Shared travel from Forway to Tastyleaf | Answered (2026-12-26); applied |
| Q16 | Whether each traveller pays the Half-Cruro boat's price | Answered (2026-12-26); applied |
| Q17 | On board the Half-Cruro boat, and its house in Tastyleaf | Answered (2026-12-26); applied |
| Q18 | Shared travel to Hifuna itself | Answered (2026-12-26); applied |
| Q19 | When the Wingas leave an embassy | Answered (2026-12-26); applied |
| Q20 | Winga mail to a place with no embassy | Answered (2026-12-26); applied |
| Q21 | Winga mail in bad weather | Answered (2026-12-26); applied |
| Q22 | How long a storm holds a letter up | Answered (2026-12-26); applied. Official since the weather is (2026-12-27) |
| Q23 | The Wingas' rest stops | Answered (2026-12-26); applied |
| Q24 | Which tribe keeps the Winga rest stop in Cruro | Answered (2026-12-26); applied in T20 |
| Q25 | Where a Winga wears its pouch | Answered (2026-12-26); applied in T22 |
| Q26 | Hiding from a letter | Answered (2026-12-31); applied |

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

**Applied** after Q1 (*Economy.md › Travel › Fares by the Circle*)
```
* The kingdom routes are the roads between the kingdoms: Forway to Sanbi, Sanbi to Waterfall, Waterfall to Tolerideme, Forway to Flatland (Gandew's road as far as Flatland), Forway to Deltacross and Deltacross to Freeish. (See World Lore Q&A › Travel, T1.)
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

**Applied** after Q9 (*Economy.md › Travel › Days on the Road*)
```
* Where two roads share circles, a traveller may change from one to the other there without going into town, when it saves a day. (See World Lore Q&A › Travel, T2.)
```

The Vraki West March campaign keeps its pace knob (1, 2 or 3 days a circle, the DM's call) as a table rule on top of the lore's day a circle (Q10). It is the campaign's, so it stays out of the World Lore.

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

**Applied** after Q2 and Q3 (*Economy.md › Travel › Ways to Travel*)
```
* A walker pays no fare, but every other circle on land takes an extra night. Across the water, a walker takes the Shared Boat at its fare. (See World Lore Q&A › Travel, T3.)
* A Private Wagon, or a Private Boat on the water, costs 1.6 times the Shared Wagon's fare per traveller, plus 8 Pearls a circle for the party's escort, and has a bunk every night. (See World Lore Q&A › Travel, T3.)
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

**Applied** after Q4, the game's numbers (*Economy.md › Travel › Ways to Travel*)
```
* Riding one's own Egua, a child Egua's rider pays half the fare and an adult Egua's rider pays none. A hired escort for the ride is 8 Pearls a circle. (See World Lore Q&A › Travel, T4.)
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

**Applied** after Q5 (*Economy.md › Travel › Nights on the Road*)
```
* A night at a pearl-tier inn costs 10 Pearls; the better tiers cost an Amethyst, an Aquamarine or a Sapphire. On the road, a better inn costs 1.5 times the city's price. (See World Lore Q&A › Travel, T5.)
```

---

## T6. Food on the road

The World Lore prices "Common Food & beer" at a pearl (*Economy.md › Pearl*), with no daily amount. The Vraki West March campaign: "1 ration per person per day (~2–5 pearls in town)". The planner counts **3 pearls a day per traveller** (a switch on the form leaves it out). See Q6.

**Applied** after Q6 (*Economy.md › Travel › Food on the Road*, new)
```
* Food on the road comes to about 3 Pearls a day per traveller. (See World Lore Q&A › Travel, T6.)
```

---

## T7. Off the roads

The planner goes from anywhere: a spot pressed on the map, or a place with no road of its own (a landmark goes from its city). A spot walks to the nearest road circles, measured on the map at 1.5 Km a pixel (Lore Consistency #262), at **30 Km a day** (half the 65 Km of a ride on the road: no road, no wagon), free and slept outside. A place within **45 Km** of a road circle sits on it (Byblood on circle 216, World Lore Q&A › World Map). See Q7.

**Applied** after Q7 (*Economy.md › Travel › Off the Roads*, new)
```
* Off the roads, a traveller makes about 30 Km a day, for free and sleeping outside. A place within 45 Km of a road circle counts as on the road. (See World Lore Q&A › Travel, T7.)
```

---

## T8. The Deltacross ferry

**Already in the World Lore** (*City.md › Deltacross*): 15 Pearls per wagon per passage, 2 Pearls per person per passage.

**After Q8:** a trip pays the ferry when it goes through Deltacross from a road on the north bank (the roads to Forway and Minala) to one on the south bank (to Freeish and Triangle), or back. The planner shows it as its own line of the trip's cost, with its fare, and adds it to the total. Each traveller pays the 2 Pearls; the party pays the 15 for its wagon only on the Private Wagon, because the Shared Wagon's own crossing is the kingdom's, in its fare. A trip that starts or ends in Deltacross pays nothing.

**Ruled.** That reading of "per wagon" was the AI's; Deovandski kept it and made it lore (2026-12-22, word for word, the project chat, answering "the 15 pearls a wagon is charged only on the Private Wagon, since the Shared Wagon's fare covers its crossing. Keep that?"):
> fair. Makes sense. Add to the official lore.

**Applied** (*Economy.md › Travel › Ferries and Elevators*, updated 2026-12-22)
```
* The Deltacross ferry is paid by trips that cross the river at Deltacross, between the north bank's roads (to Forway and Minala) and the south bank's (to Freeish and Triangle): 2 Pearls a person per passage, and 15 Pearls a wagon per passage on a Private Wagon. The Shared Wagon's own crossing is in its fare. (See World Lore Q&A › Travel, T8.)
```

How the ferry goes, from bank to bank, was ruled on 2026-12-31: World Lore Q&A › Town Life, TL1.

---

## T9. Waterfall's elevators

On 2026-12-22 Deovandski asked (word for word, the project chat):
> Also are we charging the fee for going up/down waterfall city? And display the fare fees as well for those special cases?

**Already in the World Lore** (*City.md › Waterfall*): the Upper Docks are "the upper half of the Waterfall city. Connecting Tolerideme by boat", the Lower Docks "the lower half of the city connecting to Sanbi Kingdom". The Elevators guild runs the elevators between them: "Per Person: 20 Pearls (if really fat, or Darfaries, they charge double. Sorefaries rides free.)", "Per weight: 1 Pearl for 3kg", at most 5,120 Kg. The Cliff Walk's 10,764 steps go up and down too, "now mostly used as a punishment or by some people, be it financial, law, or weight loss".

**What the planner does** (Q12, answered as suggested): a trip pays the elevator when it goes through Waterfall between the upper city (the roads to Tolerideme and Wingarest, which leave north of the fall) and the lower city (the roads to Sanbi and Cruro, which share their circles below it), 20 Pearls a traveller, as its own line of the trip's cost. A walker takes the Cliff Walk for free. A trip that starts or ends in Waterfall pays nothing. The double fare and the free Sorefaries are not counted, since the planner doesn't know who travels, and neither is cargo by weight: the boats on both sides stay on their own water, so no wagon goes up, and an Egua's weight isn't in the World Lore. See Q12.

**The Cliff Walk's time.** Deovandski, answering Q12 (2026-12-22, word for word, the project chat):
> Yes on this, with the stairs taking longer and costing energy (for sinoi game)
>
> I believe there is calculation of the stairs on the docs, so estipulate from thet

The calculation is in *Sinoi the Fisherman*'s white paper (09 › Waterfall's two halves, the game's issue #848, 2026-12-16): the 10,764 steps of 20 cm are about 2.15 km straight up, which the game makes **about 4 hours up and 2 and a half hours down** (Claude's estimate there, built in the game). The World Lore takes those times; the energy it costs is the game's own (3 bars up and 1 down, G1). The elevator takes about 12 minutes either way (City.md). The planner shows the Cliff Walk's hours on a walker's trip, beside its days; they add no day, since a circle is a day's stage.

**Applied** (*Economy.md › Travel › Ferries and Elevators*)
```
* Waterfall's elevators are paid by trips that go between the upper city (the roads to Tolerideme and Wingarest) and the lower city (the roads to Sanbi and Cruro): 20 Pearls a person. A walker takes the Cliff Walk instead, for free but slower: about 4 hours up and 2 and a half hours down. (See World Lore Q&A › Travel, T9.)
```

---

## T10. No Shared Boat to Aldemeri or Cruro

**Deovandski's words** (2026-12-26, in the Sinoi the Fisherman project, word for word; he dictates, and "Sambi" is Sanbi)
> One thing I just noticed, is that from Sambi, if you select to aldemeri, it shows both shared wagon and boat, and private wagon and boat.... Make it official With the Atlas there is no shared boat on the path to aldemeri or cruro, only private boat. There is still shared boat to tastyleaf, but it goes through the ocean instead. From Sanbi, the user can pay for a private boat that goes through cruro to tastyleaf instead of the ocean because it's faster. But the shared boat takes longer.
>
> The reason for this is because aldemeri it's basically a ruin. And cruro has no embassy.... It's not officially a city. Coordinated by forway...

**What it means for a trip:** the Shared Boat keeps off every road that starts or ends in Cruro (Sanbi to Cruro, Waterfall to Cruro, Cruro to Tastyleaf), and off the water on the way to Aldemeri, which has no road of its own. Sanbi to Tastyleaf by the Shared Boat goes up the east coast, 26 circles (25 in the planner, which may change lanes at a shared circle, T2); a Private Boat goes through Cruro, 15 circles. No road and no circle on the map changes.

**How his words were read:**
- "Coordinated by forway" was read as the shared travel being coordinated by Forway, so that a place without an embassy has none. That reading is the AI's, so it isn't in the World Lore.
- One's own Egua still goes: he ruled on the boats, and an Egua naturally walks on water (*Fauna.md*).
- That message is about boats only. He ruled on the wagons (Q13) and the walkers (Q14) the same day, on a card.

**Applied** (*Economy.md › Travel › Ways to Travel*)
```
* There is no Shared Boat on the way to Aldemeri or Cruro, only a Private Boat. Aldemeri is basically a ruin, and Cruro has no embassy: it is not officially a city. (See World Lore Q&A › Travel, T10.)
* There is still a Shared Boat from Sanbi to Tastyleaf, but it goes through the ocean instead, which takes longer. From Sanbi, a traveller can pay for a Private Boat that goes through Cruro to Tastyleaf, because it is faster. (See World Lore Q&A › Travel, T10.)
* There is no Shared Wagon to Aldemeri or Cruro either, and a walker needs a Private Boat to reach Cruro. (See World Lore Q&A › Travel, T10.)
```

`content/travel.json` › `private_only` holds the two places, and `/data/travel.json` marks each of their roads. Cruro stays among the cities of *City.md* and the map, since "not officially a city" was the reason he gave, not something he asked to change there.

---

## T11. The Half-Cruro guild's boats

**Deovandski's words** (2026-12-26, in the Sinoi the Fisherman project, word for word)
> For cruro, we can add an option where the half-cruro gives discounted private rides to and from cruro to sanbi and tastyleaf, if the player has a good reputation with them....

**His picks on that project's proposal** (2026-12-26, word for word: each question's title, then his pick; the ones about the game alone are in G1 or stay with the game)
> Where the guild stands: The house it has now, east of the fountain
>
> What a ride costs: 8 pearls at three hearts, 5 at five
>
> What the locked row says: "Friends of the guild only."

**What it means for a trip:** the guild's boat runs from Sanbi to Cruro and from Cruro to Tastyleaf, and back, on the roads only a Private Boat takes (T10). It doesn't take strangers. The price is by the circle: the Sinoi project says its page asked it "Per day of travel", with whole trips of 80 and 50 pearls from Sanbi to Cruro (10 circles), 40 and 25 from Cruro to Tastyleaf (5) and 120 and 75 from Sanbi to Tastyleaf (15), and a circle is a day (T2). The hearts are the game's way to count a reputation, so `content/travel.json` says "friend" for three hearts and "close_friend" for five.

**Who pays, what is on board and where it ties up** (Deovandski, 2026-12-26): his words are under Q16 and Q17. How they were read:
- Each traveller pays, so the guild's boat is shared by the friends on it. A group renting a boat or a wagon for itself pays as a group; he said that is for another game that isn't made yet, so it has no price and nothing in `content/travel.json` or the planner uses it. The planner's Private Wagon and Private Boat keep their price (Q3).
- The guild's boat has the bunk and the crew's protection he gave a shared boat. (T23 says it for good: a Shared Boat has the bunk, and only the guild's boat and a Private Boat have the protection.) The security of adventurers and guards, which greatly reduces the danger, is the Private Boat's.
- How often a paid escort still fails is a rule of the game, so it isn't here.

**Applied** (*Economy.md › Travel › Ways to Travel*)
```
* The Half-Cruro guild gives discounted private rides by boat to and from Cruro, to Sanbi and Tastyleaf, but only to those with a good reputation with the guild. (See World Lore Q&A › Travel, T11.)
* A ride on the Half-Cruro guild's boat costs each traveller 8 Pearls a circle as a friend of the guild, or 5 as one of its closest friends. (See World Lore Q&A › Travel, T11.)
* A group of travellers can also rent a boat or a wagon for themselves, and then the group pays, not each traveller. (See World Lore Q&A › Travel, T11.)
* The Half-Cruro guild's boat has a bunk and the crew's protection. It ties up at Old Wharf in Sanbi and at the Half-Cruro Guest Hut in Cruro. (See World Lore Q&A › Travel, T11.)
* A Private Boat comes with security, such as adventurers and guards, which greatly reduces the danger. (See World Lore Q&A › Travel, T11.)
```

*Kingdoms.md › Sanbi › Guilds › Half-Cruros* has a line that says the same. The numbers are in `content/travel.json` › `guild_rides`. The planner on the website doesn't offer the ride: it can't know who is a friend of the guild.

---

## T12. No shared travel to Hifuna, or through it

**Deovandski's words** (2026-12-26, word for word, his answer to Q15; he dictates)
> Should share travel from Forway guards to Tastyleaf avoid Hifuna? Yes. Only people going there are adventurers and people getting banned. Or Forway guards.

**And to Hifuna itself** (2026-12-26, on a card that asked "Should shared wagons and boats go to Hifuna at all?"): he chose "No, private only", which the card explained as "Hifuna joins Aldemeri and Cruro: only a private boat or wagon, or one's own Egua, goes there." (Q18)

**What it means for a trip:** the Shared Wagon and the Shared Boat don't go to Hifuna, or through it on the way to somewhere else. From Forway to Tastyleaf they go by Sanbi and the ocean, 31 circles in the planner. A walker crosses the water on the Shared Boat (T3), so walking goes the same way, and since both roads to Hifuna cross water, a walker needs a Private Boat to get there, as with Cruro (Q14). A Private Wagon or Boat, or one's own Egua, may still go to Hifuna and through it. "People getting banned" are the criminals exiled to Hifuna (*Laws and Treaties.md*).

**Applied** (*Economy.md › Travel › Ways to Travel*)
```
* Shared travel from Forway to Tastyleaf avoids Hifuna. The only people going there are adventurers, people getting banned and Forway guards. (See World Lore Q&A › Travel, T12.)
* No Shared Wagon or Shared Boat goes to Hifuna itself either, only a Private Wagon or a Private Boat, or one's own Egua. (See World Lore Q&A › Travel, T12.)
```

`content/travel.json` › `private_only` holds Hifuna beside Aldemeri and Cruro (T10), and `/data/travel.json` marks its roads.

---

## T13. How long Winga mail takes

**Deovandski's words** (2026-12-26, word for word, asking for it in Vraki Atlas)
> To also standardize the winga mail mechanics on the atlas itself so that all games that makes use of it has to deal with the "delay" in communication.

**And his ruling on the speed** (2026-12-12, word for word, the game's issue #680; the whole of it is in *Sinoi the Fisherman*, Q15)
> Also Winga mail to/from Loan sharks is not accounting time properly. It said a winga in Forway to Sanbi's loan shark would take about a day... But it needs to account the travel time it takes for Wingas to get to and from Sanbi. See world lore and embassy on that and propose an official timing. My initial math in my head is that it would take half as many circles/days for a winga to travel the distance

> Formalize everything communication wise to take into account Winga mail. Except Forway is always back to Forway for "crosscheck". For pleas, it is fine if they are slow if the user is too far away. It's part of the world map being being. It grounds realism.

**What it means for a letter:**
- A Winga flies two road circles a day. The days are rounded up, and a letter takes at least one.
- The way is the one with the fewest circles, changing roads where two of them share a circle (T2), by the roads and the coast (T15). A Winga doesn't care which roads have no Shared Boat (T10).
- The answer flies back, so it takes twice as long. A crosscheck with Forway always goes to Forway and back.
- In the same town no Winga has to fly. An answer there comes the next day, as in the game.
- Winga mail flies only between embassies (Q20). A letter for a place with none, such as Cruro, waits at the nearest embassy town, and somebody has to pick it up there. The nearest is the one with the fewest road circles on the way, and the nearer one on the map when two have as many: Tastyleaf for Cruro, and Forway for Long Bridge. *(How to count the nearest was worked out by Claude.)*

**The novels agree.** In Vol 3, Chapter IV, a letter from Sanbi's embassy to Forway leaves on Paulin 66th, a Freeday, and "They should receive by the end of Gannday": three days later. Sanbi to Forway is 6 circles, so 3 days.

**Applied** (*Embassies & Guilds.md › Cross-Kingdom Courier Services*)
```
* Winga mail takes time to travel. (See World Lore Q&A › Travel, T13.)
  * A Winga flies two road circles a day, so a letter takes half the days a traveller would, and never less than a day. (See World Lore Q&A › Travel, T13.)
  * The answer has to fly back, which takes as long again. From Sanbi to Forway, a letter takes 3 days, and its answer is there after 6. (See World Lore Q&A › Travel, T13.)
  * Whatever an embassy has to crosscheck with Forway always flies to Forway and back. (See World Lore Q&A › Travel, T13.)
  * A letter from far away is slow. (See World Lore Q&A › Travel, T13.)
  * Winga mail flies only between embassies. A letter to a place with no embassy waits at the nearest embassy town, and somebody has to pick it up there. (See World Lore Q&A › Travel, Q20.)
```

**A line it corrects** (*Embassies & Guilds.md*, storing money with Forway): it said "Money taken out is ready at that embassy about two days later" (P10, 2026-12-10). A crosscheck flies to Forway and back, so it is now "once a Winga has flown to Forway and back to check it, about 6 days in Sanbi".

The rule is `content/travel.json` › `winga_mail`, and the build publishes the days between every two embassies, and the nearest embassy of every other place, as `/data/winga-mail.json`. What a letter says, and what comes of it, is each game's own.

---

## T14. Fares are updated about every 100 years

Deovandski ruled on 2026-12-26 that what the Shared Wagon and the Shared Boat cost basically remains the same, and is only updated about every 100 years. His words, and how prices work in general, are in [Prices.md](Prices.md) (P2). The fares of T1 are the ones of the 1000s A.G., and no number changed.

---

## T15. Where Wingas fly

**Deovandski's words** (2026-12-26, word for word)
> By the way, for Winga mail, they do not travel over open ocean, or on open desert (use the sunpathing towers to guide the winga)
>
> Wingas follow the main roads as well as there is rest stops along the way. Propose the rest stops as well.

**What it means for a letter:**
- A Winga keeps to the roads of the map, and to the lanes along the coast where there is no road. It still flies two road circles a day (T13).
- In the desert the roads to Gandew and Sundeath run by the seven Sunpathing Towers (World Map, M11), so letters go from tower to tower, and no day changes there.
- The islands are reached where the water is narrow: Sanbi to Otherside by Fastwater's lighthouse, down the coast to Triangle, and across to Endlessfog by Foggy Point.
- *(Worked out by Claude:)* open ocean is anything farther from land than a day's flight, 130 km (Fauna.md › Winga). With 115 km the days are the same.
- *(Worked out by Claude:)* no Winga flies through Hifuna. It has no main road and no place to rest, and only adventurers, people getting banned and Forway guards go there (T12). Without this, letters from Tastyleaf to Flatland, Gandew and Sundeath would be 5 days faster.

**The days that change:** 31 of the 136 pairs of embassies. Every letter to Triangle but the one from Endlessfog is slower, the most from the south coast: Ganyrami 6 to 19 days, Freeish 7 to 17, Deltacross 6 to 15, Forway 7 to 11, Sanbi 5 to 8. So are most of the ones from Ganyrami, by one to four days, four from Endlessfog, by one or two, and Tastyleaf to Flatland (9 to 14), Gandew (14 to 19) and Sundeath (18 to 23). Sanbi to Forway stays at 3 days, as in Vol 3.

**Applied** (*Embassies & Guilds.md › Cross-Kingdom Courier Services*)
```
* Wingas follow the main roads, and there are rest stops along the way. (See World Lore Q&A › Travel, T15.)
* They do not travel over the open ocean or the open desert. In the desert, the Sunpathing Towers guide them. (See World Lore Q&A › Travel, T15.)
```

Which rest stops there are is Q23. The same day he changed some of the ways: One Way Camp in Hifuna gets mail after all, and the days above are the ones before that (T16).

---

## T16. The Wingas' own ways, and their rest stops

Deovandski got a picture of the map with the ways of T15 and 44 rest stops (Q23), named by the road circles they stand on.

**Deovandski's words** (2026-12-26, word for word)
> Few changes.
>
> Remove 142, 121, 97 and the pathing up the mountain to Old Fuhrair used by Wingas. Wings will fly straight into Old Fuhrair from circle 82. and from Old Fuhrair into broken tip, and flatland.
>
> Circl 231 stop needs be be one circle earlier.
>
> Wingarest do connect to the One Way Camp in Hifuna. It is a special connection so that camp can receive/send messages. It's basically a special outpost from Forway. Remove the path through Cruro (94, 79, 57)
>
> Remove 205, have it be on Sandwich as a resting stop. Alson on otherside village instead of 180. Have the winga fly over land instead of sea on the pathing Triangle <-> Otherwqise

("Otherwqise" was read as Otherside.)

**What it means for a letter:**
- Straight flights, with no road under them: circle 82 (on the road from Forway to Flatland) to Old Fuhrair, Old Fuhrair to Broken Tip and to Flatland, and Wingarest to One Way Camp. From Triangle to Otherside the way is over land, by the village with no name north of Triangle, and Sandwich.
- No Winga takes the mountain road from Freeish up to Old Fuhrair, the sea lane from Saltwater to Triangle, or a road to Cruro.
- One Way Camp gets Winga mail although it has no embassy. Only its own letters go there: no other place's mail waits at the camp.
- *(Worked out by Claude, and proposed:)* a straight flight counts as if it had a road circle about every 100 km, the usual gap between two. So Old Fuhrair to circle 82 is 5, and One Way Camp to Wingarest 4, which is 2 days.
- *(Worked out by Claude:)* "one circle earlier" is circle 225, counted from Freeish, where the road's circles start.

**The days that change,** next to T15: 37 pairs of embassies.
- **Old Fuhrair** is much nearer to the north and the east: Flatland 16 to 1 day, Gandew 19 to 6, Forway 13 to 4, Sanbi 16 to 7. The south is farther, without the mountain road: Freeish 7 to 10, Ganyrami 8 to 12, Blood 9 to 12, Sweetlake 11 to 13.
- *(Changed the same day by T18.)* **Tastyleaf** is farther from everybody but Old Fuhrair, by 5 to 7 days, because its letters now go down the east coast: Sanbi 8 to 13 days, Forway 11 to 16, Waterfall 8 to 14.
- **Triangle** is a day nearer to nine towns. From Sanbi it stays at 8 days.
- Sanbi to Forway stays at 3 days, as in Vol 3.

**Applied** (*Embassies & Guilds.md › Cross-Kingdom Courier Services*, and the line on One Way Camp in *Land.md*)
```
* Some ways are the Wingas' own. They fly straight between Old Fuhrair and the road from Forway to Flatland, and from Old Fuhrair to Broken Tip and to Flatland, not up the mountain road. (See World Lore Q&A › Travel, T16.)
* Between Triangle and Otherside they fly over land, resting at Sandwich. (See World Lore Q&A › Travel, T16.)
* No Winga flies through Cruro. (See World Lore Q&A › Travel, T16.)   [replaced by T18]
* One Way Camp in Hifuna is the exception to the embassies: it is a special outpost of Forway, and Wingas fly between it and Wingarest, so the camp can send and receive messages. (See World Lore Q&A › Travel, T16.)
* It is a special outpost of Forway: Wingas fly between the camp and Wingarest, so it can send and receive messages. (See World Lore Q&A › Travel, T16.)
```

---

## T17. One list of paths, for travellers and Wingas

**Deovandski's words** (2026-12-26, word for word)
> Also let's have an universal pathing system shared by winga and the current pathing system, but each pathing will have attributes such what can/cannot travel, danger etc...
>
> Not sure if this is how you setup but I am just telling from a bird's eye level (pun intended) what I think the architecture should be. If you see flaws with this proposal do inform me

Claude agreed, with three changes: the attributes go on each stretch between two circles and not on a whole road, because roads share circles; danger is looked up from the ground a stretch crosses, because the bandits change with the years; and a rule such as "no Shared Boat to Cruro" stays one rule by place, from which every stretch is marked.

> Architecture makes sense. go for it

**Applied:** `content/paths.json`, made by `tools/paths.py` from the roads and the travel rules and never edited by hand. Every stretch says what it is on (land, sea, lake, swamp, or the air), who can go along it (each way to travel, a guild's boat, a Winga), and which zones it lies in. The Winga days and the travel planner both read it, and the build publishes it as `/data/paths.json`, with the danger of 1039 A.G. on every stretch. No trip changes because of it, and the files the games read already keep their fields.

---

## T18. Winga mail to Tastyleaf through Cruro, and to Endlessfog

With no way through Cruro (T16), letters to Tastyleaf went along the east coast, and Claude proposed six rest stops there. Asked on a card "Keep the six new rest stops on the coast to Tastyleaf?", he chose "Let me change some".

**Deovandski's words** (2026-12-26, word for word, with a picture of the map: dashes from Wingarest to a black dot on the Great Cluster, from there to a second one on a hut in Cruro, and on to Tastyleaf)
> Remove this pathing by the coast to tastyleaf. Instead let's make two stops at the black dots I put which will connect through Cruro at a specific tribe. This tribe has close connection with Half-cruro guild which is their job to maintain this winga rest stop in order to connect to Tastyleaf

**And a minute later** (word for word, with a picture: dashes from Otherside to Foggy Point's lighthouse and on to Endlessfog)
> Winga will take a more direct route between endlessFog and Otherwise with a stop by the lighthouse in the way

("Otherwise" was read as Otherside.)

**What it means for a letter:**
- Tastyleaf's letters fly from Wingarest to the Great Cluster, to a tribe's hut in Cruro (the Half-Cruro Guest Hut since T20), and to Tastyleaf. It is the only way there: no Winga takes the coast, and the six stops proposed on it are gone.
- Endlessfog's letters fly from Otherside to Foggy Point's lighthouse and to Endlessfog. No Winga takes the sea lane from Saltwater anymore.
- *(Worked out by Claude:)* the first black dot stands on the Great Cluster, which the lore says is mostly inhabited by Wingas. The second is on the hut that his own sketch gives to tribe #3; which tribe it is, is Q24, and T20 has the answer.
- *(Worked out by Claude, as in T16:)* the straight flights count one circle for about every 100 km: Wingarest to Tastyleaf is 10, which is 5 days, and Otherside to Endlessfog 6. On the two longer legs, the Great Cluster to Cruro and Cruro to Tastyleaf, a Winga is on the wing for two days or more without a stop.

**The days that change,** next to T16 (T19 made some of them shorter still): Tastyleaf is nearer to everybody but Triangle and Endlessfog.
- **Tastyleaf:** Sanbi 13 to 10 days, Forway 16 to 13, Waterfall 14 to 7, Tolerideme 16 to 7, Wingarest 16 to 5, One Way Camp 18 to 7, Old Fuhrair 20 to 17. Triangle goes from 15 to 16, and Endlessfog from 13 to 14.
- **Endlessfog:** one circle less to most towns, and two to Triangle, so a day less to about half of them. Sanbi stays at 6 days and Forway at 9.

**Applied** (*Embassies & Guilds.md › Cross-Kingdom Courier Services*; *City.md › Cruro › Cruro Tribes*, and *Wingarest › The Great Cluster*)
```
* Letters to Tastyleaf fly from Wingarest, with two rest stops on the way: the Great Cluster, and the Half-Cruro Guest Hut in Cruro, on tribe #9's "island". No Winga takes the coast there. (See World Lore Q&A › Travel, T18.)
* Tribe #9 has a close connection with the Half-Cruro guild, and it is their job to maintain the Winga rest stop, in order to connect to Tastyleaf. (See World Lore Q&A › Travel, T18.)
* Between Endlessfog and Otherside they take a more direct route, with a stop by the lighthouse on the way, Foggy Point's. (See World Lore Q&A › Travel, T18.)
* They have a close connection with the Half-Cruro guild, and it is their job to maintain the Winga rest stop, in order to connect to Tastyleaf. (See World Lore Q&A › Travel, T18.)
* Wingas with mail rest here on the way between Wingarest and Tastyleaf. (See World Lore Q&A › Travel, T18.)
```

---

## T19. Winga mail by Tofame, and the castle's mood to Tolerideme

**Deovandski's words** (2026-12-26, word for word, with a picture of the map: dashes over the lake from the unnamed village by circle 73, towards Tolerideme and to Waterfall)
> Wingas will take a more direct path so no rest stop near circle 60 instead make a rest stop at Tofame and the wingas will fly direct from the umnanned vilage near circle 73.  Next stop is Totame then straight into Tolerideme. From Tofame it will also fly straight into Topame and from that into Waterfall City. 
>
> With that said no wingas will fly north of 65. Tolerideme will have a output connection to Bahyumk village in the most direct manner and it's basically used by the Tolerideme embassy and the kingdom to know the current castle mood and prep for it.

**What it means for a letter:**
- From Forway a Winga follows the road to circle 73, and then flies straight: the unnamed village, Tofame, Totame, Tolerideme, or from Tofame to Topame and Waterfall. The three villages are rest stops.
- *(Worked out by Claude:)* "north of 65" is read as all the roads around Bahyum: from circle 65 up to Bahyum, from there to Tolerideme, and over the lake to Waterfall. The road between Tolerideme and Waterfall stays open to them.
- The way between Bahyum's village and Tolerideme is only for the castle's mood. *(Worked out by Claude:)* Bahyum still has no embassy, so any other letter for it waits at the nearest one, Tolerideme's (Q20). The straight flight counts 5 circles, as in T16, so the news is 3 days old when it lands.

**The days that change:** everybody who writes by way of Forway is 1 to 3 days nearer to Tolerideme, Waterfall, Wingarest, One Way Camp and Tastyleaf. From Forway: Tolerideme 7 to 5 days, Waterfall 6 to 5, Wingarest 8 to 6, One Way Camp 10 to 8, Tastyleaf 13 to 11.

**Applied** (*Embassies & Guilds.md › Cross-Kingdom Courier Services*, and *Villages.md › Bahyum*)
```
* From Forway to Tolerideme and Waterfall they take a more direct path: straight from the unnamed village near the road to Tofame, and from there by Totame into Tolerideme, or by Topame into Waterfall. No Winga with mail takes the road north of there. (See World Lore Q&A › Travel, T19.)
* Tolerideme has a connection of its own to Bahyum's village, in the most direct manner. It is basically used by the Tolerideme embassy and the kingdom, to know the current castle mood and prepare for it. (See World Lore Q&A › Travel, T19.)
* Wingas fly the castle's mood straight to Tolerideme, whose embassy and kingdom prepare for it. (See World Lore Q&A › Travel, T19.)
```

---

## T20. The Half-Cruro Guest Hut moves, and is the Winga rest stop

**Deovandski's words** (2026-12-26, word for word)
> On the Half-cruro rest stop, have it re-use the hallf-cruro guest hut. Also move the guest hut to X 3029 and Y 495 so that island is Half-cruro tribe and guest hut. the most properous "island" in the cruro land.

**What it means:**
- The rest stop in Cruro (T18) is the Half-Cruro Guest Hut, and no hut of its own. The Guest Hut moves there on the map, from X 2968, Y 548. The guild's boat ties up at it, as before (T11).
- *(Worked out by Claude:)* "Half-cruro tribe" is read as tribe #9: *City.md* says it works well with Half-Cruro, and the Guest Hut is kept with its blessing. His sketch had tribe #3 on this "island" and tribe #9 in the west, so the two change places in the layout of Cruro, and tribe #3 has the hut in the west now.
- No letter changes its days.

**Applied** (*City.md › Cruro › Cruro Tribes*, and *Half-Cruro Guest Hut*; `content/world-map.json`)
```
* Their land is the most prosperous "island" of Cruroland. The Half-Cruro Guest Hut stands on it. (See World Lore Q&A › Travel, T20.)
* It stands on tribe #9's "island", and it is the Winga rest stop too, on the way to Tastyleaf. (See World Lore Q&A › Travel, T20.)
```

---

## T21. From Sanbi and Forway down to the boats by land

**Deovandski's words** (2026-12-26, word for word, of the proposal for where the world's roads meet a city's streets, which has a road from Sanbi's south gate down to the landing by Saltwater)
> Definitely in the right direction! Approved

**What it means:**
- From Sanbi's south gate a road goes down to the landing by Saltwater, at circle 291, where the boats to Triangle, Ganyrami Bay and Northpoint leave. The list of paths (T17) had that stretch down as sea, because the circle is on the water.
- *(Worked out by Claude:)* the same goes for Forway and circle 123, where the boat to Triangle leaves: the road starts at Forway's south-east gate, and circle 123 stands on dry land on the map.
- No trip changes its days, its cost or who can take it, and no letter its days.

**Applied:** `"ashore"` in `content/travel.json`, and `content/paths.json` made again.

---

## T22. Letters fly on at night, and the Wingas' pouch

**Deovandski's words** (2026-12-26, word for word)
> One thing that we should tweak is that wingas still fly at night. The idea of the rest stop is that the same letter can be exchanged to another winga and that keeps on flying. That's the whole point of the resting stops, so that people are there to help exchange the letters around to keep it going. And one winga can hold multiple letters. Exact number varies because of what is being written or what is on the pouch, but if you look at the illustration for it, you can see that there's a pouch on its belly and that's how it carries stuff.

**What it means:**
- A rest stop is where a letter changes Wingas. The one that brought it rests, and another flies on with it, by day and by night. This replaces Claude's proposal on the Vraki Atlas that the Wingas sleep at the stops at night with their letters.
- One Winga carries several letters. How many has no fixed number.
- *(Worked out by Claude:)* no letter changes its days. It is still two road circles a day (T13), now counted as a day and a night, and Vol 3's letter from Sanbi to Forway still takes 3 days. The daily departure at Sunnulow (Q19) is an embassy's. At a rest stop a letter doesn't wait for it.
- *(Worked out by Claude:)* on the straight way to Tastyleaf (T18) the same Winga has to fly for more than a day: about a day and a half from Wingarest to the Great Cluster, and about two and a half days on each of the next two legs, to the Half-Cruro Guest Hut and to Tastyleaf. There is nowhere to exchange a letter in between.
- The pouch is on the back: the belly in his words is settled by his answer to Q25.

**Applied** (*Embassies & Guilds.md › Cross-Kingdom Courier Services*)
```
* At the rest stops, people are there to help exchange the letters: a letter goes on with another Winga, so it keeps on flying, at night too. (See World Lore Q&A › Travel, T22.)
* One Winga can hold multiple letters, in the small pouch on its back. The exact number varies with what is written and what else is in the pouch. (See World Lore Q&A › Travel, T22.)
```
In `content/travel.json` they are two lines of `"keeps"`, `relay` and `pouch`.

---

## T23. The bunk on a Shared Boat, and who is protected

**Asked** (2026-12-27, for the Sinoi the Fisherman project): Does every Shared Boat have a bunk and the crew's protection, or only the Half-Cruro guild's?

**Deovandski's answer** (2026-12-27, word for word)
> 1) every shared boat has a bunk. Crew protection comes with the Half-Cruro guild (or private boat.) there is a bit of less chance of bandit on shared wagon as often adventures and guards to happen to usw it too.

**What it means:**
- A traveller on a Shared Boat has a bunk every night on the water. Before this, the World Lore had everybody sleep on deck there (T5). The deck is left for whoever has no bunk.
- A Shared Boat has no crew protection. The Half-Cruro guild's boat has its crew's (T11), and a Private Boat has more, its adventurers and guards.
- A Shared Wagon has no guards of its own either, but bandits come a bit less often. How much less is each game's own.
- *(Worked out by Claude:)* the bunk is part of the seat's fare, as it is on a Private Boat, so no trip costs more or less.

**Applied** (*Economy.md › Travel › Ways to Travel*)
```
* Every Shared Boat has a bunk. (See World Lore Q&A › Travel, T23.)
* Crew protection comes with the Half-Cruro guild's boat or a Private Boat, not with a Shared Boat. (See World Lore Q&A › Travel, T23.)
* There is a bit less chance of bandits on a Shared Wagon, because adventurers and guards often happen to use it too. (See World Lore Q&A › Travel, T23.)
```
and (*Nights on the Road*), in place of T5's line:
```
* There is a campfire along every road on land, free for anyone; on the water, every Shared Boat has a bunk, and whoever has none sleeps on deck. (See World Lore Q&A › Travel, T5.) (See World Lore Q&A › Travel, T23.)
```
In `content/travel.json` the Shared Wagon has `"water_bunk"` and `"fewer_bandits"`.

---

## T24. What the roads are made of

**Asked** (2026-12-31, on Vraki Atlas's GitHub, [issue 141](https://github.com/Deovandski/vraki-atlas/issues/141), question 7): "What are the main roads between the towns made of?" (a: "Dirt everywhere, but sand in the desert and rock in the mountains."; b: "Dirt everywhere."; c: "Some main roads are paved. Say which.")

**Deovandski's answer** (2026-12-31, word for word)
> 7) roads between kingdoms and forway are paved. Everything else is as (a) describes.

**What it means:**
- *(Worked out by Claude:)* the roads between the kingdoms and Forway are the kingdom routes of T1. So Gandew's road is paved as far as Flatland and sand after it, and the road from Forway past Bahyum to Tolerideme isn't paved.
- What they are paved with isn't said. Vraki Atlas has cobblestone, as a guess.
- The dirt roads in volumes 1 and 3 are the ones around Sanbi's villages, so they stay as they are.

**Applied** (*Economy.md › Travel › Fares by the Circle*)
```
* The roads between the kingdoms and Forway are paved. Everything else is dirt, but sand in the desert and rock in the mountains. (See World Lore Q&A › Travel, T24.)
```

---

## G1. Game-only travel

These stay in *Sinoi the Fisherman*, not in the World Lore: the road's energy (half a bar a circle), the odds of encounters and how each way and an Egua change them, the Merchant's Wagon and the merchant hearts, Danger sense, grilling a fish, the roads Sinoi himself never takes (#777) (since 2026-12-31 he "can travel past the road Forway <-> Tolerideme if Bahyum castle is not moody", #1174) and Fork Point left off his map (#1019). So does how Sinoi gets to Cruro: only by a Private Boat or the Half-Cruro guild's boat, and no longer with a merchant or on his own Egua (Deovandski, 2026-12-31, #1175: "Merchants don't really go there often enough for this to make sense and neither it makes sense for Sinoi to go there with his Egua."). For everybody else, T10 stays as it is. So does how Sinoi befriends the Half-Cruro guild (Deovandski, 2026-12-26: "Whose hearts count: Its own five hearts" and "How he earns them: Two good turns a week, and the road"; T11). The Merchant's Wagon stays free through Waterfall, the merchant paying the elevator (Deovandski, 2026-12-22, the project chat, asked "Merchant's free ride: it stays free through Waterfall, with the merchant paying the elevator. Keep that?": "yes."). The planner shows the danger of the land on the way from the map's Danger types instead (bandits, nature and the Hash band).

---

## Questions for Deovandski

Each answer the planner uses until you answer is marked "Proposed" on the page (with the question's number), and is the game's number where the game has one.

**Deovandski's answer to Q1 to Q11** (2026-12-22, word for word, the project chat, to the list of the eleven with their suggested answers)
> Proposal numbers looks good.

So each of Q1 to Q11 is answered as suggested. Where the suggestion offered a choice (Q4), it is the one the list sent to him suggested: the game's numbers, so the game and the lore match.

**Q1. The main roads.** Are the main roads (3 pearls a circle) the six the game uses: Forway–Sanbi, Sanbi–Waterfall, Waterfall–Tolerideme, Forway–Flatland, Forway–Deltacross and Deltacross–Freeish? *Suggested: yes. Forway–Bahyum–Tolerideme would be the seventh if Bahyum counts as a kingdom route; the game leaves it out because Sinoi doesn't go there.*

**Answered** (2026-12-22): as suggested. The six roads are the main roads; Forway–Bahyum–Tolerideme is not.

**Q2. Walking.** Is walking free with an extra night every other circle (Forway to Sanbi, 6 circles: 9 days on foot)? *Suggested: yes, the game's numbers. Across water a walker takes the Shared Boat at its fare.*

**Answered** (2026-12-22): as suggested. Applied in T3.

**Q3. The Private Wagon.** 1.6 times the Shared Wagon's fare per traveller, plus 8 pearls a circle for the party's escort, with a bunk every night? *Suggested: yes. On the main road from Forway to Sanbi that is about 29 pearls a traveller plus 48 for the escort, between the pearl tier and Economy.md's aquamarine "well protected/guarded travel" on a long trip.*

**Answered** (2026-12-22): as suggested. Applied in T3.

**Q4. Riding one's own Egua.** The game halves the fare for a child Egua's rider and charges an adult's nothing. *Suggested: in the lore, riding your own Egua on land is free (no seat to buy) and the rider pays the boat on water circles; but keeping the game's numbers is simpler for the two to match. Which?*

**Answered** (2026-12-22): as suggested. The game's numbers: half the fare with a child Egua, none with an adult. Applied in T4.

**Q5. A night's price.** Pearl tier: the game charges 10 pearls a night, the Vraki campaign about 5, and Deltacross's Two Pearl Hostel 2. The better tiers cost one ball of their tier (an amethyst, an aquamarine, a sapphire), and a better road inn 1.5 times the town price. *Suggested: 10 pearls for the pearl tier, as in the game, and the rest as written.*

**Answered** (2026-12-22): as suggested. 10 Pearls for the pearl tier. Applied in T5.

**Q6. Food.** 3 pearls a day per traveller on the road? *Suggested: yes, the middle of the campaign's 2 to 5.*

**Answered** (2026-12-22): as suggested. Applied in T6.

**Q7. Off the roads.** 30 Km a day off the roads, free, and a place within 45 Km of a road circle sits on it? *Suggested: yes.*

**Answered** (2026-12-22): as suggested. Applied in T7.

**Q8. The Deltacross ferry.** Which roads cross the river at Deltacross (and pay the ferry)? *Suggested: the roads from the north bank (Forway, Minala) to the south (Freeish, Triangle), so the ferry is added on those trips.*

**Answered** (2026-12-22): as suggested. The north bank's roads to the south bank's pay the ferry, and the planner adds it to the total. Applied in T8.

**Q9. Changing roads at a shared circle.** Where two roads share circles (like the two deep blue circles north of Sanbi), may a traveller change from one road to the other there, without going into town? *Suggested: yes, but only when it saves a day; otherwise the planner keeps to one road, as the route table does.*

**Answered** (2026-12-22): as suggested. Applied in T2; the planner already changes roads only when it saves a day.

**Q10. The campaign's pace knob.** The lore now counts a circle as a day. Should the Vraki West March campaign keep its 1, 2 or 3 days a circle as a DM's table rule on top? *Suggested: yes: the lore's day is its "Fast"; the planner there offers the knob.*

**Answered** (2026-12-22): as suggested. The campaign keeps its knob; the planner there offers it.

**Q11. Public or Behind The Scenes.** The planner sits on the Interactive World Map, which is public, while *Economy.md* (and so its Travel section) is Behind The Scenes. *Suggested: keep the rules in Behind The Scenes and the planner public, like the map's road circles.*

**Answered** (2026-12-22): as suggested. The rules stay in Behind The Scenes and the planner stays public.

**Q12. Waterfall's elevators.** Which trips pay the elevator's 20 Pearls a person (City.md), and who? *Suggested: a trip pays it when it goes through Waterfall between the upper city (the roads to Tolerideme and Wingarest) and the lower city (the roads to Sanbi and Cruro), each traveller 20 Pearls; a walker takes the Cliff Walk for free; a trip that starts or ends in Waterfall pays nothing; an Egua rides along with no charge until the World Lore gives an Egua's weight.*

**Answered** (2026-12-22): yes, as suggested, with the stairs taking longer (and, in the game, costing energy). His words and the Cliff Walk's times are in T9.

**Q13. Shared Wagons to Aldemeri and Cruro.** T10 is about boats. Is there no Shared Wagon to Aldemeri or Cruro either? *Suggested: yes, for the same reasons. Today it changes nothing on the map: every road to Cruro is on the water, and no road goes to Aldemeri.*

**Answered** (2026-12-26, on a card in the project that asked "Should the no-shared-boat rule also cover wagons and walkers?"): he chose "Yes, both", which the card explained as "No Shared Wagon goes to Aldemeri or Cruro either, and a walker needs a Private Boat to reach Cruro. The website planner already works this way." Applied in T10.

**Q14. Walkers.** A walker crosses the water by the Shared Boat (T3). With none to Aldemeri or Cruro, does a walker need a Private Boat to get there, and go by the ocean to Tastyleaf? *Suggested: yes. The planner does so until he answers, marked "Proposed".*

**Answered** (2026-12-26): yes, by the same choice as Q13. Applied in T10.

**Q15. Forway to Tastyleaf.** The planner takes the fewest days. With the Shared Boat off the Cruro swamps, that is now the road by Flatland and Hifuna (24 circles), and by Sanbi and the ocean it is 31. Does the Shared Wagon run through Hifuna? *Suggested: no, Hifuna is too dangerous, so shared travel to Tastyleaf always goes by Sanbi and the ocean. Until he answers, the planner still takes the fewest days.*

**Answered** (2026-12-26): yes, it avoids Hifuna. His words are in T12.

**Q16. The Half-Cruro boat's price.** 8 pearls a circle, or 5 for the closest friends (T11): does each traveller pay it, or the party once? *Suggested: each traveller, like a seat on any other boat. A Private Boat for one traveller is 16 pearls a circle, so a friend pays half, and the closest friends pay what a Shared Boat's seat costs (5).*

**Answered** (2026-12-26, word for word)
> Each traveler... unless we're talking about a group of travelers renting a boat or a wagon for themselves...  This feature is more for another game that we have not yet made. If it's a shared boat, yes.

Applied in T11.

**Q17. The Half-Cruro boat.** Three things the Sinoi the Fisherman project suggested, for him to rule on:
- Does the boat have a bunk every night and the crew's protection, as a Private Boat does? *Suggested: yes, as that project's proposal page said, though it wasn't one of his picks. `content/travel.json` has the bunk, marked "proposed".*
- Does it tie up at Sanbi's Old Wharf and at the Half-Cruro Guest Hut in Cruro? *Suggested: yes. Old Wharf is "used chiefly by smaller boats", and the guild keeps the Guest Hut.*
- City.md names a "Sanbi/Tastyleaf Half-Cruro guild", but the map has no place for it in Tastyleaf. Does it have a house or a landing there, and where? *No suggestion: the place is his to pick.*

**Answered** (2026-12-26, word for word, one answer to each)
> If it's a shared boat, then yes. Except private boat comes with security with adventures/guards etc which greatly reduce danger.

> Sure

> If there's docks written in the lore, then add it near the docks, towards Cruros

The lore has them: *City.md › Tastyleaf › Tastyleaf Docking (#5)*, "The main way people get in and out of Tastyleaf". Applied in T11, and the house in *World Map*, M36.

**Q18. Shared travel to Hifuna itself.** T12 keeps shared travel from going through Hifuna. Does a Shared Wagon or Shared Boat go to Hifuna at all, for someone whose trip ends there? *Suggested: no, since only adventurers, people getting banned and Forway guards go there. Until he answers, the planner still offers it.*

**Answered** (2026-12-26, on a card): he chose "No, private only". Applied in T12.

**Q19. When the Wingas leave.** In Vol 3, Chapter IV, the guard at Sanbi's embassy says "The next Wingas will leave at Sunnulow. They should receive by the end of Gannday." Does every embassy send its Wingas once a day, at Sunnulow, so that a letter handed in later waits for the next day? And does a letter always land by the end of its last day? *Suggested: yes to both. Until he answers, `content/travel.json` has it as "proposed", and a game that counts whole days doesn't need it.*

**Answered** (2026-12-26, on a card that asked "Make the last two Winga mail guesses official?", this one and Q21): he chose "Only the daily departure", which the card explained as "Wingas leave once a day at Sunnulow, but storms or snow can delay them. I'd propose by how much."

**Applied** (*Embassies & Guilds.md › Cross-Kingdom Courier Services*)
```
* Every embassy sends its Wingas once a day, at Sunnulow. A letter handed in later leaves the next day. (See World Lore Q&A › Travel, Q19.)
```

**Q20. A place with no embassy.** Can somebody send Winga mail from a place with no embassy, or get it there, such as Cruro or a village? *Suggested: yes, at the same speed. Wingas "recognize People's faces and places" (Fauna.md), and in Vol 3, Chapter VI, Eiri tells Arukia to send one when she gets to Long Bridge, a village with no embassy on the map.*

**Answered** (2026-12-26, on a card that asked "Can Winga mail reach places with no embassy, like Cruro?"): he chose "Only between embassies", which the card explained as "A letter to a village waits at the nearest embassy town, and somebody has to pick it up there." Applied in T13. Eiri's line in Vol 3 stays as published: from Long Bridge, the nearest embassy is Forway's, 3 circles away.

**Q21. Bad weather.** Does a storm or snow hold a Winga up? *Suggested: no, so that the days between two embassies are always the same, in every game.*

**Answered** (2026-12-26, on the same card as Q19): he chose "Only the daily departure", so storms or snow can delay them.

**Q22. How long a storm holds a letter up.** Asked on a card on 2026-12-26: "How long can storms or snow hold up a letter?", with "One day at most", "One day for each storm" and "Until the sky clears".

**Answered** (2026-12-26): he chose "One day for each storm", which the card explained as "Every spell of bad weather costs one day, so long trips add up. Sanbi to Forway takes 3 days, and 6 at the very worst."

The weather comes from the date (Vraki Atlas, `weather/`), so a storm holds the same letter up in every game. He watched that weather on the Atlas first, and approved it on 2026-12-27: "Odds are good." Since then these days are part of the rule in every game. *(Worked out by Claude:)* a Winga is held up on a day with a storm or snow at noon on the stretch it would fly, and never two days in a row.

**Applied** (*Embassies & Guilds.md › Cross-Kingdom Courier Services*)
```
* Storms and snow can hold a Winga up: each one costs a letter a day. (See World Lore Q&A › Travel, Q21.)
```

**Q23. The rest stops.** Which rest stops do the Wingas have along the main roads (T15)? *Suggested: one so that there are never more than two road circles, a day's flight, from one to the next. The road inns, the lighthouses, the villages and the Sunpathing Towers are most of them, and a small Winga Rest, named after the sixth floor of every embassy (Embassies & Guilds.md), stands where the road has nothing. He was asked with a picture of the map.*

**Answered** (2026-12-26, first on a card that asked "Use these 44 rest stops for the Wingas?": "Let me change some first", and then with his changes, word for word in T16). Read as a yes to the ones he didn't change. They are `"rest_stops"` in `content/travel.json`: 38 stops, of which 7 are new Winga Rests, by circles 60, 82, 87, 154, 185, 225 and 311.

With no way through Cruro, letters to Tastyleaf went along the east coast, which had no rest stops, and Claude proposed six there. He replaced that way and its stops with a flight through Cruro (T18), so there were 40 stops. With T19 there are 41: Tofame, Totame and Topame came in, and the Winga Rest by circle 60 and the unnamed village by circle 15 went, because no Winga passes them anymore.

**Q24. The tribe with the Winga rest stop.** Which tribe keeps the rest stop in Cruro (T18)? His dot is on the hut his sketch gives to tribe #3, one of the oldest, in a constant power struggle, while *City.md* says it is tribe #9 that works well with Half-Cruro. *Suggested: tribe #3, where the dot is, beside #9.*

**Answered** (2026-12-26, in his words in T20): the island is the Half-Cruro tribe's. That is read as tribe #9, the one that works well with Half-Cruro and gave the Guest Hut its blessing.

**Q25. The Wingas' pouch.** Does a Winga wear its pouch on its belly or on its back? In T22 he says "there's a pouch on its belly", from the illustration. In the illustration (*Guards/Forway Winga and Big Winga.png*) the pouch is on the back, and what is on the belly side is Forway's round emblem, on the same strap. Vol 3, Chapter IV, has it on the back too: "taking out the envelopes from the Winga's small back pouch". *Suggested: on its back, as published.*

**Answered** (2026-12-26, on a card that asked "Does a Winga wear its letter pouch on its back or belly?"): he chose "On its back", which the card explained as "The lore says back, as the illustration and volume 3 already show. Nothing published changes." Applied in T22.

**Q26. Hiding from a letter.** Can Sinoi hide from his debts where there is no embassy? Letters wait for him at the nearest embassy (Q20). The loan sharks' threat and Forway's guards don't wait: they find him anywhere. *(Asked on the game's GitHub, [issue 1176](https://github.com/Deovandski/Sinoi-the-fisherman/issues/1176), question 5.)* *Suggested: they find him anywhere, as now, or Cruro would be a way out of every loan. The other choice was "They have to wait too".*

**Deovandski's answer** (2026-12-31, word for word)
> 5) b. Make it official that sinoi has to receive the letter (Forway officials can be paid to deliver the letter and the sender is notified.) This adds a better "hiding away" mechanic.

**What it means:**
- A threat or a warning that comes by letter waits like any other letter, until the person it is for receives it.
- *(Worked out by Claude:)* "make it official" is read as a rule for everyone who gets Winga mail, not only for Sinoi. The sender is the one who can pay an official to bring the letter to wherever the person is, and is notified once it is delivered.
- What the official costs and how long it takes isn't said. Each game has its own number until he rules on it.

**Applied** (*Embassies & Guilds.md › Cross-Kingdom Courier Services*)
```
* The person a letter is for has to receive it. Until then it waits at the embassy. (See World Lore Q&A › Travel, Q26.)
* Forway officials can be paid to deliver a letter, and the sender is notified. (See World Lore Q&A › Travel, Q26.)
```

It is `"received"` and `"delivered"` under `"keeps"` in the mail rule, in Vraki Atlas's `world/travel.json`.
