"""Compute candidate 'average discharge' reference levels per NRW station from the GloFAS v5 reanalysis (AB#45959)."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path
from typing import cast

import numpy as np
import pandas as pd
import xarray as xr
from analysis.glofas_v5_thresholds.download_reanalysis import (
    DEFAULT_DOWNLOAD_DIRECTORY,
    DISCHARGE,
    GLOFAS_VERSIONS,
    LAST_YEAR,
    STATION,
    TIME,
    WINDOW_RADIUS_CELLS,
)

# The v5 threshold analysis's per-station table, read as a file: its module needs a constant that left `pipelines`.
THRESHOLD_COMPARISON_PATH = (
    Path(__file__).parents[1]
    / "glofas_v5_thresholds"
    / "results"
    / "station_threshold_comparison.csv"
)
V5_FIRST_YEAR = GLOFAS_VERSIONS["v5"].first_year
RESULTS_DIRECTORY = Path(__file__).parent / "results"
AVERAGES_FILENAME = "station_average_discharge.csv"
SHARE_ABOVE_FILENAME = "share_of_days_above_average.csv"
THRESHOLD_RETURN_PERIODS = [1.5, 2.0, 5.0, 10.0]
RECENT_PERIOD_YEARS = 30
MONTHS = list(range(1, 13))
DAYS_PER_YEAR = 365.25


@dataclass(frozen=True)
class Period:
    name: str
    first_year: int
    last_year: int

    @property
    def label(self) -> str:
        return f"{self.first_year}–{self.last_year}"


FULL_PERIOD = Period("full", V5_FIRST_YEAR, LAST_YEAR)
RECENT_PERIOD = Period("recent", LAST_YEAR - RECENT_PERIOD_YEARS + 1, LAST_YEAR)
PERIODS = [FULL_PERIOD, RECENT_PERIOD]


@dataclass(frozen=True)
class AverageOption:
    name: str
    label: str


ANNUAL_MEAN = AverageOption("annual_mean", "Annual mean")
ANNUAL_MEDIAN = AverageOption("annual_median", "Annual median")
MONTHLY_MEAN = AverageOption("monthly_mean", "Monthly mean")
MONTHLY_MEAN_INTERPOLATED = AverageOption(
    "monthly_mean_interpolated", "Monthly mean, interpolated by date"
)
AVERAGE_OPTIONS = [ANNUAL_MEAN, ANNUAL_MEDIAN, MONTHLY_MEAN, MONTHLY_MEAN_INTERPOLATED]


def main() -> None:
    arguments = parse_arguments()
    stations = load_station_table()
    discharge = load_river_cell_discharge(arguments.download_directory, stations)

    averages = pd.DataFrame(
        [
            {
                **station.to_dict(),
                **compute_station_averages(
                    cast(pd.Series, discharge[station["station_code"]])
                ),
            }
            for _, station in stations.iterrows()
        ]
    )
    share_above = pd.concat(
        [
            compute_share_of_days_above(
                cast(pd.Series, discharge[code]),
                averages.set_index("station_code").loc[code],
                code,
            )
            for code in stations["station_code"]
        ],
        ignore_index=True,
    )

    RESULTS_DIRECTORY.mkdir(exist_ok=True)
    averages.to_csv(RESULTS_DIRECTORY / AVERAGES_FILENAME, index=False)
    share_above.to_csv(RESULTS_DIRECTORY / SHARE_ABOVE_FILENAME, index=False)
    print(f"Wrote {len(averages)} stations to {RESULTS_DIRECTORY / AVERAGES_FILENAME}")


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--download-directory", type=Path, default=DEFAULT_DOWNLOAD_DIRECTORY
    )
    return parser.parse_args()


def load_station_table() -> pd.DataFrame:
    """The stations with their v5 river cell and v5 (preview) thresholds, from the v5 threshold analysis."""
    comparison = pd.read_csv(THRESHOLD_COMPARISON_PATH)
    columns = cast(
        pd.DataFrame,
        comparison[
            [
                "country",
                "station_code",
                "station_name",
                "v5_river_cell_offset",
                "v5_trend_per_decade_relative",
                "v5_trend_r_squared",
                *[
                    f"v5_rp{return_period:g}"
                    for return_period in THRESHOLD_RETURN_PERIODS
                ],
            ]
        ],
    )
    return columns.sort_values(["country", "station_code"], ignore_index=True)


def load_river_cell_discharge(
    download_directory: Path, stations: pd.DataFrame
) -> pd.DataFrame:
    """Daily v5 discharge per station (columns) in the cell its v5 thresholds come from."""
    reanalysis = xr.open_dataset(download_directory / "station_discharge_v5.nc")
    series: dict[str, pd.Series] = {}
    for _, station in stations.iterrows():
        station_code = cast(str, station["station_code"])
        river_cell_offset = cast(str, station["v5_river_cell_offset"])
        row_offset, column_offset = (
            int(offset) for offset in river_cell_offset.split(",")
        )
        series[station_code] = cast(
            pd.Series,
            reanalysis[DISCHARGE]
            .sel({STATION: station_code})
            .isel(
                row=WINDOW_RADIUS_CELLS + row_offset,
                column=WINDOW_RADIUS_CELLS + column_offset,
            )
            .sel({TIME: slice(f"{FULL_PERIOD.first_year}", f"{FULL_PERIOD.last_year}")})
            .to_pandas(),
        )
    return pd.DataFrame(series)


def compute_station_averages(discharge: pd.Series) -> dict[str, float]:
    averages: dict[str, float] = {}
    for period in PERIODS:
        in_period = cast(
            pd.Series, discharge[str(period.first_year) : str(period.last_year)]
        )
        monthly_means = cast(
            pd.Series, in_period.groupby(calendar_months(in_period.index)).mean()
        )
        annual_maxima = cast(
            pd.Series, in_period.groupby(calendar_years(in_period.index)).max()
        )
        averages[f"{ANNUAL_MEAN.name}_{period.name}"] = float(in_period.mean())
        averages[f"{ANNUAL_MEDIAN.name}_{period.name}"] = float(in_period.median())
        averages[f"mean_annual_maximum_{period.name}"] = float(annual_maxima.mean())
        for month in MONTHS:
            averages[f"{MONTHLY_MEAN.name}_{period.name}_{month:02d}"] = float(
                monthly_means.loc[month]
            )
    return averages


def monthly_means(averages: pd.Series, period: Period) -> np.ndarray:
    return np.array(
        [averages[f"{MONTHLY_MEAN.name}_{period.name}_{month:02d}"] for month in MONTHS]
    )


def average_line(
    option: AverageOption,
    averages: pd.Series,
    dates: pd.DatetimeIndex,
    period: Period = FULL_PERIOD,
) -> np.ndarray:
    """The reference level that a chart starting on each date would show."""
    if option == ANNUAL_MEAN:
        return np.full(len(dates), averages[f"{ANNUAL_MEAN.name}_{period.name}"])
    if option == ANNUAL_MEDIAN:
        return np.full(len(dates), averages[f"{ANNUAL_MEDIAN.name}_{period.name}"])
    by_month = monthly_means(averages, period)
    if option == MONTHLY_MEAN:
        return by_month[calendar_months(dates) - 1]
    # Linear between the middles of the months, wrapping around the new year.
    middle_of_month_days = (np.array(MONTHS) - 0.5) * DAYS_PER_YEAR / 12
    return np.interp(
        days_of_year(dates).to_numpy(),
        middle_of_month_days,
        by_month,
        period=DAYS_PER_YEAR,
    )


def compute_share_of_days_above(
    discharge: pd.Series, averages: pd.Series, station_code: str
) -> pd.DataFrame:
    """Per option and calendar month: the share of days on which the discharge is above the reference level."""
    dates = pd.DatetimeIndex(discharge.index)
    rows: list[dict[str, object]] = []
    for option in AVERAGE_OPTIONS:
        above = pd.Series(
            discharge.to_numpy() > average_line(option, averages, dates),
            index=discharge.index,
        )
        share_by_month = cast(
            pd.Series, above.groupby(calendar_months(above.index)).mean()
        )
        for month, share in share_by_month.items():
            rows.append(
                {
                    "station_code": station_code,
                    "option": option.name,
                    "month": month,
                    "share_of_days_above": share,
                }
            )
    return pd.DataFrame(rows)


# pandas' inline type hints don't declare DatetimeIndex's calendar fields; the `.dt` accessor's are untyped.
def calendar_months(dates: pd.Index) -> pd.Index:
    return pd.Index(pd.DatetimeIndex(dates).to_series().dt.month)


def calendar_years(dates: pd.Index) -> pd.Index:
    return pd.Index(pd.DatetimeIndex(dates).to_series().dt.year)


def days_of_year(dates: pd.Index) -> pd.Index:
    return pd.Index(pd.DatetimeIndex(dates).to_series().dt.dayofyear)


if __name__ == "__main__":
    main()
