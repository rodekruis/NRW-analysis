"""
Draw the method of the flood footprint for one example GloFAS cell, in three panels: the curve of
the cell, today's discharge read off it as a return period, and that return period turned into a
flood depth. The cell and its numbers are made up, to explain the method; the other figures use
real data.

Usage (from the data directory):
    uv run python -m analysis.flood_footprint.plot_method_one_cell
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.ticker import FixedLocator, NullLocator

RESULTS_DIRECTORY = Path(__file__).parent / "results"
FIGURE_PATH = RESULTS_DIRECTORY / "method_one_cell.png"
FIGURE_RESOLUTION_DOTS_PER_INCH = 150

# The example cell: its Gumbel curve (m³/s), today's forecast discharge, and the depth of the flood
# maps at one of its pixels.
GUMBEL_LOCATION = 520.0
GUMBEL_SCALE = 190.0
FORECAST_DISCHARGE = 850.0
STATION_THRESHOLD_RETURN_PERIODS = (1.5, 2.0, 5.0, 10.0, 20.0)
FLOOD_MAP_DEPTHS_METRES = {10: 1.2, 20: 1.6, 50: 2.3}
ZERO_DEPTH_RETURN_PERIOD = 1.0
# Years of reanalysis behind the curve, one highest discharge each.
REANALYSIS_YEARS = 40
RANDOM_SEED = 7

RETURN_PERIOD_TICKS = (1.5, 2, 5, 10, 20, 50)
DEPTH_RETURN_PERIOD_TICKS = (1, 10, 20, 30, 40, 50)
CURVE_RETURN_PERIODS = np.geomspace(1.05, 60, 200)
DISCHARGE_LIMITS_CUBIC_METRES_PER_SECOND = (200.0, 1450.0)

CURVE_COLOUR = "#2c5282"
MAXIMUM_COLOUR = "#9aa5b1"
THRESHOLD_COLOUR = "#c7830a"
FORECAST_COLOUR = "#c0392b"
FLOOD_MAP_COLOUR = "#1f8a4c"
NOTE_COLOUR = "#52606d"


def main() -> None:
    forecast_return_period = gumbel_return_period(FORECAST_DISCHARGE)
    forecast_depth = depth_below_lowest_map(forecast_return_period)

    figure, (curve_axis, lookup_axis, depth_axis) = plt.subplots(
        1, 3, figsize=(15, 5.2), constrained_layout=True
    )
    plot_curve(curve_axis)
    plot_lookup(lookup_axis, forecast_return_period)
    plot_depth(depth_axis, forecast_return_period, forecast_depth)

    RESULTS_DIRECTORY.mkdir(parents=True, exist_ok=True)
    figure.savefig(FIGURE_PATH, dpi=FIGURE_RESOLUTION_DOTS_PER_INCH)
    plt.close(figure)
    print(f"Wrote {FIGURE_PATH}")


def plot_curve(axis: Axes) -> None:
    random = np.random.default_rng(RANDOM_SEED)
    ranks = np.arange(1, REANALYSIS_YEARS + 1)
    maximum_return_periods = (REANALYSIS_YEARS + 1) / ranks
    maxima = gumbel_discharge(maximum_return_periods) * random.uniform(
        0.93, 1.07, REANALYSIS_YEARS
    )
    axis.scatter(
        maximum_return_periods,
        maxima,
        s=14,
        color=MAXIMUM_COLOUR,
        label="highest discharge of a year in the reanalysis",
        zorder=2,
    )
    _plot_gumbel_curve(axis)
    _plot_station_thresholds(axis, with_values=True)
    axis.text(
        0.03,
        0.95,
        f"2 numbers per cell: location {GUMBEL_LOCATION:g}, scale {GUMBEL_SCALE:g} m³/s",
        transform=axis.transAxes,
        color=CURVE_COLOUR,
        fontweight="bold",
        va="top",
    )
    _format_discharge_axis(
        axis,
        "1 · Fit a full curve instead of just 5 threshold values\n(once, per GloFAS version)",
    )


def plot_lookup(axis: Axes, forecast_return_period: float) -> None:
    _plot_gumbel_curve(axis)
    _plot_station_thresholds(axis, with_values=False)
    axis.plot(
        [CURVE_RETURN_PERIODS[0], forecast_return_period],
        [FORECAST_DISCHARGE, FORECAST_DISCHARGE],
        color=FORECAST_COLOUR,
        linestyle="--",
    )
    axis.plot(
        [forecast_return_period, forecast_return_period],
        [DISCHARGE_LIMITS_CUBIC_METRES_PER_SECOND[0], FORECAST_DISCHARGE],
        color=FORECAST_COLOUR,
        linestyle="--",
    )
    axis.scatter(
        [forecast_return_period],
        [FORECAST_DISCHARGE],
        s=50,
        color=FORECAST_COLOUR,
        zorder=4,
        label="today's forecast in this cell",
    )
    axis.annotate(
        f"forecast: {FORECAST_DISCHARGE:g} m³/s",
        (CURVE_RETURN_PERIODS[0], FORECAST_DISCHARGE),
        xytext=(4, 6),
        textcoords="offset points",
        color=FORECAST_COLOUR,
        fontweight="bold",
    )
    axis.annotate(
        f"→ return period {forecast_return_period:.1f} years",
        (forecast_return_period, DISCHARGE_LIMITS_CUBIC_METRES_PER_SECOND[0]),
        xytext=(6, 8),
        textcoords="offset points",
        color=FORECAST_COLOUR,
        fontweight="bold",
    )
    _format_discharge_axis(
        axis,
        "2 · Map today's discharge to return period\nvia the curve (every forecast)",
        legend_location="upper left",
    )


def plot_depth(
    axis: Axes, forecast_return_period: float, forecast_depth: float
) -> None:
    return_periods = [ZERO_DEPTH_RETURN_PERIOD, *FLOOD_MAP_DEPTHS_METRES]
    depths = [0.0, *FLOOD_MAP_DEPTHS_METRES.values()]
    axis.plot(return_periods, depths, color=FLOOD_MAP_COLOUR, linewidth=2.5)
    axis.scatter(
        list(FLOOD_MAP_DEPTHS_METRES),
        list(FLOOD_MAP_DEPTHS_METRES.values()),
        marker="s",
        s=45,
        color=FLOOD_MAP_COLOUR,
        zorder=3,
    )
    for return_period, depth in FLOOD_MAP_DEPTHS_METRES.items():
        axis.annotate(
            f"{return_period}-year map: {depth:g} m",
            (return_period, depth),
            xytext=(8, -14),
            textcoords="offset points",
            color=FLOOD_MAP_COLOUR,
            ha="left",
            fontsize="small",
        )
    axis.scatter(
        [ZERO_DEPTH_RETURN_PERIOD],
        [0.0],
        marker="s",
        s=45,
        facecolor="white",
        edgecolor=FLOOD_MAP_COLOUR,
        zorder=3,
    )
    axis.plot(
        [forecast_return_period, forecast_return_period],
        [0.0, forecast_depth],
        color=FORECAST_COLOUR,
        linestyle="--",
    )
    axis.plot(
        [ZERO_DEPTH_RETURN_PERIOD, forecast_return_period],
        [forecast_depth, forecast_depth],
        color=FORECAST_COLOUR,
        linestyle="--",
    )
    axis.scatter(
        [forecast_return_period],
        [forecast_depth],
        s=50,
        color=FORECAST_COLOUR,
        zorder=4,
    )
    axis.annotate(
        f"depth {forecast_depth:.2f} m",
        (forecast_return_period, forecast_depth),
        xytext=(10, -4),
        textcoords="offset points",
        color=FORECAST_COLOUR,
        fontweight="bold",
    )
    axis.annotate(
        f"{forecast_return_period:.1f} years, from panel 2",
        (forecast_return_period, 0.0),
        xytext=(6, 8),
        textcoords="offset points",
        color=FORECAST_COLOUR,
        fontweight="bold",
    )
    axis.text(
        0.03,
        0.95,
        "Straight lines between the flood maps,\ndown to zero at 1 year",
        transform=axis.transAxes,
        color=NOTE_COLOUR,
        va="top",
    )
    axis.set_xlim(0, 66)
    axis.set_ylim(0, 2.6)
    axis.xaxis.set_major_locator(FixedLocator(DEPTH_RETURN_PERIOD_TICKS))
    axis.xaxis.set_minor_locator(NullLocator())
    axis.set_xticklabels([f"{tick:g} y" for tick in DEPTH_RETURN_PERIOD_TICKS])
    axis.set_xlabel("return period")
    axis.set_ylabel("flood depth at a pixel of this cell (m)")
    axis.set_title(
        "3 · Map today's return period to depth\nvia interpolation (every forecast)",
        loc="left",
        fontsize="large",
    )
    axis.spines[["top", "right"]].set_visible(False)


def gumbel_discharge(return_period: np.ndarray) -> np.ndarray:
    return GUMBEL_LOCATION - GUMBEL_SCALE * np.log(-np.log(1 - 1 / return_period))


def gumbel_return_period(discharge: float) -> float:
    return float(
        1 / (1 - np.exp(-np.exp(-(discharge - GUMBEL_LOCATION) / GUMBEL_SCALE)))
    )


def depth_below_lowest_map(return_period: float) -> float:
    """The depth below the lowest flood map: that map's depth, scaled down to zero at 1 year."""
    lowest_map_return_period = min(FLOOD_MAP_DEPTHS_METRES)
    return (
        FLOOD_MAP_DEPTHS_METRES[lowest_map_return_period]
        * (return_period - ZERO_DEPTH_RETURN_PERIOD)
        / (lowest_map_return_period - ZERO_DEPTH_RETURN_PERIOD)
    )


def _plot_gumbel_curve(axis: Axes) -> None:
    axis.plot(
        CURVE_RETURN_PERIODS,
        gumbel_discharge(CURVE_RETURN_PERIODS),
        color=CURVE_COLOUR,
        linewidth=2.5,
        label="Gumbel curve of this cell",
        zorder=2,
    )


def _plot_station_thresholds(axis: Axes, with_values: bool) -> None:
    return_periods = np.array(STATION_THRESHOLD_RETURN_PERIODS)
    discharges = gumbel_discharge(return_periods)
    axis.scatter(
        return_periods,
        discharges,
        marker="s",
        s=45,
        color=THRESHOLD_COLOUR,
        edgecolor="white",
        zorder=3,
        label="thresholds of a station on this cell",
    )
    if with_values:
        for return_period, discharge in zip(return_periods, discharges):
            axis.annotate(
                f"{discharge:.0f}",
                (return_period, discharge),
                xytext=(6, -12),
                textcoords="offset points",
                color=THRESHOLD_COLOUR,
                fontweight="bold",
                fontsize="small",
            )


def _format_discharge_axis(
    axis: Axes, title: str, legend_location: str = "lower right"
) -> None:
    axis.set_xscale("log")
    axis.set_xlim(CURVE_RETURN_PERIODS[0], CURVE_RETURN_PERIODS[-1])
    axis.set_ylim(*DISCHARGE_LIMITS_CUBIC_METRES_PER_SECOND)
    axis.xaxis.set_major_locator(FixedLocator(RETURN_PERIOD_TICKS))
    axis.xaxis.set_minor_locator(NullLocator())
    axis.set_xticklabels([f"{tick:g} y" for tick in RETURN_PERIOD_TICKS])
    axis.set_xlabel("return period: how rare the discharge is (log scale)")
    axis.set_ylabel("discharge in this cell (m³/s)")
    axis.set_title(title, loc="left", fontsize="large")
    axis.spines[["top", "right"]].set_visible(False)
    axis.legend(loc=legend_location, frameon=False, fontsize="small")


if __name__ == "__main__":
    main()
