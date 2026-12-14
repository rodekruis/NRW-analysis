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
  section.chart table { font-size: 15px; margin: 6px auto 0; }
  section.chart td, section.chart th { padding: 1px 10px; }
  section.small { font-size: 19px; }
  section.small h2 { font-size: 28px; }
  section.small table { font-size: 16px; }
  section.small td, section.small th { padding: 3px 10px; }
---

# Weekly AVG line: checks before implementation

AB#45959, 14 December 2026: 72 stations (SSD removed), GloFAS v5 reanalysis, ECMWF's published v5 thresholds.

- **Years to average:** 1996–2025, the latest 30 years. Barely noisier than all 46 years, without the wetter 1980s that lift the AVG above today's trend-lowered thresholds; fewer years get noisy.
- **AVG above the 1.5-year line** at 24 stations: expected on long, slow floods. The 1.5-year level is an alert level only in Uganda.
- **AVG above the lowest alert level** at 3 stations, in 7 station-weeks: rivers that reach that level most years.
- **Implementation:** a fixed week rule (ISO week 53 → 52), averages of 0, and an AVG line above a threshold line.

---

<!-- _class: chart -->

## Which years: the latest 30, 1996–2025

![w:950](weekly_average_spans.png)

| Years         | n   | Chance part, median (p90) | Largest week-to-week change, median station | AVG ≥ alert level |
| ------------- | --- | ------------------------- | ------------------------------------------- | ----------------- |
| 1980–2025     | 46  | 7% (19%)                  | ×1.39                                       | 28 at 4 stations  |
| **1996–2025** | 30  | 8% (23%)                  | ×1.42                                       | 7 at 3 stations   |
| 2006–2025     | 20  | 9% (27%)                  | ×1.49                                       | 13 at 4 stations  |
| 2016–2025     | 10  | 13% (35%)                 | ×1.70                                       | 5 at 3 stations   |

Fewer years: noisier (a dry or wet year weighs more). More years: the wetter 1980s count at stations with a falling trend, while ECMWF's v5 thresholds are lowered to the 2025 level of that trend. 30 years is also the length of a WMO climate normal.

---

<!-- _class: chart -->

## Why the weekly average can be above the 1.5-year threshold

![w:1100](weekly_average_against_thresholds.png)

- A 1.5-year flood is reached in 2 of 3 years: median station 67% of years in the reanalysis, so thresholds and reanalysis agree.
- On floodplain and lake-fed rivers the flood lasts weeks: at the 24 stations with AVG above the 1.5-year line (ZMB 14, ETH 7, UGA 2, MWI 1), a flood above it lasts 32 days at the median station. Peak-season weeks then average above it.

---

<!-- _class: small -->

## Should we worry? Compare with each country's alert level, not 1.5 years

| Country | Lowest alert level | Stations | AVG ≥ 1.5 yr | AVG ≥ alert level | Days per year ≥ alert level, median station |
| ------- | ------------------ | -------- | ------------ | ----------------- | ------------------------------------------- |
| ETH     | 2 yr               | 27       | 7            | 1                 | 7                                           |
| KEN     | 5 yr               | 3        | 0            | 0                 | 2                                           |
| MWI     | 5 yr               | 4        | 1            | 0                 | 11                                          |
| PHL     | 5 yr               | 10       | 0            | 0                 | 0                                           |
| UGA     | 1.5 yr             | 8        | 2            | 2                 | 25                                          |
| ZMB     | 10 yr              | 20       | 14           | 0                 | 2                                           |

The chart draws no threshold line below the alert level, so in ZMB the AVG line sits under the 10-year line.

**AVG at or above the alert level**, 1996–2025:

| Station                            | Alert level | Weeks | Years reaching it | Days per year at or above it |
| ---------------------------------- | ----------- | ----- | ----------------- | ---------------------------- |
| ETH G4953 Bahir Dar                | 2 yr        | 1     | 63%               | 16                           |
| UGA G5189 Muzizi (85211)           | 1.5 yr      | 5     | 90%               | 41                           |
| UGA G5196 Akokorio at Uganda Gauge | 1.5 yr      | 1     | 60%               | 33                           |

Not a data error: these rivers reach their alert level most years. Expect long or frequent alerts there once the ensemble agrees. Why none so far: until 9 December 2026 production ran GloFAS v4 forecasts with v4 thresholds, a different model; since then, up to 11 December, G5189 stayed below its alert level.

---

<!-- _class: small -->

## Exceptions to handle in the implementation

| Case                           | Where                                                                                                                        | Handle                                                                                                                                     |
| ------------------------------ | ---------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------ |
| **ISO week 53**                | 2026 and 2032 have one: 28 Dec 2026–3 Jan 2027 is week 53                                                                    | Count it as week 52, as in the averages. Let the API pick the week from the chart's first date, so the frontend needs no week rule.        |
| **AVG of 0**                   | 3 stations have weeks that average 0 m³/s; 9 have weeks below 1 m³/s                                                         | Draw a line at 0, not 'no data': check for null, not falsy.                                                                                |
| **No AVG**                     | Every station has all 52 weeks; a station added later has none                                                               | Nullable in the API; then no line.                                                                                                         |
| **AVG above a threshold line** | 3 stations (previous slide)                                                                                                  | Labels must not overlap; AVG may be the top line.                                                                                          |
| **Jumps between weeks**        | 14 stations change by more than ×2 from one week to the next: rivers that (nearly) dry up, or rise fast when the rains start | Accept: the line changes when the chart's first day enters a new week.                                                                     |
| **Which cell**                 | Production samples forecast and thresholds in the station's own cell                                                         | The averages use that cell. Check: ECMWF's 1.5-year thresholds differ from our own computation for that cell by a median 0.5%, at most 9%. |
