"""Export the daily v5 reanalysis discharge of all NRW stations as CSV, for use outside this repo (e.g. realistic design data)."""

from __future__ import annotations

import zipfile
from typing import cast

import numpy as np
import pandas as pd
import xarray as xr
from analysis.average_discharge.compute_average_discharge import (
    DEFAULT_DOWNLOAD_DIRECTORY,
    FULL_PERIOD,
    load_river_cell_discharge,
    STATION,
    THRESHOLD_COMPARISON_PATH,
    WINDOW_RADIUS_CELLS,
)

EXPORT_DIRECTORY = DEFAULT_DOWNLOAD_DIRECTORY.parent / "station-discharge-export"
EXPORT_NAME = f"nrw_station_daily_discharge_glofas_v5_{FULL_PERIOD.first_year}_{FULL_PERIOD.last_year}"
DISCHARGE_FILENAME = "daily_discharge_m3s.csv"
STATIONS_FILENAME = "stations.csv"
README_FILENAME = "README.txt"
DISCHARGE_DECIMALS = 2
THRESHOLD_COLUMNS = {
    f"v5_rp{return_period}": f"threshold_{return_period}yr_m3s"
    for return_period in ["1.5", "2", "5", "10", "20"]
}


def main() -> None:
    stations = load_stations()
    discharge = load_river_cell_discharge(DEFAULT_DOWNLOAD_DIRECTORY, stations)
    discharge.index = pd.Index(
        pd.DatetimeIndex(discharge.index).to_series().dt.date.to_numpy()
    )
    discharge.index.name = "date"
    stations = add_river_cell_coordinates(stations)

    EXPORT_DIRECTORY.mkdir(parents=True, exist_ok=True)
    zip_path = EXPORT_DIRECTORY / f"{EXPORT_NAME}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(
            f"{EXPORT_NAME}/{DISCHARGE_FILENAME}",
            discharge.round(DISCHARGE_DECIMALS).to_csv(),
        )
        archive.writestr(
            f"{EXPORT_NAME}/{STATIONS_FILENAME}",
            cast(
                pd.DataFrame,
                stations[
                    [
                        "country",
                        "station_code",
                        "station_name",
                        "cell_latitude",
                        "cell_longitude",
                        *THRESHOLD_COLUMNS,
                    ]
                ],
            )
            .rename(columns=THRESHOLD_COLUMNS)
            .round(dict.fromkeys(THRESHOLD_COLUMNS.values(), DISCHARGE_DECIMALS))
            .to_csv(index=False),
        )
        archive.writestr(f"{EXPORT_NAME}/{README_FILENAME}", readme(len(stations)))
    print(
        f"Wrote {zip_path}: {discharge.shape[0]} days × {discharge.shape[1]} stations"
    )


def load_stations() -> pd.DataFrame:
    comparison = pd.read_csv(THRESHOLD_COMPARISON_PATH)
    columns = cast(
        pd.DataFrame,
        comparison[
            [
                "country",
                "station_code",
                "station_name",
                "v5_river_cell_offset",
                *THRESHOLD_COLUMNS,
            ]
        ],
    )
    return columns.sort_values(["country", "station_code"], ignore_index=True)


def add_river_cell_coordinates(stations: pd.DataFrame) -> pd.DataFrame:
    """The centre of the GloFAS cell the discharge comes from, from the reanalysis download itself."""
    reanalysis = xr.open_dataset(DEFAULT_DOWNLOAD_DIRECTORY / "station_discharge_v5.nc")
    latitudes: list[float] = []
    longitudes: list[float] = []
    for _, station in stations.iterrows():
        river_cell_offset = cast(str, station["v5_river_cell_offset"])
        row_offset, column_offset = (
            int(offset) for offset in river_cell_offset.split(",")
        )
        window = reanalysis.sel({STATION: station["station_code"]})
        latitudes.append(
            float(window["cell_latitude"][WINDOW_RADIUS_CELLS + row_offset])
        )
        longitudes.append(
            float(window["cell_longitude"][WINDOW_RADIUS_CELLS + column_offset])
        )
    return stations.assign(
        cell_latitude=np.round(latitudes, 3), cell_longitude=np.round(longitudes, 3)
    )


def readme(station_count: int) -> str:
    return f"""Daily river discharge at the {station_count} NRW GloFAS stations, {FULL_PERIOD.label}

Files
- {DISCHARGE_FILENAME}: one row per day, one column per station (station code). Values in m3/s.
- {STATIONS_FILENAME}: per station its country, name, the centre of the GloFAS cell (about 5 x 5 km) the values
  come from, and flood thresholds (m3/s) per return period.

What the values are
- GloFAS v5 reanalysis (CEMS, dataset 'cems-glofas-historical', consolidated, LISFLOOD): the river model run over
  past weather (ERA5). Each value is the mean discharge over that day.
- A model reconstruction, not river gauge measurements and not a forecast: there is one value per day,
  no ensemble range and no forecast error.
- Per station, the river cell its v5 thresholds come from.

Thresholds
- Preview v5 thresholds, computed by NRW with ECMWF's method, until ECMWF publishes its own. A day at or above
  the 1.5-year threshold is roughly a day on which NRW would show a flood alert.

Source: NRW-analysis, data/analysis/average_discharge/export_station_discharge.py (AB#45959).
"""


if __name__ == "__main__":
    main()
