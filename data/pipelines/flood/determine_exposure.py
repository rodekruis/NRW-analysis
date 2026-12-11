from __future__ import annotations

import numpy as np
from shapely.geometry.base import BaseGeometry
from shapely.ops import unary_union

from pipelines.infra.data_types.admin_area_types import AdminAreasSet
from pipelines.infra.data_types.loaded_data_types import RasterData


def build_alert_area(
    place_codes: list[str], admin_areas: AdminAreasSet
) -> BaseGeometry:
    """The admin areas of an alert as one polygon, inside which the footprint is computed."""
    return unary_union(
        [
            admin_areas.admin_areas[place_code].to_geometry()
            for place_code in place_codes
        ]
    )


def has_flooded_cells(flood_depth: RasterData) -> bool:
    return bool(
        np.any((flood_depth.array > 0) & (flood_depth.array != flood_depth.nodata))
    )
