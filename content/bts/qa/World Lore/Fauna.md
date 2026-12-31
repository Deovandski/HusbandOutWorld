# Fauna: abridgement Q&A (proof of work)

- **Raw (Legacy):** `Legacy/Behind The Scenes/World Lore/Fauna.md` (unchanged)
- **Abridged (website):** `content/bts/World Lore/Fauna.md`
- **Issue:** #103

Every question asked of the author and his answer (word for word), every gap filled from elsewhere in Legacy (with its source), every discrepancy and how it was settled, and what was left out. Source order: (1) the author's decision, (2) the published novels, (3) the rest of Legacy.

**Polish (the author's standing instruction, 2026-11-22: "Polish grammar, typos always."):** the descriptions and fact lines were then polished for grammar and typos (e.g. "Butcher cut meat" → "Meat cut by a butcher", "Freish" → "Freeish", "Hippothamus" → "Hippopotamus").

**How this one was abridged:** the nature docs (Fauna, Flora, Beasts) all follow one template, so each entry was restructured into the same readable layout, with the author's wording kept: the Isekai History as a short description, then a list of facts (Inspired by, Habitat, Tastes like, Food, Intelligence, Reproduction, Interface, Skills, and any other fields), then the products under "Economic value" with their pictures. "Scientific History" is labeled "Inspired by". Empty values ("None", "-", "See above") and the Website Description (the public text, already shown on the page) are left out. Documentation Notation and Distance Cost Tier stay as written. Every picture in the doc is kept.

---

## Questions for the author

Status: **open** until answered. Asked as one batch on 2026-11-22 and answered the same day.

### N1. Monica or Monika? (answered)
- **Asked:** 2026-11-22
- **Legacy text:** Fauna: "Monica"; Beasts: "Monica Swarm"; Science - Nari Gels: "Monika Sight".
- **Why:** Which spelling is right? I can make the website consistent.
- **Answered:** 2026-11-22
- **Answer (verbatim):**
  > Monica is the right one, but some people, usually freeish and around it, also spell it out with K instead.
- **Change to the abridged text:** Monica everywhere in the abridged text (Beasts' swarm now says "Monica butterflies"); the Monica entry adds "some people, usually in and around Freeish, spell it Monika". The Nari Gels list keeps "Monika Sight" (the Freeish spelling).

### N2. Egua loads (answered, and decided the same day)
- **Asked:** 2026-11-22
- **Legacy text:** Gait table: "5km @ ~10% Load (Max Load of ~90 kilos)", "~20% Load (Max Load of ~180 kilos)". Tamed Child Egua: "smaller loads (~0.4x load ~ 240kg.)". Economy spreadsheet: "Egua Cargo Pull Limit 150 kg", an adult Egua weighs 900 kg.
- **Why:** How do these fit? (Is the % of the Egua's 900 kg body weight it can carry on its back, with 150 kg the cart it pulls? And is a child's 240 kg 0.4 of an adult's 600 kg?)
- **Answered:** 2026-11-22
- **Answer (verbatim):**
  > I did this without any AI research back in the day trying to base it off horses... Do the research and make a formal proposal to streamline line this calculation. And % of the egua was meant to put into perspective how much weight was the egua pulling... More weight, more strain. Going faster, more strain as well.
- **Change to the abridged text:** The proposal is in `content/bts/qa/World Lore/Fauna - Egua load proposal.md`. His decision and what it changed are under "N2 answer: the Egua load rule", below.

### N3. Legunia: desert or lower plains? (answered)
- **Asked:** 2026-11-22
- **Legacy text:** Isekai History: "Natural birds found in the deserts." Habitat: "Lower plains".
- **Why:** Both (deserts and lower plains)?
- **Answered:** 2026-11-22
- **Answer (verbatim):**
  > dessert most of their life, approaches lower plains for breeding season.
- **Change to the abridged text:** "Birds native to the deserts, where they spend most of their lives; they come down to the lower plains for the breeding season."

---

## Gaps filled from other Legacy sources

None.

## Discrepancies

Settled in N1, N2 and N3, and the Ptaina question below.

### N2 answer: the Egua load rule
- **Asked:** Option A (pack Eguas only) or B (carts everywhere), and should the strain rule appear on the Egua entry? See [Fauna - Egua load proposal.md](Fauna%20-%20Egua%20load%20proposal.md).
- **Answered:** 2026-11-22
- **Answer (verbatim):**
  > N2: We can have both. Some roads they can use carts others not. Plus there are other fees into shipping not discussed like protection fee, insurance, profit etc that will cover the gap now that shipping is less expensive as the éguas can pull a lot more when pulling carts.
  >
  > So from distance cost tier it is basically the same as we can explain the cost away, and we're just updating the calculations that led to that tier calculation.
- **Change to the abridged text:** the Egua entry gets a "Load and strain" section (the strain rule, the gait table as the 10% and 20% columns, and the 0.4 rule for children), since the author is "updating the calculations". The Economy shipping note explains both pack and cart routes and the extra fees (see the Economy Q&A).
- **Made official** (2026-11-22, the author: "Also for egua load with the new calculation."): `content/fixes.json` adds the strain rule under the raw gait table and the new child loads to the raw Tamed Child Egua note. The `Formulas - Economy.xlsx` spreadsheet (150 kg of cargo) can't be corrected on the website; the Economy note explains it as pack cargo.
- **Superseded:** Tamed Child Egua, "~0.4x load ~ 240kg": the strain rule gives a child ~360 kg of body weight, ~36 kg comfortable on its back and ~72 kg at most, so the abridged line points to Load and strain instead of 240 kg.

### Ptaina reproduction
- **Legacy text:** Ptaina › Reproduction: "Tens of Sanbies per year." (the same line as the Sanbi entry)
- **Asked:** Is it copied? How many Ptaina a year?
- **Answered:** 2026-11-22
- **Answer (verbatim):**
  > And for Ptainas. It was supposed to say "hundreds of Ptainas per year but most become food for other fish along the way"
- **Change to the abridged text:** "Hundreds of Ptainas per year, but most become food for other fish along the way."
- **Made official** (2026-11-22, the author: "Make that official for ptainas."): the raw note's display is corrected in `content/fixes.json`.

## Left out on purpose

- The Website Description of each entry (the public text, already on the page).
- Empty values ("None", "-", "--", "See above", "See Item Visual Reference").

## Documentation notes (2026-11-23)

The doc's own notes (Documentation Notation, and Distance Cost Tier where the doc has one) were still showing the raw text; now abridged.
- "See Races / Beasts / Fauna" pointers → links to those pages; "See Economy Calculator for Prices" → "Prices: see Economy".
- Distance Cost Tier gets the same one-line explanation as Nari Gels (from the author's NB1 answer, content/bts/qa/World Lore/Science - Nari Bombs.md), then this doc's tiers as written.
- Polished: "Fauna/Beats" → "fauna or beasts"; "butchers" → "butcher"; "specially" → "especially".

## Sinoi the Fisherman Q&A (2026-12-04, Q6)

Documentation Notation gets one line: any fauna, fish included, can mutate into a Hash variant, more rarely the farther from Hifuna. Also added to the raw notes. Source: the author's answer, word for word, in `Legacy/Behind The Scenes/World Lore Q&A/Sinoi the Fisherman.md` (issue #169). The "(See World Lore Q&A › Sinoi the Fisherman, Qn.)" pointers are dropped in the abridged text, as with Vol 4 Draft 2.

## Sinoi the Fisherman Q&A (2026-12-04, P4, P5, Q5)

Documentation Notation gets one line: fish are caught young, adult or legend; young is about half an adult. The game's own numbers for legends (150% to 200%) stay in the game. Source: the author's answers, word for word, in `Legacy/Behind The Scenes/World Lore Q&A/Sinoi the Fisherman.md` (issue #172). Grammar is polished in the abridged text only ("less balls" reads "fewer balls").

## Sinoi the Fisherman Q&A (2026-12-06, D5)

Fihi gets one line: it is also called Wozeefish, a name that alludes to the Wozen (the author's ruling on issue #178, word for word in `Legacy/Behind The Scenes/World Lore Q&A/Sinoi the Fisherman.md`, D5). Also added to the raw notes. "Meat akin to catfish" in the Website Description is a comparison and stays as written. Polished in the abridged text only: "long nose look" reads "long-nosed look".

## Sinoi the Fisherman Q&A (2026-12-06, Q7)

Sanbi and Fihi each get their adult size (40 to 90 cm; 80 to 300 cm). The other approved facts (water, day and night, seasons, places) wait for each fish's own entry. Source: the author's approval of the game's fish facts on issue #177 (*"All makes sense to me, and tracks to lore. Approved."*), recorded with the full table in `Legacy/Behind The Scenes/World Lore Q&A/Sinoi the Fisherman.md` (Q7). Also added to the raw notes.

## Sinoi the Fisherman Q&A (2026-12-06, Q7 follow-up and P6)

The author answered four follow-up questions (saved word for word in the Q&A file, Q7):
- Documentation Notation gets the legend rule: 150% to 200% of an adult as the norm, with some being the legend of legends, like the True Sanbi King.
- Sanbi and Fihi get day and night and their seasons, with the game's bite numbers ("With the numbers").
- A new category, "Fish Awaiting a Full Entry", holds short entries for Sabala, Dock Sanbi, Karkoi, Bagnazu and Magatum ("Short entries now"). They are not abridged yet, so the website shows the raw text. They have no Website Description on purpose: nothing about them was public on the blog, so they stay Behind The Scenes.
- Prices: only Karkoi and Bagnazu came out within range of the Economy spreadsheet and of market value, so only those two carry a price line. The analysis is in the Q&A file.

The same day the author settled what the price analysis turned up: Sabala 1 to 2 Pearls, Dock Sanbi 1 to 4, Magatum 10 to 400, and an adult Sanbi reaches 110 cm (was 90). All four are in the Q&A file (Q7), word for word.

## Sinoi the Fisherman Q&A (2026-12-10, P13, issue #233)

Thirty new fish, full entries for Sabala, Dock Sanbi, Karkoi, Bagnazu and Magatum, and a Food Chains section. The author approved them all as written. They are not abridged: the website shows their raw text, which is already written as finished entries. Each has a Website Description, his approved website text, so it shows in Public like the other Fauna entries; the rest is Behind The Scenes. Food Chains is a note about the doc, like Documentation Notation, so it stays first and Behind The Scenes. The holding category "Fish Awaiting a Full Entry" is gone. Source: `Legacy/Behind The Scenes/World Lore Q&A/Sinoi the Fisherman.md` (P13).

## Sinoi the Fisherman Q&A (2026-12-12, Q15)

The author set how fast Winga mail travels (saved word for word in the Q&A file, Q15): half the days a traveller takes on the road, about two road circles a day, and at least a day for a letter. The abridged Winga paragraph gets the same sentence.

## Sinoi the Fisherman Q&A (2026-12-18, P19)

Bait for the game (Deovandski/Sinoi-the-fisherman#938). The author approved the bait lines and answered three questions (saved word for word in the Q&A file, P19): Grubs is the name, Grubs are sold everywhere, and every roe is bait except Tainhamu Roe. The abridged Fihi, Sanbi and Ptaina Fish Roe lines get the same sentence as the raw text. Hotasol, Tobilula and Dock Sanbi Bait aren't abridged, so the website shows their raw text. Source: `Legacy/Behind The Scenes/World Lore Q&A/Sinoi the Fisherman.md` (P19).

## Fauna, Flora and Beasts Q&A (2026-12-21, L22, issue #455)

The Rakili lives in the Flatland Lakes too, and the Food Chains' "Desert ponds" covers both the Midridge Ponds and the Flatland Lakes: the Rakili chain and the Barina in both, Culuim in the Midridge Ponds only (L10). Source: the author's answer, word for word in `Legacy/Behind The Scenes/World Lore Q&A/Fauna, Flora and Beasts.md` (L22). Rakili and Food Chains aren't abridged, so the website shows their raw text.

## Fauna, Flora and Beasts Q&A (2026-12-21, issue #449)

The Habitat lines of Winga/Pink Winga, Legunia, Barina, Wozen, Piratu and Sanbi now follow the author's map rulings (L4, L5, L8, L10, L11, L12, L13 and L15 in `Legacy/Behind The Scenes/World Lore Q&A/Fauna, Flora and Beasts.md`), and his answer on Piratu, word for word there as L21 ("yes" to "only at its mouth by Deltacross, never upstream"). The raw notes carry the rulings with their pointers; the abridged Habitat lines of Winga/Pink Winga, Legunia, Barina, Wozen and Sanbi say the same without them. Piratu isn't abridged, so the website shows its raw text.

## Lore Consistency Q&A (2026-12-21, #415 Q8, issue #454)

Ptaina's size in its picture is about 45 cm long, roughly, as the arrow in the picture marks: the author's answer, "45cm, roughly.", saved word for word in `Legacy/Behind The Scenes/World Lore Q&A/Lore Consistency/415 - Heights.md` (Q8). The ruler's ~54 cm and the ~34 cm height read with it are dropped. Also changed in the raw notes. The alt text for Fihi now gives the 55 cm its size line gives.

## Sinoi the Fisherman Q&A (2026-12-22, P23)

The Fihi is also found, fewer, sometimes, in the Tolerideme Sea: the author's "yes" on the game's issue Deovandski/Sinoi-the-fisherman#996, and his answer of 2026-12-22, "The game needs to obey the world lore always, if there is something discrepant we will need to fix on HusbandOutWorld", both saved word for word in `Legacy/Behind The Scenes/World Lore Q&A/Sinoi the Fisherman.md` (P23). The abridged Habitat line gets the same sentence as the raw text. Also changed in the raw notes.

## Sinoi the Fisherman Q&A follow-up (2026-12-22, P23, issue #491)

The Fihi lives in the Tolerideme Sea, not only "also found, fewer, sometimes": asked "City.md says most people catch Fihi on the Buhraies Plains: should the Tolerideme Sea be a home water (main, full bite rate) rather than "also"?", the author answered "Yes for Fihi.", saved word for word in `Legacy/Behind The Scenes/World Lore Q&A/Sinoi the Fisherman.md` (P23). The abridged Habitat line now says it also lives in the Tolerideme Sea, where most people catch their Fihi (City.md › Flatland › Abandoned Docker (#3): "Most people catch Fihi on the Buhraies Plains instead"). Also changed in the raw notes.

## Lore Consistency Q&A (2026-12-22, #533)

Both Monica and Monika are official, and Monika is the scientific spelling (replaces N1's "the right one"). The Ptaina gets its size and price, and the Sanbi and Fihi their prices, from Sinoi the Fisherman. Source: the author's answers, word for word, in `Legacy/Behind The Scenes/World Lore Q&A/Lore Consistency/533 - Lore sync.md`. Also changed in the raw notes.

## Fauna, Flora and Beasts Q&A (2026-12-31, L26)

The Winga gets a "Sounds like" line after Habitat, with when it is quiet. Source: the author's answers, word for word, in `Legacy/Behind The Scenes/World Lore Q&A/Fauna, Flora and Beasts.md` (L26). The same facts are in the raw notes, with their pointers.
