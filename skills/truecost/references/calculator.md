# Calculator input

Run `python3 scripts/cost.py offers.json` from the skill folder, or pipe the JSON in.
Only `offers` with a `price` each is required. Leave out what you don't know. Never invent it.

```json
{
  "state": "TX",
  "tax_percent": 8.25,
  "category": "general",
  "memberships": ["prime"],
  "list_price": 649.99,
  "wait_for_price": 549,
  "offers": [
    {
      "name": "Example store, open-box",
      "store": "Best Buy",
      "url": "https://example.com",
      "price": 629.99,
      "in_stock": true,
      "condition": "open-box, Excellent",
      "coupon": {"percent": 10, "min_spend": 50, "max": 40, "confirmed": false},
      "cashback": {"percent": 2, "confirmed": false}
    }
  ]
}
```

## Order
- `tax_percent`: the exact local rate, if known. Otherwise the state average is used.
- `category`: `general`, `clothing` or `exempt`. Use `general` for accessories, sports gear,
  costumes and protective gear, because clothing exemptions often leave them out.
- `memberships`: `prime`, `walmart+`, `target circle card`, `target circle 360`.
- `wait_for_price`: a realistic sale price backed by a dated past deal.

## Each offer
- `price`: total listing price before tax. For a 2-pack, give the pack price and `"units": 2`.
- `shipping`: the amount on the page, or 0 if it says free. Leave out if not shown. The script
  then uses the store's usual rule, or assumes $7.99, and marks the result with ~.
- `store`: Amazon, Best Buy, Carhartt, Dick's Sporting Goods, Kohl's, Lowe's, Macy's, Nike, Target
  or Walmart, to use the saved shipping rules.
- `marketplace`: true if another seller ships it, so the store's shipping rule won't apply.
- `import_duty_percent`, `import_fees`: only if not already in the price.
- `other_fees`: proxy, handling or buyer fees.
- `missing_parts`: cost to replace a missing controller, charger or cable.
- `no_sales_tax`: true for a private local sale.
- `in_stock`: true only if the product page showed a working add-to-cart button for that exact
  color, size and condition. False removes it.
- `fake_risk`: `low`, `medium` or `high`. High removes it.
- `problem`: any other reason to reject the offer.
- `notes`: anything worth showing. Include "best offer" and a `condition` when the seller takes
  offers, and the script works out the most to bid.

## Savings
`coupon`, `gift_card`, `cashback` and `card` each take `percent` or `amount`, and optionally
`min_spend`, `max` and `confirmed`. `gift_card` can also take `face_value`.
Unconfirmed savings never lower the real cost. They are shown as "could drop to".
Cashback is not combined with a coupon or gift card unless you set `"savings_stack": true`
because the terms clearly allow it.

## Updating the data
Rates and store rules are in `data/us.json`, with the date they were checked. If that date is
more than six months old, look up the current rate and pass `tax_percent` and `shipping` yourself.
