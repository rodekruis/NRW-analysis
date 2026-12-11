import {
  buildBasicGlofasStationGeoFeature,
  MockFloodAlert,
} from '@api-service/src/seed/seed-data/mock-events/floods/mock-flood-alert-builders.helper';
import { SSD_G5100_FLOOD_DEPTH_BASE64 } from '@api-service/src/seed/seed-data/mock-events/floods/mock-flood-rasters.const';
import { LayerName } from '@api-service/src/shared-enums';

export function buildSouthSudanFloodAlerts(issuedAt: Date): MockFloodAlert[] {
  return [
    {
      eventName: 'G5100',
      centroid: { latitude: 6.6054, longitude: 31.5382 },
      stationThresholds: {
        1.5: 1051.76,
        2: 1401.04,
        5: 2260.62,
        10: 2829.73,
        20: 3375.64,
        50: 4082.26,
        100: 4611.78,
        200: 5139.36,
        500: 5835.4,
      },
      exposure: {
        adminAreas: [
          {
            placeCode: 'SS030301',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 1164,
          },
          {
            placeCode: 'SS030302',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 4726,
          },
          {
            placeCode: 'SS030303',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 83708,
          },
          {
            placeCode: 'SS030304',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 3954,
          },
          {
            placeCode: 'SS030305',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 11680,
          },
          {
            placeCode: 'SS030306',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 703,
          },
          {
            placeCode: 'SS031001',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 15340,
          },
          {
            placeCode: 'SS031002',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 50362,
          },
          {
            placeCode: 'SS031003',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 9866,
          },
          {
            placeCode: 'SS031004',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 29982,
          },
          {
            placeCode: 'SS031005',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 16402,
          },
          {
            placeCode: 'SS040101',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 502,
          },
          {
            placeCode: 'SS040103',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 2389,
          },
          {
            placeCode: 'SS040104',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 7466,
          },
          {
            placeCode: 'SS040105',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 13,
          },
          {
            placeCode: 'SS040106',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 7394,
          },
          {
            placeCode: 'SS040107',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 6891,
          },
          {
            placeCode: 'SS040108',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 286,
          },
          {
            placeCode: 'SS040701',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 736,
          },
          {
            placeCode: 'SS040703',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 299,
          },
          {
            placeCode: 'SS040704',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 370,
          },
          {
            placeCode: 'SS040705',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 61,
          },
          {
            placeCode: 'SS040706',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 145,
          },
          {
            placeCode: 'SS0303',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 105935,
          },
          {
            placeCode: 'SS0310',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 121952,
          },
          {
            placeCode: 'SS0401',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 24941,
          },
          {
            placeCode: 'SS0407',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 1611,
          },
          {
            placeCode: 'SS03',
            adminLevel: 1,
            layer: LayerName.exposedPopulation,
            value: 227887,
          },
          {
            placeCode: 'SS04',
            adminLevel: 1,
            layer: LayerName.exposedPopulation,
            value: 26552,
          },
          {
            placeCode: 'SS',
            adminLevel: 0,
            layer: LayerName.exposedPopulation,
            value: 254439,
          },
        ],
        geoFeatures: [
          buildBasicGlofasStationGeoFeature({
            issuedAt,
            geoFeatureId: 'G5100',
            medianDischarge: 3728.95,
            onset: { startDay: 3, dischargeBeforeStart: 946.58 },
          }),
        ],
        rasters: [
          {
            layer: LayerName.floodDepth,
            valueGreyscale: SSD_G5100_FLOOD_DEPTH_BASE64,
            extent: {
              xmin: 30.318751350720206,
              ymin: 5.849566666679536,
              xmax: 32.63291802377786,
              ymax: 7.449566666678081,
            },
          },
        ],
      },
    },
  ];
}
