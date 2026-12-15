#!/usr/bin/env python3
"""Creates (or completes) Word Wizard's Google Play products. Idempotent.

    WORDWIZARD_REVENUECAT_SA_JSON_B64=... python3 tool/launch/create_play_products.py [--dry-run]

Needs the developer account's payments (merchant) profile. Prices are the
launch prices (docs/Launch Checklist.md): every region gets Play's own
conversion of the US price, except the UK, set by hand to the same number in
pounds. The ids match lib/domain/premium/premium.dart and RevenueCat.
"""
import json
import sys

from play_api import PACKAGE, call, token

DRY = "--dry-run" in sys.argv
REGIONS_VERSION = {"regionsVersion.version": "2022/02"}

BENEFITS = ["Daily crosswords with the AI editor", "Word Hunt and recall games",
            "Friend groups and shared puzzles", "No ads"]
DESCRIPTION = "Daily personalised crosswords, Word Hunt, recall games, friend groups and no ads."

SUBS = [
    ("premium_monthly_v1", "monthly", "P1M", "Word Wizard Premium (monthly)", (4, 990_000_000)),
    ("premium_annual_v1", "annual", "P1Y", "Word Wizard Premium (annual)", (29, 990_000_000)),
]
FOUNDER = ("premium_founder_lifetime_v1", "Founding Member (lifetime)",
           "Premium for as long as Word Wizard runs, for one of the first 500 members. "
           "Fair-use limits apply to server-generated content.", (34, 990_000_000))
UK_OVERRIDE = {"premium_monthly_v1": (4, 990_000_000), "premium_annual_v1": (29, 990_000_000),
               "premium_founder_lifetime_v1": (34, 990_000_000)}


def money(cur, units_nanos):
    u, n = units_nanos
    return {"currencyCode": cur, "units": str(u), "nanos": n}


def regional_prices(tok, usd):
    """Play's suggested local price in every billable region for a US$ price."""
    status, out = call("POST", "pricing:convertRegionPrices", {"price": money("USD", usd)}, tok)
    if status != 200:
        sys.exit(f"convertRegionPrices: {status} {out}")
    return out["convertedRegionPrices"], out.get("convertedOtherRegionsPrice", {})


def ensure_subscription(tok, pid, bp, period, title, usd):
    status, existing = call("GET", f"subscriptions/{pid}", tok=tok)
    regions, other = regional_prices(tok, usd)
    configs = []
    for code, p in regions.items():
        price = money("GBP", UK_OVERRIDE[pid]) if code == "GB" else p["price"]
        configs.append({"regionCode": code, "newSubscriberAvailability": True, "price": price})
    base_plan = {
        "basePlanId": bp,
        "autoRenewingBasePlanType": {"billingPeriodDuration": period, "gracePeriodDuration": "P7D",
                                     "accountHoldDuration": "P30D", "resubscribeState": "RESUBSCRIBE_STATE_ACTIVE",
                                     "prorationMode": "SUBSCRIPTION_PRORATION_MODE_CHARGE_ON_NEXT_BILLING_DATE",
                                     "legacyCompatible": True},
        "regionalConfigs": configs,
        "otherRegionsConfig": {"usdPrice": other.get("usdPrice", money("USD", usd)),
                               "eurPrice": other.get("eurPrice", money("EUR", usd)),
                               "newSubscriberAvailability": True},
    }
    body = {"packageName": PACKAGE, "productId": pid,
            "listings": [{"languageCode": "en-US", "title": title, "benefits": BENEFITS, "description": DESCRIPTION},
                         {"languageCode": "en-GB", "title": title, "benefits": BENEFITS, "description": DESCRIPTION}],
            "basePlans": [base_plan]}
    if status == 200:
        print(f"exists  {pid} (base plans: {[b['basePlanId'] + ':' + b.get('state', '?') for b in existing.get('basePlans', [])]})")
    elif DRY:
        print(f"would create {pid} with {len(configs)} regions")
        return
    else:
        status, out = call("POST", "subscriptions", body, tok, {"productId": pid, **REGIONS_VERSION})
        if status != 200:
            sys.exit(f"create {pid}: {status} {json.dumps(out)[:600]}")
        print(f"created {pid}")
        existing = out
    for b in existing.get("basePlans", []):
        if b["basePlanId"] == bp and b.get("state") != "ACTIVE" and not DRY:
            status, out = call("POST", f"subscriptions/{pid}/basePlans/{bp}:activate",
                               {"packageName": PACKAGE, "productId": pid, "basePlanId": bp}, tok)
            print(f"activate {pid}/{bp}: {status}" + ("" if status == 200 else f" {json.dumps(out)[:300]}"))


def ensure_founder(tok):
    sku, title, desc, usd = FOUNDER
    status, _ = call("GET", f"inappproducts/{sku}", tok=tok)
    if status == 200:
        print(f"exists  {sku}")
        return
    if DRY:
        print(f"would create {sku}")
        return
    regions, _ = regional_prices(tok, usd)
    prices = {code: {"priceMicros": str(int(p["price"]["units"]) * 1_000_000 + p["price"].get("nanos", 0) // 1000),
                     "currency": p["price"]["currencyCode"]} for code, p in regions.items()}
    prices["GB"] = {"priceMicros": str(UK_OVERRIDE[sku][0] * 1_000_000 + UK_OVERRIDE[sku][1] // 1000), "currency": "GBP"}
    body = {"packageName": PACKAGE, "sku": sku, "status": "active", "purchaseType": "managedUser",
            "defaultLanguage": "en-US",
            "defaultPrice": {"priceMicros": str(usd[0] * 1_000_000 + usd[1] // 1000), "currency": "USD"},
            "prices": prices,
            "listings": {"en-US": {"title": title, "description": desc}, "en-GB": {"title": title, "description": desc}}}
    status, out = call("POST", "inappproducts", body, tok, {"autoConvertMissingPrices": "true"})
    print(f"created {sku}" if status == 200 else f"create {sku}: {status} {json.dumps(out)[:600]}")


def main():
    tok = token()
    for pid, bp, period, title, usd in SUBS:
        ensure_subscription(tok, pid, bp, period, title, usd)
    ensure_founder(tok)


if __name__ == "__main__":
    main()
