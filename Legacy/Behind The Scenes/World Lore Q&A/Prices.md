# Prices: World Lore Q&A

On 2026-12-26 Deovandski set how prices work in Vraki, while asking for the travel costs to be shared with every game through [Vraki Atlas](https://github.com/Deovandski/vraki-atlas). This file keeps his words, what the World Lore already said about it, the research he asked for, and what the AI (Claude) suggested where he left a number or a list open, with his answer.

Every World Lore line added from this file ends with "(See World Lore Q&A › Prices, P#.)" or "Q#.", so it can be traced back here. The website leaves these pointers out.

**Deovandski's words** (2026-12-26, word for word; he dictates)
> Another thing that I want you to bring over is the cost system for shared wagon and boat travel.,. If you have not done so already. That cost will basically remain the same and only really update every 100 years probably....
>
> The idea here is that Forway has a stronger control on the inflation to make sure that it's very small and steady. Some of the idea here is that it's similar to the way Japanese companies set prices and how public expectation of prices are in.... That's going to be a core feature of how prices are handled where a lot of the basic goods and services barely changes in price. And then you have stuff that can go more dynamic so that Forway is not seen as too oppressive. It's kinda like a dual economy system, And that's where the comparative advantage comes into play to ensure the stability of the prices and of the economy and overall system. But there's also capitalistic things on top of that.

**And later the same day** (word for word, the part about the World Lore)
> Also do research on something that resembles that and similar type of economies for us to better adjust the overall price boards, behavior of the economy, etc... You can create an artifact if the prices have to move and we are now classifying the good between the two types and things like that. But if everything already kind of makes senses and there's a good basis that you can just formalize this system around, then you can just go ahead and do it and submit the PR.

No price in the World Lore had to change for this. The prices it gives are the ones of the 1000s A.G., the century of the novels.

## Contents

| # | Topic | Status |
|---|---|---|
| P1 | Basic goods and services barely change in price | Ruled; applied |
| P2 | Wagon and boat fares: about every 100 years | Ruled; applied |
| P3 | Other goods are more dynamic | Ruled; applied |
| P4 | Comparative advantage keeps it stable | Ruled; applied |
| Q1 | How much a steady price goes up | Answered (2026-12-26): as suggested; applied |
| Q2 | Which goods and services are steady | Answered (2026-12-26): as suggested; applied |
| Q3 | When the prices are updated | Answered (2026-12-26): as suggested; applied |
| Q4 | Who pays when a steady good costs more to make | Answered (2026-12-26): as suggested; applied |
| Q5 | What happens in a bad year | Answered (2026-12-26): as suggested; applied |
| Q6 | The Two Pearl Hostel's 2 Pearls | Answered (2026-12-27); applied |
| Q7 | What a spent Nari Stone sells for | Answered (2026-12-27); applied |

---

## P1. Basic goods and services barely change in price

**Applied** (*Economy.md › Prices › Steady Prices*)
```
* Forway has a strong control over inflation, to make sure that it is very small and steady. (See World Lore Q&A › Prices, P1.)
* Prices follow the public expectation of what they are, and a lot of the basic goods and services barely change in price. (See World Lore Q&A › Prices, P1.)
```

---

## P2. Wagon and boat fares: about every 100 years

**Applied** (*Economy.md › Travel › Fares by the Circle*)
```
* What the Shared Wagon and the Shared Boat cost basically remains the same, and is only updated about every 100 years. (See World Lore Q&A › Prices, P2.)
```

The fares themselves stay as they were ruled: 3 Pearls a circle on the kingdom routes, 5 on every other road (Travel, T1). `content/travel.json` is unchanged, and Vraki Atlas reads it.

---

## P3. Other goods are more dynamic

**Applied** (*Economy.md › Prices › Dynamic Prices*)
```
* Other goods can be more dynamic, so that Forway is not seen as too oppressive. It is kind of a dual economy, with capitalistic things on top. (See World Lore Q&A › Prices, P3.)
```

---

## P4. Comparative advantage keeps it stable

**Applied** (*Economy.md › Prices › Dynamic Prices*)
```
* Comparative advantage comes into play to ensure the stability of the prices, of the economy and of the overall system. (See World Lore Q&A › Prices, P4.)
```

---

## What the World Lore already said

- *Embassies & Guilds.md*, the Winga couriers: Forway holds the price at 1 Pearl to send a letter to any embassy.
- *Laws and Treaties.md*, Prosperity Treaty, Section 6: a comparative advantage comes with a ceiling price and a minimum quota, and is renewed every five years.
- Section 7: every year during Paulin, the kings and city representatives discuss Economic Health at the Forway Palace.
- Section 9 (705 A.G.): essential goods are managed by Forway, with subsidies funded with taxpayer money.

---

## Research: real economies like this one

Research by Deovandski and Claude, 2026-12-26. None of this is lore. It is why the suggestions below are what they are.

| Where | What happened | What Vraki takes from it |
|---|---|---|
| Japan | A popular ice pop went from 60 to 70 yen in 2016, its first rise in 25 years, and [its maker apologized in an ad](https://www.philstar.com/entertainment/2026/06/16/2535442/apologizing-price-increase-after-25-years). In 1999, [about half of what households buy barely changed in price](https://www.carf.e.u-tokyo.ac.jp/old/pdf/workingpaper/fseries/F408.pdf). Train, bus and taxi fares, electricity and gas [need the government's approval](https://www.caa.go.jp/policies/policy/consumer_partnerships/price_measures/utility/utility_charges_001), and the rest is a market. | The model he named: expected prices, and controlled fares beside free ones |
| Britain, 1840 to 1918 | [One penny](https://en.wikipedia.org/wiki/Penny_Post) for a letter, [whatever the distance](https://en.wikipedia.org/wiki/Uniform_Penny_Post) | The Winga letter at 1 Pearl; one price can hold for generations |
| United States, 1886 to 1959 | [A Coke cost a nickel for over 70 years](https://www.npr.org/sections/money/2012/11/15/165143816/why-coke-cost-a-nickel-for-70-years). The ads had taught everybody the price, and the machines took one coin. Inflation ended it. | People hold a price in place as much as a law does, but only while inflation is small |
| England, from the 1200s to the 1800s | [The Assize of Bread and Ale](https://en.wikipedia.org/wiki/Assize_of_Bread_and_Ale): the price of a loaf stayed, and its weight fell when wheat got dear | Q5, a smaller portion in a bad year; and beer beside bread in Q2 |
| Egypt, 1989 to 2024 | [Subsidized bread stayed at 5 piastres a loaf](https://www.ifpri.org/blog/egypt-increases-price-of-subsidized-bread-for-the-first-time-since-1989-implications-for-nutrition-and-food-security/), then went to 20. By then the state paid 96% of its cost, and loaves had become smaller. | Q4, tax money; and Q1, because a price that never moves gets very dear to keep |
| China, the 1980s | [The same good had a plan price and a market price](https://en.wikipedia.org/wiki/Dual-track_price_system). A truck was [20,000 yuan at one and about 35,000 at the other](https://en.wikipedia.org/wiki/Profiteer_(Daoye)), and people with connections lived off the difference. | Q2: a good is steady or dynamic, never both |
| Rome, 301 | Diocletian set [a highest price for over a thousand goods, wages and freight](https://en.wikipedia.org/wiki/Edict_on_Maximum_Prices), with death as the penalty. It wasn't kept, and seems to have been out of force by 305. [One account](https://www.econlib.org/diocletian-the-roman-empire-and-forever-failing-price-controls/) says that goods disappeared from the markets. | Few goods, and never a ceiling without a quota and money behind it (P4) |
| Europe, about 1520 to 1640 | [The Price Revolution](https://en.wikipedia.org/wiki/Price_revolution): 1 to 1.5% a year was enough to be remembered as one | Q1: a tenth in 100 years is about 0.1% a year, less than a tenth of that |

---

## Questions for Deovandski

**Answered** (2026-12-26, on a card that asked "Make the suggested price rules official for steady goods?"): he chose "Yes, all of them", which the card explained as "A tenth more every 100 years, one update day, tax money covers losses, smaller portions in bad years, and the six steady foods become lore." The services of Q2 were in the message beside the card. The words of the World Lore lines below are the AI's, from the suggestions he approved. They are in *Economy.md › Prices › Steady Prices*, and the games read the same rules in Vraki Atlas (`trade/trade.json`).

**Q1. How much does a steady price go up every 100 years?** *Suggested: a tenth, in whole Pearls, from the prices of the 1000s A.G.*

| In Pearls | 700s | 800s | 900s | 1000s | 1100s | 1200s | 1300s |
|---|---|---|---|---|---|---|---|
| A seat, a circle on a kingdom route | 2 | 2 | 3 | **3** | 3 | 4 | 4 |
| A seat, a circle on another road | 4 | 4 | 5 | **5** | 6 | 6 | 7 |
| Waterfall's elevator | 15 | 17 | 18 | **20** | 22 | 24 | 27 |

**Applied**
```
* Every 100 years, a steady price goes up by a tenth, in whole Pearls. The prices written here are the ones of the 1000s A.G. (See World Lore Q&A › Prices, Q1.)
```

**Q2. Which goods and services are steady?** *Suggested: what everybody eats and drinks every day (Greenbread, Tenderthrough, Domar Flour, Domar Beer, Lonllow and Purplebread), and the services nobody can do without (the seats of P2, the Winga letter, the Deltacross ferry, Waterfall's elevators, food on the road, pearl-tier inns and Nari Stones). The other goods are dynamic: Black Honey, Chitin, Copper, Dried Fish, Fanchaki, Fost Stone, Iron Ore, Tamed Sayna, Tastyleaf Leaves, Winga, Wood People and Wooly Cheese. A good is one or the other in every region, never both.*

**Applied**
```
* The steady goods are what everybody eats and drinks every day: Greenbread, Tenderthrough, Domar Flour, Domar Beer, Lonllow and Purplebread. (See World Lore Q&A › Prices, Q2.)
* The steady services are the ones nobody can do without: the seats on the Shared Wagon and the Shared Boat, Winga letters, the Deltacross ferry, Waterfall's elevators, food on the road and pearl-tier inns. Nari Stones are steady too. (See World Lore Q&A › Prices, Q2.)
* A good is either steady or dynamic, the same in every region, and never both. (See World Lore Q&A › Prices, Q2.)
```

**Q3. When are the prices updated?** *Suggested: all together, at the gathering of the first Paulin of a century (Prosperity Treaty, Section 7).*

**Applied**
```
* All the steady prices are updated together, at the Forway Palace's gathering in the first Paulin of a century. (See World Lore Q&A › Prices, Q3.)
```

**Q4. Who pays when a steady good costs more to make than it sells for?** *Suggested: Forway, with tax money (Prosperity Treaty, Section 9).*

**Applied**
```
* When a steady good costs more to make than it sells for, Forway pays the rest with taxpayer money. (See World Lore Q&A › Prices, Q4.)
```

**Q5. What happens to a steady good in a bad year?** *Suggested: the price stays, and there is less of it: a smaller portion, or it sells out.*

**Applied**
```
* In a bad year a steady good keeps its price, and there is less of it: a smaller portion, or it sells out. (See World Lore Q&A › Prices, Q5.)
```

**Q6. The Two Pearl Hostel.** A night at a pearl-tier inn costs 10 Pearls everywhere, and a bed at the Two Pearl Hostel in Deltacross costs 2 (*City.md*; Places to Sleep, Q51). Is the hostel an exception to the steady price? *Asked for the Sinoi the Fisherman project.*

**Answered** (2026-12-27, word for word)
> 2) yes.

**Applied** (*Economy.md › Travel › Nights on the Road*)
```
* The Two Pearl Hostel in Deltacross is the exception: a bed there costs 2 Pearls. (See World Lore Q&A › Prices, Q6.)
```
In `content/travel.json` it is `"exceptions"` under `"nights"`.

**Q7. Spent Nari Stones.** Do only fresh Nari Stones keep a steady price? Spent ones sold for the most in the kingdoms' five capitals (Sinoi the Fisherman, P9). *Asked for the Sinoi the Fisherman project.*

**Answered** (2026-12-27, word for word)
> 3) spent Nari stones needs to sell at half price of the fresh nari stones, with I believe a specific place do paying more for it because they make heavy use of it.

A fresh one costs an Amethyst, 50 Pearls (*Economy.md › Amethyst*), so a spent one sells for 25. Since the fresh price is steady, so is its half. This replaces the capitals' better price (P9 there).

**Which place pays more?** No doc names a buyer. The closest is *Badges & Embassies* (public): the embassies are built "using the same specialty-made nari-glass from the Forway City palace", and *Beasts.md* says that spent stones are "melted into alternative glass". That the nari-glass is made from spent stones is Claude's suggestion, and so are the prices on the card.

**Answered** (2026-12-27, on a card that asked "Which place pays more for spent Nari Stones, and how much?"): he chose "Forway, at 35 Pearls", which the card explained as "Forway melts them into the nari-glass of its palace and embassies. Everywhere else pays 25, half of a fresh one's 50."

He added right after: "In regard to spent Nari stones, also have Forway use for arts, decor etc. use Nari stones is a versatile component"

**Applied** (*Economy.md › Prices › Steady Prices*)
```
* A spent Nari Stone sells for half the price of a fresh one. (See World Lore Q&A › Prices, Q7.)
* Forway pays more for spent Nari Stones, 35 Pearls each, because it makes heavy use of them: they are melted into the nari-glass of its palace and of the embassies, and used for arts, decor and more. A used Nari Stone is a versatile component. (See World Lore Q&A › Prices, Q7.)
```
and (*Natural and Crafted Resources.md › Spent Nari Stone*)
```
  * Sold in bulk to be melted into glass. They sell for half the price of a fresh Nari stone, and Forway pays more, for the nari-glass of its palace and of the embassies, and for arts, decor and more: a used Nari Stone is a versatile component. (See World Lore Q&A › Prices, Q7.)
```
