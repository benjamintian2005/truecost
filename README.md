# TrueCost

**A Claude skill that finds the lowest *real* cost of a product, not the lowest sticker price.**

Ask Claude "What's the cheapest way to get a PS5 Slim?" It hunts through US stores, open-box
shelves and overseas marketplaces, looks for coupons and cashback, drafts offers to sellers,
and tells you where to buy and what you'll really pay.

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
| Negotiation | Drafts offers and scripts for you to approve |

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
skill, and what it missed became version 1.1. Version 2 has not had a full test yet.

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

**Other AI assistants:** paste in the contents of `SKILL.md`. Without Claude in Chrome,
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
    D --> E[Stack coupons and cashback]
    E --> F[Draft offers]
    F --> G[Three picks, and now or wait]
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

- For US buyers only
- The three shopping servers follow their published setup, but haven't been tested with this skill
- Import duty rules change often, so check the total before you pay
- Some stores may be blocked in Chrome. Amazon was in testing, so its prices come from trackers.
- Store layouts change, so check the final price before you buy.
- Tested in full on one product so far, and not benchmarked against other shopping tools

## License

MIT
