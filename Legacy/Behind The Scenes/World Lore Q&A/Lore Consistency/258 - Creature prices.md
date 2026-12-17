# #258 Creature prices and protected status

Asked and answered 2026-12-17, in the chat. Issue: https://github.com/Deovandski/HusbandOutWorld/issues/258

| # | Asked | His answer | Applied |
|---|---|---|---|
| 1 | Nari Worms are protected by Forway/Blood law, yet their meat, jerky and eggs are priced as game. | Black market: keep the meat, jerky and eggs, with the entries saying they're black-market goods and the prices marked so. | Beasts › Nari Worms: meat, jerky and egg say they are black-market goods. Economy sheet, Beast Base Price Calculator: the block is headed "Nari Worms (black market)". |
| 2 | Flinga "Tamed" priced at 50,000, though no one has ever tamed one. | Not for sale ("--"), as the sheet does for Bruntos. | Beast Base Price Calculator: Flinga Tamed is "--" in every region. |
| 3 | Big Wingas are near extinct and costly, yet the egg cost 10, they were at home price in three regions, and their diet left out the meat their own entry mentions. | Rare prices and a meat diet: egg 500, tamed 5,000 (an Aquamarine and a Sapphire); Tolerideme/Wingarest the one home region, with shipping elsewhere; "and meat" in its Alimentation. | Beasts › Big Wingas › Alimentation adds "and meat". Beast Base Price Calculator: Tolerideme is home (no shipping); egg 500 and tamed 5,000 there (UOM "*1 Sapphire"); Freeish, Gandew and Sanbi add the shipping from Tolerideme. |
| 4 | Meat prices ran against each meat's desirability. | Swap the sheet: Wozen 5/kg, Sayna 15/kg. | Fauna Base Price Calculator: Wozen's and Sayna's base cost are set to 5 and 15. |
| 5 | Legunia meat "same price as Winga", but the sheet prices it 12 against Winga's 7. | Change the text: "Dearer than Winga: more meat per body, plus a stronger taste." | Fauna › Legunia Meat. |
| 6 | Sanbi's base price is 6 in the Fauna calculator and 5 in the Adventurer calculator. | 6 everywhere: the Adventurer row becomes 6. | BeastFauna Adventurer Calculator: Sanbi's City/Village Base Cost is 6. |
| 7 | Sundeath is in both the Freeish and the Gandew regions, so Sayna pays shipping into one of them. | A border city: Economy.md says it trades at home price in both; Sayna shipping into Freeish becomes 0. | Economy › Gandew Region adds the line; Fauna Base Price Calculator: Sayna's Freeish shipping is 0. |

The spreadsheet's cells were changed in place, and it recalculates when opened.
