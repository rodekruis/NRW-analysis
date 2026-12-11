import {
  buildBasicGlofasStationGeoFeature,
  MockFloodAlert,
} from '@api-service/src/seed/seed-data/mock-events/floods/mock-flood-alert-builders.helper';
import { PHL_NABUA_FLOOD_DEPTH_BASE64 } from '@api-service/src/seed/seed-data/mock-events/floods/mock-flood-rasters.const';
import { LayerName } from '@api-service/src/shared-enums';

export function buildPhilippinesFloodAlerts(issuedAt: Date): MockFloodAlert[] {
  return [
    {
      eventName: 'Nabua',
      centroid: { latitude: 13.5326, longitude: 123.1983 },
      stationThresholds: {
        1.5: 274.5,
        2: 325.87,
        5: 452.3,
        10: 536.0,
        20: 616.29,
        50: 720.22,
        100: 798.11,
        200: 875.7,
        500: 978.08,
      },
      exposure: {
        adminAreas: [
          {
            placeCode: 'PH0500507',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 126,
          },
          {
            placeCode: 'PH0501701',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 4784,
          },
          {
            placeCode: 'PH0501703',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 38,
          },
          {
            placeCode: 'PH0501704',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 9671,
          },
          {
            placeCode: 'PH0501706',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 13865,
          },
          {
            placeCode: 'PH0501707',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 14212,
          },
          {
            placeCode: 'PH0501708',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 49576,
          },
          {
            placeCode: 'PH0501709',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 25224,
          },
          {
            placeCode: 'PH0501710',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 35215,
          },
          {
            placeCode: 'PH0501713',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 12502,
          },
          {
            placeCode: 'PH0501718',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 42699,
          },
          {
            placeCode: 'PH0501720',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 20430,
          },
          {
            placeCode: 'PH0501721',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 19164,
          },
          {
            placeCode: 'PH0501722',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 15887,
          },
          {
            placeCode: 'PH0501723',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 11599,
          },
          {
            placeCode: 'PH0501724',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 32403,
          },
          {
            placeCode: 'PH0501726',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 5429,
          },
          {
            placeCode: 'PH0501732',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 3998,
          },
          {
            placeCode: 'PH05005',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 126,
          },
          {
            placeCode: 'PH05017',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 316696,
          },
          {
            placeCode: 'PH05',
            adminLevel: 1,
            layer: LayerName.exposedPopulation,
            value: 316822,
          },
          {
            placeCode: 'PH',
            adminLevel: 0,
            layer: LayerName.exposedPopulation,
            value: 316822,
          },
        ],
        geoFeatures: [
          buildBasicGlofasStationGeoFeature({
            issuedAt,
            geoFeatureId: 'G4611',
            medianDischarge: 668.25,
            onset: { startDay: 2, dischargeBeforeStart: 247.05 },
          }),
        ],
        rasters: [
          {
            layer: LayerName.floodDepth,
            valueGreyscale: PHL_NABUA_FLOOD_DEPTH_BASE64,
            extent: {
              xmin: 122.79791827423342,
              ymin: 12.985400000015474,
              xmax: 123.86541827718152,
              ymax: 13.777900000014753,
            },
          },
        ],
      },
    },
  ];
}
