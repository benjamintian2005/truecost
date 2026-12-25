# TrueCost

**A Claude skill that finds the lowest *real* cost of a product, not the lowest sticker price.**

Ask Claude "What's the cheapest way to get a PS5 Slim?" It checks US stores in your own
Chrome browser, weeds out wrong items and overpriced resellers, looks for cashback and
coupons, and tells you where to buy and what you'll really pay.

- **No API keys**
- **No server and nothing to host**
- **One text file:** [`SKILL.md`](skills/truecost/SKILL.md)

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
skill, and what it missed became version 1.1.

## Install

You need Claude and the [Claude in Chrome](https://claude.ai/chrome) extension.

**Claude Code**

```
/plugin marketplace add benjamintian2005/truecost
/plugin install truecost@truecost
```

Start it with `claude --chrome` so it can use your browser.

**Claude app:** zip the `skills/truecost` folder and upload it as a skill, if your plan
and organization allow it.

**Other AI assistants:** paste in the contents of `SKILL.md`. Without Claude in Chrome,
the assistant will rely on web search, so prices may be less current.

## Use

- "What's the cheapest way to get a PS5 Slim? Used is fine if it's good quality."
- "Find the lowest real cost for AirPods Pro. I have Amazon Prime and my ZIP is 90210."
- "Should I buy a Steam Deck now or wait?"

## How it works

```mermaid
flowchart LR
    A[Pin down the exact item] --> B[Check stores in Chrome]
    B --> C[Remove wrong items and bad sellers]
    C --> D[Find cashback, coupons, gift cards]
    D --> E[Calculate final cost]
    E --> F[Where to buy, and now or wait]
```

Savings are labelled **confirmed** or **possible**, because discounts often cancel each
other. Only confirmed savings count toward the final cost.

## Safety

TrueCost is instructed only to look. It doesn't add to cart, buy, sign in or ask for card
numbers. It skips robot checks. Chrome asks before Claude uses a new site, depending on
your settings.

## Limits

- US stores only
- Some stores may be blocked in Chrome. Amazon was in testing, so it falls back to web search.
- Store layouts change, so check the final price before you buy.
- Tested in full on one product so far, and not benchmarked against other shopping tools

## License

MIT
