#!/usr/bin/env python3
"""TrueCost calculator: what each offer really costs, delivered.

Usage: python3 cost.py offers.json      (or pipe the JSON in; add --json for raw output)
Needs only Python 3.9 or newer. See references/calculator.md for the input format.
"""

import json
import sys
from decimal import ROUND_HALF_UP, Decimal
from itertools import combinations
from pathlib import Path

DATA = json.loads((Path(__file__).parent.parent / "data" / "us.json").read_text(encoding="utf-8"))
GUESSED_SHIPPING = Decimal("7.99")
ZERO = Decimal(0)
SAVINGS = ("coupon", "gift_card", "cashback", "card")
OFFER_KEYS = {
    "name", "store", "url", "price", "units", "shipping", "marketplace", "import_duty_percent",
    "import_fees", "other_fees", "missing_parts", "no_sales_tax", "in_stock", "fake_risk",
    "problem", "condition", "delivery", "notes", "savings_stack", *SAVINGS,
}


class InputError(ValueError):
    pass


def number(value, label, low=0, high=None):
    try:
        result = Decimal(str(value))
    except ArithmeticError:
        raise InputError(f"{label} must be a number, not {value!r}") from None
    if not result.is_finite() or result < low or (high is not None and result > high):
        raise InputError(f"{label} is out of range: {value}")
    return result


def cents(value):
    return value.quantize(Decimal("0.01"), ROUND_HALF_UP)


def sales_tax(item, units, shipping, offer, order):
    """Return (tax, notes). item is the total after any coupon."""
    if offer.get("no_sales_tax"):
        return ZERO, []
    state = order["state"]
    if order["rate"] is None:
        return ZERO, ["Sales tax not included: no state or rate given"]
    notes, taxable = [], item
    if order["category"] == "exempt":
        taxable = ZERO
    elif order["category"] == "clothing" and state in DATA["clothing_exempt"]:
        rule = DATA["clothing_exempt"][state]
        each = item / units
        if "only_if_item_under" in rule:
            taxable = ZERO if each < rule["only_if_item_under"] else item
        elif "exempt_up_to" in rule:
            taxable = max(ZERO, each - rule["exempt_up_to"]) * units
        else:
            taxable = ZERO
        if taxable == 0:
            notes.append(rule.get("note", f"Most everyday clothing is not taxed in {state}"))
    # Shipping on an untaxed item is normally untaxed too.
    if shipping and taxable and state not in DATA["shipping_not_taxed"]:
        taxable += shipping
    if shipping and taxable and state in DATA["shipping_tax_uncertain"]:
        notes.append(f"{state} rules on taxing shipping vary, so tax may differ slightly")
    return cents(taxable * order["rate"] / 100), notes


def shipping_cost(offer, item, order):
    """Return (cost, estimated, notes)."""
    if offer.get("shipping") is not None:
        return number(offer["shipping"], "shipping"), False, []
    policy = DATA["store_shipping"].get(str(offer.get("store", "")).lower())
    if policy and not offer.get("marketplace"):
        if set(policy.get("free_with", [])) & order["memberships"]:
            return ZERO, False, ["Free shipping with your membership"]
        if item >= policy["free_at"]:
            return ZERO, True, [policy.get("note", f"Free shipping from ${policy['free_at']}")]
        fee = Decimal(str(policy["fee"])) if policy["fee"] is not None else GUESSED_SHIPPING
        gap = cents(policy["free_at"] - item)
        return fee, True, [f"Shipping is an estimate. It is free if you add ${gap} more or can pick up"]
    return GUESSED_SHIPPING, True, ["Shipping not shown: a typical $7.99 is assumed"]


def saving_value(kind, deal, item, checkout, gift_face):
    base = {"coupon": item, "gift_card": checkout, "cashback": item, "card": checkout - gift_face}[kind]
    if base < number(deal.get("min_spend", 0), f"{kind} min_spend"):
        return ZERO
    if "percent" in deal:
        value = base * number(deal["percent"], f"{kind} percent", high=100) / 100
    elif "amount" in deal:
        value = number(deal["amount"], f"{kind} amount")
    else:
        raise InputError(f"{kind} needs a percent or an amount")
    if deal.get("max") is not None:
        value = min(value, number(deal["max"], f"{kind} max"))
    return cents(min(value, base))


def receipt(offer, order, deals, price=None):
    """Price one offer using one set of savings."""
    price = number(offer["price"], "price") if price is None else price
    units = offer.get("units", 1)
    coupon = saving_value("coupon", offer["coupon"], price, price, ZERO) if "coupon" in deals else ZERO
    item = price - coupon
    shipping, estimated, notes = shipping_cost(offer, item, order)
    tax, tax_notes = sales_tax(item, units, shipping, offer, order)
    duty = cents(item * number(offer.get("import_duty_percent", 0), "import_duty_percent") / 100)
    fees = number(offer.get("import_fees", 0), "import_fees") + number(offer.get("other_fees", 0), "other_fees")
    parts = number(offer.get("missing_parts", 0), "missing_parts")
    checkout = item + shipping + tax + duty + fees
    saved, gift_face = {}, ZERO
    if coupon:
        saved["coupon"] = coupon
    if "gift_card" in deals:
        deal = offer["gift_card"]
        gift_face = checkout
        if deal.get("face_value") is not None:
            gift_face = min(checkout, number(deal["face_value"], "gift_card face_value"))
        saved["gift_card"] = saving_value("gift_card", deal, item, gift_face, ZERO)
    for kind in ("cashback", "card"):
        if kind in deals:
            saved[kind] = saving_value(kind, offer[kind], item, checkout, gift_face)
    later = sum((v for k, v in saved.items() if k != "coupon"), ZERO)
    return {
        "item": price, "coupon": coupon, "shipping": shipping, "tax": tax, "import": duty + fees,
        "missing_parts": parts, "pay_at_checkout": checkout, "later_savings": later,
        "final": checkout + parts - later, "each": cents((checkout + parts - later) / units),
        "savings": saved, "estimated": estimated, "notes": notes + tax_notes,
    }


def best_receipt(offer, order, confirmed_only, price=None):
    usable = [k for k in SAVINGS if offer.get(k) and (offer[k].get("confirmed") or not confirmed_only)]
    best = None
    for size in range(len(usable) + 1):
        for deals in combinations(usable, size):
            clash = "cashback" in deals and ("coupon" in deals or "gift_card" in deals)
            if confirmed_only and clash and not offer.get("savings_stack"):
                continue
            result = receipt(offer, order, deals, price)
            if best is None or result["final"] < best["final"]:
                best = result
    return best


def price_to_beat(offer, order, target_each):
    """Highest listing price at which this offer still beats target_each. Used for making offers."""
    low, high = 0, int(number(offer["price"], "price") * 100)
    while low < high:
        middle = (low + high + 1) // 2
        cost = best_receipt(offer, order, True, Decimal(middle) / 100)
        if cost["final"] / offer.get("units", 1) < target_each:
            low = middle
        else:
            high = middle - 1
    return Decimal(low) / 100


def rejected_because(offer):
    if offer.get("problem"):
        return str(offer["problem"])
    if offer.get("in_stock") is False:
        return "Out of stock"
    if offer.get("fake_risk") == "high":
        return "High risk of a fake"
    return None


def calculate(request):
    if not isinstance(request, dict) or not request.get("offers"):
        raise InputError("Give a JSON object with a non-empty 'offers' list")
    state = str(request.get("state") or "").upper() or None
    if state and state not in DATA["sales_tax"]:
        raise InputError(f"Unknown state: {state}. Use a two-letter code")
    category = request.get("category", "general")
    if category not in ("general", "clothing", "exempt"):
        raise InputError("category must be general, clothing or exempt")
    rate = request.get("tax_percent")
    exact = rate is not None
    if rate is None and state:
        rate = DATA["sales_tax"][state]
    order = {
        "state": state, "category": category,
        "rate": None if rate is None else number(rate, "tax_percent", high=20),
        "memberships": {str(m).lower() for m in request.get("memberships", [])},
    }

    ranked, rejected = [], []
    for offer in request["offers"]:
        name = offer.get("name") or offer.get("store") or "Unnamed offer"
        unknown = set(offer) - OFFER_KEYS
        if unknown:
            raise InputError(f"{name}: unknown field {', '.join(sorted(unknown))}")
        units = offer.get("units", 1)
        if not isinstance(units, int) or isinstance(units, bool) or units < 1:
            raise InputError(f"{name}: units must be a whole number of 1 or more")
        if number(offer.get("price"), f"{name}: price") == 0:
            raise InputError(f"{name}: price must be more than 0")
        reason = rejected_because(offer)
        if reason:
            rejected.append({"name": name, "price": number(offer["price"], "price"), "reason": reason})
            continue
        confirmed = best_receipt(offer, order, True)
        possible = best_receipt(offer, order, False)
        notes = list(confirmed["notes"])
        if offer.get("in_stock") is None:
            notes.append("Stock not confirmed")
        if offer.get("fake_risk") == "medium":
            notes.append("Some risk of a fake: check the seller and return policy")
        if offer.get("notes"):
            notes.append(str(offer["notes"]))
        ranked.append({"name": name, "url": offer.get("url"), "units": units, **confirmed, "notes": notes,
                       "condition": offer.get("condition"), "delivery": offer.get("delivery"),
                       "possible": possible["final"] if possible["final"] < confirmed["final"] else None,
                       "offer": offer})
    ranked.sort(key=lambda r: r["final"] / r["units"])

    result = {"state": state, "tax_percent": order["rate"], "tax_is_average": not exact and rate is not None,
              "ranked": ranked, "rejected": rejected, "baseline": None, "wait": None, "make_offers": []}
    if request.get("list_price") is not None:
        full = {"price": request["list_price"], "shipping": 0}
        result["baseline"] = receipt(full, order, ())["final"]
    if ranked:
        best = ranked[0]["final"] / ranked[0]["units"]
        for row in ranked:
            if row["offer"].get("condition") and "best offer" in str(row["offer"].get("notes", "")).lower() \
                    and row is not ranked[0]:
                limit = price_to_beat(row["offer"], order, best)
                if limit > 0:
                    result["make_offers"].append({"name": row["name"], "offer_at_most": limit})
        if request.get("wait_for_price") is not None:
            later = {"price": request["wait_for_price"], "shipping": request.get("wait_shipping", 0)}
            cost = receipt(later, order, ())["final"]
            result["wait"] = {"cost": cost, "saves": cents(best - cost)}
    for row in ranked:
        del row["offer"]
    return result


def money(value):
    return f"-${-value:.2f}" if value < 0 else f"${value:.2f}"


def cell(value):
    return str(value).replace("|", "/").replace("\n", " ")


def as_text(result):
    lines = []
    if result["tax_percent"] is not None:
        kind = "state average, so your exact rate may differ" if result["tax_is_average"] else "rate you gave"
        lines += [f"Sales tax: {result['tax_percent']}% ({kind})", ""]
    lines += ["| # | Offer | Item | Coupon | Shipping | Tax | Import | Parts | Pay at checkout | **Real cost** | Each |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for i, r in enumerate(result["ranked"], 1):
        mark = "~" if r["estimated"] and r["shipping"] else ""
        lines.append(f"| {i} | {cell(r['name'])} | {money(r['item'])} | {money(-r['coupon'])} | "
                     f"{mark}{money(r['shipping'])} | {money(r['tax'])} | {money(r['import'])} | "
                     f"{money(r['missing_parts'])} | {money(r['pay_at_checkout'])} | **{mark}{money(r['final'])}** | "
                     f"{mark}{money(r['each'])} |")
    if any(r["estimated"] and r["shipping"] for r in result["ranked"]):
        lines += ["", "~ includes estimated shipping"]
    lines.append("")
    for i, r in enumerate(result["ranked"], 1):
        details = list(r["notes"])
        if r["later_savings"]:
            details.insert(0, f"{money(r['later_savings'])} comes back later or through a discounted gift card")
        if r["possible"] is not None:
            details.insert(0, f"Could drop to {money(r['possible'])} if the unconfirmed savings work")
        if details:
            lines.append(f"{i}. {'. '.join(details)}.")
    if result["baseline"] is not None and result["ranked"]:
        saved = result["baseline"] - result["ranked"][0]["final"] / result["ranked"][0]["units"]
        gap = cents(saved)
        change = "the same as" if gap == 0 else f"{money(abs(gap))} {'less' if gap > 0 else 'MORE'} each than"
        lines += ["", f"The best offer costs {change} list price plus tax ({money(result['baseline'])})."]
    if result["wait"]:
        lines += ["", f"Waiting for the target price would cost {money(result['wait']['cost'])}, "
                      f"a further saving of {money(result['wait']['saves'])}."]
    for o in result["make_offers"]:
        lines += ["", f"Offer at most {money(o['offer_at_most'])} on '{o['name']}' for it to become the cheapest."]
    if result["rejected"]:
        lines += ["", "Not counted:"]
        lines += [f"- {r['name']} at {money(r['price'])}: {r['reason']}" for r in result["rejected"]]
    return "\n".join(lines)


def main(argv):
    raw = "--json" in argv
    paths = [a for a in argv if a != "--json"]
    try:
        text = Path(paths[0]).read_text(encoding="utf-8") if paths else sys.stdin.read()
        result = calculate(json.loads(text))
    except (InputError, json.JSONDecodeError, OSError) as error:
        print(f"Problem with the input: {error}", file=sys.stderr)
        return 1
    print(json.dumps(result, default=float, indent=2) if raw else as_text(result))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
