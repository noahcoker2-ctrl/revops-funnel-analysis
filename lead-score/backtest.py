"""Lead score back-test on the synthetic CRM in ../data.

Scores every lead two ways and checks which score's top band actually closes:
  1. A typical points score (bigger company, Enterprise, inbound, Software, MQL get points)
  2. A score weighted by what closed in 2025 (log-odds of winning per signal)
Both are tested on leads created January to June 2026, which the second score never saw.
Run from this folder: python backtest.py
"""
import json
import numpy as np
import pandas as pd

D = "../data/"
leads = pd.read_csv(D + "leads.csv", parse_dates=["created_at", "mql_at", "sql_at"])
accounts = pd.read_csv(D + "accounts.csv")
opps = pd.read_csv(D + "opportunities.csv")

df = leads.merge(accounts[["account_id", "industry", "employee_band"]], on="account_id", how="left")
won = opps[opps.is_won == True]
df["won"] = df.opportunity_id.isin(won.opportunity_id).astype(int)
df["won_amt"] = np.where(df.won == 1, df.opportunity_id.map(opps.set_index("opportunity_id").amount), 0)
df["mql"] = df.mql_at.notna()

# 1. Typical points score, the kind decided on a whiteboard
SEGMENT = {"Enterprise": 25, "Mid-Market": 15, "SMB": 5}
EMPLOYEES = {"5,000+": 20, "1,001-5,000": 15, "501-1,000": 10, "201-500": 5, "51-200": 0, "11-50": 0}
SOURCE = {"Inbound": 15, "Partner": 10, "Events": 10, "Outbound": 5}
df["points_score"] = (df.segment.map(SEGMENT) + df.employee_band.map(EMPLOYEES) + df.source.map(SOURCE)
                      + np.where(df.industry == "Software", 10, 0) + np.where(df.mql, 20, 0))

train = df[df.created_at < "2026-01-01"].copy()
test = df[(df.created_at >= "2026-01-01") & (df.created_at < "2026-07-01")].copy()
base = train.won.mean()


def log_odds(col):
    r = train.groupby(col).won.agg(["sum", "size"])
    p = (r["sum"] + 1) / (r["size"] + 1 / base)  # smoothed win rate
    return np.log(p / base)


# 2. Score built from 2025 wins: source, segment, company size and MQL status
mql_rate = train.groupby("mql").won.mean()
test["history_score"] = (sum(test[c].map(log_odds(c)).fillna(0) for c in ["source", "segment", "employee_band"])
                         + np.where(test.mql, np.log((mql_rate[True] + 1e-4) / base),
                                    np.log((mql_rate[False] + 1e-4) / base)))


def by_band(score):
    band = pd.qcut(test[score].rank(method="first"), 4, labels=["Bottom 25%", "2nd 25%", "3rd 25%", "Top 25%"])
    return test.groupby(band, observed=True).agg(leads=("won", "size"), win_rate=("won", "mean"),
                                                 revenue_per_lead=("won_amt", "mean")).round(4)


out = {}
for s in ["points_score", "history_score"]:
    t = by_band(s)
    print(f"\n{s}\n{t}")
    out[s] = t.to_dict(orient="index")
out["test_leads"] = len(test)
out["test_win_rate"] = round(test.won.mean(), 4)
json.dump(out, open("results.json", "w"), indent=2)
