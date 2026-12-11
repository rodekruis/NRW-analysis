import {
  buildBasicGlofasStationGeoFeature,
  MockFloodAlert,
} from '@api-service/src/seed/seed-data/mock-events/floods/mock-flood-alert-builders.helper';
import {
  ETH_ADAITU_FLOOD_DEPTH_BASE64,
  ETH_ADDIS_ZEMEN_FLOOD_DEPTH_BASE64,
  ETH_GAMBELLA_FLOOD_DEPTH_BASE64,
  ETH_TENDAHO_FLOOD_DEPTH_BASE64,
} from '@api-service/src/seed/seed-data/mock-events/floods/mock-flood-rasters.const';
import { LayerName } from '@api-service/src/shared-enums';

export function buildEthiopiaFloodAlerts(issuedAt: Date): MockFloodAlert[] {
  return [
    {
      eventName: 'Adaitu',
      centroid: { latitude: 10.7846, longitude: 40.7136 },
      stationThresholds: {
        1.5: 139.64,
        2: 224.91,
        5: 434.76,
        10: 573.69,
        20: 706.96,
        50: 879.47,
        100: 1008.73,
        200: 1137.53,
        500: 1307.45,
      },
      exposure: {
        adminAreas: [
          {
            placeCode: 'ET020105',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 422,
          },
          {
            placeCode: 'ET020106',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 61,
          },
          {
            placeCode: 'ET020112',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 48,
          },
          {
            placeCode: 'ET020303',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 2746,
          },
          {
            placeCode: 'ET020305',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 462,
          },
          {
            placeCode: 'ET020308',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 0,
          },
          {
            placeCode: 'ET020602',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 26,
          },
          {
            placeCode: 'ET020603',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 154,
          },
          {
            placeCode: 'ET020604',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 11,
          },
          {
            placeCode: 'ET0201',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 531,
          },
          {
            placeCode: 'ET0203',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 3208,
          },
          {
            placeCode: 'ET0206',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 191,
          },
          {
            placeCode: 'ET02',
            adminLevel: 1,
            layer: LayerName.exposedPopulation,
            value: 3930,
          },
          {
            placeCode: 'ET',
            adminLevel: 0,
            layer: LayerName.exposedPopulation,
            value: 3930,
          },
        ],
        geoFeatures: [
          buildBasicGlofasStationGeoFeature({
            issuedAt,
            geoFeatureId: 'G1053',
            // Ongoing: above its return period from day 0
            medianDischarge: 329.84,
            // Narrower than default, to stay above ETH's minimum exceedance probability on all alert days
            rangeScale: 0.4,
          }),
        ],
        rasters: [
          {
            layer: LayerName.floodDepth,
            valueGreyscale: ETH_ADAITU_FLOOD_DEPTH_BASE64,
            extent: {
              xmin: 39.926251377414005,
              ymin: 9.657900000009406,
              xmax: 41.241251381045615,
              ymax: 11.769566666674152,
            },
          },
        ],
      },
    },
    {
      eventName: 'Tendaho',
      centroid: { latitude: 11.7504, longitude: 40.6902 },
      stationThresholds: {
        1.5: 196.53,
        2: 295.81,
        5: 540.12,
        10: 701.88,
        20: 857.05,
        50: 1057.89,
        100: 1208.39,
        200: 1358.34,
        500: 1556.18,
      },
      exposure: {
        adminAreas: [
          {
            placeCode: 'ET020101',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 36130,
          },
          {
            placeCode: 'ET020103',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 24626,
          },
          {
            placeCode: 'ET020402',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 9,
          },
          {
            placeCode: 'ET030308',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 3,
          },
          {
            placeCode: 'ET030422',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 10,
          },
          {
            placeCode: 'ET0201',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 60756,
          },
          {
            placeCode: 'ET0204',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 9,
          },
          {
            placeCode: 'ET0303',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 3,
          },
          {
            placeCode: 'ET0304',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 10,
          },
          {
            placeCode: 'ET02',
            adminLevel: 1,
            layer: LayerName.exposedPopulation,
            value: 60765,
          },
          {
            placeCode: 'ET03',
            adminLevel: 1,
            layer: LayerName.exposedPopulation,
            value: 13,
          },
          {
            placeCode: 'ET',
            adminLevel: 0,
            layer: LayerName.exposedPopulation,
            value: 60778,
          },
        ],
        geoFeatures: [
          buildBasicGlofasStationGeoFeature({
            issuedAt,
            geoFeatureId: 'G1045',
            // Scenario 'rising': crosses several return periods (1.5, 2, 5) before peaking, then recedes
            waterDischarge: [
              { day: 0, median: 176.97 },
              { day: 1, median: 246.37 },
              { day: 2, median: 418.38 },
              { day: 3, median: 418.38 },
              { day: 4, median: 620.44 },
              { day: 5, median: 620.44 },
              { day: 6, median: 620.44 },
              { day: 7, median: 418.38 },
            ],
            // Narrower than default, to stay above ETH's minimum exceedance probability on all alert days
            rangeScale: 0.35,
          }),
        ],
        rasters: [
          {
            layer: LayerName.floodDepth,
            valueGreyscale: ETH_TENDAHO_FLOOD_DEPTH_BASE64,
            extent: {
              xmin: 39.53625137633695,
              ymin: 11.179566666674688,
              xmax: 41.61875138208815,
              ymax: 12.232066666673731,
            },
          },
        ],
      },
    },
    {
      eventName: 'Nr. ADDIS ZEMEN',
      centroid: { latitude: 11.963, longitude: 37.8419 },
      stationThresholds: {
        1.5: 123.67,
        2: 132.5,
        5: 154.24,
        10: 168.63,
        20: 182.43,
        50: 200.3,
        100: 213.69,
        200: 227.03,
        500: 244.63,
      },
      exposure: {
        adminAreas: [
          {
            placeCode: 'ET030202',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 9153,
          },
          {
            placeCode: 'ET030203',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 10867,
          },
          {
            placeCode: 'ET030204',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 26,
          },
          {
            placeCode: 'ET0302',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 20046,
          },
          {
            placeCode: 'ET03',
            adminLevel: 1,
            layer: LayerName.exposedPopulation,
            value: 20046,
          },
          {
            placeCode: 'ET',
            adminLevel: 0,
            layer: LayerName.exposedPopulation,
            value: 20046,
          },
        ],
        geoFeatures: [
          buildBasicGlofasStationGeoFeature({
            issuedAt,
            geoFeatureId: 'G4965',
            // Near the top of the narrow 10-year band (168.85-182.81),
            // so that with a narrower range day 7 stays above ETH's minimum exceedance probability
            medianDischarge: 180.78,
            // Starts at exactly the ETH trigger lead time (P7D), so that it triggers
            onset: { startDay: 7, dischargeBeforeStart: 111.3 },
            rangeScale: 0.2,
          }),
        ],
        rasters: [
          {
            layer: LayerName.floodDepth,
            valueGreyscale: ETH_ADDIS_ZEMEN_FLOOD_DEPTH_BASE64,
            extent: {
              xmin: 37.48541803733987,
              ymin: 11.680400000007566,
              xmax: 38.21458470602026,
              ymax: 12.36790000000694,
            },
          },
        ],
      },
    },
    {
      eventName: 'Gambella',
      centroid: { latitude: 8.345, longitude: 34.0627 },
      stationThresholds: {
        1.5: 1052.32,
        2: 1125.29,
        5: 1304.85,
        10: 1423.73,
        20: 1537.77,
        50: 1685.38,
        100: 1795.99,
        200: 1906.2,
        500: 2051.6,
      },
      exposure: {
        adminAreas: [
          {
            placeCode: 'ET120102',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 3250,
          },
          {
            placeCode: 'ET120103',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 34267,
          },
          {
            placeCode: 'ET120206',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 5688,
          },
          {
            placeCode: 'ET120407',
            adminLevel: 3,
            layer: LayerName.exposedPopulation,
            value: 4181,
          },
          {
            placeCode: 'ET1201',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 37517,
          },
          {
            placeCode: 'ET1202',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 5688,
          },
          {
            placeCode: 'ET1204',
            adminLevel: 2,
            layer: LayerName.exposedPopulation,
            value: 4181,
          },
          {
            placeCode: 'ET12',
            adminLevel: 1,
            layer: LayerName.exposedPopulation,
            value: 47386,
          },
          {
            placeCode: 'ET',
            adminLevel: 0,
            layer: LayerName.exposedPopulation,
            value: 47386,
          },
        ],
        geoFeatures: [
          buildBasicGlofasStationGeoFeature({
            issuedAt,
            geoFeatureId: 'G1603',
            // Near the top of the narrow 10-year band (1425.68-1540.02),
            // so that with a narrower range all days stay above ETH's minimum exceedance probability
            medianDischarge: 1526.58,
            // Reaches 'high' 6 days ahead, just closer than the ETH trigger lead time (P7D), so that it does not trigger
            onset: { startDay: 6, dischargeBeforeStart: 947.09 },
            rangeScale: 0.3,
          }),
        ],
        rasters: [
          {
            layer: LayerName.floodDepth,
            valueGreyscale: ETH_GAMBELLA_FLOOD_DEPTH_BASE64,
            extent: {
              xmin: 33.46125135955974,
              ymin: 8.027900000010888,
              xmax: 34.60875136272877,
              ymax: 8.709566666676935,
            },
          },
        ],
      },
    },
  ];
}
