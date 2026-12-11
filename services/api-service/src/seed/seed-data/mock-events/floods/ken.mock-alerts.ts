import {
  buildBasicGlofasStationGeoFeature,
  MockFloodAlert,
} from '@api-service/src/seed/seed-data/mock-events/floods/mock-flood-alert-builders.helper';
import { KEN_ATHI_MUNYU_3DA02_FLOOD_DEPTH_BASE64 } from '@api-service/src/seed/seed-data/mock-events/floods/mock-flood-rasters.const';
import { LayerName } from '@api-service/src/shared-enums';

export function buildKenyaFloodAlerts(issuedAt: Date): MockFloodAlert[] {
  return [
    {
      eventName: 'ATHI MUNYU (3DA02)',
      centroid: { latitude: -3.1789, longitude: 39.3795 },
      stationThresholds: {
        1.5: 151.77,
        2: 219.57,
        5: 386.4,
        10: 496.87,
        20: 602.82,
        50: 739.98,
        100: 842.75,
        200: 945.15,
        500: 1080.25,
      },
      exposure: {
        adminAreas: [
          {
            placeCode: 'KEN.14.1.1_1',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 169,
          },
          {
            placeCode: 'KEN.14.1.4_1',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 259,
          },
          {
            placeCode: 'KEN.14.3.1_1',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 14573,
          },
          {
            placeCode: 'KEN.14.3.3_1',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 2814,
          },
          {
            placeCode: 'KEN.14.5.1_1',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 1273,
          },
          {
            placeCode: 'KEN.14.5.2_1',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 7661,
          },
          {
            placeCode: 'KEN.14.5.5_1',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 17745,
          },
          {
            placeCode: 'KEN.14.6.2_1',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 417,
          },
          {
            placeCode: 'KEN.14.6.3_1',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 2866,
          },
          {
            placeCode: 'KEN.39.3.1_1',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 255,
          },
          {
            placeCode: 'KEN.39.3.3_1',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 2,
          },
          {
            placeCode: 'KEN.39.3.4_1',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 29,
          },
          {
            placeCode: 'KEN.39.3.6_1',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 6,
          },
          {
            placeCode: 'KEN.14.1_1',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 428,
          },
          {
            placeCode: 'KEN.14.3_1',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 17387,
          },
          {
            placeCode: 'KEN.14.5_1',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 26679,
          },
          {
            placeCode: 'KEN.14.6_1',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 3283,
          },
          {
            placeCode: 'KEN.39.3_1',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 292,
          },
          {
            placeCode: 'KEN.14_1',
            adminLevel: 1,
            layer: LayerName.exposedPopulation,
            value: 47777,
          },
          {
            placeCode: 'KEN.39_1',
            adminLevel: 1,
            layer: LayerName.exposedPopulation,
            value: 292,
          },
          {
            placeCode: 'KE',
            adminLevel: 0,
            layer: LayerName.exposedPopulation,
            value: 48069,
          },
        ],
        geoFeatures: [
          buildBasicGlofasStationGeoFeature({
            issuedAt,
            geoFeatureId: 'G5142',
            medianDischarge: 597.41,
            onset: { startDay: 1, dischargeBeforeStart: 136.66 },
          }),
        ],
        rasters: [
          {
            layer: LayerName.floodDepth,
            valueGreyscale: KEN_ATHI_MUNYU_3DA02_FLOOD_DEPTH_BASE64,
            extent: {
              xmin: 38.433751373292196,
              ymin: -3.966266666653965,
              xmax: 40.193751378152754,
              ymax: -2.3087666666554725,
            },
          },
        ],
      },
    },
  ];
}
