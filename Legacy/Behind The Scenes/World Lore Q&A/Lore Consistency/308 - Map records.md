# #308 Map records

Asked and answered 2026-12-17, in the chat. Issue: https://github.com/Deovandski/HusbandOutWorld/issues/308

| # | Asked | His answer | Applied |
|---|---|---|---|
| 1 | City-map numbers on the map file that don't match the lore's (#n): Old Wharf and Ungady's factory still "#?" in Kingdoms after M18; two #1s in Ganyrami; Tastyleaf's and Triangle's embassies numbered where the lore's #1/#2 are other places; Flatland's geysers numbered 3, 2, 1 against the Market, the Resort and the Docker. | The lore's numbers win: M18 applied in Kingdoms (Old Wharf #8, Ungady's factory #9), and the map's "n" fields renumbered from the lore headings. | Kingdoms › Sanbi; `content/world-map.json`: the numbers that clashed with the lore's, or with each other, taken off (the geysers, Ganyrami's two, Tastyleaf's and Triangle's embassies). |
| 2 | Sundeath to Sweetlake: 7 circles recorded as decided, while M15 still marked it as the AI's reading for him to confirm. | 7, confirmed; the Q&A note closes (the campaign table's 8 is the one to change). | World Map Q&A › M15. The Vraki campaign's Maps/README.md already says 7. |
| 3 | Unconfirmed placements, with three misfits: Cloud Maker Camp on the summit's rim, The Biggest Catch 12 px (about 9 km) from the fountain, Shore Cast Inn filed under Flatland though it sits on the road. | Fix the three misfits: Cloud Maker Camp moves to the mountain's foot, The Biggest Catch beside the fountain, Shore Cast Inn filed under the road (Land.md). Every other placement stays flagged for his X/Y picker. | `content/world-map.json`; Places to Sleep › positions; Shore Cast Inn moved, word for word, from City › Flatland to Land › Lukewarm. |
| 4 | Follow-up: the numbered lore places with no map point. | Place a first pass. | `content/world-map.json`; World Map Q&A › M22. |
| 5 | Follow-up: the lore names two Freeish farms "Carbeyland" (#2 and #11). Is one of them meant to have another name? | "Keep both. There's a fight in between them with who actually is called Carney and and both sides refuse to bend the knee" ("Carney" read as Carbeyland). | Kingdoms › Freeish › Carbeyland (#2). |

