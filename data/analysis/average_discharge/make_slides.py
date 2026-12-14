"""Write the slide deck on the 'average discharge' reference line from the computed averages, so it only needs a rerun when they change."""

from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import cast

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from analysis.average_discharge.compute_average_discharge import (
    ANNUAL_MEAN,
    ANNUAL_MEDIAN,
    AVERAGES_FILENAME,
    AverageOption,
    average_line,
    days_of_year,
    DEFAULT_DOWNLOAD_DIRECTORY,
    FULL_PERIOD,
    load_river_cell_discharge,
    load_station_table,
    MONTHLY_MEAN,
    MONTHLY_MEAN_INTERPOLATED,
    monthly_means,
    MONTHS,
    RECENT_PERIOD,
    RESULTS_DIRECTORY,
    SHARE_ABOVE_FILENAME,
)

SLIDES_FILENAME = "average_discharge_slides.md"
SEASONALITY_CHART_FILENAME = "seasonality_by_station.png"
EXAMPLES_CHART_FILENAME = "examples_through_the_year.png"
MOCKUPS_CHART_FILENAME = "chart_mockups.png"
SHARE_ABOVE_CHART_FILENAME = "share_of_days_above.png"
PERIOD_CHART_FILENAME = "period_difference.png"
DISTANCE_CHART_FILENAME = "distance_to_alert_threshold.png"

# Chosen to show the range of rivers: strongly seasonal, wet most of the year, lake-buffered, and a falling trend.
EXAMPLE_STATION_CODES = ["G1045", "G5368", "G1724", "G5100"]
SHARE_ABOVE_EXAMPLE_CODE = EXAMPLE_STATION_CODES[0]
SEASONALITY_CHART_MINIMUM_RATIO = 0.01
SEASONALITY_CHART_MAXIMUM_RATIO = 8
ALERT_THRESHOLD_COLUMN = "v5_rp1.5"
CHART_THRESHOLD_COLUMNS = {"v5_rp1.5": "1.5 YR", "v5_rp2": "2 YR", "v5_rp5": "5 YR"}
# The NRW chart shows lead times 0 to 7 days.
FORECAST_WINDOW_DAYS = 8
DAYS_BEFORE_PEAK_IN_WINDOW = 3
MOCKUP_EVENTS_PER_STATION = 2
MINIMUM_DAYS_BETWEEN_EVENTS = 60
RECENT_EVENT_YEARS = 10
# A month-to-month change in the monthly mean above this factor is a visible jump in the line between two forecasts.
LARGE_MONTHLY_JUMP_FACTOR = 2.0
# Stations whose recent mean differs from the full-period mean by more than this share.
PERIOD_DIFFERENCE_RELEVANCE = 0.15
# An AVG line above this share of the 1.5-year threshold nearly touches the threshold line in the chart.
CLOSE_TO_ALERT_THRESHOLD_SHARE = 0.7
MONTH_ABBREVIATIONS = ["J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N", "D"]

# The annual median is only mentioned on the method slide; the other slides compare these.
SLIDE_OPTIONS = [ANNUAL_MEAN, MONTHLY_MEAN, MONTHLY_MEAN_INTERPOLATED]
OPTION_COLOURS = {
    ANNUAL_MEAN.name: "tab:grey",
    MONTHLY_MEAN.name: "tab:green",
    MONTHLY_MEAN_INTERPOLATED.name: "tab:purple",
}
THRESHOLD_COLOURS = {"v5_rp1.5": "#f2c94c", "v5_rp2": "#f2994a", "v5_rp5": "#eb5757"}
DISCHARGE_COLOUR = "#1f4e9c"


def main() -> None:
    averages = pd.read_csv(RESULTS_DIRECTORY / AVERAGES_FILENAME).set_index(
        "station_code"
    )
    share_above = pd.read_csv(RESULTS_DIRECTORY / SHARE_ABOVE_FILENAME)
    discharge = load_river_cell_discharge(
        DEFAULT_DOWNLOAD_DIRECTORY, load_station_table()
    )
    facts = compute_facts(averages, share_above)

    plot_seasonality(facts, RESULTS_DIRECTORY / SEASONALITY_CHART_FILENAME)
    plot_examples_through_the_year(
        averages, discharge, RESULTS_DIRECTORY / EXAMPLES_CHART_FILENAME
    )
    plot_chart_mockups(averages, discharge, RESULTS_DIRECTORY / MOCKUPS_CHART_FILENAME)
    plot_share_above(share_above, RESULTS_DIRECTORY / SHARE_ABOVE_CHART_FILENAME)
    plot_period_difference(averages, RESULTS_DIRECTORY / PERIOD_CHART_FILENAME)
    plot_distance_to_alert_threshold(
        averages, RESULTS_DIRECTORY / DISTANCE_CHART_FILENAME
    )

    slides = [
        title_slide(averages, facts),
        method_slide(facts),
        examples_slide(),
        seasonality_slide(facts),
        mockups_slide(),
        share_above_slide(share_above, facts),
        month_boundaries_slide(facts),
        period_slide(averages, facts),
        distance_slide(facts),
        options_slide(facts),
        open_questions_slide(averages),
    ]
    output_path = RESULTS_DIRECTORY / SLIDES_FILENAME
    output_path.write_text(
        _front_matter() + "\n\n" + "\n\n---\n\n".join(slides) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {output_path}")


def compute_facts(averages: pd.DataFrame, share_above: pd.DataFrame) -> pd.DataFrame:
    """One row per station with the numbers the slides quote."""
    by_month = np.vstack(
        [monthly_means(averages.loc[code], FULL_PERIOD) for code in averages.index]
    )
    annual_mean = averages[f"{ANNUAL_MEAN.name}_{FULL_PERIOD.name}"].to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        jumps = np.abs(np.log(np.roll(by_month, -1, axis=1) / by_month))
    share_spread = (
        share_above.groupby(["station_code", "option"])["share_of_days_above"]
        .agg(lambda shares: shares.max() - shares.min())
        .unstack()
    )
    return pd.DataFrame(
        {
            "country": averages["country"],
            "wettest_month_ratio": by_month.max(axis=1) / annual_mean,
            "driest_month_ratio": by_month.min(axis=1) / annual_mean,
            "largest_monthly_jump_factor": np.exp(np.nanmax(jumps, axis=1)),
            "recent_against_full": averages[f"{ANNUAL_MEAN.name}_{RECENT_PERIOD.name}"]
            / averages[f"{ANNUAL_MEAN.name}_{FULL_PERIOD.name}"],
            "annual_mean_against_alert": annual_mean / averages[ALERT_THRESHOLD_COLUMN],
            "annual_median_against_mean": averages[
                f"{ANNUAL_MEDIAN.name}_{FULL_PERIOD.name}"
            ]
            / annual_mean,
            "wettest_month_against_alert": by_month.max(axis=1)
            / averages[ALERT_THRESHOLD_COLUMN],
            "driest_month_against_alert": by_month.min(axis=1)
            / averages[ALERT_THRESHOLD_COLUMN],
            **{
                f"share_spread_{option.name}": share_spread[option.name]
                for option in SLIDE_OPTIONS
            },
        },
        index=averages.index,
    )


def plot_seasonality(facts: pd.DataFrame, output_path: Path) -> None:
    """Per station, one bar from its driest to its wettest monthly mean, relative to its annual mean."""
    ordered = facts.assign(
        spread=facts["wettest_month_ratio"] / facts["driest_month_ratio"]
    ).sort_values("spread")
    positions = np.arange(len(ordered))
    is_example = ordered.index.isin(EXAMPLE_STATION_CODES)
    figure, axis = plt.subplots(figsize=(12, 4.8))
    axis.vlines(
        positions,
        ordered["driest_month_ratio"],
        ordered["wettest_month_ratio"],
        color=np.where(is_example, DISCHARGE_COLOUR, "lightgrey"),
        linewidth=5,
    )
    axis.axhline(1, color=OPTION_COLOURS[ANNUAL_MEAN.name], linewidth=2)
    axis.annotate(
        "annual mean",
        (1, 1),
        xycoords=("axes fraction", "data"),
        xytext=(-4, 4),
        textcoords="offset points",
        ha="right",
        color=OPTION_COLOURS[ANNUAL_MEAN.name],
    )
    examples = [
        (position, code, row)
        for position, (code, row) in zip(positions, ordered.iterrows(), strict=True)
        if code in EXAMPLE_STATION_CODES
    ]
    for label_index, (position, code, row) in enumerate(examples):
        axis.annotate(
            f"{row['country']} {code}",
            (position, row["driest_month_ratio"]),
            xytext=(0, -12 - 12 * (label_index % 2)),
            textcoords="offset points",
            ha="center",
            fontsize=9,
            color=DISCHARGE_COLOUR,
        )
    axis.set_yscale("log")
    axis.set_ylim(SEASONALITY_CHART_MINIMUM_RATIO, SEASONALITY_CHART_MAXIMUM_RATIO)
    axis.set_yticks(
        [0.01, 0.1, 0.2, 0.5, 1, 2, 5],
        ["≤×0.01", "×0.1", "×0.2", "×0.5", "×1", "×2", "×5"],
    )
    axis.set_xticks([])
    axis.set_xlabel("Stations, from least to most seasonal")
    axis.set_ylabel("Monthly mean ÷ annual mean")
    _save(figure, output_path)


def plot_examples_through_the_year(
    averages: pd.DataFrame, discharge: pd.DataFrame, output_path: Path
) -> None:
    figure, axes = plt.subplots(2, 2, figsize=(13, 6.6))
    # A non-leap year, so day 1..365 maps to one date each.
    year_dates = pd.date_range("2025-01-01", "2025-12-31")
    for axis, code in zip(axes.flat, EXAMPLE_STATION_CODES, strict=True):
        station = averages.loc[code]
        series = cast(pd.Series, discharge[code])
        by_day = series.groupby(days_of_year(series.index))
        days = np.arange(1, 366)
        axis.fill_between(
            year_dates,
            by_day.quantile(0.1).reindex(days),
            by_day.quantile(0.9).reindex(days),
            color=DISCHARGE_COLOUR,
            alpha=0.15,
            linewidth=0,
            label="Daily discharge, 10–90%",
        )
        axis.plot(
            year_dates,
            cast(pd.Series, by_day.mean()).reindex(days),
            color=DISCHARGE_COLOUR,
            linewidth=1,
            label="Daily discharge, mean",
        )
        for option in SLIDE_OPTIONS:
            axis.plot(
                year_dates,
                average_line(option, station, year_dates),
                color=OPTION_COLOURS[option.name],
                linewidth=2,
                drawstyle="steps-post" if option == MONTHLY_MEAN else "default",
                label=option.label,
            )
        _draw_thresholds(axis, station)
        axis.set_title(
            f"{station['country']} {code} {_station_name(station)}", fontsize=11
        )
        axis.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b"))
        axis.set_ylabel("m³/s")
    handles, labels = axes.flat[0].get_legend_handles_labels()
    figure.legend(
        handles, labels, loc="lower center", ncol=5, fontsize=9, frameon=False
    )
    figure.suptitle(
        f"Through the year, {FULL_PERIOD.label}: the options against the daily discharge"
    )
    figure.tight_layout(rect=(0, 0.07, 1, 1))
    _save(figure, output_path)


def plot_chart_mockups(
    averages: pd.DataFrame, discharge: pd.DataFrame, output_path: Path
) -> None:
    """Recent events in the reanalysis, drawn like the NRW chart, with the annual and the monthly mean as AVG."""
    figure, axes = plt.subplots(
        MOCKUP_EVENTS_PER_STATION,
        len(EXAMPLE_STATION_CODES),
        figsize=(14, 6.4),
    )
    for column, code in enumerate(EXAMPLE_STATION_CODES):
        station = averages.loc[code]
        series = cast(pd.Series, discharge[code])
        for row, window_start in enumerate(_event_windows(series, station)):
            axis = axes[row, column]
            window = cast(
                pd.Series,
                series[
                    window_start : window_start
                    + pd.Timedelta(days=FORECAST_WINDOW_DAYS - 1)
                ],
            )
            axis.plot(window.index, window, color=DISCHARGE_COLOUR, linewidth=2)
            for option in [ANNUAL_MEAN, MONTHLY_MEAN]:
                level = average_line(option, station, pd.DatetimeIndex([window_start]))[
                    0
                ]
                axis.axhline(
                    level,
                    color=OPTION_COLOURS[option.name],
                    linestyle="--",
                    linewidth=1.5,
                )
                axis.annotate(
                    f"AVG {'year' if option == ANNUAL_MEAN else window_start.strftime('%b')}",
                    (1.0, level),
                    xycoords=("axes fraction", "data"),
                    fontsize=8,
                    color=OPTION_COLOURS[option.name],
                    va="center",
                )
            _draw_thresholds(axis, station, labels_on_right=True)
            axis.set_title(
                f"{station['country']} {code}, {window_start:%-d %b %Y}", fontsize=10
            )
            axis.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%-d.%-m"))
            axis.tick_params(labelsize=8)
    figure.suptitle(
        f"Recent events as an {FORECAST_WINDOW_DAYS}-day NRW chart: grey = annual mean as AVG, green = mean of that month"
    )
    figure.tight_layout()
    _save(figure, output_path)


def _event_windows(series: pd.Series, station: pd.Series) -> list[pd.Timestamp]:
    """The largest recent events above the alert threshold (else the largest peaks), as chart start dates."""
    recent = cast(
        pd.Series, series[str(FULL_PERIOD.last_year - RECENT_EVENT_YEARS + 1) :]
    )
    peaks: list[pd.Timestamp] = []
    for day in pd.DatetimeIndex(recent.sort_values(ascending=False).index):
        if all(abs((day - peak).days) >= MINIMUM_DAYS_BETWEEN_EVENTS for peak in peaks):
            peaks.append(day)
        if len(peaks) == MOCKUP_EVENTS_PER_STATION:
            break
    return sorted(
        cast(pd.Timestamp, peak - pd.Timedelta(days=DAYS_BEFORE_PEAK_IN_WINDOW))
        for peak in peaks
    )


def plot_share_above(share_above: pd.DataFrame, output_path: Path) -> None:
    """For one example station: per month, the share of days above each line."""
    figure, axis = plt.subplots(figsize=(10, 4.2))
    example = cast(
        pd.DataFrame,
        share_above[share_above["station_code"] == SHARE_ABOVE_EXAMPLE_CODE],
    )
    for option in [ANNUAL_MEAN, MONTHLY_MEAN]:
        shares = cast(pd.DataFrame, example[example["option"] == option.name])
        shares = shares.sort_values("month")
        axis.plot(
            shares["month"],
            shares["share_of_days_above"],
            marker="o",
            linewidth=2.5,
            color=OPTION_COLOURS[option.name],
            label=f"AVG = {option.label.lower()}",
        )
    axis.set_xticks(MONTHS, MONTH_ABBREVIATIONS)
    axis.set_ylim(0, 1)
    axis.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    axis.set_ylabel("Days above the AVG line")
    axis.grid(axis="y", alpha=0.3)
    axis.legend(frameon=False)
    _save(figure, output_path)


def plot_period_difference(averages: pd.DataFrame, output_path: Path) -> None:
    ratio = (
        averages[f"{ANNUAL_MEAN.name}_{RECENT_PERIOD.name}"]
        / averages[f"{ANNUAL_MEAN.name}_{FULL_PERIOD.name}"]
    ).sort_values()
    figure, axis = plt.subplots(figsize=(12, 4.6))
    colours = [
        "tab:red" if abs(value - 1) > PERIOD_DIFFERENCE_RELEVANCE else "tab:blue"
        for value in ratio
    ]
    axis.bar(range(len(ratio)), ratio - 1, color=colours)
    axis.axhline(0, color="black", linewidth=0.8)
    for limit in [-PERIOD_DIFFERENCE_RELEVANCE, PERIOD_DIFFERENCE_RELEVANCE]:
        axis.axhline(limit, color="grey", linestyle=":", linewidth=0.8)
    axis.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    labelled = ratio[(ratio - 1).abs() > PERIOD_DIFFERENCE_RELEVANCE]
    axis.set_xticks(
        [ratio.index.get_loc(code) for code in labelled.index],
        [f"{averages.loc[code, 'country']} {code}" for code in labelled.index],
        rotation=90,
        fontsize=8,
    )
    axis.set_ylabel(f"Mean {RECENT_PERIOD.label} vs {FULL_PERIOD.label}")
    axis.set_title(
        f"Annual mean over the last {RECENT_PERIOD.last_year - RECENT_PERIOD.first_year + 1} years against all {FULL_PERIOD.last_year - FULL_PERIOD.first_year + 1} years, per station"
    )
    _save(figure, output_path)


def plot_distance_to_alert_threshold(averages: pd.DataFrame, output_path: Path) -> None:
    by_month = np.vstack(
        [monthly_means(averages.loc[code], FULL_PERIOD) for code in averages.index]
    )
    alert = averages[ALERT_THRESHOLD_COLUMN].to_numpy()
    series = {
        ANNUAL_MEAN.label: averages[f"{ANNUAL_MEAN.name}_{FULL_PERIOD.name}"].to_numpy()
        / alert,
        "Monthly mean, driest month": by_month.min(axis=1) / alert,
        "Monthly mean, wettest month": by_month.max(axis=1) / alert,
    }
    colours = [
        OPTION_COLOURS[ANNUAL_MEAN.name],
        OPTION_COLOURS[MONTHLY_MEAN.name],
        OPTION_COLOURS[MONTHLY_MEAN.name],
    ]
    figure, axis = plt.subplots(figsize=(10, 4.6))
    for position, (values, colour) in enumerate(
        zip(series.values(), colours, strict=True), start=1
    ):
        jitter = np.random.default_rng(position).uniform(-0.15, 0.15, len(values))
        axis.scatter(values, position + jitter, s=12, color=colour, alpha=0.7)
        axis.plot(
            [np.median(values)] * 2, [position - 0.3, position + 0.3], color="black"
        )
    axis.set_yticks(range(1, len(series) + 1), list(series))
    axis.set_xscale("log")
    axis.axvline(1, color=THRESHOLD_COLOURS[ALERT_THRESHOLD_COLUMN], linewidth=2)
    axis.set_xticks(
        [0.001, 0.003, 0.01, 0.03, 0.1, 0.3, 1, 3],
        ["0.1%", "0.3%", "1%", "3%", "10%", "30%", "100%", "300%"],
    )
    axis.set_xlabel(
        "AVG line as a share of the station's 1.5-year (alert) threshold; black = median"
    )
    axis.set_title("How far below the alert threshold the AVG line sits")
    _save(figure, output_path)


def _draw_thresholds(
    axis: Axes, station: pd.Series, labels_on_right: bool = False
) -> None:
    for column, label in CHART_THRESHOLD_COLUMNS.items():
        axis.axhline(
            cast(float, station[column]),
            color=THRESHOLD_COLOURS[column],
            linestyle=":",
            linewidth=1.2,
        )
        if labels_on_right:
            axis.annotate(
                label,
                (1.0, station[column]),
                xycoords=("axes fraction", "data"),
                fontsize=8,
                color=THRESHOLD_COLOURS[column],
                va="center",
            )


def _station_name(station: pd.Series) -> str:
    name = str(station["station_name"])
    return "" if name.lower() == "na" else f"({name})"


def _save(figure: Figure, output_path: Path) -> None:
    figure.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close(figure)


def title_slide(averages: pd.DataFrame, facts: pd.DataFrame) -> str:
    return f"""# An 'average discharge' line in the NRW flood chart

Analysis for AB#45959, {date.today():%-d %B %Y}: {len(averages)} NRW stations, GloFAS v5 reanalysis {FULL_PERIOD.label}.

**Question:** which 'average' should the AVG line in the river discharge chart show?

- The design shows one flat, dashed line labelled AVG, below the return-period lines.
- Rivers are seasonal: at the median station, the wettest month's mean is {_ratio(_median(facts, "wettest_month_ratio"))} the annual mean, the driest {_ratio(_median(facts, "driest_month_ratio"))}.
- So the main choice is **one value per station** or **one value per station and month**, and then **which years**."""


def method_slide(facts: pd.DataFrame) -> str:
    return f"""<!-- _class: small -->

## Data and options

**Data:** the [GloFAS v5 daily reanalysis](https://ewds.climate.copernicus.eu/datasets/cems-glofas-historical), {FULL_PERIOD.label}, already downloaded for the v5 threshold analysis (AB#45890). Per station, the cell its v5 thresholds come from. No new download needed.

**Why v5:** NRW switches forecasts and thresholds to v5 together; the average must come from the same model as the forecast line, or it is off by the model difference (v5 thresholds are a median ×0.67 of v4).

**Options, each one value per chart:**

| Option | Per station | The chart shows |
| --- | --- | --- |
| {ANNUAL_MEAN.label} (of all days) | 1 value | the same line all year |
| {MONTHLY_MEAN.label} | 12 values | the mean of the forecast's start month |
| {MONTHLY_MEAN_INTERPOLATED.label} | 12 values | the same, but smooth between the middles of the months |

**Mean or median:** a median ('a typical day') is also possible. It is lower, as a few flood days pull the mean up: at the median station, the median is {_percent(_median(facts, "annual_median_against_mean"))} of the mean. The rest of this deck uses the mean.

**Periods:** all years, {FULL_PERIOD.label}, or the last 30, {RECENT_PERIOD.label}. Both run to {FULL_PERIOD.last_year}, the last full year.

**Thresholds** in the charts are the v5 previews of AB#45891."""


def seasonality_slide(facts: pd.DataFrame) -> str:
    strongly_seasonal = int(
        (facts["wettest_month_ratio"] / facts["driest_month_ratio"] > 5).sum()
    )
    return f"""<!-- _class: chart -->

## All stations: most rivers are strongly seasonal

![w:1050]({SEASONALITY_CHART_FILENAME})

One bar per station: from its driest month's mean (bottom) to its wettest month's mean (top), relative to its annual mean. The four example stations in blue: three of them are among the *least* seasonal.

Median station: wettest month {_ratio(_median(facts, "wettest_month_ratio"))}, driest {_ratio(_median(facts, "driest_month_ratio"))} the annual mean. {strongly_seasonal} of {len(facts)} stations have a wettest month more than 5× their driest."""


def examples_slide() -> str:
    return f"""<!-- _class: chart -->

## Four example stations through the year

![w:1120]({EXAMPLES_CHART_FILENAME})

The annual mean (grey) is one line all year; the monthly mean (green) follows the season."""


def mockups_slide() -> str:
    return f"""<!-- _class: chart -->

## What a user would see, on recent events in the reanalysis

![w:1150]({MOCKUPS_CHART_FILENAME})

The annual mean is far below most events; the month's mean says how unusual the flow is *for this time of year*."""


def share_above_slide(share_above: pd.DataFrame, facts: pd.DataFrame) -> str:
    example = cast(
        pd.DataFrame,
        share_above[share_above["station_code"] == SHARE_ABOVE_EXAMPLE_CODE],
    )

    def monthly_shares(option: AverageOption) -> pd.Series:
        of_option = cast(pd.DataFrame, example[example["option"] == option.name])
        return cast(pd.Series, of_option.set_index("month")["share_of_days_above"])

    annual = monthly_shares(ANNUAL_MEAN)
    monthly = monthly_shares(MONTHLY_MEAN)
    return f"""<!-- _class: chart -->

## Is 'above AVG' a warning, or just the rainy season?

![w:850]({SHARE_ABOVE_CHART_FILENAME})

{facts.loc[SHARE_ABOVE_EXAMPLE_CODE, "country"]} {SHARE_ABOVE_EXAMPLE_CODE}, gap between its highest and lowest month:

- **{ANNUAL_MEAN.label}** (grey): {_percent(annual.max())} in {_month_name(int(cast(int, annual.idxmax())))} − {_percent(annual.min())} in {_month_name(int(cast(int, annual.idxmin())))} = **{_percent(annual.max() - annual.min())}**. 'Above AVG' mostly means 'rainy season'.
- **{MONTHLY_MEAN.label}** (green): {_percent(monthly.max())} in {_month_name(int(cast(int, monthly.idxmax())))} − {_percent(monthly.min())} in {_month_name(int(cast(int, monthly.idxmin())))} = **{_percent(monthly.max() - monthly.min())}**. 'Above AVG' means 'high for this time of year'.

The same gap for all {len(facts)} stations, median: **{_percent(_median(facts, f"share_spread_{ANNUAL_MEAN.name}"))}** with the {ANNUAL_MEAN.label.lower()}, **{_percent(_median(facts, f"share_spread_{MONTHLY_MEAN.name}"))}** with the {MONTHLY_MEAN.label.lower()}."""


def _month_name(month: int) -> str:
    return date(2025, month, 1).strftime("%B")


def month_boundaries_slide(facts: pd.DataFrame) -> str:
    large_jumps = facts[
        facts["largest_monthly_jump_factor"] > LARGE_MONTHLY_JUMP_FACTOR
    ]
    return f"""<!-- _class: small -->

## The catch of a monthly mean: jumps at month boundaries

A forecast on 31 May and one on 1 June show the May and the June mean.

- Median station: the largest change from one month to the next is {_ratio(_median(facts, "largest_monthly_jump_factor"))}.
- {len(large_jumps)} of {len(facts)} stations have a jump of more than {_ratio(LARGE_MONTHLY_JUMP_FACTOR)} somewhere in the year.

**{MONTHLY_MEAN_INTERPOLATED.label}** removes the jumps with the same 12 values per station: the backend interpolates linearly between the middles of the months, for the forecast's start date.

- Pro: no jump from one day's forecast to the next.
- Con: harder to label. 'Mean for June' becomes 'mean for this time of year'."""


def period_slide(averages: pd.DataFrame, facts: pd.DataFrame) -> str:
    relevant = cast(
        pd.DataFrame,
        facts[(facts["recent_against_full"] - 1).abs() > PERIOD_DIFFERENCE_RELEVANCE],
    ).sort_values("recent_against_full")
    rows = "\n".join(
        f"| {row.country} {code} | {_signed_percent(row.recent_against_full - 1)} | {_signed_percent(averages.loc[code, 'v5_trend_per_decade_relative'])} |"
        for code, row in relevant.iterrows()
    )
    return f"""<!-- _class: chart -->

## Which years: all {FULL_PERIOD.last_year - FULL_PERIOD.first_year + 1}, or the last 30?

![w:1000]({PERIOD_CHART_FILENAME})

Median difference {_signed_percent(_median(facts, "recent_against_full") - 1)}; {len(relevant)} stations differ by more than {_percent(PERIOD_DIFFERENCE_RELEVANCE)}:

| Station | Last 30 vs all years | Trend in annual peaks, per decade |
| --- | --- | --- |
{rows}"""


def distance_slide(facts: pd.DataFrame) -> str:
    close_in_wettest_month = int(
        (facts["wettest_month_against_alert"] > CLOSE_TO_ALERT_THRESHOLD_SHARE).sum()
    )
    return f"""<!-- _class: chart -->

## How far below the alert threshold the line sits

![w:900]({DISTANCE_CHART_FILENAME})

Medians: {ANNUAL_MEAN.label.lower()} {_percent(_median(facts, "annual_mean_against_alert"))}, wettest month {_percent(_median(facts, "wettest_month_against_alert"))} of the 1.5-year threshold.

- **Monthly mean:** in the wettest month, {close_in_wettest_month} of {len(facts)} stations have AVG above {_percent(CLOSE_TO_ALERT_THRESHOLD_SHARE)} of the 1.5-year line, so the two lines nearly touch during wet-season events.
- **Annual line:** a low line stretches the y-axis and squeezes the forecast into the top of the chart."""


def options_slide(facts: pd.DataFrame) -> str:
    def spread(option: AverageOption) -> str:
        return _percent(_median(facts, f"share_spread_{option.name}"))

    return f"""<!-- _class: small -->

## The options side by side

| | {ANNUAL_MEAN.label} | {MONTHLY_MEAN.label} | {MONTHLY_MEAN_INTERPOLATED.label} |
| --- | --- | --- | --- |
| Values per station | 1 | 12 | 12 |
| 'Above AVG' differs between months by (median) | {spread(ANNUAL_MEAN)} | {spread(MONTHLY_MEAN)} | {spread(MONTHLY_MEAN_INTERPOLATED)} |
| Line ÷ 1.5-year threshold (median) | {_percent(_median(facts, "annual_mean_against_alert"))} | {_percent(_median(facts, "driest_month_against_alert"))}–{_percent(_median(facts, "wettest_month_against_alert"))} | same |
| Jumps between forecasts | no | at month boundaries | no |
| Label in the chart | AVG | AVG (June) | AVG (this time of year) |

**To decide:** the option, and the period ({FULL_PERIOD.label} or {RECENT_PERIOD.label})."""


def open_questions_slide(averages: pd.DataFrame) -> str:
    g5100 = averages.loc["G5100"]
    return f"""<!-- _class: small -->

## Notes for the implementation

- **One value per chart:** for a monthly option, take the month (or date) of the forecast start, so the line stays flat as in the design.
- **Data path:** a one-time script writes the values into the seed station files, and a data migration writes them into production, as for the v5 thresholds.
- **Other hazards:** the API field is kept generic (an average reference level on the event details), so other hazards can fill it later.
- **Trend stations, e.g. SSD G5100:** its v5 thresholds are lowered to the {FULL_PERIOD.last_year} level of a falling trend ({_signed_percent(g5100["v5_trend_per_decade_relative"])} per decade in annual peaks). Its mean over {FULL_PERIOD.label} ({g5100[f"{ANNUAL_MEAN.name}_{FULL_PERIOD.name}"]:,.0f} m³/s) is above its 1.5-year threshold ({g5100[ALERT_THRESHOLD_COLUMN]:,.0f} m³/s). The averages are not trend-adjusted; a shorter period reduces this, but does not remove it."""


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
  section.chart table { font-size: 14px; margin: 6px auto 0; }
  section.chart td, section.chart th { padding: 1px 10px; }
  section.small { font-size: 20px; }
  section.small table { font-size: 17px; }
  section.small td, section.small th { padding: 4px 12px; }
---"""


def _median(facts: pd.DataFrame, column: str) -> float:
    return cast(pd.Series, facts[column]).median()


def _ratio(value: float) -> str:
    return f"×{value:.1f}"


def _percent(value: float) -> str:
    return f"{100 * value:.0f}%"


def _signed_percent(value: float) -> str:
    return f"{100 * value:+.0f}%"


if __name__ == "__main__":
    main()
