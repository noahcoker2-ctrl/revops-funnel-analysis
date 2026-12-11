# Lead score back-test

Does a high lead score actually mean the lead closes? This scores the same synthetic CRM two ways and tests both on leads the scores never saw.

![Win rate by score band](lead-score-chart.png)

## What it does

- **Data:** the synthetic CRM in [`../data`](../data) (10,710 leads, 22 months). No real company's numbers.
- **Points score:** a typical whiteboard score. Points for Enterprise, bigger companies, inbound and partner sources, the Software industry, and MQL status.
- **Score built from past wins:** each signal (source, segment, company size, MQL status) weighted by how often it led to a won deal in 2025 (smoothed log-odds).
- **Test:** leads created January to June 2026 (3,347 leads), split into four bands by each score.

## Results (test leads)

| Band | Points score win rate | Score from past wins win rate |
|---|---|---|
| Bottom 25% | 0.0% | 0.0% |
| 2nd 25% | 4.7% | 0.0% |
| 3rd 25% | 6.6% | 4.1% |
| Top 25% | 5.7% | 12.9% |

Average win rate on the test leads: 4.2%.

The points score's top band won less often than its third band, but brought in the most revenue per lead ($3,345 vs $2,138 for the other score's top band), because Enterprise deals were about 12x bigger and closed about a third as often. Which score is "right" depends on what you want reps to chase.

## Run it

```
pip install pandas numpy
cd lead-score
python backtest.py
```

Writes `results.json`.
