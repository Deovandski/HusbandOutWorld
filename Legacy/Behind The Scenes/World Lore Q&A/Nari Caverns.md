# Nari Caverns: World Lore Q&A

On 2026-12-25 Deovandski asked for a way to navigate the caverns of the Nari Mountains, for an adventure type of game: "I also want you to build a cavern navigation system for the Nari Mountains.... This is something that's going to be used more for an adventure type of game, but it makes sense for us to build a pipeline for that since we're able to navigate around through the Vraki Atlas website."

The World Lore had the Nari Worms, the miners, the tremors and the Deep Hole Chamber, but nothing on where the ways in are or how the caverns join. The AI (Claude) drew a prototype with its guesses marked, and asked five questions. This file keeps each question as it was asked and his answer word for word (he dictates: "free-ish" is Freeish, "Sweet Lake" is Sweetlake).

Every World Lore line added from this file ends with "(See World Lore Q&A › Nari Caverns, N#.)" so it can be traced back here. The website leaves these pointers out.

---

## N1. The black holes are the cave mouths

**Asked:** Your world map has 15 black holes on the mountains around Blood. Are they the cave mouths?

**Deovandski's answer** (2026-12-25, word for word)
> For the first question, yes.

**Applied**
- `Land.md` › Nari Caverns: the black holes on the mountains around Blood are the ways in.
- `content/world-map.json`: the 15 mouths are points of interest on the Interactive World Map (`nari-mouth-1` to `nari-mouth-15`), placed by the AI on the holes of the map's picture. They have no names of their own, so each one says Cave Mouth.
- Not asked: the painted map has more holes like these on the mountains at its bottom edge.

---

## N2. The mountains join under Blood

**Asked:** Do the north and south mountains join under Blood, and can someone get down from the city?

**Deovandski's answer** (2026-12-25, word for word)
> Second question, yes..

**Applied**
- `Land.md` › Nari Caverns: the caverns of both mountains join under Blood, and there is a way down from the city. Where in the city it is, and what it looks like, isn't said.

---

## N3. The Deep Hole Chamber and the Queen

**Asked:** Where is the Deep Hole Chamber, and is the Queen really there or only a rumor? I put it deep under the south, five days from the nearest way in.

**Deovandski's answer** (2026-12-25, word for word)
> Third question. it's very deep inside at the core. Hard to reach, so to speak. And let's make it 8 days on average... People know it's true, but it's very hard to find. Because of the shape-shifting nature of it being so deep and hard to reach.

**Applied**
- `Land.md` › Deep Hole Chamber: it is very deep, at the core, and takes 8 days on average to reach. "Rumored" is gone from both of its lines: people know that it and the Queen are true, but the chamber is very hard to find.
- Read as: "it's true" covers the chamber and the Queen, since the question asked about both.

---

## N4. The tunnels change, and tremors are common

**Asked:** Do the tunnels change over time as the worms dig, or stay put? I kept them in place so people can learn the way, except that a tremor can block one for three days.

**Deovandski's answer** (2026-12-25, word for word)
> For the fourth question, yes, it will change. And we do have tremors as well, so we should make that official as being something that happens and it's rather common. Around blood and the surrounding terrain... A bit into free-ish around As well, and closer to Sweet Lake. Because the idea here is that the depths of the Nari Mountains and the worms digging around, those go like a tree branch as well that is not only vertical but also horizontal.

**Applied**
- `Land.md` › Nari Caverns: the tunnels change as the worms dig, and spread like the branches of a tree, down and sideways. That is why tremors are rather common around Blood and the terrain around it, a bit into Freeish, and closer to Sweetlake.
- The older line stays: too much noise irritates the worms and causes tremors too.
- How often a tunnel changes, and how long a tremor blocks one, are for a game to set. They aren't lore.

---

## N5. Who may go in

**Asked:** Who may go in? I let anyone use the mouths and miners use the city's side. The rest needs permission from the Nari Extraction Coordination Office.

**Deovandski's answer** (2026-12-25, word for word)
> In regards to who may go to the caverns, I agree that it can be anyone and everyone... Wood is the kind of place that it's not for the faint of heart.

**Applied**
- `Land.md` › Nari Caverns: anyone and everyone may go in, but the caverns are not for the faint of heart. Nobody needs permission from the Nari Extraction Coordination Office to go in. Harming a worm stays a crime (`Beasts.md` › Nari Worms).
- Read as: the sentence is about the caverns. He dictates, and "Wood" may stand for "But" or for Blood, so nothing is written about the city.
