"""Scores the same won deals under five attribution models and compares how much revenue credit each channel gets."""
import csv, json
from collections import defaultdict
from datetime import date

deals = {r["deal_id"]: r for r in csv.DictReader(open("deals.csv"))}
journeys = defaultdict(list)
for r in csv.DictReader(open("touches.csv")):
    journeys[r["deal_id"]].append(r)
for j in journeys.values():
    j.sort(key=lambda r: int(r["touch_order"]))

def weights(journey, close, model):
    n = len(journey)
    if model == "First touch":
        return [1.0] + [0.0] * (n - 1)
    if model == "Last touch":
        return [0.0] * (n - 1) + [1.0]
    if model == "Linear":
        return [1 / n] * n
    if model == "Position (40/20/40)":
        if n == 1: return [1.0]
        if n == 2: return [0.5, 0.5]
        return [0.4] + [0.2 / (n - 2)] * (n - 2) + [0.4]
    if model == "Time decay (7-day half-life)":
        raw = [0.5 ** ((close - date.fromisoformat(t["touch_date"])).days / 7) for t in journey]
        s = sum(raw)
        return [x / s for x in raw]
    raise ValueError(model)

MODELS = ["First touch", "Last touch", "Linear", "Position (40/20/40)", "Time decay (7-day half-life)"]
credit = {m: defaultdict(float) for m in MODELS}
total = 0.0
for deal_id, d in deals.items():
    amt = float(d["amount"]); total += amt
    close = date.fromisoformat(d["close_date"])
    j = journeys[deal_id]
    for m in MODELS:
        w = weights(j, close, m)
        assert abs(sum(w) - 1) < 1e-9
        for t, wi in zip(j, w):
            credit[m][t["channel"]] += amt * wi

channels = sorted({t["channel"] for j in journeys.values() for t in j}, key=lambda c: -credit["First touch"][c])
out = {"total_revenue": total, "deals": len(deals), "touches": sum(len(j) for j in journeys.values()),
       "avg_touches": round(sum(len(j) for j in journeys.values()) / len(deals), 2), "shares": {}}
for m in MODELS:
    # Every model must hand out exactly 100% of won revenue.
    assert abs(sum(credit[m].values()) - total) < 1e-6
    out["shares"][m] = {c: round(100 * credit[m][c] / total, 1) for c in channels}
json.dump(out, open("results.json", "w"), indent=2)
print(json.dumps(out, indent=2))
