"""
The settings decided on 1 December 2026 (AB#45929), and the alternatives the analysis compares them
with. The pipeline in this repo still has the draft settings (0.2 m, nearest regridding, cells
from 500 km²), so the analysis passes these explicitly.
"""

from __future__ import annotations

from pipelines.flood.footprint_method import RegriddingMethod

DECIDED_MINIMUM_FLOOD_DEPTH_METRES = 0.05
DECIDED_REGRIDDING_METHOD = RegriddingMethod.BILINEAR
# Every cell drives the footprint; the small streams rule below is postponed.
DECIDED_MINIMUM_UPSTREAM_AREA_SQUARE_KILOMETRES = 0.0

# The small streams rule that was studied and postponed: smaller cells do not drive the footprint.
SMALL_STREAMS_MINIMUM_UPSTREAM_AREA_SQUARE_KILOMETRES = 500.0
# Pixels below this return period stay dry: the alert minimum, compared with a minimum depth of
# 0.02 m as in the Philippines trigger study.
DRY_FLOOR_RETURN_PERIOD_YEARS = 1.5
