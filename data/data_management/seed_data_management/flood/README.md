# Flood seed data

## Flood depth source rasters

`build_flood_depth_sources.py` builds `hazard/flood/flood-extents/sources-tif/{ISO3}_flood_extent_rp{N}.tif` in the seed repo from the [JRC/GloFAS global river flood hazard maps](https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/CEMS-GLOFAS/flood_hazard/) (water depth in metres, ~90 m).

Per country and return period, it:

1. Selects the JRC tiles intersecting the country's adm0 bounding box (via `tile_extents.geojson`).
2. Merges the `_depth.tif` tiles, cropped to that bounding box.
3. Masks lakes from [HydroLAKES](https://www.hydrosheds.org/products/hydrolakes) as nodata (`-9999`).
4. Masks JRC's permanent-water fill as nodata: pixels where the `Permanent_WaterBodies` tile is `1` and the depth is exactly 1.00 m. JRC writes that constant on permanent water where its flood model has no depth, so it is a placeholder and not a flood depth. Modelled depths on permanent water are kept.

Where files go:

- **Output**: written directly into the local seed repo (`SEED_DATA_REPO_ROOT` in `data/.env`), overwriting `sources-tif/`. Use `--output-directory` to write elsewhere for review.
- **Downloads**: cached in this repo under `data/data/flood-depth-sources-cache/` and `data/data/lakes/` (gitignored, several GB for all countries).

Afterwards, `convert_flood_depth_to_png.py` converts `sources-tif/` into `data-png/` (plus metadata and manifests), also in the seed repo.

```bash
cd data
uv run python -m data_management.seed_data_management.flood.build_flood_depth_sources --countries MWI
uv run python -m data_management.seed_data_management.flood.convert_flood_depth_to_png
```

## GloFAS return period curves

`build_glofas_return_period_curves.py` builds `hazard/flood/glofas-return-period-curves/{ISO3}_glofas_{version}_return_period_curves.tif` in the seed repo from the [GloFAS auxiliary data](https://confluence.ecmwf.int/spaces/CEMS/pages/242067380/Auxiliary+Data) that ECMWF publishes. The flood pipeline uses them to turn the forecast discharge of each GloFAS cell into a return period.

Each file has two bands on the GloFAS grid (0.05°), clipped to the country and its stations plus `--padding-degrees`:

- `location` and `scale`: the Gumbel parameters `mu` and `sigma` of annual peak discharge (m³/s).

The station thresholds in `glofas-stations/` lie on the curve of each station's cell, so curves and thresholds must stay on the same GloFAS version. To add a version, add its global files to `GLOBAL_FILES_BY_GLOFAS_VERSION` and set `GLOFAS_VERSION` in `pipelines/flood/constants.py`.

Where files go:

- **Output**: written directly into the local seed repo (`SEED_DATA_REPO_ROOT` in `data/.env`). Use `--output-directory` to write elsewhere for review.
- **Downloads**: cached in this repo under `data/data/glofas-auxiliary-cache/` (gitignored, about 430 MB).

```bash
cd data
uv run python -m data_management.seed_data_management.flood.build_glofas_return_period_curves --countries MWI
```

# GloFAS station thresholds

`update_glofas_station_thresholds.py` updates the thresholds in `hazard/flood/glofas-stations/{ISO3}_station_thresholds.json` in the seed repo, and writes the Prisma data migration that brings them to existing databases (seed reset is not available in production).

- **Source:** ECMWF's published threshold maps of a GloFAS version (`--glofas-version`), sampled at each station's coordinates like the pipeline samples the forecast. Or a CSV with `station_code`, `return_period` and `threshold_value` (`--thresholds-csv`). Missing, non-finite or non-positive values are rejected before anything is written.
- **Check first:** `--dry-run` reports the largest change per station.
- **Cell boundaries:** a station exactly on a cell boundary can be sampled in a different cell from the threshold maps than from the forecast. Keep stations at a cell centre.
- **Migration:** covers all stations, not only those that changed locally, so it can be regenerated from an updated seed checkout. Prisma does not rerun an applied migration: to change thresholds after it is deployed, generate a new migration.
- **Afterwards:** regenerate the mock forecasts with `generate_mock_glofas_discharge.py`, as they are built from the thresholds.

```bash
cd data
uv run python -m data_management.seed_data_management.flood.update_glofas_station_thresholds --glofas-version v5 --dry-run
uv run python -m data_management.seed_data_management.flood.update_glofas_station_thresholds --glofas-version v5 \
  --migration-path ../services/api-service/src/prisma/migrations/<timestamp>_glofas_v5_station_thresholds/migration.sql
```

ECMWF's file name for a new version is not known before it publishes; check `THRESHOLD_MAP_FILENAME` against the [Auxiliary Data page](https://confluence.ecmwf.int/spaces/CEMS/pages/242067380/Auxiliary+Data).

# Flood GloFAS station-area mapping

## Spatial migration

`migrate_glofas_station_area_mapping.py` is the migration-style step in the admin-area update workflow. It takes existing station mappings tied to a source admin-area dataset and produces mappings tied to a target admin-area dataset. It is rerunnable with different source and target inputs. It transfers the existing mappings instead of creating new mappings based on river analysis, to minimize differences compared with v1 while IBF and NRW run side by side and before the basin refactor (AB#42674).

For each station, the script:

1. Loads the source deepest-level PCODEs from the source station-threshold JSON.
2. Unions the corresponding source admin-area geometries into the station's source footprint.
3. Finds target deepest-level admin areas that overlap that footprint.
4. Includes a target area when at least the configured fraction of the target area is covered by the source footprint.
5. Writes proposed station-threshold JSON and a detailed per-station overlap report.

The default per-area threshold is `0.25`: a target area must have at least 25%
of its area covered by the source footprint. The report also calculates combined
coverage using the union of all accepted target areas, avoiding double-counting
overlapping polygons. A station is flagged for review when combined coverage of
the source footprint is below the default `0.9` threshold. This allows target
areas to be larger than their source counterparts while preserving the source
footprint as the primary requirement. Source repositories are never modified.

Each deepest-level area should drain to a single station, but step 3 runs per
station and cannot see the other stations' claims. The report therefore lists
`shared_new_pcodes` per station: any proposed area that another station also
claims, with the competing station codes. This is expected to be empty, and is
flagged in `review` when it is not. Shallower levels are not checked, because a
parent area legitimately contains sub-areas draining to different stations.

### Example

The source repository can be materialized from a Git ref and the target repository can be the currently checked-out seed-data branch:

```bash
rm -rf /tmp/nrw-seed-old-main /tmp/nrw-glofas-migration
mkdir -p /tmp/nrw-seed-old-main /tmp/nrw-glofas-migration
git -C /path/to/NRW-seed-data archive origin/main | tar -x -C /tmp/nrw-seed-old-main

cd data
uv run python -m data_management.seed_data_management.flood.migrate_glofas_station_area_mapping \
  --old-seed-repo /tmp/nrw-seed-old-main \
  --new-seed-repo /path/to/NRW-seed-data \
  --old-seed-revision cb5bda2d8b80984b5bfff8d7c4f451468e0e6a94 \
  --new-seed-revision "$(git -C /path/to/NRW-seed-data rev-parse HEAD)" \
  --output-directory /tmp/nrw-glofas-migration \
  --minimum-new-area-overlap 0.25 \
  --minimum-old-footprint-coverage 0.9
```

The source data is reproducible from the set Git revision passed in
`--old-seed-revision`; the temporary extracted directory is only a working
copy. The output contains one proposed `*_station_thresholds.json` file, one
`*_station_area_migration.json` report, and one
`*_migration_manifest.json` provenance file per flood country. The manifest
records both repository URLs, revisions, exact input paths, threshold, and
output paths. Review the reports before copying proposed JSON and its manifest
into the seed-data repository.
