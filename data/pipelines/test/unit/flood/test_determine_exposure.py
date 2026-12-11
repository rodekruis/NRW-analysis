from __future__ import annotations

import numpy as np
from pipelines.constants import DEFAULT_CRS, POPULATION_NODATA_VALUE
from pipelines.flood.determine_exposure import build_alert_area, has_flooded_cells
from pipelines.flood.forecast import validate_alert_config_place_codes
from pipelines.infra.data_types.admin_area_types import (
    AdminArea,
    AdminAreaProperties,
    AdminAreasSet,
)
from pipelines.infra.data_types.loaded_data_types import AlertConfig, RasterData
from pipelines.infra.utils.exposure import (
    aggregate_population_exposed,
    compute_population_exposed,
)
from rasterio.transform import from_origin


def _build_admin_areas() -> AdminAreasSet:
    return AdminAreasSet(
        admin_areas={
            "PC001": AdminArea(
                properties=AdminAreaProperties(
                    pcode="PC001",
                    name="Test Area",
                    admin_level=1,
                    country_code="PC",
                ),
                geometry_type="Polygon",
                coordinates=[
                    [
                        [0.0, 0.0],
                        [0.0, 2.0],
                        [2.0, 2.0],
                        [2.0, 0.0],
                        [0.0, 0.0],
                    ]
                ],
            )
        },
    )


def test_validate_alert_config_place_codes_accepts_known_place_codes():
    # Arrange
    alert_configs = [
        AlertConfig(
            spatial_extent_name="station-1",
            spatial_extent_place_codes=["PC001"],
            temporal_extents=[],
        )
    ]

    # Act
    errors = validate_alert_config_place_codes(
        alert_configs,
        _build_admin_areas(),
        "TST",
    )

    # Assert
    assert errors == []


def test_validate_alert_config_place_codes_rejects_unknown_place_codes():
    # Arrange
    alert_configs = [
        AlertConfig(
            spatial_extent_name="station-1",
            spatial_extent_place_codes=["PC001", "PC002", "PC003"],
            temporal_extents=[],
        )
    ]

    # Act
    errors = validate_alert_config_place_codes(
        alert_configs,
        _build_admin_areas(),
        "TST",
    )

    # Assert
    assert errors == [
        "TST flood alert config 'station-1' references 2 place code(s) not present in target admin areas: PC002, PC003"
    ]


def test_compute_population_exposed_sums_only_flooded_pixels():
    population_data = RasterData(
        array=np.array([[10.0, 20.0], [30.0, 40.0]], dtype=np.float32),
        transform=from_origin(0, 2, 1, 1),
        crs=DEFAULT_CRS,
        nodata=-9999.0,
    )
    flood_depth_data = RasterData(
        array=np.array([[0, 5], [2, 0]], dtype=np.float32),
        transform=from_origin(0, 2, 1, 1),
        crs=DEFAULT_CRS,
        nodata=POPULATION_NODATA_VALUE,
    )

    population_exposed_raster = compute_population_exposed(
        population_raster=population_data,
        hazard_spatial_extent_raster=flood_depth_data,
    )
    assert population_exposed_raster is not None

    population = aggregate_population_exposed(
        population_exposed_raster=population_exposed_raster,
        place_codes_exposed=["PC001"],
        admin_areas=_build_admin_areas(),
    )

    assert population == {"PC001": 50.0}


def test_compute_population_exposed_returns_zero_for_empty_spatial_extent():
    population_data = RasterData(
        array=np.array([[10.0, 20.0], [30.0, 40.0]], dtype=np.float32),
        transform=from_origin(0, 2, 1, 1),
        crs=DEFAULT_CRS,
        nodata=-9999.0,
    )
    flood_depth_data = RasterData(
        array=np.zeros((2, 2), dtype=np.float32),
        transform=from_origin(0, 2, 1, 1),
        crs=DEFAULT_CRS,
        nodata=POPULATION_NODATA_VALUE,
    )

    population_exposed_raster = compute_population_exposed(
        population_raster=population_data,
        hazard_spatial_extent_raster=flood_depth_data,
    )
    assert population_exposed_raster is not None

    population = aggregate_population_exposed(
        population_exposed_raster=population_exposed_raster,
        place_codes_exposed=["PC001"],
        admin_areas=_build_admin_areas(),
    )

    assert population == {}


def test_aggregate_population_exposed_keeps_flooded_area_without_population():
    # Arrange
    population_data = RasterData(
        array=np.array([[0.0, 0.0], [30.0, 40.0]], dtype=np.float32),
        transform=from_origin(0, 2, 1, 1),
        crs=DEFAULT_CRS,
        nodata=POPULATION_NODATA_VALUE,
    )
    flood_depth_data = RasterData(
        array=np.array([[5, 5], [0, 0]], dtype=np.float32),
        transform=from_origin(0, 2, 1, 1),
        crs=DEFAULT_CRS,
        nodata=POPULATION_NODATA_VALUE,
    )
    population_exposed_raster = compute_population_exposed(
        population_raster=population_data,
        hazard_spatial_extent_raster=flood_depth_data,
    )
    assert population_exposed_raster is not None

    # Act
    population = aggregate_population_exposed(
        population_exposed_raster=population_exposed_raster,
        place_codes_exposed=["PC001"],
        admin_areas=_build_admin_areas(),
    )

    # Assert
    assert population == {"PC001": 0.0}


def test_build_alert_area_joins_the_admin_areas():
    # Arrange: a second admin area east of the first
    admin_areas = _build_admin_areas()
    admin_areas.admin_areas["PC002"] = AdminArea(
        properties=AdminAreaProperties(
            pcode="PC002", name="East Area", admin_level=1, country_code="PC"
        ),
        geometry_type="Polygon",
        coordinates=[[[2.0, 0.0], [2.0, 2.0], [4.0, 2.0], [4.0, 0.0], [2.0, 0.0]]],
    )

    # Act
    alert_area = build_alert_area(["PC001", "PC002"], admin_areas)

    # Assert
    assert alert_area.bounds == (0.0, 0.0, 4.0, 2.0)
    assert alert_area.area == 8.0


def test_has_flooded_cells_is_true_for_positive_flood_depth():
    # Arrange
    flood_depth_data = RasterData(
        array=np.array([[-9999.0, 0.0], [0.0, 0.4]], dtype=np.float32),
        transform=from_origin(0, 2, 1, 1),
        crs=DEFAULT_CRS,
        nodata=-9999.0,
    )

    # Act
    result = has_flooded_cells(flood_depth_data)

    # Assert
    assert result is True


def test_has_flooded_cells_is_false_without_positive_flood_depth():
    # Arrange
    flood_depth_data = RasterData(
        array=np.array([[-9999.0, 0.0], [0.0, -9999.0]], dtype=np.float32),
        transform=from_origin(0, 2, 1, 1),
        crs=DEFAULT_CRS,
        nodata=-9999.0,
    )

    # Act
    result = has_flooded_cells(flood_depth_data)

    # Assert
    assert result is False
