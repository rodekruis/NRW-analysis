---
marp: true
paginate: true
size: 16:9
style: |
  section { font-size: 24px; padding: 56px 56px 44px; }
  h1 { font-size: 40px; }
  h2 { font-size: 32px; }
  section.chart img { display: block; margin: 0 auto; }
  section.small { font-size: 21px; }
  section.small table { font-size: 18px; }
  section.small td, section.small th { padding: 4px 14px; }
---

# Flood exposure will follow the rivers that are in flood

Decided on 1 December 2026, for the next release (AB#45929). Presentation of 2 December 2026.

- **The alert does not change.** The station still decides whether there is an alert, and how severe it is.
- **The flooded area is new.** Today every alert shows the station's flood map, at least the 10-year map, over its whole area. Now each river cell gets its own return period from the forecast, and the flood maps are scaled to it.
- **Method:** that of the CLIMADA river flood module, implemented in our own pipeline.

---

## What the CLIMADA method does, for each river cell

![w:1150](method_one_cell.png)

- **One return period scale:** the curves are ECMWF's, the same that the station thresholds come from.
- **Every river cell in the alert area** goes through steps 2 and 3, and each flood-map pixel blends the four cells around it. Water under 0.05 m is left out.

---

## Malawi, 2 September 2026: from today's footprint to the new one

![w:1170](footprint_steps_G2001.png)

Station G2001, in alert at 2 years.

1. **Depth from the return period of each cell.** The same extent as today, but much shallower.
2. **At least 0.05 m deep.** Thin water drops out, and with it most of the rivers at their usual level.

---

<!-- _class: small -->

## The number of people exposed now follows how severe the flood is

People exposed for the three alerts in this forecast, all at 2 years:

| Station  |  Today |   New |
| -------- | -----: | ----: |
| G1724    |  9,136 | 1,756 |
| G2001    | 16,273 | 5,714 |
| Chikwawa |  1,117 |   467 |

G1724 again, with the discharge multiplied to mimic larger floods:

| Return period at the station | 2.2 years | 5.1 years | 8.9 years |  21.3 years |
| ---------------------------- | --------: | --------: | --------: | ----------: |
| Today                        |     9,136 |     9,136 |     9,136 | 20-year map |
| New                          |     1,756 |     3,959 |     5,413 |       6,944 |

- **Today** every alert below 20 years shows the 10-year flood map, so a 2-year and a 9-year flood expose the same people.
- **New:** a 2-year alert shows a fifth to two fifths of today's number, and the number grows with the flood.

---

<!-- _class: small -->

## Applying the CLIMADA method is simple, but it takes five decisions

| Decision            | Decided                                      | Why                                                                                              |
| ------------------- | -------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| **Minimum depth**   | 0.05 m                                       | Next slide.                                                                                      |
| **Regridding**      | Bilinear: a pixel blends the cells around it | CLIMADA's default. No clear reason for the alternative (nearest cell).                           |
| **Small streams**   | Every river cell counts, also small streams  | Postponed: a rule from 500 km² has a basis, but we do not know its effect well enough yet.       |
| **Empty footprint** | No water at the minimum depth: no alert      | As today. At 0.05 m it does not happen at any station's lowest alert level.                      |
| **Import CLIMADA**  | Our own implementation                       | It gives the same result, without CLIMADA's heavy dependencies. We follow CLIMADA's development. |

---

<!-- _class: small -->

## Minimum depth: 0.05 m, one rule close to the Philippines study

![w:860](minimum_depth_options_G2001.png)

| People exposed at a 2-year alert     | G1724 |  G2001 | Chikwawa |
| ------------------------------------ | ----: | -----: | -------: |
| At least 0.02 m (Philippines study)  | 4,954 | 11,584 |      906 |
| At least 0.02 m, dry below 1.5 years | 1,764 |  7,559 |      713 |
| **At least 0.05 m (decided)**        | 1,756 |  5,714 |      467 |
| At least 0.2 m (earlier draft)       |   102 |    471 |      115 |

- **The Philippines study uses 0.02 m,** but its curves leave rivers dry below about 1.6 years on our scale. With our curves, 0.02 m alone also counts rivers at their usual level.
- **0.05 m comes within 35% of "0.02 m, dry below our 1.5-year alert minimum",** with one rule instead of two.

---

# Backup

---

<!-- _class: small -->

## Minimum depth: the number follows severity at every value

G1724, with the discharge multiplied to mimic larger floods:

| Return period at the station         | 2.2 years | 5.1 years | 8.9 years | 21.3 years |
| ------------------------------------ | --------: | --------: | --------: | ---------: |
| No minimum depth                     |     9,136 |     9,136 |     9,136 |      9,315 |
| At least 0.02 m                      |     4,954 |     6,745 |     7,474 |      8,163 |
| At least 0.02 m, dry below 1.5 years |     1,764 |     5,024 |     6,649 |      7,607 |
| **At least 0.05 m (decided)**        |     1,756 |     3,959 |     5,413 |      6,944 |
| At least 0.1 m                       |       686 |     2,013 |     3,166 |      5,513 |
| At least 0.2 m                       |       102 |       976 |     1,740 |      3,467 |

- **Without a minimum depth, every flood covers today's extent:** the depth below the 10-year map is the 10-year depth, scaled down.
- **Below 1.5 years** a river is at its usual level. 0.02 m alone keeps much of it; a dry floor or a higher minimum leaves it out.
- **Where 0.05 m and "0.02 m, dry below 1.5 years" differ:** the floor removes calm rivers that are deep in the flood maps, the minimum depth removes shallow edges at any flood size.

---

<!-- _class: small -->

## Small streams: postponed

![bg right:46% fit](flooded_cells_by_upstream_area.png)

- **The rule:** cells below 500 km² upstream area would not drive the footprint; their pixels would follow the large river next to them.
- **The basis:** the flood maps start at about 500 km² (Dottori et al. 2022, and the chart: 14–38% of the cells below 500 km² have flooding, 71–99% above).
- **The effect** at 0.05 m: G1724 1,756 → 2,178, G2001 5,714 → 9,644, Chikwawa 467 → 545 people.
- **Why postponed:** the effect is large, and we cannot yet say whether the small streams or the large rivers give the right return period there. A follow-up exploration.

---

<!-- _class: small -->

## Regridding: bilinear, CLIMADA's default

![w:900](regridding_G2001.png)

| People exposed at 0.05 m | G1724 | G2001 | Chikwawa |
| ------------------------ | ----: | ----: | -------: |
| Nearest cell             | 1,222 | 4,334 |      527 |
| **Bilinear (decided)**   | 1,756 | 5,714 |      467 |

- **Nearest:** a pixel takes one cell, so sharp borders. **Bilinear:** a pixel blends the four cells around it.
- Neither is clearly better here, so we follow CLIMADA.

---

<!-- _class: small -->

## Empty footprint: no alert, as today

An alert has an empty footprint when no water in its area reaches the minimum depth. It is dropped, as today when the flood map does not cover the area.

How often that can happen, of the 70 stations whose area the flood maps cover, when every cell is at the alert level:

| Minimum depth | 0.02 m | 0.05 m (decided) | 0.1 m | 0.2 m |
| ------------- | -----: | ---------------: | ----: | ----: |
| At 1.5 years  |      0 |                0 |     1 |     2 |
| At 2 years    |      0 |                0 |     0 |     1 |
| At 5 years    |      0 |                0 |     0 |     0 |

One station, ETH G4979, has no flooding in any flood map in its area and gets no alert, as today.

---

<!-- _class: small -->

## Import CLIMADA: no, our own implementation

- **The same result:** on the Malawi forecast, with the same inputs and settings, CLIMADA and our code give the same people exposed (9,136, 16,273 and 1,117 without a minimum depth). Depths differ by at most 0.02 mm.
- **Why not import:** CLIMADA brings its own forecast download, older flood maps and curves, which we do not use. Its regridding needs ESMF, which is not on PyPI, and it is GPL-3 while our pipeline is Apache-2.0.
- **Follow-up:** we keep track of important changes in CLIMADA by hand.
