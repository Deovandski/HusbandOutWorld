# #300 Which region each town belongs to

Asked and answered 2026-12-17, in the chat. Issue: https://github.com/Deovandski/HusbandOutWorld/issues/300

| # | Asked | His answer | Applied |
|---|---|---|---|
| 1 | The Economical Regions' text, the World Map's economy layer and the game disagree on who belongs where; many towns are in no region. | The text plus the game's picks: Economy.md lists every town, keeping the text's shared towns (Waterfall and Tastyleaf in Sanbi and Tolerideme, Sundeath in Freeish and Gandew) and taking the game's placements for the rest (Endlessboil, Sandwich → Sanbi; Bahyum → Tolerideme; Ganyrami, Cocona Island, Midridge → Freeish; Fuhrair, Old Fuhrair → Gandew; Cruro, Aldemeri, Hifuna in none). The map's economy layer is redrawn to match. | Economy › Economical Regions. `content/world-map.json` › economy: Waterfall added to Sanbi, Sundeath and Old Fuhrair to Gandew. |
| 2 | Characters files Arukia Long-Bridge and Emelia Lakeeye under "Forway Villages", while Villages.md puts Long Bridge, Lakeeye and Likenia in the Sanbi Region. | A Forway group: Villages.md gets a "Forway" group for the villages around the city (Long Bridge, Lakeeye, Likenia…), matching Characters' "Forway Villages". | Villages: Lakeeye, Likenia and Long Bridge moved, word for word, into a new "Forway Villages" group. |
| 3 | Steen: the lore prices it at 3 Pearls in the Freeish region, the game only from Sanbi. | The game follows P8: Sinoi the Fisherman adds Freeish to Steen's home regions; the lore stands. | Nothing here; tracked in Sinoi the Fisherman issue #893. |
| 4 | Follow-up on PR #388, after checking the redrawn regions over the map: Tastyleaf in the Tolerideme Region. | "remove Tolerideme control over Tastyleaf. Their region ends right at the cliff." (2026-12-17, in the chat) | Economy › Tolerideme Region: Tastyleaf taken out of the list. The map's Tolerideme outline is back to the GIMP file's, which ends at the cliff. |
| 5 | Follow-up on PR #388: Cruro and Aldemeri, cut out of the Sanbi Region by item 1. | "Give Sanbi control over Aldemeri and cruros as well." (2026-12-17, in the chat) | Economy › Sanbi Region: Cruro and Aldemeri added; only Hifuna is in no region. The map's Sanbi outline keeps both, as the GIMP file drew it. |
| 6 | Follow-up: the Rebula trio is filed under "Forway Villages" in Characters, but Rebula stayed in the Freeish Region in Villages. | "Forway Villages" | Villages: Rebula moved, word for word, into the Forway Villages group. |

