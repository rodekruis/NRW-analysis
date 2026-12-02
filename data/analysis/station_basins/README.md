# One HydroBASINS area per GloFAS station

|            |                                                                                                                                                                                                                                                             |
| ---------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Status     | In progress                                                                                                                                                                                                                                                 |
| Concluded  | –                                                                                                                                                                                                                                                           |
| DevOps     | AB#45940 (task), AB#45930 (parent item)                                                                                                                                                                                                                     |
| Conclusion | No rule is chosen yet; the deck sets out the options. The interim rule (rodekruis/NRW#554) beats today's lists and the PR #99 rule on both gain and cost. Reach rules cover the station's own river with small areas, but no rule is best in every country. |
| Follow-ups | Interim rule: rodekruis/NRW#554, rodekruis/NRW-seed-data#26                                                                                                                                                                                                 |

Analysis for spike AB#42674: replace the hand-made list of admin areas per GloFAS station with an area derived from river basins.

It starts from the rule of draft PR #99 (the largest HydroBASINS basin that contains the station and no other station), shows where that rule falls short, and measures variants of it, including rules that follow the station's own river (reach rules). Nothing here is used by the pipelines.

## Inputs

- A local clone of the seed repo (`SEED_DATA_REPO_ROOT` in `data/.env`, or `--seed-repo-root`): the station thresholds with their admin areas, the admin areas, and the 10-year flood map in `hazard/flood/flood-extents/data-png/`.
- [HydroBASINS](https://www.hydrosheds.org/products/hydrobasins) v1.c, standard variant, for Africa and Australasia. The Philippines is in the Australasia file, not in the Asia file. The archives go in `data/data/hydrobasins/`, which is not tracked (or pass `--basins-dir`):

```bash
cd data
mkdir -p data/hydrobasins
curl --fail -o data/hydrobasins/hybas_af_lev01-12_v1c.zip https://data.hydrosheds.org/file/hydrobasins/standard/hybas_af_lev01-12_v1c.zip
curl --fail -o data/hydrobasins/hybas_au_lev01-12_v1c.zip https://data.hydrosheds.org/file/hydrobasins/standard/hybas_au_lev01-12_v1c.zip
```

## Scripts

- `initial_rule.py` applies the rule of PR #99 to all stations: a map per country, a summary per station and per country, the stations whose current footprint is in separate parts, and before-and-after figures against the flood map. It also runs the rule with the stations of all countries counted together.
- `rule_sensitivity.py` varies one choice of the rule at a time (start level, area cap, minimum area, which other stations count, lumped coastal units, whether a station must be alone, following the river downstream, following the station's own river) and measures every variant on the same numbers. It draws a chart per choice, a chart of all variants, and a comparison per country.

The numbers per variant:

- **Gain:** of the flood map on the stations' own rivers, the share inside the station's own area. A station's own river is the chain of level-12 polygons from the station's polygon to the river's end, plus upstream along the main stem (the polygon with the largest upstream area).
- **Cost:** the share of an area's flood map that lies on other rivers.
- **Overlap:** the share of the flood map inside two or more areas.
- **Checks:** stations without an area of at least 100 km², and areas that change when other stations are left out.

A reach rule follows the own river downstream while the station's upstream area is at least a share (50, 70 or 90%) of the river's, optionally upstream along the main stem to the same share, and stops at a polygon with another station. Its cost is 0% by construction: it follows the same river line the cost is measured against.

```bash
uv run python -m analysis.station_basins.initial_rule
uv run python -m analysis.station_basins.rule_sensitivity
```

Results are written to `results/`. Run `npm run fix:prettier` from the repo root afterwards; it formats the generated `results/summary.md`. Intermediate files that can be rebuilt go to `data/data/station_basins/`, and the extracted shapefiles next to the archives.

`results/station_basin_rule_slides.md` is a [Marp](https://marp.app) slide deck that hands over the analysis: goal, method and previous work, insights, and options. Its texts and tables are written by hand, so check them after the numbers change.

## State of the results

- The results use the seed repo at commit `a8300d6`, which includes the move of 17 stations to the centre of their river cell (NRW-seed-data PR #24).
- "Outside the country" counts lake surface as outside, also for lakes inside a country.
- Gain and cost are counted on level-12 polygons (median 106 km² along the rivers). A floodplain wider than those polygons partly counts as "other rivers".
- Not analysed yet: stopping at lakes and reservoirs (the standard HydroBASINS files have no lake field), clipping the areas to the country, and manual corrections.
