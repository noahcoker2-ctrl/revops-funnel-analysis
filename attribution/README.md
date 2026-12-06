# Attribution: five models, one pipeline

How much does the choice of attribution model change which channel gets the credit?

I took 640 simulated won deals ($20.7M) with the 1,806 marketing and sales touches that came before them, and scored the same deals under five models.

![Share of won revenue credited to each channel under three models](attribution-chart.png)

## What it shows

| Channel | First touch | Last touch | Linear | Position 40/20/40 | Time decay |
|---|---|---|---|---|---|
| Paid search | 31.5% | 9.8% | 18.3% | 19.7% | 11.2% |
| Content / SEO | 24.2% | 11.2% | 22.8% | 19.4% | 15.8% |
| Outbound | 21.3% | 32.0% | 23.8% | 25.7% | 28.9% |
| Events | 11.8% | 21.4% | 12.1% | 15.1% | 17.9% |
| Partner | 9.1% | 10.0% | 9.1% | 9.4% | 10.3% |
| Webinar | 2.1% | 15.6% | 13.9% | 10.7% | 15.9% |

- Paid search gets 31.5% of the credit under first touch and 9.8% under last touch: a $4.5M swing with no change in the deals.
- Webinars go from 2.1% to 15.6%. They rarely open a journey and often sit near the end of one.
- Partner is the only channel every model agrees on (9 to 10%), because partner-sourced journeys are short.
- The three multi-touch models still disagree with each other by more than 8 points on paid search.

The model does not measure marketing. It decides which part of the journey you believe.

## Run it

```
python generate.py      # writes deals.csv and touches.csv (seeded, so the output is always the same)
python attribution.py   # writes results.json and prints the shares
```

No dependencies beyond the Python standard library.

## How it works

- `generate.py` builds the deals and their touch journeys. Channels have different odds of being the first, a middle or the last touch, and partner-sourced deals tend to have short journeys.
- `attribution.py` gives each touch a weight under each model and splits the deal amount by those weights. Two checks run on every model: the weights for a deal sum to 1, and the credit handed out equals total won revenue.

## Data

The data is simulated, with no real company's numbers in it. The patterns are built in on purpose so there is something to compare.
