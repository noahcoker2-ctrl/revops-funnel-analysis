"""Builds a synthetic set of won B2B deals with the marketing and sales touches that came before each one.
All data is simulated. No real company's numbers are in it."""
import csv, random
from datetime import date, timedelta

random.seed(7)
CHANNELS = ["Paid search", "Content / SEO", "Outbound", "Events", "Webinar", "Partner"]
# How likely each channel is to open a journey, sit in the middle, or be the last touch before the deal is created.
FIRST = {"Paid search": .34, "Content / SEO": .27, "Outbound": .17, "Events": .08, "Webinar": .04, "Partner": .10}
MID   = {"Paid search": .10, "Content / SEO": .30, "Outbound": .22, "Events": .10, "Webinar": .22, "Partner": .06}
LAST  = {"Paid search": .07, "Content / SEO": .09, "Outbound": .36, "Events": .22, "Webinar": .16, "Partner": .10}
SEGMENTS = {"SMB": (0.55, 9000, 3), "Mid-Market": (0.33, 32000, 5), "Enterprise": (0.12, 110000, 8)}

def pick(weights):
    r, acc = random.random(), 0
    for k, w in weights.items():
        acc += w
        if r <= acc:
            return k
    return k

deals, touches = [], []
for i in range(1, 641):
    r, acc = random.random(), 0
    for seg, (share, avg, max_t) in SEGMENTS.items():
        acc += share
        if r <= acc:
            break
    amount = round(random.lognormvariate(0, 0.45) * avg, -2)
    n = max(1, min(max_t + 2, int(random.gauss(max_t * 0.75, 1.6))))
    first = pick(FIRST)
    # Partner-sourced deals tend to be short journeys that stay with the partner.
    if first == "Partner" and random.random() < 0.6:
        n = min(n, 2)
    close = date(2026, 1, 5) + timedelta(days=random.randint(0, 330))
    span = random.randint(20, 60) + n * random.randint(8, 22)
    days = sorted(random.sample(range(1, span), n)) if span > n else list(range(1, n + 1))
    deal_id = f"D{i:04d}"
    deals.append([deal_id, seg, amount, close.isoformat()])
    for j, d in enumerate(days):
        if j == 0:
            ch = first
        elif j == n - 1:
            ch = pick(LAST)
        else:
            ch = pick(MID)
        touches.append([deal_id, j + 1, (close - timedelta(days=span - d)).isoformat(), ch])

with open("deals.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["deal_id", "segment", "amount", "close_date"]); w.writerows(deals)
with open("touches.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["deal_id", "touch_order", "touch_date", "channel"]); w.writerows(touches)
print(len(deals), "deals,", len(touches), "touches")
