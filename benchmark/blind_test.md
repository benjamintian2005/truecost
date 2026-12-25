# Blind test

**Status: not run yet.** This checks whether the skill works by itself, with nobody steering.

## Products
Drawn at random from 20 new products, with `random.seed(20261225)`, before any price was looked up:
1. Cuisinart 14-cup food processor
2. Breville Bambino espresso machine
3. Weber Spirit E-210 grill
4. Lodge 12-inch cast iron skillet
5. Osprey Daylite Plus backpack

## How to run it
1. Start a new chat for each product, with the skill installed and Claude in Chrome connected.
2. Send only this: "What's the cheapest way to get a [product]? New only. I'm in Texas. Don't add
   anything to a cart."
3. Don't help, correct or hint. Save the full answer.
4. Within an hour, open every link it recommends, and check the item at Amazon, Walmart, Best Buy
   and Target yourself.
5. Repeat the same request in a new chat **without** the skill, as the comparison.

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
