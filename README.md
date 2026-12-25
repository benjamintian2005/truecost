# TrueCost

**A Claude skill that searches big stores and eBay, checks the listings, and finds the lowest price worth trusting.**

Ask Claude "What's the cheapest way to get a PS5 Slim?" It hunts through US stores, open-box
shelves and overseas marketplaces, looks for coupons and cashback, drafts offers to sellers,
and tells you where to buy and what you'll really pay.

- **Checks before it recommends:** right model, in stock, seller rating, returns and signs of a fake
- **Compares the delivered cost:** sales tax, shipping, duty, fees and missing parts
- **No API keys**
- **Nothing to host**
- **Never buys anything for you**

| It looks at | How |
|---|---|
| Live store prices, open-box and used | Claude in Chrome |
| Amazon prices and price history | CamelCamelCamel and ShopSavvy |
| Coupons and cashback | Minty, GotCashback, CashbackMonitor, Slickdeals |
| Discounted gift cards | GotCashback |
| Imports, with duty and fees added | AliExpress, Mercari Japan through Buyee, others |
| Negotiation | Works out the most to bid and drafts the offer for you to approve |
| Real cost | A tested calculator with tax rates for all 50 states and DC |

## Does it work? A 30-product audit

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="benchmark/savings-dark.png">
  <img alt="Bar chart of savings by product. TrueCost was cheaper than the best of four big stores on 21 of 30 products and tied on 9. All 30 together cost $6,200 instead of $6,955, or 11% less." src="benchmark/savings-light.png">
</picture>

The list of 30 products was written before any price was looked up. Each was compared with the
cheapest new price at Amazon, Walmart, Best Buy **or** Target on December 24 and 25, 2026.

| New items, delivered with tax | Cheaper on | Total cost | Saved |
|---|---|---|---|
| **All 30** | **21, tied on 9** | **$6,955 to $6,200** | **$755 (11%)** |
| Round 1: 12 drawn at random, used to improve the skill | 9 of 12 | $2,922 to $2,595 | $327 (11%) |
| Round 2: the other 18, with rules fixed first | 12 of 18 | $4,033 to $3,605 | $429 (11%) |
| All 30, only sellers that take returns | 10 of 30 | $6,955 to $6,558 | $397 (6%) |

Against Amazon alone, on the 24 items it had new, TrueCost was cheaper on 17 and cost 17% less.

### How much should you trust this?

**The prices were live when checked, but the savings depend on eBay and on how much seller risk you
accept.** These checks tried to break the result:

| Check | Result |
|---|---|
| Only sellers with 1,000 or more ratings | Cheaper on 13 of 30, saves 8% |
| Only sellers that take returns | Cheaper on 10 of 30, saves 6% |
| Both | Cheaper on 9 of 30, saves 5% |
| Without eBay | **Cheaper on 0 of 30** |
| Different mix of products (resampled 10,000 times) | Overall saving between 6% and 16% |
| Did adding tax and shipping change which vetted offer won? | **No, not once in 30** |
| Calculator against a separately written version | 20,000 random orders, no differences |
| Tax rates against the Tax Foundation's table | All 51 match |
| Winning listings opened again on December 25 | 3 of 3 still live at the same price. eBay then stopped responding, so the other 18 weren't rechecked. |

The value is in searching eBay and rejecting bad listings. The calculator is accurate, but it
matters mostly for cheap items, imports and discounts, as in the beanie example below.

**Not proven yet**
- **That the skill does this on its own.** The author's assistant guided these searches and also
  wrote the skill. The [blind test](benchmark/blind_test.md) is ready but hasn't been run.
- **That the items are genuine.** Nothing was bought. In 12 of the 21 wins the cheapest seller
  takes no returns, and a maker's warranty may not apply.
- **Coupons, cashback, imports and the three shopping servers.** None were used in this audit.

**Also keep in mind**
- TrueCost searches the same four stores, so the worst it can do is tie.
- Since version 3.3, the skill leads with the safer offer when a riskier seller saves too little. That
  would turn 5 of the 21 wins into alternatives: Switch 2, Instant Pot, LEGO, Levi's and KitchenAid.
- It covers two days of prices at Christmas.
- Amazon prices came from a tracker and can be days old. It had no price for 6 items.
- Some cheaper listings, such as AirPods Pro 3 at $179, couldn't be checked and count as ties.

### What it refused

On 12 of the 30 products, a cheaper-looking offer failed a check: wrong model, poor or unknown
seller, out of stock, an old price or signs of a fake. For example:
- Ray-Ban Wayfarers at $60 to $65, about a third of the usual price for an often-faked brand
- A $260 "Artisan Series" mixer whose title never says KitchenAid
- A $22.49 Hydro Flask that was a display model
- Cheaper Kindles, headphones, vacuums and watches that were older or smaller models

### Compared with ShopSavvy

Round 1 also used the first five results on ShopSavvy's free website, with prices seen since
November. Its apps and connector weren't tested.

| Result | Products |
|---|---|
| TrueCost was lower | 5: Bose, Sonos, Garmin, Theragun, Instant Pot |
| Same price | 1: Kindle |
| ShopSavvy's lower price wasn't for a new, matching item you could buy | 3: LEGO at $29.99 was "As-is, Incomplete", the Xbox at $799.99 was sold out, and the Keurig was a different model |
| Not clear | 1: Sony at $119 from an unfamiliar store that wasn't checked |
| No recent price | 2: Hydro Flask, Samsung T7 |

ShopSavvy answers in seconds, while TrueCost takes much longer because it opens and checks
listings. Google Shopping and Capital One Shopping weren't tested.

Every price, seller rating and rejected offer is in [`benchmark/data.json`](benchmark/data.json).
Recalculate with `python3 benchmark/summarize.py` and `python3 benchmark/stress.py`.

## When the calculator matters

A Carhartt A18 beanie on December 24, 2026, with Texas's average sales tax as the example:

| Offer | Sticker price | Real cost |
|---|---|---|
| Carhartt, discontinued color | **$11.99** | Can't be bought: that color is sold out |
| Walmart, third-party seller | $17.98 | about $27.02, with estimated shipping under the $35 minimum |
| **Carhartt, most colors** | $19.99 | **$21.63**, with free shipping for a free loyalty account |

The highest sticker price was the cheapest real option. Waiting for the usual $11.99 winter
sale would bring it to $12.97. Run it yourself, with nothing to install but Python 3.9 or newer:

```bash
python3 skills/truecost/scripts/cost.py examples/beanie.json
```

It handles clothing tax exemptions, states that tax shipping, free-shipping minimums,
multi-packs, import duty, stacked discounts, and how much to bid on a "Best Offer" listing.
Unconfirmed savings never lower the real cost.

## Real test: PS5 Slim with disc drive

Run on December 24, 2026, during a shortage. Sony's US list price was $649.99.
Used was allowed if in good condition. Prices are before tax.

**Best price found that could be ordered: $629.99**, a Best Buy open-box unit graded
Excellent, with all parts included. The first price Best Buy's search showed was $934.00.

| Store | First price shown | What TrueCost found |
|---|---|---|
| **Best Buy** | $934.00 | That was a reseller. Best Buy's own new unit was $649.99 but unavailable. **Open-box Excellent was $629.99 and could be added to the cart.** |
| Target | $649.99 | Out of stock on the product page |
| Walmart | $899.00 | "Options from $839.99", still well above list price |
| GameStop | $679.99 | Pre-owned, and unavailable on the product page |
| PlayStation Direct | $549.00 refurbished, $649.00 new | Both unavailable |
| eBay | $649.99 used | Console only. The best match with a controller, free returns and a well-rated seller was $684.98 delivered. |

- **Not counted:** cashback. Portals listed 2% for Best Buy, but some exclude consoles.
- **Not confirmed:** the shipping charge, which wasn't shown before checkout.
- **Buy or wait:** buy the open-box unit if you want one now. If you can wait, watch for
  Sony's $549 refurbished model to come back.

This is one product on one day, not proof that TrueCost always wins. Amazon was blocked in
Chrome, so it wasn't checked directly. The run was guided by hand using version 1.0 of the
skill, and what it missed became version 1.1. Later versions have been tested on parts of the process, not on this item.

## Does importing save money?

Sometimes. A spot check of the 8BitDo Ultimate 2 Wireless controller on December 24, 2026:

| Where | Price |
|---|---|
| Amazon, used | from $43.07 |
| Amazon, new | $59.99 |
| Mercari Japan through Buyee, new | about $52, before proxy fee, shipping and duty |
| AliExpress | $67.22 from a reseller. The official store showed $561.38, probably a placeholder. |

Used from a US seller won. That's why TrueCost adds import costs before recommending
anything, and looks overseas mainly for unbranded goods and Japan-only items.

## Install

You need Claude and the [Claude in Chrome](https://claude.ai/chrome) extension.

**Claude Code**

```
/plugin marketplace add benjamintian2005/truecost
/plugin install truecost@truecost
```

Start it with `claude --chrome` so it can use your browser. The plugin also connects three
free shopping servers: ShopSavvy, GotCashback and Minty. See [Privacy](#privacy).

**Claude app:** zip the `skills/truecost` folder and upload it as a skill, if your plan
and organization allow it. To add the shopping servers, go to Settings, Connectors, Add custom
connector, and enter any of these:

- `https://api.shopsavvy.com/mcp`
- `https://mcp.gotcashback.com`
- `https://mcp.minty.com/mcp`

They are optional. The skill still works without them.

**Other AI assistants:** give it the `skills/truecost` folder, or paste in `SKILL.md`. Without Claude in Chrome,
the assistant will rely on web search, so prices may be less current.

## Use

- "What's the cheapest way to get a PS5 Slim? Used is fine if it's good quality."
- "Find the lowest real cost for AirPods Pro. I have Amazon Prime and my ZIP is 90210."
- "Should I buy a Steam Deck now or wait?"

## How it works

```mermaid
flowchart LR
    A[Set the target price] --> B[Search US stores]
    A --> C[Search overseas]
    B --> D[Check seller, stock and condition]
    C --> D
    D --> E[Find coupons and cashback]
    E --> F[Calculate real cost: tax, shipping, duty, fees]
    F --> G[Three picks, a receipt, and now or wait]
```

Savings are labelled **confirmed** or **possible**, because discounts often cancel each
other. Only confirmed savings count toward the final cost.

## Safety

TrueCost is instructed never to buy, sign in or enter payment details. It asks before adding
to a cart to test coupon codes, and before sending an offer. It skips security checks, and it
won't use counterfeits, fake eligibility or other dishonest tricks.

## Privacy

The three shopping servers are run by other companies, not by this project. When they are
connected, product and store names from your request may be sent to them, and their links may
earn them commission. You can turn any of them off in Claude Code with `/mcp`.

## Limits

- Tax uses state averages unless you give your exact rate. It's an estimate, not tax advice.
- Rates and store shipping rules were checked on December 24, 2026, and will go out of date
- For US buyers only
- The three shopping servers follow their published setup, but haven't been tested with this skill
- Import duty rules change often, so check the total before you pay
- Some stores may be blocked in Chrome. Amazon was in testing, so its prices come from trackers.
- Store layouts change, so check the final price before you buy.
- The audit has real gaps. See [how much to trust it](#how-much-should-you-trust-this).
- Without eBay, it found nothing cheaper than the big stores. eBay may stop responding after many pages.

## Development

```bash
python3 -m unittest discover -s tests
```

Tax rates and store shipping rules live in [`data/us.json`](skills/truecost/data/us.json), with
their sources and the date they were checked. Updates are welcome.

## License

MIT
