# Mission architecture trade: number of spacecraft and payload split

Draft for team review, 2 December 2026. This version replaces the drafts of 1–2 December; Appendix C lists what changed. Every number comes from the scripts in this folder, mostly `trade.py` (tables `data/trade_final_tables.md`, data `data/trade_final.json`); see `README.md`.

## Summary

**Recommendation: two identical combined spacecraft, each with fifteen 25 mm event-camera heads and its own crater camera (2xA15), in one polar plane at 3000 km, 180° apart. Estimated cost $146M (2023 $), 427 kg total launch mass.**

* **Why two spacecraft.** Under the science-derived objectives proposed here (section 2), no single spacecraft reaches full success with the pessimistic sensor, even at a survival probability of R = 0.96. The best one, 1xA15, gets there with probability 0.79 (gate 0.90). A second identical spacecraft costs $19M more than one, because the design is paid for only once. It doubles the sample and is the only kind of layout that still meets the minimum science after any single spacecraft failure (SYS-012).
* **Why the camera stays on each watcher.** A dedicated imager saves mass (2xC15+I, 381 kg), but it is a second spacecraft design (+$63M) and a single point of failure for the crater images. It also cannot image the flashes from the last months of the mission.
* **Why fifteen 25 mm heads.** They make the sample robust to the unproven faint-flash sensitivity of the event sensor. With six 16 mm heads, two spacecraft reach 100 pairs with the pessimistic sensor with probability 0.85. Fifteen 25 mm heads fill the visible dark cap at 3000 km; more heads need longer lenses and add little except in the pessimistic case (section 5.9).
* **The selection is stable.** 2xA15 is the cheapest option passing every gate at every R from 0.80 to 0.96, under all cost variants, with a 0.5-yr imaging lag, with availability fixed at 60 %, and with or without SYS-012 and the mission-wide false-trigger limit as gates.

**When one spacecraft would be enough.** If the flight-sensor characterisation confirms the measured IMX636 performance and the rev-5 pessimistic case is retired, one combined spacecraft passes at R = 0.96: 1xA6 ($118M) with the yield model's availability, or 1xA15 ($127M) with availability fixed at 60 %. SYS-012 would then have to be met by redundancy inside the spacecraft, which the S15 masses do not include.

**Proposed SRR changes** (section 6): MO-001/MSC-001 anchored on the luminous efficiency (≥ 40 pairs minimum, ≥ 100 full); MO-002/MSC-002 as a rate model fitted to all flashes instead of hours per 10° band; MR-003 as ≥ 500 detected flashes; SYS-002 availability raised from 35 % to 60 % [TBR], since at 35 % no architecture reaches full success.

## 1. Question and scope

The concept proposal asks the team to decide "whether a single large-aperture spacecraft or a constellation of smaller spacecraft better serves the science" [1, pp. 16–17]. The SRR baseline is a single micro- to mini-class spacecraft that watches for flashes for 2.5 yr and then lowers its orbit to image the craters [2, §3]. No documented trade supports that choice. This study runs the trade from an open starting point, for two decisions that interact:

* **D1 Coverage:** how many watcher spacecraft, with how many and which camera heads.
* **D2 Payload split:** whether the crater camera flies on each watcher (combined), on one dedicated imaging spacecraft, or on an external orbiter.

Fixed for all options: the IMX636 event-camera head (16 mm or 25 mm lens, f/1), a 3000 km circular polar watch orbit, a 300 km crater-imaging orbit, a TriScape200-class crater camera, and the S14 science model [3]. The 3000 km altitude is kept because MR-006 (1.3 km [TBR] at 65° emission angle) is met at 3000 km and missed at 5000 km (2.0 km) [3, §2].

## 2. Objectives and gates

A trade can only be as good as the criteria it is judged against. The SRR success criteria for MO-001 and MO-002 were taken from the design's own simulation output rather than from a science need (Appendix A). This section derives them from the science instead. The derived values are proposals [TBR]; the SRR stays authoritative until the team adopts them, and the trade is also run against the SRR as written (section 5.4).

### 2.1 MO-001: anchored on the luminous efficiency

**Science need.** The impactor energy behind a flash is uncertain mainly through the luminous efficiency η. Suggs et al. carry an order-of-magnitude range (η = 5×10⁻⁴ to 5×10⁻³) and call it "the largest uncertainty in determination of impactor energy" [6, §4.3 and §6]. STK-001/001A ask for it to be resolved [2]. Flash–crater pairs constrain η through the energy that forms a crater of a given size. Turning that into η also needs a crater-scaling rule, whose own uncertainty (σ_rule ≥ 0.3 in ln, S7 [3]) does not shrink with more pairs. More pairs are therefore worth having until the sample's statistical error is small next to that floor, and not beyond.

**Derivation.** The statistical error in ln E at a fixed crater size is sd(a)/α, where sd(a) is the S14 ensemble spread of the fitted mean ln D at 30 kJ (0.100, 0.065 and 0.042 at 30, 80 and 240 pairs, interpolated log-log [3, §9.3]) and α = 0.30 (`objectives.py`).

| Target | σ(ln η), statistical | Pairs, nominal sensor | Pairs, adverse sensor (S14) | Total η error above the rule floor |
|---|---|---|---|---|
| Statistical term equal to the floor: **minimum** | 0.30 | 38 → **40** | 61 | +41 % |
| Statistical term ⅔ of the floor: **full** | 0.20 | 98 → **100** | 163 | +20 % |
| Statistical term ½ of the floor | 0.15 | 202 | 337 | +12 % |
| Extended goal: slope to ±0.02, separating α = 0.30 from the anchor-pair value 0.34 at 2σ | – | **150** | 163 | – |

**Proposed text** [TBR]:

> **MO-001** Determine the empirical relation between emitted flash light energy (600–900 nm) and fresh-crater diameter precisely enough that the impact luminous efficiency is limited by crater-scaling physics, not by sample size.
>
> **MSC-001** Minimum: statistical uncertainty of ln(flash energy) at a given crater diameter ≤ 0.30 (1σ), equal to the smallest assumed crater-rule uncertainty; this needs ≥ 40 verified pairs. Full: ≤ 0.20 (1σ), so that the total η uncertainty is at most 20 % above the crater-rule floor; this needs ≥ 100 verified pairs. Extended goal (not a success criterion): slope uncertainty ≤ 0.02, which needs ≥ 150 pairs.
>
> **MR-001** The mission shall deliver at least 40 verified flash–crater pairs.

The SRR's 30/80 pairs were close; the change is that the numbers now follow from the η science.

### 2.2 MO-002: a rate model fitted to all flashes

**Science need.** STK-002A and STK-003A ask for impact-hazard data "across lunar equatorial and polar exploration zones" [2], and SRR §1.3 asks for rates by latitude and for the leading versus trailing hemisphere. These are rate measurements. Hours of watching (the SRR's 306 h per 10° band) are only a means, and the 306 h value is the worst band of the S1 design itself. The 10° band width has no science basis either: counting flashes per 10° band would make the 80–90° caps, which hold 0.8 % of the surface and get about 1.5 % of the flashes, decide the whole mission.

**Model.** All detected flashes are fitted with one smooth model of the impact rate:

ln rate(lat, lon) = c0 + c1·sin(lat) + c2·P2(sin lat) + b·cos γ

where γ is the angular distance from the apex of the Moon's orbital motion (0° N, 90° W). The science quantities are the **pole-to-equator contrast**, ln(rate at the poles / rate at the equator) = 1.5·c2, and the **apex-to-antapex contrast**, ln(rate at apex / rate at antapex) = 2b. c1 is a north–south null test. A P4 latitude term is added when quoting the pole/equator contrast, so that the result does not depend on a purely quadratic profile.

**Precision** (`ratemodel.py`). For a Poisson sample the Fisher information is F = N·Σ s_k g_k g_kᵀ over the exposure map, with s_k the share of detected flashes in surface cell k and g_k the gradient of ln rate. Per detected flash, the 1σ uncertainty is 3.24 for the pole/equator contrast and 3.81 for the apex/antapex contrast with six 16 mm heads (3.29 and 3.79 with fifteen 25 mm heads). Watchers in one plane multiply the exposure map, so only the flash count N changes between options, and the uncertainty falls as 1/√N of all detected flashes.

**Targets.** Minimum: as precise as today's best ground-based rate ratio, about 17 % counting-only (145 against 47 events [5]). Full: 10 %.

| Level | σ of both contrasts | Detected flashes needed |
|---|---|---|
| Minimum | ≤ 0.17 | ≥ 500 (pole/equator alone: 365) |
| Full | ≤ 0.10 | ≥ 1 450 (pole/equator alone: 1 080) |

**Proposed text** [TBR]:

> **MO-002** Measure how the impact-flash rate varies over the lunar surface, from equator to poles and between the leading and trailing hemispheres, by fitting a rate model to all detected flashes, at least as precisely as today's best ground-based rate measurements.
>
> **MSC-002** Minimum: pole-to-equator and apex-to-antapex rate contrasts each determined to ≤ 0.17 in ln (1σ), from flashes detected at all latitudes including both poles. Full: ≤ 0.10 (1σ).
>
> **MR-003** The mission shall detect at least 500 impact flashes over the observation phase, with exposure at every latitude including both poles, verified by analysis with the exposure map and the rate-model fit.

The poles still have to be watched, otherwise the pole term is unconstrained, but no single band sets the requirement. Whether 10 % resolves the contrasts that dynamical models of the impactor population predict has not been checked here and is left to the science team.

### 2.3 Gates and selection rule

The report guide asks for criteria with units, derived from requirements [4, p. 4]. Each option is tested against these gates:

| Gate | Requirement | Criterion |
|---|---|---|
| G1 | MSC-001 minimum, MR-001 | P(≥ 40 pairs) ≥ 0.95 [TBR] at R, with the nominal **and** the pessimistic sensor |
| G2 | MSC-001 full | P(≥ 100 pairs) ≥ 0.90 [TBR] at R, nominal **and** pessimistic sensor |
| G3 | MSC-002 minimum, MR-003 | both rate contrasts ≤ 0.17 (1σ) with the nominal sensor, i.e. ≥ 500 detected flashes |
| G4 | SYS-012 | after any single spacecraft failure, P(≥ 40 pairs) ≥ 0.95 with the nominal sensor |
| G5 | MR-005 | false triggers summed over all heads of all spacecraft < 1 per hour (measured sensor) |
| G6 | programme control | no dependence on an imaging asset outside the project |

The pessimistic sensor is part of G1 and G2 because the faint-flash performance of the sensor "remains unproven" [5, §4]; it is the largest open risk to the pair count. R, the probability that one spacecraft survives the 3.5-yr mission, is a parameter [TBR]; the team's working value is 0.96.

**Selection:** among the options that pass every gate, the **lowest cost** wins. Launch mass is reported as the second criterion. Cost is preferred because it captures what mass misses: the number of distinct designs, which dominates development cost (section 4.6).

For comparison, the SRR as written is applied as: MR-003 band hours ≥ 306 h/yr, P(≥ 30) ≥ 0.95 and P(≥ 80) ≥ 0.90 for both sensors.

## 3. Options

The options form a morphological matrix of D1 × D2. Notation: `nxA6` means n identical combined spacecraft with six heads and a crater camera (S15 "Option A"). `C` is a watcher without a camera (S15 "Option C"). `+I` is one dedicated imager. `+ext` means the craters are imaged by an orbiter outside the project.

| Group | Options | What changes |
|---|---|---|
| Combined, six 16 mm heads | 1xA6 (SRR baseline), 2xA6, 3xA6, 4xA6 | number of identical spacecraft |
| Combined, fifteen 25 mm heads | 1xA15, 2xA15 | larger optics (S5/S14 configuration) |
| Smaller watchers | 2xA4, 3xA4, 3xA2, 4xA2 | the heads split over more, smaller spacecraft |
| One camera carrier | 1A6+1C6, 1A6+2C6 | extra watchers without a camera; one spacecraft lowers and images all sites |
| Dedicated imager | 1xC6+I, 2xC6+I, 3xC6+I, 1xC15+I, 2xC15+I | camera-less watchers plus one imager in 300 km from arrival |
| External imaging | 1xC6+ext, 2xC6+ext, 3xC6+ext | no own crater camera |

Multi-watcher options place all watchers in one polar plane, equally phased (section 5.1 shows why).

## 4. Method

All numbers come from calculations in this folder. No weighted scoring is used.

### 4.1 Coverage (`coverage_n.py`, `run_coverage.py`)

This is a re-implementation of the S1 model [3, §2], because the original script is not in the repository. It uses the same orbit, Sun, grid, mosaic and visibility conditions, extended to several spacecraft: a surface point counts once per time step if any spacecraft watches it, so overlap is not double counted.

| Validation case | S1 | This model |
|---|---|---|
| 1 watcher, 6 × 16 mm, 3000 km: watched share Φ | 0.0639 | 0.0641 (+0.3 %) |
| 1 watcher, 15 × 25 mm, 3000 km: Φ | 0.0663 | 0.0668 (+0.8 %) |
| 625 km, 16 × 25 mm: Φ / median h/yr | 0.0031 / 21.4 | 0.0032 / 22.9 |
| 1 watcher, 6 × 16 mm: worst-band h/yr | 306 | 351 |

The watched share agrees within 1 %. The worst-band hours come out 15 % higher, probably from an undocumented S1 detail such as the Sun's starting phase. Φ is scaled to the S1 value and band hours by 306/351, so options are compared as ratios within one model. The exposure map is also the input to the MO-002 precision (section 2.2).

### 4.2 Yield and timeline (`yields.py`, `trade.py`)

The S14 joint model [3, §S14] is imported unchanged: population, detection tables, crater-confirmation curve, association rule and Monte Carlo factor ranges, including an availability of 60–80 % (nominal 70 %). Pairs and flashes scale with watched share × watching time, so only Φ, the timeline and the imaging route change between options. Without failures the model reproduces S14 for one watcher: 208 against 210 pairs (nominal sensor), 75 against 75 (pessimistic), 271 against 272 (15 × 25 mm).

**One timeline for all options.** The observation phase lasts 2.5 yr and all operations end 0.5 yr later, 3.0 yr into the phase (3.5 yr after launch, SYS-001).

* Combined spacecraft watch for 2.5 yr, lower, and image a shared target list for 0.5 yr. If a camera carrier fails during imaging, the share of sites it has not yet imaged is lost unless another camera survives.
* A dedicated imager is in its 300 km orbit from arrival and images each site 0.25 yr after the flash (0.5 yr as a sensitivity; S4 only shows that every site has at least one usable pass per six months [3]). Camera-less watchers keep watching until 3.0 yr, but flashes in the last 0.25 yr can no longer be imaged.

**Spacecraft losses.** Each spacecraft fails at an exponential random time, with survival probability R over 3.5 yr [TBR]. A watcher that fails stops adding exposure; a camera that fails stops imaging. **SYS-012** is checked separately with deterministic single failures and no other losses: a watcher lost at the start, the imaging spacecraft lost at the start, and the imaging spacecraft lost halfway through its imaging.

**Imaging capacity (SYS-003).** Each crater camera images up to 880 [TBR] sites per six months. If an option detects more sites than its cameras can image, its yield is scaled down in proportion.

**Sensor cases.** Nominal and pessimistic are the rev-5 cases behind the SRR. The measured case uses the published IMX636 low-light data (sensor trade, 3 Nov 2026), which raises the six-head median from 205 to 254 pairs. The sensor trade kept the rev-5 numbers as the reference because the measurement rests on one unit at an unreported temperature; this report does the same and shows the measured case as a sensitivity.

### 4.3 False triggers (MR-005)

"< 1 false trigger per hour over all heads" applies to the mission. The rates per spacecraft come from the sensor trade (moving lunar texture in 1 % of trigger groups, the binding case): 0.18 per hour for six 16 mm heads and 0.26 for fifteen 25 mm heads with the measured sensor, 0.39 for six heads with the rev-5 nominal sensor. They are scaled with the number of heads and summed over the watchers.

### 4.4 Mass (`yields.py`)

The S15 bottom-up allocation [3, §S15]: 20 % margin on payload, 10 % on bus, Isp 300 s, the rocket equation, and the same Δv structure (capture + 30 m/s/yr keeping + 40 m/s corrections and disposal, +10 %). It reproduces S15: Option A 118 kg dry and 190 kg wet, Option C 77/102 kg. Added items [assumptions]:

* watcher bus −0.5 kg per head removed and +0.5 kg per head added;
* 25 mm heads at 0.9 kg each, as in the SRR SWaP range [2, §3];
* dedicated imager: 12.1 kg camera on the Option A bus without the watcher items, propulsion 12 kg: 97 kg dry. Its Δv is capture directly into 300 km (784 m/s from v∞ = 0.8 km/s) plus 30 m/s/yr for 3.25 yr: 1014 m/s, 137 kg wet.

### 4.5 Cost (`duration_cost.py`)

All costs in 2023 US$.

| Element | Relation | Source |
|---|---|---|
| Bus, per design | development NR = 6.145 m^0.55 $M; first unit T1 = 0.6977 m^0.662 $M; m = bus dry mass with margins [kg] | Arney & Wilhite CER, "uncrewed Earth orbital" [C1, slide 13] |
| Instrument, per design | NR = 3.284 m^0.5 $M; T1 = 0.4651 m^0.7 $M | Arney & Wilhite CER, "scientific instrument" [C1, slide 13] |
| n identical units | unit k costs T1 · k^p, p = ln S / ln 2, S = 0.85 | learning curve [C1, slides 18–20] |
| Launch, per spacecraft | $350k up to 50 kg + $7,000/kg (SpaceX rideshare to SSO, Feb 2026), as a floor because no lunar price is published | [C2] |
| Operations, ground segment | not costed: no CER in the sources | – |

A new design pays its development cost once; a second identical spacecraft pays only a production unit. That difference drives the cost ranking. The CERs come from a general database, so absolute totals are indicative only. Section 5.5 tests the ranking against a 95 % learning curve, an imager that reuses the watcher bus (25 % of a new bus NR for delta qualification), and a lunar launch at 3× and 5× the SSO rate.

## 5. Results

### 5.1 Coverage (D1)

| Layout | Spacecraft × heads | Φ (raw) | Φ relative to 1 × 6 | Worst band [h/yr, scaled] |
|---|---|---|---|---|
| W1x6 | 1 × 6 (16 mm) | 0.0641 | 1.00 | 306 |
| W1x15 | 1 × 15 (25 mm) | 0.0668 | 1.04 | 330 |
| W2x6s | 2 × 6, same plane, 180° | 0.1282 | **2.00** | 615 |
| W2x6p | 2 × 6, planes 90° apart, in phase | 0.1069 | 1.67 | 617 |
| W2x6q | 2 × 6, planes 90° apart, 90° staggered | 0.1253 | 1.95 | 617 |
| W3x6s | 3 × 6, same plane, 120° | 0.1923 | 3.00 | 921 |
| W3x6p | 3 × 6, planes 60° apart, in phase | 0.1310 | 2.04 | 844 |
| W4x6s | 4 × 6, same plane, 90° | 0.2556 | 3.99 | 1230 |
| W4x6p | 4 × 6, planes 45° apart, in phase | 0.1445 | 2.25 | 956 |
| W1x4 / W2x4s / W3x4s | 4 heads per spacecraft | 0.044 / 0.088 / 0.133 | 0.69 / 1.38 / 2.07 | 212 / 426 / 639 |
| W1x2 / W3x2s / W4x2s | 2 heads per spacecraft | 0.021 / 0.062 / 0.082 | 0.32 / 0.96 / 1.28 | 87 / 264 / 352 |

1. **Watchers phased within one plane add coverage exactly.** Their 38.8° footprints never overlap. Polar planes at different nodes all cross the poles and, unless phased, watch the same regions at the same time, losing 17–44 % of the gain. One plane can also be reached from one launch with a phasing manoeuvre.
2. **Splitting the same heads over more, smaller spacecraft does not pay.** Three watchers with two heads each watch the same share as one with six heads (0.96×) and weigh 538 kg instead of 190 kg. The bus is 79 % of a combined spacecraft's dry mass (S15), and every extra spacecraft needs another bus and another 629 m/s capture. The concept proposal's "constellation of smaller spacecraft" loses at this altitude.
3. **Larger optics are the cheapest way to add sensitivity.** Fifteen 25 mm heads add 24 kg and $9M to one spacecraft, watch about the same share, and almost double the pessimistic-sensor yield (73 → 139 median pairs).

### 5.2 All options

R = 0.96 unless stated. Median pairs for the nominal / pessimistic / measured sensor. Flashes: expected detected flashes, nominal sensor. Full table with all sensitivities: `data/trade_final_tables.md`, T1.

| Option | Spacecraft (designs) | Wet [kg] | Cost [$M] | Median pairs | P(≥100) pessimistic, R 0.96 / 0.90 | Flashes | σ apex/antapex | G1–G3, R 0.96 | G4 SYS-012 |
|---|---|---|---|---|---|---|---|---|---|
| 1xA6 (SRR baseline) | 1 (1) | 190 | 118 | 205 / 73 / 254 | 0.17 / 0.16 | 1 199 | 0.110 | fail | fail |
| 1xA15 | 1 (1) | 214 | 127 | 265 / 139 / 283 | 0.79 / 0.75 | 3 078 | 0.068 | fail | fail |
| 2xA4 | 2 (1) | 369 | 134 | 283 / 101 / 353 | 0.52 / 0.49 | 1 654 | 0.094 | fail | pass |
| 2xA6 | 2 (1) | 380 | 136 | 410 / 146 / 511 | 0.85 / 0.82 | 2 398 | 0.078 | fail | pass |
| **2xA15** | **2 (1)** | **427** | **146** | **533 / 278 / 570** | **0.99 / 0.98** | **6 157** | **0.048** | **pass** | **pass** |
| 3xA2 | 3 (1) | 538 | 146 | 196 / 70 / 246 | 0.14 / 0.13 | 1 153 | 0.112 | fail | fail |
| 3xA4 | 3 (1) | 554 | 149 | 424 / 151 / 528 | 0.87 / 0.85 | 2 481 | 0.076 | fail | pass |
| 3xA6 | 3 (1) | 570 | 152 | 617 / 220 / 768 | 0.98 / 0.97 | 3 598 | 0.063 | pass | pass |
| 4xA6 | 4 (1) | 760 | 168 | 818 / 292 / 1018 | 0.99 / 0.99 | 4 781 | 0.055 | pass | pass |
| 1A6+1C6 | 2 (2) | 292 | 194 | 244 / 145 / 266 | 0.83 / 0.78 | 2 398 | 0.078 | fail | fail |
| 1A6+2C6 | 3 (2) | 394 | 207 | 243 / 218 / 266 | 0.95 / 0.89 | 3 598 | 0.063 | pass | fail |
| 1xC6+I | 2 (2) | 239 | 186 | 223 / 80 / 277 | 0.26 / 0.23 | 1 439 | 0.100 | fail | fail |
| 1xC15+I | 2 (2) | 259 | 195 | 290 / 151 / 317 | 0.83 / 0.78 | 3 694 | 0.062 | fail | fail |
| 2xC6+I | 3 (2) | 342 | 198 | 443 / 159 / 553 | 0.88 / 0.83 | 2 878 | 0.071 | fail | fail |
| 2xC15+I | 3 (2) | 381 | 209 | 577 / 302 / 631 | 0.98 / 0.95 | 7 388 | 0.044 | pass | fail |
| 3xC6+I | 4 (2) | 444 | 210 | 666 / 238 / 829 | 0.97 / 0.94 | 4 317 | 0.058 | pass | fail |

1. **G2, full success with the pessimistic sensor, is the gate that decides.** Every option passes G3: even the SRR baseline detects 1 199 flashes, more than twice the 500 needed, so MO-002 does not drive the architecture once it is measured with a fitted model. G1 fails only for options that are weak overall.
2. **No single spacecraft passes.** With one spacecraft the pessimistic-sensor chance of 100 pairs is at most 0.79 (1xA15), and any single failure ends the mission (G4).
3. **Only 2xA15, 3xA6, 4xA6, 2xC15+I and 3xC6+I pass G1–G3 at R = 0.96 and 0.90** (1A6+2C6 passes at 0.96 only, because its single camera caps the nominal yield). Of these, only the identical combined layouts also pass G4.
4. **2xA15 meets every full and extended target as well:** both MO-002 contrasts to better than 0.05 (full level 0.10), and the 150-pair extended goal with the pessimistic sensor (median 278). At its median sample the slope is known to ±0.009.

### 5.3 Payload split (D2)

The same watcher configurations with each imaging route, at R = 0.96:

| Watchers | Combined | Dedicated imager | Camera on one watcher only |
|---|---|---|---|
| 1 × 6 heads | 1xA6: 190 kg, $118M, P(≥100) pes 0.17 | 1xC6+I: 239 kg, $186M, 0.26 | – |
| 1 × 15 heads | 1xA15: 214 kg, $127M, 0.79 | 1xC15+I: 259 kg, $195M, 0.83 | – |
| 2 × 6 heads | 2xA6: 380 kg, $136M, 0.85 | 2xC6+I: 342 kg, $198M, 0.88 | 1A6+1C6: 292 kg, $194M, 0.83 |
| 2 × 15 heads | **2xA15: 427 kg, $146M, 0.99** | 2xC15+I: 381 kg, $209M, 0.98 | – |

1. **A dedicated imager buys mass, not science, and costs money.** With two or more watchers it is lighter (one camera and one lowering instead of several): 2xC15+I is 46 kg lighter than 2xA15. But it is a second spacecraft design, about $60M more, and its yield gain is small once operations end at a fixed date, because the flashes of the last 0.25–0.5 yr cannot be imaged (1xC15+I: 0.87 with no end date, 0.83 with it, 0.78 with a 0.5-yr lag; section 5.7). It is also a single point of failure: lose the imager and no pairs are made (section 5.6).
2. **A camera on only one of several watchers fails.** One camera cannot image all the sites within SYS-003, and its carrier is a single point of failure.
3. **External imaging is the lightest route, but it is a bet on someone else's spacecraft** and fails G6. In the first-draft runs its pessimistic-sensor yield fell to near zero if only 20 % of sites could be imaged. No orbiter with ≤ 1 m pixels and a commitment to image about 900–2600 targeted sites in 2031–2034 is identified in the repository. It is therefore not carried further (`data/trade_tables.md`).

### 5.4 Selection by survival probability

| R | Gates | Lowest cost | Lowest mass | Single spacecraft passing |
|---|---|---|---|---|
| 1.00 | SRR as written | 1xA15 ($127M) | 1xA15 (214 kg) | 1xA15 |
| 1.00 | proposed G1–G3 | 2xA15 ($146M) | 2xC6+I (342 kg) | – |
| 0.96 | SRR as written | 2xA6 ($136M) | 1xC15+I (259 kg) | – |
| 0.96 | proposed G1–G3 | **2xA15 ($146M)** | 2xC15+I (381 kg) | – |
| 0.90 | SRR as written | 2xA6 ($136M) | 2xA6 (380 kg) | – |
| 0.90 | proposed G1–G3 | **2xA15 ($146M)** | 2xC15+I (381 kg) | – |
| 0.80 | SRR as written | 2xA15 ($146M) | 2xC15+I (381 kg) | – |
| 0.80 | proposed G1–G3 | **2xA15 ($146M)** | 2xC15+I (381 kg) | – |
| 0.80–0.96 | proposed, all gates G1–G6 | **2xA15 ($146M)** | **2xA15 (427 kg)** | – |

1. **Under the proposed objectives the answer does not depend on R.** 2xA15 is the cheapest passing option from R = 0.80 to 1.00. Adding G4 and G5 removes the dedicated-imager options, so 2xA15 then also has the lowest mass.
2. **Under the SRR as written, two six-head spacecraft (2xA6, $136M) would win for R = 0.85–0.96.** The difference is the full-success threshold: with the pessimistic sensor 2xA6 reaches 80 pairs with P = 0.90–0.94 but 100 pairs only with 0.82–0.85. Even under the SRR as written, no single spacecraft passes below R = 1.

### 5.5 Robustness of the selection

Proposed gates G1–G3 unless stated (`data/trade_final_tables.md`, T3 and T4).

| Case | R = 0.96: lowest cost | R = 0.96: lowest mass | R = 0.90: lowest cost | Single spacecraft passing at R = 0.96 |
|---|---|---|---|---|
| Reference | 2xA15 ($146M) | 2xC15+I (381 kg) | 2xA15 ($146M) | – |
| MO-002 at the full level (≤ 0.10) | 2xA15 | 2xC15+I | 2xA15 | – |
| Imaging lag 0.5 yr | 2xA15 | 2xC15+I | 2xA15 | – |
| Availability fixed at 60 % | 2xA15 | 2xC15+I | 2xA15 | – |
| Availability at the SRR floor of 35 % | none | none | none | – |
| + G4 (SYS-012) | 2xA15 | 2xA15 | 2xA15 | – |
| + G5 (false triggers) | 2xA15 | 2xC15+I | 2xA15 | – |
| Measured IMX636 replaces the pessimistic case | 1xA6 ($118M) | 1xA6 (190 kg) | 2xA4 ($134M) | 1xA6, 1xA15 |
| Same, availability fixed at 60 % | 1xA15 ($127M) | 1xA15 (214 kg) | 2xA4 ($134M) | 1xA15 |
| Same, availability 35 % | 2xA6 ($136M) | 2xC6+I (342 kg) | 2xA6 ($136M) | – |

Cost variants (lowest-cost option passing G1–G3; the same at R = 0.96, 0.90 and 0.80):

| Cost variant | Winner | Cost of 2xA15 / 2xA6 / 1xC15+I / 2xC15+I [$M] |
|---|---|---|
| Reference | 2xA15 | 146 / 136 / 195 / 209 |
| 95 % learning curve | 2xA15 | 148 / 138 / 195 / 210 |
| Imager reuses the watcher bus | 2xA15 | 146 / 136 / 143 / 157 |
| Lunar launch at 3× the SSO rate | 2xA15 | 152 / 141 / 198 / 214 |
| Lunar launch at 5× | 2xA15 | 158 / 147 / 202 / 219 |

1. **The selection holds against every variant that keeps the rev-5 pessimistic sensor in the gates.** Only the sensor case changes the answer.
2. **With the measured sensor, one spacecraft passes at R = 0.96**, and fifteen heads become the margin rather than a need: 1xA6 at the yield model's availability, 1xA15 once availability is fixed at 60 %. At R = 0.90 a single spacecraft fails G1 (P(≥40) 0.93), and two smaller spacecraft (2xA4) win on cost.
3. **At the SRR availability floor of 35 % nothing passes with the pessimistic sensor**, and with the measured sensor two spacecraft are needed. The floor is therefore not consistent with the full-success criterion (section 6).
4. **Reusing the watcher bus for the imager closes most of the cost gap** (1xC15+I at $143M), but the options that become cheaper than 2xA15 still fail G2. Launch price does not change any ranking: it is 1–3 % of the total at the SSO floor and under 10 % at 5×.

### 5.6 Single-point failures (SYS-012)

Deterministic single failures with no other losses. Median pairs, nominal / pessimistic sensor, and P(≥40) for the nominal sensor:

| Option | Watcher lost at start | Imaging spacecraft lost at start | Imaging spacecraft lost halfway through imaging |
|---|---|---|---|
| 1xA6 / 1xA15 | 0 (mission lost) | 0 | 104 / 37 (0.98); 136 / 70 (0.99) |
| 1xC15+I | 0 | 0 | 135 / 70 (0.99) |
| 2xA6 | 208 / 74 (1.00) | 208 / 74 (1.00) | 416 / 148 (1.00) |
| **2xA15** | **271 / 141 (1.00)** | **271 / 141 (1.00)** | **541 / 282 (1.00)** |
| 2xC6+I / 2xC15+I | 229 / 81; 299 / 155 (1.00) | **0 (imager is a single point)** | 208 / 74; 271 / 141 (1.00) |

Any single-spacecraft option fails SYS-012 at architecture level, and so does every option with a dedicated imager, because the imager carries the only crater camera. Identical combined spacecraft are the only layout in which any single loss still leaves the minimum science. With fifteen heads, a surviving 2xA15 spacecraft alone still reaches the full-success sample with the pessimistic sensor (median 141). After a watcher loss, 2xA15 still measures the MO-002 contrasts to 0.068. Launch and ground segment remain common-mode for all options.

### 5.7 Imaging schedule and availability

P(≥100) with the pessimistic sensor at R = 0.96:

| Option | Reference (lag 0.25 yr) | Lag 0.5 yr | No end date for imaging (first draft) | Availability 60 % | Availability 35 % | Staggered descents |
|---|---|---|---|---|---|---|
| 1xA15 | 0.79 | 0.79 | 0.79 | 0.67 | 0.16 | – |
| 2xA6 | 0.85 | 0.85 | 0.85 | 0.74 | 0.17 | 0.78 |
| **2xA15** | **0.99** | **0.99** | **0.99** | **0.98** | **0.80** | **0.98** |
| 1xC15+I | 0.83 | 0.78 | 0.87 | 0.74 | 0.23 | – |
| 2xC6+I | 0.88 | 0.83 | 0.90 | 0.79 | 0.25 | – |
| 2xC15+I | 0.98 | 0.97 | 0.98 | 0.97 | 0.83 | – |

1. **Combined spacecraft do not depend on the imaging lag**, because they image after watching ends. Dedicated-imager options lose 0.04–0.10 when operations have a fixed end date and the lag grows. A dated imaging schedule (illumination, slews, downlink, a final window for late flashes) is still needed for all options; these runs bracket it.
2. **Staggered descents** (one spacecraft lowering 0.5 yr early and imaging for a full year) cost about 10 % of the pairs (2xA6: 410 → 370 median). They buy an early end-to-end check of the imaging chain, not yield. This is an operations choice within 2xA15, not a different architecture.
3. **Availability.** The yield model samples 60–80 %. Fixing it at 60 % costs 2xA15 almost nothing (0.98). At the SRR floor of 35 % even 2xA15 drops to 0.80.

### 5.8 Shorter observation phase (what-if)

The SRR fixes the observation phase at 2.5 yr. If it were shortened (operations still end 0.5 yr after the phase; masses recomputed):

| Observation phase | R = 0.96 | R = 0.90 | R = 0.80 |
|---|---|---|---|
| 2.5 yr | 2xA15 ($146M) | 2xA15 ($146M) | 2xA15 ($146M) |
| 2.0 yr | 2xA15 | 2xA15 | 2xA15 |
| 1.5 yr | 2xA15 | 4xA6 ($168M) | 4xA6 ($168M) |
| 1.0 yr | none | none | none |

(Lowest-cost option passing G1–G3. P(≥100) with the pessimistic sensor at R = 0.90 for 2xA15: 0.98, 0.96, 0.89 and 0.61 at 2.5, 2.0, 1.5 and 1.0 yr.) No single spacecraft passes at any shorter phase. 2xA15 keeps its margin down to 2.0 yr; below that, more watchers are needed. The 2.5-yr phase should therefore be recorded as derived from MO-001, with about 0.5 yr of margin for 2xA15.

### 5.9 More than fifteen heads

**Where fifteen comes from.** At 3000 km the dark cap visible from the watcher is 38.8° across. Fifteen 25 mm heads (a 3 × 5 mosaic) already fill it, so more heads with the same lens add no coverage. The limit is therefore a consequence of the 25 mm lens, not of physics. More heads only help with longer f/1 lenses: each head sees less sky, but its larger aperture collects more light from a point-like flash, while the background per pixel stays the same. Two such mosaics were simulated end to end, with new detection tables, coverage, false-alarm thresholds over all heads, and yields (`heads_detect.py`, `heads.py`, `data/heads_tables.md`). Head mass is taken as 0.9 kg × (aperture / 25 mm)² above 25 mm, the rough rule of the orbit-trade explorer; power is not re-budgeted.

| Option | Lens, heads | Payload / wet [kg] | Cost [$M] | Median pairs nom / pes / meas | P(≥100) pes, R 0.96 / 0.90 | P(≥100) pes, 60 % availability | False triggers/h (worst sensor case) |
|---|---|---|---|---|---|---|---|
| 1xA15 | 25 mm, 15 | 16 / 214 | 127 | 268 / 139 / 283 | 0.79 / 0.75 | 0.67 | 0.39 |
| 1xA28 | 35 mm, 28 (4 × 7) | 52 / 294 | 147 | 281 / 197 / 297 | **0.91** / 0.86 | 0.87 | 0.69 |
| 1xA60 | 50 mm, 60 (6 × 10) | 219 / 644 | 200 | 294 / 231 / 296 | 0.93 / 0.89 | 0.90 | 0.24 |
| 2xA15 | 25 mm, 15 | 16 / 427 | 146 | 539 / 278 / 569 | 0.99 / 0.98 | 0.98 | 0.78 |
| 2xA28 | 35 mm, 28 | 52 / 589 | 172 | 566 / 395 / 597 | 1.00 / 0.99 | 0.99 | **1.38** |

1. **Returns fall quickly.** Coverage is unchanged (Φ 0.066), and the nominal and measured yields rise by only 5–10 %, because pairs are then limited by crater confirmation, imaging access and the archive, not by the cameras. The pessimistic case gains most (139 → 197 → 231 median pairs), because faint-flash sensitivity is exactly what it lacks. Above 28 heads, the imaging capacity (SYS-003) also starts to bind (capacity factor 0.97).
2. **One spacecraft with 28 × 35 mm heads (1xA28) is the only single-spacecraft option that passes G1–G3 at R = 0.96.** It costs about the same as 2xA15 ($147M against $146M) and is 133 kg lighter in total. But it fails at R = 0.90 (0.86), with availability fixed at 60 % (0.87), and SYS-012 (any failure ends the mission). At 294 kg it also leaves the 151–250 kg rideshare class, and its payload mass and power rest on a rough scaling.
3. **Sixty 50 mm heads are not credible** for this class of spacecraft (219 kg of cameras, 644 kg launch mass), and add little over 35 mm.
4. **Two spacecraft with 35 mm heads overshoot** and break the mission-wide false-trigger budget in the pessimistic case (1.38 per hour).

**Conclusion.** The fifteen-head limit is not a physical limit, but raising it does not change the recommendation. 2xA15 remains the cheapest option that passes every gate. 1xA28 becomes the strongest single-spacecraft alternative if SYS-012 is dropped and R ≥ 0.96 holds; it would need a proper head design (35 mm f/1 lens mass, power, thermal) before it could be compared on equal terms.

## 6. Recommendation

1. **Adopt 2xA15 as the baseline:** two identical combined spacecraft, each with fifteen 25 mm heads and a crater camera, in one polar plane at 3000 km, 180° apart. $146M, 427 kg in total (214 kg each, within the 151–250 kg rideshare class assessed in `10_LaunchAndDeployment`), one spacecraft design. It passes every gate at every R from 0.80 to 0.96, meets SYS-012 at architecture level, and keeps the mission-wide false-trigger rate at 0.52 per hour.
2. **Keep 1xA15 as the single-spacecraft fallback** ($127M, 214 kg); 1xA28 (28 × 35 mm heads, $147M, 294 kg) is the stronger single-spacecraft option if SYS-012 is dropped (section 5.9). It becomes sufficient if (a) the flight-sensor characterisation confirms the measured IMX636 performance, (b) R ≥ 0.96 is substantiated, and (c) SYS-012 is met by redundancy inside the spacecraft. The difference between the two is $19M. Because both use the same spacecraft design, the decision can wait until the sensor is characterised.
3. **Do not pursue** smaller multi-spacecraft constellations (dominated on mass and cost), the camera on only one of several watchers (fails capacity and SYS-012), a dedicated imager (a second design and a single point of failure, with little science gain once operations have an end date), or external imaging (no committed asset).
4. **Proposed SRR changes** [TBR]:
   * MO-001/MSC-001/MR-001 as in section 2.1 (≥ 40 pairs minimum, ≥ 100 full, 150 extended).
   * MO-002/MSC-002/MR-003 as in section 2.2 (rate contrasts ≤ 0.17 / ≤ 0.10; ≥ 500 detected flashes), replacing the 306 h per 10° band.
   * **SYS-002:** raise the availability floor from 35 % to 60 % [TBR], backed by an operations budget. At 35 % no option reaches full success with the pessimistic sensor.
   * **SYS-012:** keep. The recommended architecture meets it; removing it would not change the cost winner, only remove protection against a single failure.
   * **MR-005:** state explicitly that the false-trigger budget applies to all heads of all spacecraft.
   * **SYS-001/MSC-002 duration:** record 2.5 yr of observation as derived from MO-001.

## 7. Limits and open items

* **R [TBR]** is a parameter, not a sourced value. A reliability block diagram or a sourced estimate for small lunar spacecraft should replace it. Launch failure is common-mode for spacecraft on one launch and is not modelled.
* **Sensor case.** The answer between one and two spacecraft depends on whether the rev-5 pessimistic case stays credible. The flight-sensor low-light characterisation (dark current, corner frequency, background activity) is the most valuable next measurement.
* **MO-002 model.** Detection efficiency is treated as known and uniform. In reality it depends on earthshine and range, which vary over the surface, and the fit must model it, which will widen the uncertainties somewhat. Counts are detected flashes of all energies; a rate above a common energy threshold (SRR §1.3) uses fewer flashes. The physically expected size of the contrasts has not been reviewed.
* **MO-001 derivation** assumes σ_rule = 0.3, the lowest S7 value. A larger rule uncertainty would lower the pair thresholds.
* **Cost** uses a general CER set; absolute values are indicative. Operations and the ground segment are not costed; they grow with the number of spacecraft.
* **Imaging schedule.** The 0.25/0.5-yr lags bracket a schedule that has not been built. S4 shows only that a usable pass exists in each six-month window.
* **False triggers** are summed from the sensor-trade values; thresholds were not recomputed for the larger number of heads. With the rev-5 nominal sensor, three or more six-head watchers would exceed the budget.
* **Dedicated imager orbit.** The 300 km keeping cost and direct capture are assumptions; low-orbit stability over 3 yr was not simulated.
* **Same-plane deployment.** The phasing Δv to place two watchers 180° apart, and whether both fit one launch, are not computed.
* **Stereo.** Two watchers 180° apart seldom see the same flash, so no localisation or calibration benefit from simultaneous views is claimed.
* **Heads above 25 mm** use a rough mass scaling and no power budget (section 5.9).
* **Coverage model** is a re-implementation of S1 (Φ within 1 %); band hours are scaled to S1.

## Appendix A. Review of the SRR objectives

Each objective and its success criterion (SRR §2.2 [2]) was checked against three questions: does it trace to a stakeholder need, is its number derived from that need, and is it consistent with the other objectives and the design?

| ID | Objective (short) | Traces to | Is the number justified? | Verdict |
|---|---|---|---|---|
| MO-001 | Flash-energy/crater-diameter relation: ≥ 30 pairs (minimum), ≥ 80 (full), with slope, size and scatter precisions | STK-001A/B | **Circular.** The precisions are the S14 results at 30 and 80 pairs [3, §9.3], not a science need. The fitted uncertainty is also too optimistic at 30 pairs (50 % coverage against 68 %). | Re-derive from the η science (section 2.1). |
| MO-002 | Every 10° latitude band ≥ 306 h/yr over 2.5 yr | STK-002A, STK-003A; SRR §1.3 | **Circular.** 306 h/yr is the worst band of the chosen design (S1). Whole-surface coverage is the claimed added value over LUMIO and ground networks [2, §1.5], so the objective is justified, but its number should come from the rate statistics it serves. The 10° width has no basis. | Replace with a fitted rate model (section 2.2). Pairs cannot be made above ±66° (MR-009), so polar coverage serves MO-002, not MO-001. |
| MO-003 | ≥ 90 % detection at ≥ 2×10⁴ J (≤ 0.1 s), ≥ 4×10⁴ J (≤ 0.3 s), ≥ 10⁵ J (≤ 1 s); < 1 false trigger/h over all heads | STK-001B, STK-002A, STK-003A/B | **Justified.** 2×10⁴ J matches the energy expected to form a confirmable crater (3.15 m at about 30 kJ with α = 0.30) [3]. The sensor model reaches 62 % (nominal) and 20 % (pessimistic) of confirmable-crater flashes, so verification by test is the critical open item [5]. | Keep. State that the false-trigger budget is mission-wide. |
| MO-004 | 95 % error ≤ 0.6 km at nadir and ≤ 1.3 km at 65°; time tag ≤ 10 ms | STK-001A, STK-002A, STK-003A | **Localisation justified, time tag not.** The error region sets the chance of an unrelated crater inside it (S14: 0.7 % false pairs). The 10 ms has no derivation; pairing needs only the before/after image dates. | Keep localisation. Justify 10 ms from a named use (for example joint analysis with ground or seismic data) or relax it. |
| MO-005 | Flash energy random error ≤ 25 % (1σ) | STK-001A/B | **Weakly justified.** The intrinsic crater scatter (0.252 in ln D) dominates; the S14 adverse case with 33 % energy scatter gives σ(slope) 0.032 at 75 pairs against 0.029 at 80 nominal [3, §9.3]. | Derive the number from its effect on MO-001 (about 33 % would cost about 10 % in slope precision). Add the missing calibration objective (MR-008 has no parent MO). |
| MO-006 | Image the site in daylight at ≤ 1 m pixel; confirm fresh craters ≥ 3.15 m | STK-001A, STK-002A | **Justified.** 3.15 m = 3.5 pixels × 0.9 m, the confirmation curve tested on real LRO image pairs (S18) [3]. | Keep. State that imaging is limited to ±66° (MR-009). |
| MO-007 | Pair only if exactly one new confirmable crater lies in the 95 % region; false pairs ≤ 1 % | STK-001A/B | **Justified.** S14 gives 0.7 % contamination and shows that ignoring it biases the slope by about a third of its spread [3, §9.3]. | Keep. |

Gaps in the objective set: in-flight energy calibration (MR-008) has no parent objective, although it is the key technical challenge; technology demonstration of the event camera (STK-003B) has no objective; and the observation duration should be recorded as derived from MO-001 (section 5.8).

## Appendix B. External review

An external review (GPT-6.2 "sol", forwarded by the team on 2 Dec 2026) checked the first draft against the SRR, the simulations and the cost sources, without the scripts. All its findings are addressed in this version:

| Review finding | Where addressed | Outcome |
|---|---|---|
| The coverage gate used geometric hours, not observing time; test the yield at the 35 % SRR floor | 2.2, 5.5, 5.7, 6 | Hours gate replaced by a flash-count/rate criterion that includes availability. At 35 % no option reaches full success; SYS-002 raise proposed. |
| The dedicated imager won on a schedule assumption; test the 2.5 vs 3.0-yr watch and a final imaging window; test staggered descents | 4.2, 5.3, 5.7 | One timeline for all options with a fixed end of operations; imager options lose their margin. Staggering costs about 10 % of pairs. |
| Survival probability does not answer SYS-012 | 4.2, 5.6 | Deterministic single-failure gate G4 added; only identical combined spacecraft pass. |
| Six vs fifteen heads: rerun with the measured IMX636, apply the mission-wide false-trigger limit, score slope precision | 4.2, 4.3, 5.2, 5.5 | Measured case run for all options; it is what decides between one and two spacecraft. All options meet the false-trigger budget with the measured sensor. Slope precision reported. |
| Cost gap is provisional: common bus, incremental imager, lunar launch | 4.5, 5.5 | All variants run; 2xA15 wins in every one. |
| Corrections to the shorter-duration conclusions | 5.8 | Shorter phases re-run with the consistent timeline and the proposed gates, and labelled as what-if cases. |

## Appendix C. Changes from the earlier drafts

* **1 Dec 2026, first draft:** SRR gates, mass as the selection rule, reference R = 0.90. It selected 2xC6+I (mass), and at R = 0.96 one 15-head watcher with a dedicated imager (1xC15+I). Both relied on the imager imaging without an end date, which gave camera-less watchers an extra 0.5 yr; with a fixed end of operations they no longer pass.
* **2 Dec 2026:** cost added as a criterion; it moved the camera back onto each watcher. The objective review (Appendix A) led to science-derived MO-001 thresholds. A first MO-002 proposal (≥ 35 flashes in every 10° band) was replaced the same day by the fitted rate model, because the band width has no science basis. The external review (Appendix B) led to the single timeline, the SYS-012 and false-trigger gates, the measured-sensor case and the availability tests. This version consolidates all of it; the intermediate scripts and tables remain in `data/` for traceability.

## References

[1] Spacecraft Systems Chair, TUM, "Lunar impact flash monitoring with an event camera," concept proposal, Space Mission Design AY 2026–2027, pp. 16–17 (`00_OrganizationalMatters/LETO_ProjectDescription`).
[2] LETO team, "LETO: Lunar Event-camera Transient Observatory — System Requirements Report," 20 Nov. 2026 (`00_OrganizationalMatters/LETO_SystemRequirementsReport/LETO__SRR.pdf`).
[3] LETO team, "Simulations behind the impact-energy conversion proposal," rev. 5, 11 Nov. 2026 (`02_SubSystems/01_Payload/simulation_explorer/simulation.md`), sections S1, S4, S5, S7, S14, S15, S18.
[4] Spacecraft Systems Chair, TUM, "Space Mission Design — Report Guide WS26/27," p. 4, "Trade-off Analysis" (`00_OrganizationalMatters/LETO_ReportGuidelines`).
[5] LETO team, "Lunar impact D01–D04 research," 28 Oct. 2026, §4 (`02_SubSystems/09_MissionAnalysis/supporting_studies/outputs/d01_d04_research_2026-10-28`).
[6] R. M. Suggs, D. E. Moser, W. J. Cooke, and R. J. Suggs, "The flux of kilogram-sized meteoroids from lunar impact monitoring," Icarus, vol. 238, pp. 23–36, 2014, doi: 10.1016/j.icarus.2014.04.032 (`01_ExternalResources/AB_SupervisorSelectedResources`).
[7] LETO team, "Event-sensor trade: IMX636 versus IMX646, cooling and camera heads," 3 Nov. 2026 (`02_SubSystems/01_Payload/sensor_trade/sensor_trade.md`).
[C1] Univ. of Maryland Space Systems Lab, "Cost estimation," ENAE 483/788D Lecture 07, 17 Sep. 2024, slides 13, 16, 18–20 (Arney & Wilhite CERs, 2023 $; learning curve). https://spacecraft.ssl.umd.edu/academics/483F24/483F24L07.costing/483F24L07.costing.pdf
[C2] New Space Economy, "SpaceX rideshare pricing as of February 2026," 27 Feb. 2026 (secondary source; $350k up to 50 kg and $7,000/kg to SSO; no TLI price). https://newspaceeconomy.ca/2026/02/27/spacex-rideshare-pricing-as-of-february-2026-what-it-costs-whats-included-and-how-buyers-budget-a-mission/
