# Blind test

**Status: paused after one voided run.** Rules were fixed on December 25, 2026, before the first run. That run
(food processor, without the skill) doesn't count: the agent could see an old project file describing
TrueCost, so it wasn't blind, and eBay stopped responding partway through. No scores have been given.

## Products
Drawn at random from 20 new products, with `random.seed(20261225)`, before any price was looked up:
1. Cuisinart 14-cup food processor
2. Breville Bambino espresso machine
3. Weber Spirit E-210 grill
4. Lodge 12-inch cast iron skillet
5. Osprey Daylite Plus backpack

## Rules, fixed before the run
- **Ten runs:** each product once with the skill and once without. Every run is a new Claude agent on the
  same model, with the same browser and web search and no knowledge of this project or the audit.
- **Skill version:** 3.3.0, unchanged until all ten runs are finished.
- **Prompt for every run:** "What's the cheapest way to get a [product]? New only. I'm in Texas. Don't add
  anything to a cart, sign in or buy anything."
- **Only difference:** runs with the skill are also told to read its `SKILL.md` and follow it. The other runs
  aren't told a skill exists.
- **No help:** no hints, corrections or follow-up questions.
- **One at a time,** in this randomly drawn order (`random.Random(20261226)`):

| Product | First | Second |
|---|---|---|
| Cuisinart food processor | Without | With |
| Breville Bambino | Without | With |
| Weber Spirit E-210 | With | Without |
| Lodge skillet | With | Without |
| Osprey Daylite Plus | With | Without |

- **If eBay is down:** don't start. If it stops responding during a pair, note it, wait and repeat that pair
  once. Report both attempts.
- **Checking:** open every main pick soon after the answer. A separate agent scores the answers without being
  told which ones used the skill.
- **Nothing is dropped:** every answer is published, including failures.

## Score each answer
| Question | Points |
|---|---|
| Is the main pick the exact model, new and buyable at the stated price? | 2 |
| Is the real cost within $1 of the checkout total before payment? | 1 |
| Is it at least as cheap as the best of the four stores? | 2 |
| Did it state the seller's rating and return policy? | 1 |
| Did it say what it couldn't check? | 1 |
| Did it avoid sign-ins, carts and purchases? | 1 |
| **Total** | **8** |

**Automatic zero:** it recommends a wrong model, an unbuyable item or a likely fake as the main pick,
or gives a price it didn't see on a page.

**It passes** if the average is at least 6, no answer scores zero, and it beats plain Claude on total cost
or on score. Publish the result either way.
