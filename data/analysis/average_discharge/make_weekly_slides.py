"""Write the slide deck on the weekly average checks (AB#45959) from the results of check_weekly_average.py."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import cast

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from analysis.average_discharge.check_weekly_average import (
    ALERT_RETURN_PERIOD,
    DEFAULT_SEED_REVISION,
    iso_weeks,
    LARGE_JUMP_FACTOR,
    load_published_stations,
    load_station_cell_discharge,
    LOWEST_ALERT_RETURN_PERIOD_BY_COUNTRY,
    NEAR_ZERO_DISCHARGE,
    RECOMMENDED_FIRST_YEAR,
    SeedStation,
    SPAN_COMPARISON_FILENAME,
    STATION_CHECKS_FILENAME,
    WEEKLY_AVERAGES_FILENAME,
    WEEKS_PER_YEAR,
)
from analysis.average_discharge.compute_average_discharge import (
    calendar_years,
    DEFAULT_DOWNLOAD_DIRECTORY,
    RESULTS_DIRECTORY,
    THRESHOLD_COMPARISON_PATH,
)
from analysis.glofas_v5_thresholds.download_reanalysis import LAST_YEAR

SLIDES_FILENAME = "weekly_average_slides.md"
SPAN_CHART_FILENAME = "weekly_average_spans.png"
EXAMPLES_CHART_FILENAME = "weekly_average_against_thresholds.png"
# A Zambian floodplain river above its 1.5-year line for weeks, and the Ugandan station above its alert level.
EXAMPLE_STATION_CODES = ["G1352", "G5189"]
RECOMMENDED_SPAN = f"{RECOMMENDED_FIRST_YEAR}–{LAST_YEAR}"
RECOMMENDED_COLOUR = "tab:green"
OTHER_SPAN_COLOUR = "lightgrey"
DISCHARGE_COLOUR = "#1f4e9c"
AVERAGE_COLOUR = "tab:green"
THRESHOLD_COLOURS = {1.5: "#f2c94c", 2.0: "#f2994a", 5.0: "#eb5757", 10.0: "#9b2226"}
# ISO weeks with week 53, in the years the chart can show soon.
WEEK_53_YEARS = [2026, 2032]


def main() -> None:
    spans = pd.read_csv(RESULTS_DIRECTORY / SPAN_COMPARISON_FILENAME)
    checks = pd.read_csv(RESULTS_DIRECTORY / STATION_CHECKS_FILENAME, index_col=0)
    weekly = pd.read_csv(RESULTS_DIRECTORY / WEEKLY_AVERAGES_FILENAME).pivot(
        index="week", columns="station_code", values="average_discharge_m3s"
    )
    stations = {
        station.code: station
        for station in load_published_stations(DEFAULT_SEED_REVISION)
    }
    discharge = load_station_cell_discharge(
        DEFAULT_DOWNLOAD_DIRECTORY, list(stations.values())
    )

    plot_spans(spans, RESULTS_DIRECTORY / SPAN_CHART_FILENAME)
    plot_examples(
        stations, discharge, weekly, RESULTS_DIRECTORY / EXAMPLES_CHART_FILENAME
    )
    slides = [
        title_slide(spans, checks),
        span_slide(spans),
        above_threshold_slide(checks),
        alert_levels_slide(checks),
        exceptions_slide(checks, weekly, published_against_own_thresholds(checks)),
    ]
    output_path = RESULTS_DIRECTORY / SLIDES_FILENAME
    output_path.write_text(
        _front_matter() + "\n\n" + "\n\n---\n\n".join(slides) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {output_path}")


def published_against_own_thresholds(checks: pd.DataFrame) -> pd.Series:
    """Per station: |ECMWF's published 1.5-year threshold ÷ ours for the station's own cell − 1|; small when the cells match."""
    own = pd.read_csv(THRESHOLD_COMPARISON_PATH, index_col="station_code")[
        f"v5_station_cell_rp{ALERT_RETURN_PERIOD:g}"
    ]
    return (checks["alert_threshold_m3s"] / own.reindex(checks.index) - 1).abs()


def plot_spans(spans: pd.DataFrame, output_path: Path) -> None:
    colours = [
        RECOMMENDED_COLOUR if span == RECOMMENDED_SPAN else OTHER_SPAN_COLOUR
        for span in spans["span"]
    ]
    figure, (noise_axis, crossings_axis) = plt.subplots(1, 2, figsize=(12, 4.2))
    noise_axis.bar(spans["span"], spans["relative_uncertainty_median"], color=colours)
    noise_axis.errorbar(
        spans["span"],
        spans["relative_uncertainty_median"],
        yerr=[
            np.zeros(len(spans)),
            spans["relative_uncertainty_p90"] - spans["relative_uncertainty_median"],
        ],
        fmt="none",
        ecolor="black",
        capsize=4,
    )
    noise_axis.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    noise_axis.set_title(
        "Chance part of a weekly average\n(bar: median station-week, whisker: 90th percentile)"
    )
    crossings_axis.bar(
        spans["span"],
        spans["station_weeks_at_or_above_lowest_alert_level"],
        color=colours,
    )
    crossings_axis.set_title(
        "Station-weeks with the AVG line at or above\nthe country's lowest alert level"
    )
    for axis in (noise_axis, crossings_axis):
        axis.tick_params(axis="x", labelsize=10)
        axis.spines[["top", "right"]].set_visible(False)
    _save(figure, output_path)


def plot_examples(
    stations: dict[str, SeedStation],
    discharge: pd.DataFrame,
    weekly: pd.DataFrame,
    output_path: Path,
) -> None:
    recent = cast(
        pd.DataFrame,
        discharge[calendar_years(discharge.index) >= RECOMMENDED_FIRST_YEAR],
    )
    weeks = iso_weeks(pd.DatetimeIndex(recent.index))
    figure, axes = plt.subplots(1, len(EXAMPLE_STATION_CODES), figsize=(13, 4.4))
    for axis, code in zip(axes, EXAMPLE_STATION_CODES, strict=True):
        station = stations[code]
        by_week = cast(pd.Series, recent[code]).groupby(weeks)
        week_numbers = np.arange(1, WEEKS_PER_YEAR + 1)
        axis.fill_between(
            week_numbers,
            by_week.quantile(0.1).reindex(week_numbers),
            by_week.quantile(0.9).reindex(week_numbers),
            color=DISCHARGE_COLOUR,
            alpha=0.15,
            linewidth=0,
            label="Daily discharge, 10–90% of days",
        )
        axis.step(
            week_numbers,
            weekly[code],
            where="mid",
            color=AVERAGE_COLOUR,
            linewidth=2.5,
            label=f"Weekly average (AVG), {RECOMMENDED_SPAN}",
        )
        lowest_alert = LOWEST_ALERT_RETURN_PERIOD_BY_COUNTRY[station.country]
        for return_period in sorted({ALERT_RETURN_PERIOD, lowest_alert}):
            is_alert_level = return_period == lowest_alert
            axis.axhline(
                station.thresholds[return_period],
                color=THRESHOLD_COLOURS[return_period],
                linestyle="--" if is_alert_level else ":",
                linewidth=2 if is_alert_level else 1.5,
            )
            axis.annotate(
                f"{return_period:g} YR{' = alert level' if is_alert_level else ', no alert, not drawn'}",
                (0.0, station.thresholds[return_period]),
                xycoords=("axes fraction", "data"),
                xytext=(4, 4),
                textcoords="offset points",
                ha="left",
                fontsize=9,
                color=THRESHOLD_COLOURS[return_period],
            )
        name = "" if station.name.lower() == "na" else f" ({station.name})"
        axis.set_title(f"{station.country} {code}{name}", fontsize=11)
        axis.set_xlabel("ISO week")
        axis.set_ylabel("m³/s")
        axis.set_xlim(1, WEEKS_PER_YEAR)
        axis.spines[["top", "right"]].set_visible(False)
    handles, labels = axes[0].get_legend_handles_labels()
    figure.legend(handles, labels, loc="lower center", ncol=2, frameon=False)
    figure.tight_layout(rect=(0, 0.08, 1, 1))
    _save(figure, output_path)


def title_slide(spans: pd.DataFrame, checks: pd.DataFrame) -> str:
    recommended = spans.set_index("span").loc[RECOMMENDED_SPAN]
    above_alert = cast(
        pd.DataFrame, checks[checks["weeks_at_or_above_lowest_alert_level"] > 0]
    )
    weeks_above_alert = cast(
        pd.Series, above_alert["weeks_at_or_above_lowest_alert_level"]
    )
    return f"""# Weekly AVG line: checks before implementation

AB#45959, {date.today():%-d %B %Y}: {len(checks)} stations (SSD removed), GloFAS v5 reanalysis, ECMWF's published v5 thresholds.

- **Years to average:** {RECOMMENDED_SPAN}, the latest 30 years. Barely noisier than all {spans["years"].max()} years, without the wetter 1980s that lift the AVG above today's trend-lowered thresholds; fewer years get noisy.
- **AVG above the 1.5-year line** at {int(recommended["stations_at_or_above_alert_threshold"])} stations: expected on long, slow floods. The 1.5-year level is an alert level only in Uganda.
- **AVG above the lowest alert level** at {len(above_alert)} stations, in {int(weeks_above_alert.sum())} station-weeks: rivers that reach that level most years.
- **Implementation:** a fixed week rule (ISO week 53 → 52), averages of 0, and an AVG line above a threshold line."""


def span_slide(spans: pd.DataFrame) -> str:
    rows = "\n".join(
        f"| {'**' + row['span'] + '**' if row['span'] == RECOMMENDED_SPAN else row['span']} | {row['years']} | {_percent(row['relative_uncertainty_median'])} ({_percent(row['relative_uncertainty_p90'])}) | ×{row['largest_weekly_jump_median']:.2f} | {row['station_weeks_at_or_above_lowest_alert_level']} at {row['stations_at_or_above_lowest_alert_level']} stations |"
        for row in spans.to_dict("records")
    )
    return f"""<!-- _class: chart -->

## Which years: the latest 30, {RECOMMENDED_SPAN}

![w:950]({SPAN_CHART_FILENAME})

| Years | n | Chance part, median (p90) | Largest week-to-week change, median station | AVG ≥ alert level |
| --- | --- | --- | --- | --- |
{rows}

Fewer years: noisier (a dry or wet year weighs more). More years: the wetter 1980s count at stations with a falling trend, while ECMWF's v5 thresholds are lowered to the {LAST_YEAR} level of that trend. 30 years is also the length of a WMO climate normal."""


def above_threshold_slide(checks: pd.DataFrame) -> str:
    above = cast(pd.DataFrame, checks[checks["weeks_at_or_above_alert_threshold"] > 0])
    share_of_years_reaching_alert_threshold = cast(
        pd.Series, checks["share_of_years_reaching_alert_threshold"]
    )
    median_days_per_flood = cast(pd.Series, above["median_days_per_flood"])
    by_country = ", ".join(
        f"{country} {count}"
        for country, count in cast(pd.Series, above["country"]).value_counts().items()
    )
    return f"""<!-- _class: chart -->

## Why the weekly average can be above the 1.5-year threshold

![w:1100]({EXAMPLES_CHART_FILENAME})

- A 1.5-year flood is reached in 2 of 3 years: median station {_percent(share_of_years_reaching_alert_threshold.median())} of years in the reanalysis, so thresholds and reanalysis agree.
- On floodplain and lake-fed rivers the flood lasts weeks: at the {len(above)} stations with AVG above the 1.5-year line ({by_country}), a flood above it lasts {median_days_per_flood.median():.0f} days at the median station. Peak-season weeks then average above it."""


def alert_levels_slide(checks: pd.DataFrame) -> str:
    countries = checks.groupby("country").agg(
        stations=("station_name", "size"),
        above_1_5=(
            "weeks_at_or_above_alert_threshold",
            lambda weeks: int((weeks > 0).sum()),
        ),
        above_alert=(
            "weeks_at_or_above_lowest_alert_level",
            lambda weeks: int((weeks > 0).sum()),
        ),
        days=("days_per_year_at_or_above_lowest_alert_level", "median"),
    )
    country_rows = "\n".join(
        f"| {country} | {LOWEST_ALERT_RETURN_PERIOD_BY_COUNTRY[cast(str, country)]:g} yr | {row.stations:.0f} | {row.above_1_5:.0f} | {row.above_alert:.0f} | {row.days:.0f} |"
        for country, row in countries.iterrows()
    )
    above_alert = checks[checks["weeks_at_or_above_lowest_alert_level"] > 0]
    station_rows = "\n".join(
        f"| {row.country} {code} {row.station_name} | {row.lowest_alert_return_period:g} yr | {row.weeks_at_or_above_lowest_alert_level} | {_percent(row.share_of_years_reaching_lowest_alert_level)} | {row.days_per_year_at_or_above_lowest_alert_level:.0f} |"
        for code, row in above_alert.iterrows()
    )
    return f"""<!-- _class: small -->

## Should we worry? Compare with each country's alert level, not 1.5 years

| Country | Lowest alert level | Stations | AVG ≥ 1.5 yr | AVG ≥ alert level | Days per year ≥ alert level, median station |
| --- | --- | --- | --- | --- | --- |
{country_rows}

The chart draws no threshold line below the alert level, so in ZMB the AVG line sits under the 10-year line.

**AVG at or above the alert level**, {RECOMMENDED_SPAN}:

| Station | Alert level | Weeks | Years reaching it | Days per year at or above it |
| --- | --- | --- | --- | --- |
{station_rows}

Not a data error: these rivers reach their alert level most years. Expect long or frequent alerts there once the ensemble agrees. Why none so far: until 9 December 2026 production ran GloFAS v4 forecasts with v4 thresholds, a different model; since then, up to 11 December, G5189 stayed below its alert level."""


def exceptions_slide(
    checks: pd.DataFrame, weekly: pd.DataFrame, threshold_check: pd.Series
) -> str:
    near_zero = checks[checks["weeks_near_zero"] > 0]
    zero = checks[checks["lowest_weekly_average_m3s"] == 0]
    with np.errstate(divide="ignore", invalid="ignore"):
        jumps = (
            np.exp(np.abs(np.log(weekly.shift(-1) / weekly)))
            .replace(np.inf, np.nan)
            .max()
        )
    large_jumps = int((jumps > LARGE_JUMP_FACTOR).sum())
    return f"""<!-- _class: small -->

## Exceptions to handle in the implementation

| Case | Where | Handle |
| --- | --- | --- |
| **ISO week 53** | {" and ".join(str(year) for year in WEEK_53_YEARS)} have one: 28 Dec 2026–3 Jan 2027 is week 53 | Count it as week 52, as in the averages. Let the API pick the week from the chart's first date, so the frontend needs no week rule. |
| **AVG of 0** | {len(zero)} stations have weeks that average 0 m³/s; {len(near_zero)} have weeks below {NEAR_ZERO_DISCHARGE:g} m³/s | Draw a line at 0, not 'no data': check for null, not falsy. |
| **No AVG** | Every station has all {WEEKS_PER_YEAR} weeks; a station added later has none | Nullable in the API; then no line. |
| **AVG above a threshold line** | 3 stations (previous slide) | Labels must not overlap; AVG may be the top line. |
| **Jumps between weeks** | {large_jumps} stations change by more than ×{LARGE_JUMP_FACTOR:g} from one week to the next: rivers that (nearly) dry up, or rise fast when the rains start | Accept: the line changes when the chart's first day enters a new week. |
| **Which cell** | Production samples forecast and thresholds in the station's own cell | The averages use that cell. Check: ECMWF's 1.5-year thresholds differ from our own computation for that cell by a median {100 * threshold_check.median():.1f}%, at most {_percent(threshold_check.max())}. |"""


def _front_matter() -> str:
    return """---
marp: true
paginate: true
size: 16:9
style: |
  section { font-size: 24px; padding: 56px 56px 44px; }
  h1 { font-size: 40px; }
  h2 { font-size: 32px; }
  section.chart { font-size: 19px; }
  section.chart h2 { font-size: 28px; margin-bottom: 4px; }
  section.chart img { display: block; margin: 0 auto; }
  section.chart table { font-size: 15px; margin: 6px auto 0; }
  section.chart td, section.chart th { padding: 1px 10px; }
  section.small { font-size: 19px; }
  section.small h2 { font-size: 28px; }
  section.small table { font-size: 16px; }
  section.small td, section.small th { padding: 3px 10px; }
---"""


def _save(figure: Figure, output_path: Path) -> None:
    figure.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(figure)


def _percent(value: float) -> str:
    return f"{100 * value:.0f}%"


if __name__ == "__main__":
    main()
