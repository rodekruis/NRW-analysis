---
marp: true
paginate: true
size: 16:9
style: |
  section { font-size: 24px; padding: 56px 56px 44px; }
  h1 { font-size: 40px; }
  h2 { font-size: 32px; }
  section.chart { font-size: 19px; }
  section.chart h2 { font-size: 28px; margin-bottom: 4px; }
  section.chart img { display: block; margin: 0 auto; }
  section.chart table { font-size: 14px; margin: 6px auto 0; }
  section.chart td, section.chart th { padding: 1px 10px; }
  section.small { font-size: 20px; }
  section.small table { font-size: 17px; }
  section.small td, section.small th { padding: 4px 12px; }
---

# An 'average discharge' line in the NRW flood chart

Analysis for AB#45959, 9 December 2026: 73 NRW stations, GloFAS v5 reanalysis 1980–2025.

**Question:** which 'average' should the AVG line in the river discharge chart show?

- The design shows one flat, dashed line labelled AVG, below the return-period lines.
- Rivers are seasonal: at the median station, the wettest month's mean is ×2.1 the annual mean, the driest ×0.3.
- So the main choice is **one value per station** or **one value per station and month**, and then **which years**.

---

<!-- _class: small -->

## Data and options

**Data:** the [GloFAS v5 daily reanalysis](https://ewds.climate.copernicus.eu/datasets/cems-glofas-historical), 1980–2025, already downloaded for the v5 threshold analysis (AB#45890). Per station, the cell its v5 thresholds come from. No new download needed.

**Why v5:** NRW switches forecasts and thresholds to v5 together; the average must come from the same model as the forecast line, or it is off by the model difference (v5 thresholds are a median ×0.67 of v4).

**Options, each one value per chart:**

| Option                             | Per station | The chart shows                                        |
| ---------------------------------- | ----------- | ------------------------------------------------------ |
| Annual mean (of all days)          | 1 value     | the same line all year                                 |
| Monthly mean                       | 12 values   | the mean of the forecast's start month                 |
| Monthly mean, interpolated by date | 12 values   | the same, but smooth between the middles of the months |

**Mean or median:** a median ('a typical day') is also possible. It is lower, as a few flood days pull the mean up: at the median station, the median is 66% of the mean. The rest of this deck uses the mean.

**Periods:** all years, 1980–2025, or the last 30, 1996–2025. Both run to 2025, the last full year.

**Thresholds** in the charts are the v5 previews of AB#45891.

---

<!-- _class: chart -->

## Four example stations through the year

![w:1120](examples_through_the_year.png)

The annual mean (grey) is one line all year; the monthly mean (green) follows the season.

---

<!-- _class: chart -->

## All stations: most rivers are strongly seasonal

![w:1050](seasonality_by_station.png)

One bar per station: from its driest month's mean (bottom) to its wettest month's mean (top), relative to its annual mean. The four example stations in blue: three of them are among the _least_ seasonal.

Median station: wettest month ×2.1, driest ×0.3 the annual mean. 50 of 73 stations have a wettest month more than 5× their driest.

---

<!-- _class: chart -->

## What a user would see, on recent events in the reanalysis

![w:1150](chart_mockups.png)

The annual mean is far below most events; the month's mean says how unusual the flow is _for this time of year_.

---

<!-- _class: chart -->

## Is 'above AVG' a warning, or just the rainy season?

![w:850](share_of_days_above.png)

ETH G1045, gap between its highest and lowest month:

- **Annual mean** (grey): 94% in September − 6% in June = **88%**. 'Above AVG' mostly means 'rainy season'.
- **Monthly mean** (green): 48% in December − 28% in June = **20%**. 'Above AVG' means 'high for this time of year'.

The same gap for all 73 stations, median: **92%** with the annual mean, **18%** with the monthly mean.

---

<!-- _class: small -->

## The catch of a monthly mean: jumps at month boundaries

A forecast on 31 May and one on 1 June show the May and the June mean.

- Median station: the largest change from one month to the next is ×2.4.
- 49 of 73 stations have a jump of more than ×2.0 somewhere in the year.

**Monthly mean, interpolated by date** removes the jumps with the same 12 values per station: the backend interpolates linearly between the middles of the months, for the forecast's start date.

- Pro: no jump from one day's forecast to the next.
- Con: harder to label. 'Mean for June' becomes 'mean for this time of year'.

---

<!-- _class: chart -->

## Which years: all 46, or the last 30?

![w:1000](period_difference.png)

Median difference -3%; 8 stations differ by more than 15%:

| Station   | Last 30 vs all years | Trend in annual peaks, per decade |
| --------- | -------------------- | --------------------------------- |
| ETH G4954 | -34%                 | -32%                              |
| UGA G5160 | -30%                 | -19%                              |
| SSD G5100 | -27%                 | -26%                              |
| UGA G5189 | -25%                 | -18%                              |
| UGA G5227 | -22%                 | -15%                              |
| UGA G5196 | -19%                 | -17%                              |
| ETH G4951 | -17%                 | -18%                              |
| KEN G5142 | -16%                 | -6%                               |

---

<!-- _class: chart -->

## How far below the alert threshold the line sits

![w:900](distance_to_alert_threshold.png)

Medians: annual mean 35%, wettest month 88% of the 1.5-year threshold.

- **Monthly mean:** in the wettest month, 53 of 73 stations have AVG above 70% of the 1.5-year line, so the two lines nearly touch during wet-season events.
- **Annual line:** a low line stretches the y-axis and squeezes the forecast into the top of the chart.

---

<!-- _class: small -->

## The options side by side

|                                                | Annual mean | Monthly mean        | Monthly mean, interpolated by date |
| ---------------------------------------------- | ----------- | ------------------- | ---------------------------------- |
| Values per station                             | 1           | 12                  | 12                                 |
| 'Above AVG' differs between months by (median) | 92%         | 18%                 | 25%                                |
| Line ÷ 1.5-year threshold (median)             | 35%         | 10%–88%             | same                               |
| Jumps between forecasts                        | no          | at month boundaries | no                                 |
| Label in the chart                             | AVG         | AVG (June)          | AVG (this time of year)            |

**To decide:** the option, and the period (1980–2025 or 1996–2025).

---

<!-- _class: small -->

## Notes for the implementation

- **One value per chart:** for a monthly option, take the month (or date) of the forecast start, so the line stays flat as in the design.
- **Data path:** a one-time script writes the values into the seed station files, and a data migration writes them into production, as for the v5 thresholds.
- **Other hazards:** the API field is kept generic (an average reference level on the event details), so other hazards can fill it later.
- **Trend stations, e.g. SSD G5100:** its v5 thresholds are lowered to the 2025 level of a falling trend (-26% per decade in annual peaks). Its mean over 1980–2025 (2,147 m³/s) is above its 1.5-year threshold (1,124 m³/s). The averages are not trend-adjusted; a shorter period reduces this, but does not remove it.
