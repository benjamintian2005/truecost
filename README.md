# TrueCost

**A Claude skill that finds the lowest *real* cost of a product, not the lowest sticker price.**

Ask Claude "What's the cheapest way to get a PS5 Slim?" It checks US stores in your own
Chrome browser, weeds out wrong items and overpriced resellers, looks for cashback and
coupons, and tells you where to buy and what you'll really pay.

- **No API keys**
- **No server and nothing to host**
- **One text file:** [`SKILL.md`](skills/truecost/SKILL.md)

## Why not just search?

Checking "PlayStation 5 Slim disc console" on December 24, 2026 showed the problem:

| Store | First price shown | The catch |
|---|---|---|
| Best Buy | $934.00 | Small print says "More options from $629.99" |
| Walmart | $899.00 | "Options from $839.99" |
| Target | $649.99 | "Check stores", with no add-to-cart button |
| eBay | $392.00 plus $96.39 delivery | The photo advertises $25-30 faceplates, from a seller with 0% feedback |

The first price was rarely the whole story. TrueCost tells Claude how to look past it.
These are search-page prices, not a full TrueCost result, and they will have changed.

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
- Not yet benchmarked against other shopping tools

## License

MIT
