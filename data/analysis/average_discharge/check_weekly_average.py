"""Check the weekly average discharge for the AVG line (AB#45959): exceptions to handle, threshold crossings, and which years to average over."""

from __future__ import annotations

import argparse
import json
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import cast

import numpy as np
import pandas as pd
import xarray as xr
from analysis.average_discharge.compute_average_discharge import (
    DEFAULT_DOWNLOAD_DIRECTORY,
    RESULTS_DIRECTORY,
    calendar_years,
)
from analysis.glofas_v5_thresholds.download_reanalysis import (
    DISCHARGE,
    LAST_YEAR,
    STATION,
    TIME,
    WINDOW_RADIUS_CELLS,
)
from shared.data_helpers import get_seed_data_repo_path

# The published thresholds that production uses; read from git, so the local checkout's branch does not matter.
DEFAULT_SEED_REVISION = "origin/main"
STATION_THRESHOLDS_DIRECTORY = "hazard/flood/glofas-stations"
NRW_COUNTRIES = ["ETH", "KEN", "MWI", "PHL", "UGA", "ZMB"]
# The lowest severity class per country in FLOOD_CLASSIFICATION_BY_COUNTRY (NRW api-service, seed-alert-configs.const.ts);
# NRW alerts from this return period on, and the chart draws no lower threshold line.
LOWEST_ALERT_RETURN_PERIOD_BY_COUNTRY = {
    "ETH": 2.0,
    "KEN": 5.0,
    "MWI": 5.0,
    "PHL": 5.0,
    "UGA": 1.5,
    "ZMB": 10.0,
}
ALERT_RETURN_PERIOD = 1.5
SECOND_RETURN_PERIOD = 2.0
# ISO week 53 exists in only some years; its days count towards week 52.
WEEKS_PER_YEAR = 52
SPAN_FIRST_YEARS = [1980, 1996, 2006, 2016]
RECOMMENDED_FIRST_YEAR = 1996
BOOTSTRAP_SAMPLES = 200
BOOTSTRAP_SEED = 0
# A weekly average below this is drawn as a line at (nearly) zero.
NEAR_ZERO_DISCHARGE = 1.0
# Between two consecutive weeks, a change above this factor is a visible jump of the line.
LARGE_JUMP_FACTOR = 2.0

WEEKLY_AVERAGES_FILENAME = "weekly_average_discharge.csv"
SPAN_COMPARISON_FILENAME = "weekly_average_span_comparison.csv"
STATION_CHECKS_FILENAME = "weekly_average_station_checks.csv"


@dataclass(frozen=True)
class SeedStation:
    country: str
    code: str
    name: str
    thresholds: dict[float, float]


def main() -> None:
    arguments = parse_arguments()
    stations = load_published_stations(arguments.seed_revision)
    discharge = load_station_cell_discharge(arguments.download_directory, stations)
    weeks = iso_weeks(pd.DatetimeIndex(discharge.index))
    alert_thresholds = pd.Series(
        {station.code: station.thresholds[ALERT_RETURN_PERIOD] for station in stations}
    )
    lowest_alert_thresholds = pd.Series(
        {station.code: lowest_alert_threshold(station) for station in stations}
    )

    spans = pd.DataFrame(
        [
            compare_span(
                discharge, weeks, alert_thresholds, lowest_alert_thresholds, first_year
            )
            for first_year in SPAN_FIRST_YEARS
        ]
    )
    recommended = weekly_averages(discharge, weeks, RECOMMENDED_FIRST_YEAR)
    checks = check_stations(stations, discharge, recommended)

    RESULTS_DIRECTORY.mkdir(exist_ok=True)
    spans.to_csv(RESULTS_DIRECTORY / SPAN_COMPARISON_FILENAME, index=False)
    checks.to_csv(RESULTS_DIRECTORY / STATION_CHECKS_FILENAME)
    (
        cast(pd.Series, recommended.stack())
        .rename("average_discharge_m3s")
        .rename_axis(["week", "station_code"])
        .reset_index()
        .sort_values(["station_code", "week"])
        .to_csv(RESULTS_DIRECTORY / WEEKLY_AVERAGES_FILENAME, index=False)
    )
    print(spans.round(3).to_string(index=False))
    print(f"Wrote {len(stations)} stations to {RESULTS_DIRECTORY}")


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--download-directory", type=Path, default=DEFAULT_DOWNLOAD_DIRECTORY
    )
    parser.add_argument("--seed-revision", default=DEFAULT_SEED_REVISION)
    return parser.parse_args()


def load_published_stations(seed_revision: str) -> list[SeedStation]:
    seed_repo_path = get_seed_data_repo_path()
    stations: list[SeedStation] = []
    for country in NRW_COUNTRIES:
        content = subprocess.run(
            [
                "git",
                "-C",
                str(seed_repo_path),
                "show",
                f"{seed_revision}:{STATION_THRESHOLDS_DIRECTORY}/{country}_station_thresholds.json",
            ],
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        for entry in json.loads(content):
            stations.append(
                SeedStation(
                    country=country,
                    code=str(entry["station_code"]),
                    name=str(entry["station_name"]),
                    thresholds={
                        float(threshold["return_period"]): float(
                            threshold["threshold_value"]
                        )
                        for threshold in entry["thresholds"]
                    },
                )
            )
    return stations


def load_station_cell_discharge(
    download_directory: Path, stations: list[SeedStation]
) -> pd.DataFrame:
    """Daily discharge per station (columns) in the station's own cell, where production samples the forecast and the thresholds."""
    reanalysis = xr.open_dataset(download_directory / "station_discharge_v5.nc")
    discharge_by_station = cast(
        pd.DataFrame,
        reanalysis[DISCHARGE]
        .isel(row=WINDOW_RADIUS_CELLS, column=WINDOW_RADIUS_CELLS)
        .sel({STATION: [station.code for station in stations]})
        .sel({TIME: slice(str(min(SPAN_FIRST_YEARS)), str(LAST_YEAR))})
        .to_pandas(),
    )
    return discharge_by_station.T


def iso_weeks(dates: pd.DatetimeIndex) -> np.ndarray:
    return np.minimum(dates.isocalendar().week.to_numpy(), WEEKS_PER_YEAR)


def weekly_averages(
    discharge: pd.DataFrame, weeks: np.ndarray, first_year: int
) -> pd.DataFrame:
    in_span = calendar_years(discharge.index) >= first_year
    return cast(pd.DataFrame, discharge[in_span].groupby(weeks[in_span]).mean())


def lowest_alert_threshold(station: SeedStation) -> float:
    return station.thresholds[LOWEST_ALERT_RETURN_PERIOD_BY_COUNTRY[station.country]]


def compare_span(
    discharge: pd.DataFrame,
    weeks: np.ndarray,
    alert_thresholds: pd.Series,
    lowest_alert_thresholds: pd.Series,
    first_year: int,
) -> dict[str, float | int | str]:
    averages = weekly_averages(discharge, weeks, first_year)
    at_or_above = averages.div(alert_thresholds) >= 1
    at_or_above_lowest_alert = averages.div(lowest_alert_thresholds) >= 1
    with np.errstate(divide="ignore", invalid="ignore"):
        jump_factors = np.exp(np.abs(np.log(averages.shift(-1) / averages)))
    largest_jumps = jump_factors.replace(np.inf, np.nan).max()
    uncertainty = _bootstrap_relative_uncertainty(discharge, weeks, first_year)
    return {
        "span": f"{first_year}–{LAST_YEAR}",
        "years": LAST_YEAR - first_year + 1,
        "relative_uncertainty_median": float(np.nanmedian(uncertainty)),
        "relative_uncertainty_p90": float(np.nanpercentile(uncertainty, 90)),
        "largest_weekly_jump_median": float(largest_jumps.median()),
        "stations_with_large_jump": int((largest_jumps > LARGE_JUMP_FACTOR).sum()),
        "station_weeks_at_or_above_alert_threshold": int(at_or_above.values.sum()),
        "stations_at_or_above_alert_threshold": int(at_or_above.any().sum()),
        "station_weeks_at_or_above_lowest_alert_level": int(
            at_or_above_lowest_alert.values.sum()
        ),
        "stations_at_or_above_lowest_alert_level": int(
            at_or_above_lowest_alert.any().sum()
        ),
    }


def _bootstrap_relative_uncertainty(
    discharge: pd.DataFrame, weeks: np.ndarray, first_year: int
) -> np.ndarray:
    """How much each weekly average changes when the years are resampled: the chance part of the average."""
    years_of_days = calendar_years(discharge.index)
    in_span = years_of_days >= first_year
    by_year_and_week = cast(
        pd.DataFrame,
        discharge[in_span].groupby([years_of_days[in_span], weeks[in_span]]).mean(),
    )
    years = by_year_and_week.index.get_level_values(0).unique().to_numpy()
    generator = np.random.default_rng(BOOTSTRAP_SEED)
    samples = np.stack(
        [
            cast(
                pd.DataFrame,
                pd.concat(
                    [
                        by_year_and_week.loc[year]
                        for year in generator.choice(years, len(years))
                    ]
                )
                .groupby(level=0)
                .mean(),
            ).to_numpy()
            for _ in range(BOOTSTRAP_SAMPLES)
        ]
    )
    with np.errstate(divide="ignore", invalid="ignore"):
        return samples.std(axis=0) / samples.mean(axis=0)


def check_stations(
    stations: list[SeedStation], discharge: pd.DataFrame, averages: pd.DataFrame
) -> pd.DataFrame:
    """Per station, the checks for the recommended span: threshold crossings, near-zero lines and how often floods reach the alert threshold."""
    recent = cast(
        pd.DataFrame,
        discharge[calendar_years(discharge.index) >= RECOMMENDED_FIRST_YEAR],
    )
    rows: dict[str, dict[str, object]] = {}
    for station in stations:
        alert_threshold = station.thresholds[ALERT_RETURN_PERIOD]
        lowest_alert = lowest_alert_threshold(station)
        series = cast(pd.Series, recent[station.code])
        years_of_days = calendar_years(series.index)
        above_threshold = series >= alert_threshold
        above_lowest_alert = series >= lowest_alert
        weekly = cast(pd.Series, averages[station.code])
        rows[station.code] = {
            "country": station.country,
            "station_name": station.name,
            "alert_threshold_m3s": alert_threshold,
            "lowest_alert_return_period": LOWEST_ALERT_RETURN_PERIOD_BY_COUNTRY[
                station.country
            ],
            "lowest_alert_threshold_m3s": lowest_alert,
            "weeks_at_or_above_lowest_alert_level": int((weekly >= lowest_alert).sum()),
            "share_of_years_reaching_lowest_alert_level": float(
                cast(pd.Series, above_lowest_alert.groupby(years_of_days).any()).mean()
            ),
            "days_per_year_at_or_above_lowest_alert_level": float(
                cast(pd.Series, above_lowest_alert.groupby(years_of_days).sum()).mean()
            ),
            "highest_weekly_average_m3s": float(weekly.max()),
            "lowest_weekly_average_m3s": float(weekly.min()),
            "weeks_at_or_above_alert_threshold": int((weekly >= alert_threshold).sum()),
            "weeks_at_or_above_second_threshold": int(
                (weekly >= station.thresholds[SECOND_RETURN_PERIOD]).sum()
            ),
            "highest_weekly_average_against_alert_threshold": float(
                weekly.max() / alert_threshold
            ),
            "weeks_near_zero": int((weekly < NEAR_ZERO_DISCHARGE).sum()),
            "share_of_years_reaching_alert_threshold": float(
                cast(pd.Series, above_threshold.groupby(years_of_days).any()).mean()
            ),
            "days_per_year_at_or_above_alert_threshold": float(
                cast(pd.Series, above_threshold.groupby(years_of_days).sum()).mean()
            ),
            "median_days_per_flood": _median_run_length(above_threshold),
        }
    return pd.DataFrame.from_dict(rows, orient="index").rename_axis("station_code")


def _median_run_length(flags: pd.Series) -> float:
    edges = np.diff(np.concatenate([[0], flags.to_numpy().astype(int), [0]]))
    lengths = np.flatnonzero(edges == -1) - np.flatnonzero(edges == 1)
    return float(np.median(lengths)) if len(lengths) else 0.0


if __name__ == "__main__":
    main()
