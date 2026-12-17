# #280 Soul energy sheets: recharge, reservoirs and the character sheets

Asked and answered 2026-12-17, in the chat. Issue: https://github.com/Deovandski/HusbandOutWorld/issues/280

The workbooks are `Legacy/Behind The Scenes/Spreadsheets/Formulas - Soul Energy.xlsx` and `Formulas - Soul Energy - Characters.xlsx`, patched cell by cell (charts and formatting kept), with the formulas recalculated on open.

| # | Asked | His answer | Applied |
|---|---|---|---|
| 1 | The ancient Buhraies and Lishies recharge slower than a strong human (4-8 and 1-5 a day vs Humans 3-40), against "bend soul energy to their will" and Q8 (tiers XV+ belonged to the ancient species). | Add a reservoir: the most soul energy a body can hold, apart from how fast it recharges. Recharge rates stay. | Race sheet, new row 64 "Reservoir (top tier)": Sorefaries VIII; Humans and Wozefaries IX (X only with nari stones, per #261); Darfaries X; Lishies XIV; Finaies XV; Buhraies and Fuhraies XVI, with a note in row 65. One line each in Races (Documentation Notation) and Science - Soul Energy (Recharge): a Buhraies fills its reservoir from shells, interfaces and harvested souls, not its own 4-8 a day. |
| 2 | Science - Soul Energy still says "a single Nari's worth" a day, after Q7 ruled the spreadsheet's 3-40. | Reworded, pointing to the per-race table. | Science - Soul Energy › Recharge: "Humans recharge 3–40 a day", with the per-race table. |
| 3 | Characters outside their race's range: Kozaku lifespan 500, Mimi recharge 60, Honati 1, Laramy 2. | Into range. | Characters workbook: Kozaku 350 (Forway G4), Mimi 150 (Flatland K5), Honati and Laramy 3 (Tolerideme Villages I5, J5). |
| 4 | Named characters with the placeholder lifespan 1, and some with no column. | Filled now (lifespan / recharge a day). | Itanema 85/6, Sinoi 95/8 (Sanbi Villages); Gamal 90/12, Naunet 85/10 (Sundeath); Jimmie 85/6, Kianna 82/5, Isabel 80/5, Brandi 80/4, Ariana 80/4, Amelia 80/4, Alford 80/5, Luny 85/6 (Tolerideme); Rimir 80/5 (Forway). New columns: Lofinghy 110/25 (Sanbi U), Lofingha 160/15 (Forway M), Perderhora 450/6 (Sanbi Villages I). |
| 5 | Monica, a butterfly, lives 50 years in the sheet. | Long-lived on purpose. | Fauna › Monica: Monicas live long by feeding on soul-rich corpses. The sheet keeps 50. |
| 6 | Every sheet is headed "FAUNA (HERBIVORES) AVERAGE". | Retitled. | Each sheet's header names its own group (RACE AVERAGE, FAUNA (CARNIVORES) AVERAGE, BEASTS (DEFENSIVE) AVERAGE…; the character sheets: CHARACTERS: SANBI and so on). |

**Also in these workbooks** (so the binary files change in one pull request): #282's spell costs and tier years, and #271 item 5, the Koalin's soul column moved from the herbivores sheet to Beasts (Defensive) (column K; the herbivores column J is left blank).
