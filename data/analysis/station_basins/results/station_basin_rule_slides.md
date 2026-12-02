---
marp: true
theme: default
paginate: true
size: 16:9
style: |
  section { font-size: 24px; padding: 44px 60px; }
  h1 { font-size: 42px; color: #0b3c6e; }
  h2 { font-size: 30px; color: #0b3c6e; }
  table { font-size: 19px; }
  th { background: #0b5cad; color: white; }
  blockquote { border-left: 6px solid #0b5cad; color: #222; font-size: 26px; }
  img { display: block; margin: 0 auto; }
  section.figure { padding: 22px 40px 16px 40px; }
  section.figure h2 { font-size: 25px; margin: 0 0 6px 0; }
  section.figure p { font-size: 17px; margin: 4px 0 0 0; }
  section.divider { background: #0b5cad; color: white; justify-content: center; }
  section.divider h1 { color: white; font-size: 52px; }
  section.divider p { color: #d6e6f7; }
  section.dense { font-size: 21px; }
  section.dense table { font-size: 17px; }
---

# One area per GloFAS station, from river basins

Handover of the analysis so far · Spike AB#42674 · work in progress

Station locations of NRW-seed-data `a8300d6`, after the move of 17 stations onto their river cell (seed PR #24)

---

## Overview

- **Goal:** replace the hand-made admin-area list per GloFAS station with an area derived from river basins. Keep the effort small: a pending spike on station reselection or a stationless approach may change the stations themselves.
- **Method:** 73 stations in seven countries, HydroBASINS polygons and the 10-year flood map. Each rule is scored on gain (the station's own river covered), cost (flood map on other rivers), overlap, and two checks.
- **Previous work:** the PR #99 rule, then one choice at a time, then the interim rule (now in NRW #554), then rules that follow the station's own river ("reach rules").
- **Insights:**
  - only 16% of the flood map lies on rivers that have a station;
  - today's lists put 72% of their flood map on other rivers;
  - basin rules buy gain with cost;
  - no rule is best in every country.
- **Options:** keep the interim rule, switch to a reach rule (downstream only, or with the upstream main stem), add manual corrections, or pause until the station spike.

---

## Goal and context

- **Goal:** one area per GloFAS station, derived from river basins by a rule, so that:
  - an alert covers the floodplain the station's forecast speaks for;
  - the area can be rebuilt when stations change, without hand work.
- **Why now:** the hand-made lists have clear errors (next slide), and NRW #554 needs one area per station.
- **Don't overdo it:** a separate spike looks at reselecting stations, or at dropping stations altogether. Its outcome can change or remove the stations this work maps. So:
  - prefer a simple rule that is easy to explain and to rerun;
  - avoid per-station tuning and manual corrections where possible;
  - stop refining once a rule is clearly better than today.
- **Status:** exploratory analysis, handed over for review. No rule has been chosen; nothing here has been checked with the hydrologists.

---

## Today each station is tied to a hand-made list of admin areas

- There are 73 GloFAS stations in seven countries: ETH 27, ZMB 20, PHL 10, UGA 8, MWI 4, KEN 3, SSD 1.
- When a station passes its threshold, the admin areas on its list get the alert. Since NRW #554, the alert covers only the flood extent inside the station's area.
- The lists are made by hand, and it shows:
  - 18 stations have a footprint in two separate parts, up to 219 km apart;
  - 29 stations lie outside their own footprint;
  - 2 stations have no admin areas at all (PHL G4608, ZMB G1338);
  - 72% of the flood map inside the lists lies on rivers other than the station's own.
- Zambia's lists were made at a different time, with a different method. They cover 60% of the land.

---

<!-- _class: divider -->

# Method and previous work

---

## How rules are compared

- **Gain:** of the flood map on the stations' own rivers, the share inside the station's own area. This is the flooding the station can warn for.
- **Cost:** the share of an area's flood map that lies on other rivers. The station doesn't measure those rivers, so an alert there is a likely false alarm.
- **Overlap:** the flood map in two or more areas. That flood map then shows up in two events.
- **Checks, pass or fail:** every station gets an area of at least 100 km²; an area doesn't depend on where other stations are.
- **Not used to rank rules:**
  - **land covered:** an alert covers only the flooded part of an area, so dry land costs nothing;
  - **agreement with today's lists:** where today is wrong, a better rule scores worse.

"Own river": the smallest HydroBASINS polygons (level 12) from the station down to the river's end, and upstream along the main stem, the branch with the largest upstream area.

**Caveat:** reach rules follow this same line, so their cost is 0% by construction, and gain favours them.

---

<!-- _class: dense -->

## What was tried, in order

| Step                    | Rule                                                                                                       | What it showed                                                                                                                 | Details              |
| ----------------------- | ---------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ | -------------------- |
| 1. PR #99 rule          | The largest basin (levels 4 to 12, at most 50,000 km²) that holds the station and no other station         | The basin often lies upstream of the station (27 of 73); its size depends on other stations (31); large basins on small rivers | Next slides, annex A |
| 2. One choice at a time | Start level, area cap, minimum area, which stations count, lumped coastal units, uniqueness                | No single choice fixes it: more of the own river only comes with more of other rivers                                          | Annex B              |
| 3. Interim rule         | The station's level-7 polygon plus 200 km downstream, stopping at the next station                         | Better than today and the PR rule on both gain and cost; every station gets an area                                            | Annex B              |
| 4. Reach rules          | Level-12 polygons along the own river while the station dominates it, optionally upstream on the main stem | Follow the hydrological reasoning on the next slide; open issues with overlap, early stops and long reaches                    | Next slides          |

The interim rule is implemented in NRW #554 and NRW-seed-data #26, and was tested locally. Switching to another rule later only changes the build script `build_station_spatial_extents.py` and the seed files; the API, the pipelines and the update script stay the same.

---

<!-- _class: figure -->

## PR #99 rule, where it works: the basin joins a footprint that admin borders split in two

![h:565](./before-after/ETH_G1074_before_after.png)

Metahara (ETH G1074): today's footprint is two parts 35 km apart. 94% of its flooded area lies inside the basin.

---

<!-- _class: figure -->

## PR #99 rule, where it fails: the area cap cuts off the floodplain downstream

![h:565](./before-after/KEN_G5305_before_after.png)

Tana Hola (KEN G5305): the basin holds a side catchment and a short stretch below the station; the next larger basin is over the cap. The flooded area tied to the station falls from 1,692 to 355 km².

---

## The hydrological reasoning behind the reach rules

A GloFAS forecast says how much water will pass the station, and when. That water is the sum of everything upstream.

| Where                          | What the forecast says                                           | So the area could                                |
| ------------------------------ | ---------------------------------------------------------------- | ------------------------------------------------ |
| **Downstream**                 | The same water passes later, until other water dominates         | follow the river until a large tributary joins   |
| **Upstream, on the main stem** | The water came from there, so the main stem was high just before | include the main stem up to the first big branch |
| **Upstream, in tributaries**   | Unclear: the water may come from one branch only                 | leave the tributaries out                        |

- **Downstream:** continue while the station's upstream area is at least a share of the river's at that point: 50%, 70% or 90%.
- **Upstream (optional):** continue along the main stem while it carries at least the same share of the station's upstream area.
- **Stops:** a polygon with another station, the river's end, or the edge of the data.
- A third variant adds the neighbouring polygons. This reasoning is a working hypothesis; the hydrologists haven't seen it yet.

---

<!-- _class: figure -->

## The four on one map: Ethiopia, 27 stations, one of them in Kenya

![h:565](./sensitivity/countries/ETH_comparison.png)

Gain / cost per panel: today 45% / 61%, PR rule 74% / 57%, interim 65% / 29%, reach (50%, with upstream main stem) 78% / 0%. G5173 lies in Kenya, so its reach holds no flood map in Ethiopia. G4979's reach runs 725 km into South Sudan.

---

<!-- _class: divider -->

# Insights

---

## Insights in short

- **Only 16% of the 10-year flood map lies on rivers that have a station.** No station measures the other 84%, so no rule can rightly claim it.
- **Today's lists are a weak reference:** 72% of their flood map lies on other rivers. Agreement with them can't rank rules.
- **Basin rules buy gain with cost:** larger basins cover more of the own river, but take in more other rivers as well.
- **The interim rule beats today's lists and the PR rule on both counts:** 51% gain against 46% and 42%; 37% cost against 72% and 58%.
- **Reach rules cover the own river with small areas:**
  - downstream only: 52% gain and no overlap;
  - with the upstream main stem: 66% gain, but 20% of the flood map on the stations' rivers then lies in two areas.
- **No rule is best in every country:** in the Philippines and Uganda the interim rule covers more than any reach rule.

---

<!-- _class: figure -->

## All variants: gain against cost

![h:565](./sensitivity/charts/trade_off.png)

Basin rules lie on a rising line: more gain comes with more cost, from level 9 (8% gain, 10% cost) to level 5 with shared basins (76% gain, 75% cost). The interim rule lies above that line. Reach rules lie on the left axis by construction (see the caveat on the metrics).

---

<!-- _class: figure -->

## Reach rules: three variants at three shares

![h:565](./sensitivity/charts/reach.png)

Downstream only: 52% gain at 50%, falling to 21% at 90%. With the upstream main stem: 66%. With the neighbouring polygons: 69%, but then 53% of the flood map inside lies on other rivers.

---

<!-- _class: dense -->

## Five rules side by side

|                                                          | Today's lists | PR #99 rule    | Interim (NRW #554) | Reach 50%, downstream | Reach 50%, with upstream main stem |
| -------------------------------------------------------- | ------------- | -------------- | ------------------ | --------------------- | ---------------------------------- |
| Gain: stations' rivers covered by their own area         | 46%           | 42%            | 51%                | 52%                   | 66%                                |
| Cost: area's flood map on other rivers                   | 72%           | 58%            | 37%                | 0%                    | 0%                                 |
| Overlap, as a share of the whole flood map               | 0%            | 0%             | 0.9%               | 0%                    | 3.2%                               |
| Overlap, as a share of the flood map on stations' rivers | 0%            | 0%             | 6%                 | 0%                    | 20%                                |
| Check: stations without an area of 100 km²               | 2             | 2              | 0                  | 0                     | 0                                  |
| Check: areas that depend on other stations               | –             | 31             | 21                 | 14                    | 23                                 |
| Median / largest area (km²)                              | –             | 6,246 / 48,974 | 6,455 / 18,314     | 771 / 7,683           | 1,626 / 16,153                     |
| Median distance followed downstream                      | –             | 40 km          | 151 km             | 71 km                 | 71 km                              |

- **Dependence means something different per rule.** Under the PR rule, a basin's size changes when another station is added. The interim and reach rules end at the next station, by design.
- **Overlap of the reach rule comes from two stations on one river:** the stretch between them is downstream of the upper station and upstream of the lower one.

---

<!-- _class: dense -->

## Per country: gain / cost

| Country | Stations | Today's lists | PR #99 rule | Interim (NRW #554) | Reach 50%, downstream | Reach 50%, with upstream main stem |
| ------- | -------- | ------------- | ----------- | ------------------ | --------------------- | ---------------------------------- |
| ETH     | 27       | 45 / 61       | 74 / 57     | 65 / 29            | 59 / 0                | 78 / 0                             |
| KEN     | 3        | 60 / 46       | 39 / 59     | 48 / 37            | 43 / 0                | 72 / 0                             |
| MWI     | 4        | 22 / 70       | 49 / 20     | 87 / 47            | 72 / 0                | 87 / 0                             |
| PHL     | 10       | 74 / 56       | 78 / 63     | 83 / 41            | 43 / 0                | 60 / 0                             |
| SSD     | 1        | 16 / 87       | 7 / 51      | 18 / 34            | 48 / 0                | 55 / 0                             |
| UGA     | 8        | 37 / 66       | 35 / 61     | 53 / 43            | 24 / 0                | 32 / 0                             |
| ZMB     | 20       | 67 / 74       | 46 / 57     | 61 / 37            | 61 / 0                | 75 / 0                             |

- On short rivers (Philippines) and where tributaries join soon (Uganda), reaches stop early, and the interim rule covers more.
- Overlap of the reach rule with the upstream main stem, as a share of the flood map on the stations' rivers: ZMB 40%, MWI 39%, ETH 31%, PHL 11%, none in KEN, SSD and UGA. Under the interim rule, most overlap is in Malawi, on the Shire.
- Maps for the other countries are in annex C.

---

## What the analysis doesn't settle

- **Corridor width:** gain and cost are counted on the level-12 polygons along the river, a median of 106 km² each. A wider floodplain, such as the Barotse plain, partly counts as "other rivers".
- **Early stops (reach rules):** UGA G5220 stops after 15 km, where its river (544 km² upstream) joins one of 1,321 km². PHL G1967 drains 306 km² and joins a river of 1,078 km² straight away.
- **Long reaches (reach rules):** where few tributaries join, a reach runs far, up to 725 km (ETH G4979 into South Sudan). Four areas lie more than half outside their country; NRW clips them to the country.
- **Lakes and reservoirs (all rules):** a lake flattens the flood wave (Lake Malawi, Kariba, Itezhi-Tezhi). The standard HydroBASINS files don't mark lakes; the lakes variant does.
- **Return periods (all rules):** a rule assumes the station's return period holds across its whole area.
- **Not verified station by station:** the variants are checked on totals and on the country maps only.

---

<!-- _class: divider -->

# Options

---

<!-- _class: dense -->

## Options

| Option                                            | What it takes                                               | For                                                                              | Against                                                                                                     |
| ------------------------------------------------- | ----------------------------------------------------------- | -------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| **1. Interim rule** (level 7 + 200 km downstream) | Nothing more: implemented in NRW #554 and NRW-seed-data #26 | Ready and tested; better than today on gain and cost; every station gets an area | 37% of its flood map on other rivers; 200 km is a fixed choice, not a hydrological one                      |
| **2. Reach rule, downstream only**                | Swap the build script and rebuild the seed files            | Follows the hydrological reasoning; small areas; no overlap                      | Gain about equal to the interim rule (52% against 51%); early stops; less gain in PHL and UGA               |
| **3. Reach rule, with the upstream main stem**    | As option 2, plus a choice on the overlap (below)           | Highest gain (66%), at 0% cost by construction                                   | 20% of the flood map on the stations' rivers in two areas; early stops; more areas depend on other stations |
| **4. Manual corrections** (on top of 1, 2 or 3)   | A per-station override list, and someone to maintain it     | Fixes known odd cases (G5173 in Kenya, G1967, the Sudd)                          | Hand work again, possibly wasted if the station spike changes the stations                                  |
| **5. Pause after NRW #554**                       | Nothing                                                     | No effort spent before the station spike is decided                              | The interim rule's weaknesses stay                                                                          |

**Overlap in option 3:** (a) give the stretch between two stations to the upper one, (b) split it in the middle, or (c) accept it, relying on the planned "admin area in two events" design.

---

## Open questions

For the team:

1. Which option fits the effort we want to spend, given the station spike?
2. Is the interim rule good enough to keep, at least until the station spike is decided?

For the hydrologists, if a reach rule is pursued:

1. Is "a station speaks for its river until a tributary of comparable size joins" the right principle? Which share: 50%, 70% or 90%?
2. Should a station also cover the main stem upstream, and how far?
3. The stretch between two stations: give it to one of them, split it, or accept two events?
4. Corridor width: only the river polygons, or the whole floodplain?
5. Should lakes, reservoirs and large wetlands (the Sudd) end a reach?
6. Which stations need a manual correction whatever the rule?

---

## Possible next steps

1. Review this analysis, and choose an option together with the outcome of the station spike.
2. If a reach rule is chosen:
   - decide the overlap handling, and add it as a variant if needed;
   - check the early stops station by station (Uganda, Philippines);
   - rerun with the lakes variant of HydroBASINS;
   - put the open questions to the hydrologists.
3. Switch `build_station_spatial_extents.py` in NRW #554 to the chosen rule, and rebuild the seed files in NRW-seed-data #26.

---

<!-- _class: divider -->

# Annex

A. The first run of the PR #99 rule · B. One choice at a time · C. Country deep-dives · D. Sources and method

---

<!-- _class: divider -->

# A. The first run of the PR #99 rule

Measured against today's lists, before the metrics above

---

## The initial rule (draft PR #99)

> Each station gets the largest HydroBASINS basin (levels 4 to 12) that contains it and no other station, with an area of at most 50,000 km².

- Other stations are counted per country.
- Proposed addition: drop a station whose basin is smaller than 100 km².
- We ran the rule on all 73 stations and compared the result with today's footprints and with the 10-year flood map.

---

## Every station gets a basin, but only a third of today's flooded area stays covered

| Country       | Stations | Land covered today | Land covered by the rule | Flooded area covered today that stays covered |
| ------------- | -------- | ------------------ | ------------------------ | --------------------------------------------- |
| Ethiopia      | 27       | 14%                | 32%                      | 65%                                           |
| Kenya         | 3        | 4%                 | 11%                      | 31%                                           |
| Malawi        | 4        | 2%                 | 20%                      | 46%                                           |
| Philippines   | 10       | 14%                | 25%                      | 65%                                           |
| South Sudan   | 1        | 5%                 | 2%                       | 5%                                            |
| Uganda        | 8        | 23%                | 25%                      | 32%                                           |
| Zambia        | 20       | 60%                | 25%                      | 36%                                           |
| **All seven** | **73**   | **20%**            | **21%**                  | **36%**                                       |

"Flooded area" is the 10-year flood map. Today's footprints are the reference we have, not the truth. Where the rule works and where it fails: see the two examples in the main part.

---

<!-- _class: figure -->

## Where old and new disagree completely: no overlap at all

![h:565](./before-after/ZMB_G1353_before_after.png)

Kasaka (ZMB G1353): the footprint is two parts 95 km apart. 8 stations have no overlap; 22 of 71 keep under 10% of their footprint.

---

<!-- _class: figure -->

## Kenya has three stations and three different problems

![h:565](./maps/KEN_station_basins.png)

G5142: a headwater station gets 46,798 km². G5305: the lower Tana and its delta fall outside the basin. G5195: shares its basin with a Ugandan station.

---

## What goes wrong, in four groups

| Problem                                              | How often                                                                               | Example                                              |
| ---------------------------------------------------- | --------------------------------------------------------------------------------------- | ---------------------------------------------------- |
| The basin lies upstream of the station               | 27 of 73 stations sit at the downstream end of their basin                              | SSD G5100, ETH G4979                                 |
| The basin's size depends on where other stations are | 31 of 73 stations                                                                       | MWI G1724: 22 km² on a river that drains 146,866 km² |
| Small rivers get very large basins                   | 19 basins over 20,000 km²; 10 stations sit on a small tributary of a large basin        | UGA G5160: 39,281 km²                                |
| Special cases                                        | 1 lumped coastal unit, 2 stations outside their country, 1 basin shared across a border | PHL G4611, ETH G5173, KEN G5195 with UGA G5230       |

The rule needs refinement before the hydrologists can sign off on it.

---

<!-- _class: divider -->

# B. One choice at a time

Each choice varied on its own; the others stay as in the PR rule

---

<!-- _class: dense -->

## A rule makes eleven choices; eight are tested here

| Group          | Choice                                  | In the PR rule             | Varied over                            | Tested |
| -------------- | --------------------------------------- | -------------------------- | -------------------------------------- | ------ |
| Which polygons | Start level: the coarsest level allowed | 4                          | 4 to 9                                 | yes    |
|                | Area cap                                | 50,000 km²                 | 5,000 km² to none                      | yes    |
|                | Minimum area                            | none (100 km² proposed)    | 0 to 2,500 km²                         | yes    |
|                | Lumped coastal units                    | allowed                    | excluded                               | yes    |
| Other stations | Must the station be alone in its basin? | yes                        | stations may share a basin             | yes    |
|                | Which other stations count              | own country                | all seven countries                    | yes    |
| Direction      | Reach along the river                   | the station's polygon only | plus 50 to 500 km downstream (level 7) | yes    |
|                | Follow the station's own river          | no                         | while it carries 50 to 90%, ± upstream | yes    |
| Not tested yet | Station placement                       | seed coordinates           | match on upstream area                 | no     |
|                | Lakes and reservoirs                    | ignored                    | stop at a lake (HydroBASINS lakes)     | no     |
|                | Manual corrections                      | none                       | an override list per station           | no     |

---

<!-- _class: figure -->

## Start level: level 7 removes the large basins, and halves the station's river covered

![h:565](./sensitivity/charts/start_level.png)

From level 6, 13 basins are still over 20,000 km². From level 7 there are none, and the flood map on other rivers falls from 58% to 37%. But the stations' rivers covered falls from 42% to 23%.

---

<!-- _class: figure -->

## Area cap: a larger cap covers more of the station's river and more of the other rivers

![h:565](./sensitivity/charts/area_cap.png)

Without a cap 67% of the stations' rivers is covered, with 67% of the flood map on other rivers. 65 of 73 stations then depend on other stations, and the largest basin is 552,625 km². At 5,000 km²: 18% and 29%.

---

<!-- _class: figure -->

## Minimum area: it removes stations, not a problem

![h:565](./sensitivity/charts/minimum_area.png)

100 km² drops 2 stations and 1,000 km² drops 8. They sit on large rivers; their basins are small because of a neighbouring station. Gain and cost barely move.

---

## Station scope and lumped coastal units: each changes one or two stations

**Lumped coastal units:** along a coast, HydroBASINS puts the many small catchments that drain straight into the sea into one polygon (`COAST` = 1). It's a strip of unconnected little rivers, not one river basin. A station in such a strip gets the whole strip.

| Choice                                    | Stations that change       | What changes                                                                   |
| ----------------------------------------- | -------------------------- | ------------------------------------------------------------------------------ |
| Count the stations of all seven countries | 2: KEN G5195 and UGA G5230 | They no longer share one 21,346 km² basin; they get 1,307 and 2,104 km²        |
| Exclude lumped coastal units              | 1: PHL G4611               | A 21,020 km² strip of unconnected coastal catchments becomes a 2,905 km² basin |

- Neither moves the totals: 42% of the stations' rivers covered, and 57% on other rivers with either choice, against 58% for the PR rule.
- Both are cheap to adopt. A reach rule needs neither.

---

<!-- _class: figure -->

## Uniqueness: from level 7 on, requiring a station to be alone changes almost nothing

![h:565](./sensitivity/charts/uniqueness.png)

From level 7 on, shared basins give nearly the same numbers (23–24% covered, 37–40% on other rivers), and no station depends on another. At level 5, shared basins have a median of 47,770 km², and 18% of the flood map lies in two or more basins.

---

<!-- _class: figure -->

## Downstream on level 7: the interim rule of NRW #554

![h:565](./sensitivity/charts/downstream.png)

The station's own level-7 polygon covers 24% of the stations' rivers, 200 km downstream 51%, 500 km 70%. On other rivers stays between 35% and 42%. From 200 km on, every station has a usable area, but 21 stations depend on others.

---

<!-- _class: divider -->

# C. Country deep-dives

Today's lists, the PR rule, the interim rule and the reach rule with the upstream main stem (50%). Per panel: gain (the stations' rivers covered) and cost (the share of the flood map inside that lies on other rivers). Ethiopia is in the main part.

---

<!-- _class: figure -->

## Kenya: three stations on three rivers

![h:565](./sensitivity/countries/KEN_comparison.png)

Gain / cost: today 60% / 46%, PR rule 39% / 59%, interim 48% / 37%, reach 72% / 0%. G5195 shares its river with UGA G5230.

---

<!-- _class: figure -->

## Malawi: four stations, two of them on the Shire

![h:565](./sensitivity/countries/MWI_comparison.png)

Gain / cost: today 22% / 70%, PR rule 49% / 20%, interim 87% / 47%, reach 87% / 0%. G1724 and G2001 are both on the Shire, so the interim and reach areas overlap there.

---

<!-- _class: figure -->

## Philippines: short rivers, so reaches stop soon

![h:565](./sensitivity/countries/PHL_comparison.png)

Gain / cost: today 74% / 56%, PR rule 78% / 63%, interim 83% / 41%, reach 60% / 0%. G1967 drains 306 km² and stops where it joins a river of 1,078 km². G4611 sits in a lumped coastal strip.

---

<!-- _class: figure -->

## South Sudan: one station for the whole Sudd

![h:565](./sensitivity/countries/SSD_comparison.png)

Gain / cost: today 16% / 87%, PR rule 7% / 51%, interim 18% / 34%, reach 55% / 0%. The reach follows the Nile for 529 km. The Sudd needs a manual area or more stations under any rule.

---

<!-- _class: figure -->

## Uganda: tributaries join soon, so reaches stop early

![h:565](./sensitivity/countries/UGA_comparison.png)

Gain / cost: today 37% / 66%, PR rule 35% / 61%, interim 53% / 43%, reach 32% / 0%. G5220 stops after 15 km, where a tributary of comparable size joins. To check station by station.

---

<!-- _class: figure -->

## Zambia: today's lists cover 60% of the land

![h:565](./sensitivity/countries/ZMB_comparison.png)

Gain / cost: today 67% / 74%, PR rule 46% / 57%, interim 61% / 37%, reach 75% / 0%. Today's lists were made at a different time, with a different method from the other countries.

---

<!-- _class: dense -->

## D. Sources and method

- **Stations and admin areas:** NRW-seed-data at commit `a8300d65ce2918e2f6237b3e977d408959b42d25`, after the 17 station moves in PR #24. Flood admin level 4 for Uganda and Zambia, 3 elsewhere.
- **Basins:** HydroBASINS v1.c, standard variant, levels 4 to 12. Africa file, and the Australasia file for the Philippines. Areas are `SUB_AREA`; upstream areas `UP_AREA`.
- **Flood map:** the 10-year extent from the seed repo (`data-png`), flooded where the depth is above zero, counted inside each country only, on its ~90 m grid.
- **Own river:** level-12 polygons from the station's polygon along `NEXT_DOWN` to the river's end, plus upstream along the polygon with the largest `UP_AREA`. Polygons at other levels are split into level-12 polygons by their Pfafstetter code (`PFAF_ID`); the flood map summed this way matches the pixel count to 0.01%.
- **Reach rules:** level-12 polygons along the own river, downstream while the station's `UP_AREA` is at least the share of the river's, upstream while the main stem's is at least the share of the station's. Both stop at a polygon with another station.
- **Stability** compares each station's area with the area the same rule gives that station on its own.
- **Not verified:** the variants have been checked on totals and on the country figures, not station by station.
- Scripts are in `data/analysis/station_basins/`: `initial_rule.py` and `rule_sensitivity.py`. The tables are next to this deck, for example `sensitivity/per_rule.csv`.
