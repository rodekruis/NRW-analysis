# Average discharge reference line

|            |                                                                                                                                                                                                                                                                                     |
| ---------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Status     | Concluded                                                                                                                                                                                                                                                                           |
| Concluded  | 2026-12                                                                                                                                                                                                                                                                             |
| DevOps     | AB#45959 (task), AB#45560 (parent item)                                                                                                                                                                                                                                             |
| Conclusion | Refinement chose a weekly average, over 1996–2025: barely noisier than all years, without the wetter 1980s at stations with a falling trend. It reaches the country's lowest alert level only at 3 stations (UGA G5189, G5196; ETH G4953), rivers that reach that level most years. |
| Follow-ups | rodekruis/NRW-seed-data#29, rodekruis/NRW#601, rodekruis/go-web-app#193                                                                                                                                                                                                             |

Design: [Figma](https://www.figma.com/design/ER3VUIFl5D1bdB0rOKtLHm/NRW-%E2%80%93-Handover--New-DS-?node-id=51-20586).

Which "average" the AVG line in NRW's river discharge chart should show. The design has one flat, dashed line labelled AVG below the return-period lines.

Compared, per station and from the GloFAS v5 daily reanalysis:

- **Annual mean** and **annual median** of the daily discharge: one value per station.
- **Monthly mean**: twelve values per station; the chart shows the forecast start month.
- **Monthly mean, interpolated by date**: the same twelve values, linear between the middles of the months, so the line does not jump at month boundaries.

Each for two periods: all years (1980–2025) and the last 30 (1996–2025).

## Weekly average checks

Refinement (11 December 2026) chose a **weekly** average: one horizontal line, from the week of the chart's first day. `check_weekly_average.py` checks it before implementation, for the stations in NRW (SSD removed):

- Against ECMWF's published v5 thresholds that production uses, read from the seed repo at `--seed-revision` (default `origin/main`), so the local checkout's branch does not matter.
- From the station's own cell, where production samples the forecast and the thresholds. (The options above use the v5 river cell, which differs for a few stations.)
- Weeks are ISO weeks, week 53 counted as week 52.
- Compares year spans (1980, 1996, 2006, 2016 to 2025), threshold crossings against the 1.5-year level and each country's lowest alert level, and exceptions for the implementation.

It writes `results/weekly_average_discharge.csv` (52 weeks per station, 1996–2025: the values for the seed data), `results/weekly_average_span_comparison.csv` and `results/weekly_average_station_checks.csv`. `make_weekly_slides.py` writes the deck `results/weekly_average_slides.md`.

The lowest alert level per country is copied from NRW's `FLOOD_CLASSIFICATION_BY_COUNTRY`; update `LOWEST_ALERT_RETURN_PERIOD_BY_COUNTRY` when that changes.

```bash
cd data
uv run python -m analysis.average_discharge.check_weekly_average
uv run python -m analysis.average_discharge.make_weekly_slides
```

## Inputs

- The v5 reanalysis around each station, `data/data/glofas-reanalysis/station_discharge_v5.nc`, from [glofas_v5_thresholds](../glofas_v5_thresholds/README.md) (`download_reanalysis.py`).
- That study's `results/station_threshold_comparison.csv`: per station, the cell its v5 thresholds come from, and the v5 (preview) thresholds.

## Scripts

- `compute_average_discharge.py` writes `results/station_average_discharge.csv` (one row per station, all options and periods) and `results/share_of_days_above_average.csv` (per station, option and calendar month: the share of days above the line).
- `make_slides.py` writes `results/average_discharge_slides.md`, a [Marp](https://marp.app) slide deck, and its charts. Its texts are filled in from the results, so rerun it after these change instead of editing the deck.

```bash
cd data
uv run python -m analysis.average_discharge.compute_average_discharge
uv run python -m analysis.average_discharge.make_slides
```

## Limits

- Reanalysis, not forecasts: the forecast's own climate can differ from the reanalysis.
- The averages are not trend-adjusted, while the v5 thresholds are. At stations with a strong trend, such as SSD G5100, the average can sit above the 1.5-year threshold.
