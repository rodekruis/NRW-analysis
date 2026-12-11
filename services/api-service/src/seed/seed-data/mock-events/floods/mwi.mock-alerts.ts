import {
  buildBasicGlofasStationGeoFeature,
  MockFloodAlert,
} from '@api-service/src/seed/seed-data/mock-events/floods/mock-flood-alert-builders.helper';
import { MWI_CHIKWAWA_FLOOD_DEPTH_BASE64 } from '@api-service/src/seed/seed-data/mock-events/floods/mock-flood-rasters.const';
import { LayerName } from '@api-service/src/shared-enums';

export function buildMalawiFloodAlerts(issuedAt: Date): MockFloodAlert[] {
  // NOTE: MWI currently has single threshold for both severity and probability, and therefore only 'high' alert-class is possible. Therefore only 1 event is mocked here.
  return [
    {
      eventName: 'Chikwawa',
      centroid: { latitude: -16.0636, longitude: 34.7915 },
      stationThresholds: {
        1.5: 1464.97,
        2: 1630.39,
        5: 2037.46,
        10: 2306.98,
        20: 2565.51,
        50: 2900.14,
        100: 3150.91,
        200: 3400.76,
        500: 3730.39,
      },
      exposure: {
        adminAreas: [
          {
            placeCode: 'MW31005',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 953,
          },
          {
            placeCode: 'MW31009',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 392,
          },
          {
            placeCode: 'MW31020',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 6,
          },
          {
            placeCode: 'MW310',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 1351,
          },
          {
            placeCode: 'MW3',
            adminLevel: 1,
            layer: LayerName.exposedPopulation,
            value: 1351,
          },
          {
            placeCode: 'MW',
            adminLevel: 0,
            layer: LayerName.exposedPopulation,
            value: 1351,
          },
        ],
        geoFeatures: [
          buildBasicGlofasStationGeoFeature({
            issuedAt,
            geoFeatureId: 'G5694',
            medianDischarge: 2732.82,
            // Starts at exactly the MWI trigger lead time (P6D), so that it triggers (asserted in e2e/nrw/tests/Alerts.spec.ts)
            onset: { startDay: 6, dischargeBeforeStart: 1318.48 },
          }),
        ],
        rasters: [
          {
            layer: LayerName.floodDepth,
            valueGreyscale: MWI_CHIKWAWA_FLOOD_DEPTH_BASE64,
            extent: {
              xmin: 34.65291802951741,
              ymin: -16.168766666651962,
              xmax: 34.89291803018021,
              ymax: -15.914599999985526,
            },
          },
        ],
      },
    },
  ];
}
