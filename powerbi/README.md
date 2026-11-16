# Power BI dashboard

An interactive version of this analysis in Power BI, built in the Power BI service (browser), so it works on a Mac.

## Screenshots

| Overview | Pipeline coverage |
|---|---|
| ![Overview](screenshots/01_overview.png) | ![Pipeline coverage](screenshots/02_pipeline_coverage.png) |

| Funnel and sources | Rep scorecard |
|---|---|
| ![Funnel and sources](screenshots/03_funnel_and_sources.png) | ![Rep scorecard](screenshots/04_rep_scorecard.png) |

## Files

| File | What it is |
|---|---|
| `revops_powerbi_model.xlsx` | The data model: 10 tables built from `data/` by `build_model.py` |
| `measures.dax` | All DAX measures used in the report |
| `build_model.py` | Rebuilds the workbook from the CSVs in `data/` |

## Data model

A star schema. Fact tables hold the events, dimension tables hold the things you filter by.

| Table | Rows | Role |
|---|---|---|
| `Opportunities` | 1,762 | Fact. One row per deal, with pipeline health flags (`past_due`, `stale_30d`, `pushed_2plus`, `at_risk`) |
| `Leads` | 10,710 | Fact. One row per lead with funnel stage flags |
| `Quotas` | 88 | Fact. Quota per AE per quarter |
| `StageHistory` | 4,142 | Fact. Days spent in each open stage |
| `Owners` | 15 | Dimension. AEs and SDRs |
| `Calendar` | 820 | Dimension. One row per day, 2025-01-01 to 2027-03-31 |
| `Stages`, `Regions`, `Segments`, `Sources` | 3 to 6 | Dimensions for slicers and sort order |

### Relationships (all one-to-many, single direction)

| From (one) | To (many) |
|---|---|
| `Regions[region]` | `Opportunities[region]`, `Leads[region]`, `Quotas[region]` |
| `Segments[segment]` | `Opportunities[segment]`, `Leads[segment]`, `Quotas[segment]` |
| `Sources[source]` | `Opportunities[source]`, `Leads[source]` |
| `Owners[owner_id]` | `Opportunities[owner_id]`, `Quotas[owner_id]` |
| `Stages[stage]` | `Opportunities[stage]` |
| `Opportunities[opportunity_id]` | `StageHistory[opportunity_id]` |
| `Calendar[date]` | `Opportunities[close_date]`, `Leads[created_date]`, `Quotas[quarter_start]` |

`StageHistory` hangs off `Opportunities`, so region, segment and owner filters reach it through the deal. Its direct link to `Stages` is inactive, and the `Median Days in Stage` measure switches it on with `USERELATIONSHIP`, so days are grouped by the stage they were spent in and not by the deal's current stage.

`Stages[stage]` is sorted by `stage_order` and `Segments[segment]` by `segment_order`, so charts show stages and segments in business order.

## Report pages

1. **Executive overview.** Cards for Open Pipeline, Won ACV, Win Rate, Coverage Q4 and Clean Coverage Q4. Won ACV by quarter. Slicers for region, segment and source.
2. **Pipeline coverage.** Coverage Q4 next to Clean Coverage Q4 by region, and open pipeline split by `pipeline_health` (Clean vs At risk).
3. **Funnel and sources.** Leads, MQLs, SQLs, Opportunities Created and Won From Leads as a funnel, plus Win Rate and Avg Won ACV by source and segment.
4. **Rep scorecard.** A table per AE with Quota L4Q, Won ACV L4Q, Attainment L4Q, Win Rate, Open Pipeline and At-Risk Share, and Median Days in Stage by stage.

## Checks against the SQL

The workbook reproduces the repo's headline numbers:

| Metric | SQL result | Power BI model |
|---|---|---|
| EMEA Q4 coverage | 1.85x | 1.85x |
| EMEA Q4 clean coverage | 1.04x | 1.04x |
| AMER Q4 coverage / clean | 2.11x / 1.38x | 2.11x / 1.38x |
| Share of EMEA Q4 pipeline at risk | 44% | 44% |

The snapshot date is 2026-10-27, the same as `as_of()` in `sql/00_load.sql`. All data is synthetic.
