"""Update the GloFAS station thresholds in the seed data, and write the data migration that brings them to existing databases.

The thresholds come from ECMWF's published threshold maps of a GloFAS version, sampled at each station like the
pipeline samples the forecast, or from a CSV with columns station_code, return_period, threshold_value.
Seed reset is not available in production, so the migration updates the thresholds of the glofasStations geo-features.
"""

import argparse
import csv
import json
import math
from pathlib import Path
from typing import cast

import rasterio
from shared.data_helpers import get_seed_data_repo_path, target_countries_iso_a3
from shared.download_helpers import download_file

# Linked from https://confluence.ecmwf.int/spaces/CEMS/pages/242067380/Auxiliary+Data
GLOFAS_AUXILIARY_DATA_URL = (
    "https://confluence.ecmwf.int/download/attachments/242067380"
)
# ECMWF's file name per return period; check it for a new version once ECMWF publishes the files.
THRESHOLD_MAP_FILENAME = (
    "flood_threshold_glofas_{glofas_version}_rl_{return_period:.1f}.nc"
)
DEFAULT_CACHE_DIRECTORY = Path(__file__).parents[3] / "data" / "glofas-auxiliary-cache"
STATION_THRESHOLDS_DIRECTORY = Path("hazard/flood/glofas-stations")
JSON_INDENT = 2
DRY_RUN_REPORTED_STATIONS = 5

type Threshold = dict[str, float]
type SeedStation = dict[str, object]
type ThresholdsByStation = dict[str, dict[float, float]]


def main() -> None:
    arguments = parse_arguments()
    seed_repo_path = get_seed_data_repo_path()
    station_files = [
        seed_repo_path
        / STATION_THRESHOLDS_DIRECTORY
        / f"{country}_station_thresholds.json"
        for country in sorted(arguments.countries)
    ]
    stations_by_file = {
        path: json.loads(path.read_text(encoding="utf-8")) for path in station_files
    }
    all_stations = [
        station for stations in stations_by_file.values() for station in stations
    ]
    new_thresholds = (
        load_thresholds_csv(arguments.thresholds_csv)
        if arguments.thresholds_csv
        else sample_threshold_maps(
            all_stations, arguments.glofas_version, arguments.cache_directory
        )
    )

    # Validate all stations before writing anything, so rejected input leaves the seed data unchanged.
    countries_and_stations: list[tuple[str, SeedStation]] = []
    largest_changes: dict[str, float] = {}
    changed_count = 0
    for path, stations in stations_by_file.items():
        country = path.name.split("_")[0]
        for station in stations:
            thresholds = _replace_thresholds(station, new_thresholds)
            largest_changes[str(station["station_code"])] = max(
                abs(new["threshold_value"] / old["threshold_value"] - 1)
                for old, new in zip(_thresholds(station), thresholds)
            )
            if thresholds != station["thresholds"]:
                changed_count += 1
            station["thresholds"] = thresholds
            countries_and_stations.append((country, station))

    print(f"{changed_count} of {len(all_stations)} stations get new thresholds")
    for station_code, change in sorted(
        largest_changes.items(), key=lambda item: item[1], reverse=True
    )[:DRY_RUN_REPORTED_STATIONS]:
        print(f"  {station_code}: largest change {change:+.2%}")
    if arguments.dry_run:
        return

    for path, stations in stations_by_file.items():
        path.write_text(
            json.dumps(stations, indent=JSON_INDENT, ensure_ascii=True) + "\n",
            encoding="utf-8",
        )
    if arguments.migration_path:
        arguments.migration_path.parent.mkdir(parents=True, exist_ok=True)
        # All stations, not only the locally changed ones: databases may still hold older thresholds than the seed checkout.
        arguments.migration_path.write_text(
            write_migration(countries_and_stations, arguments.migration_comment),
            encoding="utf-8",
        )
        print(f"Wrote {arguments.migration_path}")


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--glofas-version", default="v5")
    parser.add_argument(
        "--thresholds-csv",
        type=Path,
        help="Use these thresholds instead of ECMWF's threshold maps",
    )
    parser.add_argument(
        "--migration-path",
        type=Path,
        help="Write the data migration here, e.g. services/api-service/src/prisma/migrations/<name>/migration.sql",
    )
    parser.add_argument(
        "--migration-comment",
        default="Update the GloFAS station thresholds, as in the seed data.",
    )
    parser.add_argument(
        "--countries", nargs="+", default=sorted(target_countries_iso_a3)
    )
    parser.add_argument("--cache-directory", type=Path, default=DEFAULT_CACHE_DIRECTORY)
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Only report how many stations would change",
    )
    return parser.parse_args()


def sample_threshold_maps(
    stations: list[SeedStation], glofas_version: str, cache_directory: Path
) -> ThresholdsByStation:
    """Each map is sampled at the station's coordinates, so a station gets the thresholds of the cell its forecast comes from."""
    return_periods = sorted(
        {
            float(threshold["return_period"])
            for station in stations
            for threshold in _thresholds(station)
        }
    )
    coordinates = [
        (cast(float, station["lon"]), cast(float, station["lat"]))
        for station in stations
    ]
    thresholds: ThresholdsByStation = {
        str(station["station_code"]): {} for station in stations
    }
    for return_period in return_periods:
        filename = THRESHOLD_MAP_FILENAME.format(
            glofas_version=glofas_version, return_period=return_period
        )
        path = download_file(
            f"{GLOFAS_AUXILIARY_DATA_URL}/{filename}",
            cache_directory / glofas_version / filename,
        )
        with rasterio.open(path) as source:
            # Masked, so samples outside the map or at its nodata value are rejected instead of used as thresholds.
            for station, values in zip(
                stations, source.sample(coordinates, indexes=1, masked=True)
            ):
                station_code = str(station["station_code"])
                if values.mask.any():
                    raise ValueError(
                        f"No {return_period:g}-year threshold in {filename} at station {station_code}"
                    )
                thresholds[station_code][return_period] = float(values[0])
    return thresholds


def load_thresholds_csv(path: Path) -> ThresholdsByStation:
    thresholds: ThresholdsByStation = {}
    with path.open(encoding="utf-8") as file:
        for row in csv.DictReader(file):
            thresholds.setdefault(row["station_code"], {})[
                float(row["return_period"])
            ] = float(row["threshold_value"])
    return thresholds


def write_migration(updates: list[tuple[str, SeedStation]], comment: str) -> str:
    """One UPDATE per station, matched on country, layer and station code; a database without the station is unaffected."""
    lines = [
        f"-- {comment}",
        "-- Prisma does not rerun an applied migration: once deployed, change thresholds with a new migration.",
        "",
    ]
    for country, station in updates:
        thresholds_json = json.dumps(station["thresholds"]).replace("'", "''")
        lines.append(
            f'UPDATE "api-service"."geo-feature" SET "attributes" = jsonb_set("attributes", \'{{thresholds}}\', \'{thresholds_json}\'::jsonb), "updated" = CURRENT_TIMESTAMP\n'
            f"WHERE \"countryCodeIso3\" = '{country}' AND \"layerName\" = 'glofasStations' AND \"referenceId\" = '{station['station_code']}';"
        )
    return "\n".join(lines) + "\n"


def _replace_thresholds(
    station: SeedStation, new_thresholds: ThresholdsByStation
) -> list[Threshold]:
    """The same return periods as today, with the new values."""
    station_code = str(station["station_code"])
    if station_code not in new_thresholds:
        raise ValueError(f"No new thresholds for station {station_code}")
    values = new_thresholds[station_code]
    replaced: list[Threshold] = []
    for threshold in _thresholds(station):
        return_period = float(threshold["return_period"])
        if return_period not in values:
            raise ValueError(
                f"No new {return_period:g}-year threshold for station {station_code}"
            )
        value = values[return_period]
        # NaN or infinity would also break the JSON and the migration's jsonb cast.
        if not math.isfinite(value) or value <= 0:
            raise ValueError(
                f"Invalid {return_period:g}-year threshold {value} for station {station_code}"
            )
        replaced.append(
            {
                "return_period": threshold["return_period"],
                "threshold_value": value,
            }
        )
    return replaced


def _thresholds(station: SeedStation) -> list[Threshold]:
    thresholds = station["thresholds"]
    if not isinstance(thresholds, list):
        raise TypeError(
            f"Thresholds of station {station['station_code']} are not a list"
        )
    return thresholds


if __name__ == "__main__":
    main()
