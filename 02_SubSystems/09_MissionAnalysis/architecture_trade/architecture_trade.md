# Mission architecture trade: number of spacecraft and payload split

Draft for team review, 1 December 2026. Analysis code and data are in this folder (see `README.md`). Updated the same day with the team's survival assumption R = 0.96 (section 4.4 and section 5).

**Current answer (2 Dec 2026, after the external review, section 11).** It supersedes the short answers below, which are kept for traceability.

* With the proposed science-aligned objectives (MO-001: 40/100 pairs; MO-002: a smooth rate model fitted to all flashes, section 10), **the cheapest option that passes every gate at every R from 0.80 to 0.96 is two identical combined spacecraft with fifteen 25 mm heads (2xA15, $146M, 427 kg)**. It is also the only option that passes when single-point failures (SYS-012) and the mission-wide false-trigger limit are added as gates.
* **One spacecraft is enough only under two conditions together:** R ≥ 0.96, and the rev-5 pessimistic sensor case is retired in favour of the measured IMX636 case. Then the SRR baseline 1xA6 ($118M, 190 kg) passes MO-001 and MO-002 minimum. It still cannot meet SYS-012 at architecture level, because any single failure ends the mission; SYS-012 would have to be met by redundancy inside the spacecraft.
* **No option meets the revised MO-001 full criterion if availability is only the SRR floor of 35 %.** The yield model assumes 60–80 %. An availability budget is needed before the 35 % floor can stay.
* **The dedicated-imager advantage was partly a modelling artefact.** With all operations ending 3.0 yr into the observation phase, the imager cannot image the last 0.25–0.5 yr of flashes, and 1xC15+I drops from 0.87 to 0.83 (pessimistic, P(≥100), R = 0.96). The imager is also a single point of failure for MO-001.

**Short answer at R = 0.96 (1 Dec, superseded):** one watcher spacecraft is sufficient, if it carries fifteen 25 mm heads. By the selection rule, the crater camera flies on a separate imager (2 spacecraft, 259 kg). A truly single combined spacecraft (214 kg) is within 0.012 of passing every gate and is the alternative.

**Update 2 Dec 2026, cost, shorter missions and objectives (sections 7–9):**

* **Cost:** ranking by cost puts the camera back on the watcher. A separate imager is a second design and adds about $60M. The cheapest option passing every gate is two identical combined spacecraft: 2xA6 at $136M for R = 0.85–0.96, and 2xA15 at $146M for R = 0.80. The single combined 15-head spacecraft (1xA15, $127M) is the cheapest overall, but it misses the gate by 0.012.
* **Shorter missions:** below a 2.5-yr observation phase, no single-watcher option passes at any R from 0.80 to 0.95. The answer becomes two 15-head watchers (2xA15 by cost, 2xC15+I by mass).
* **Objectives:** MO-001 and MO-002 thresholds are taken from the design's own simulation results rather than from a science need. The MO-004 10 ms time tag has no stated basis. The rest are justified (section 9).

**Update 2 Dec 2026, science-aligned MO-001 and MO-002 (section 10):** MO-001 is re-anchored on the luminous efficiency: ≥ 40 pairs minimum, ≥ 100 full, 150 as an extended goal. MO-002 becomes flash counts per 10° band: ≥ 35 minimum, ≥ 100 full (later the same day replaced by a fitted rate model, section 10.2). With these objectives, no single spacecraft is enough, even at R = 0.96. The cheapest option meeting them at every R from 0.80 to 0.96 is **two identical combined spacecraft with fifteen 25 mm heads (2xA15, $146M, 427 kg)**.

## 1. Question and scope

The concept proposal asks the team to decide "whether a single large-aperture spacecraft or a constellation of smaller spacecraft better serves the science" [1, p. 16–17]. The SRR baseline is a single micro- to mini-class satellite that both watches for flashes and, after an orbit lowering, images the craters [2, §3]. No documented trade supports either choice. This study runs that trade from an open starting point. Two decisions are evaluated together because they interact:

* **D1 Coverage architecture:** how many watcher spacecraft, with how many and which camera heads.
* **D2 Payload split:** whether the crater camera flies on the watcher (combined), on a dedicated imaging spacecraft, or is replaced by an external imaging asset.

Fixed for all options: the IMX636 event-camera head (16 mm or 25 mm lens, f/1), a 3000 km circular polar watch orbit, a 300 km crater-imaging orbit, the TriScape200-class crater camera, and the S14 science model. The 3000 km altitude is kept because MR-006 (1.3 km [TBR] at 65° emission) is met at 3000 km and missed at 5000 km (2.0 km) [3, §2]. A higher orbit does not trade freely against more spacecraft.

## 2. Options

The options form a morphological matrix of D1 × D2. Notation: `nxA6` means n identical combined spacecraft with 6 heads and a crater camera (S15 "Option A"). `C` is a watcher without a camera (S15 "Option C"). `+I` is one dedicated imager. `+ext` means craters are imaged by an orbiter outside the project.

| Group | Options | What changes |
|---|---|---|
| Combined, 16 mm | 1xA6 (SRR baseline), 2xA6, 3xA6, 4xA6 | number of identical spacecraft |
| One camera carrier | 1A6+1C6, 1A6+2C6 | extra watchers without camera; one spacecraft lowers and images all sites |
| Smaller watchers | 2xA4, 3xA4, 3xA2, 4xA2 | the heads are split over more, smaller spacecraft |
| Larger optics | 1xA15, 2xA15 | fifteen 25 mm heads per spacecraft (S5/S14 configuration) |
| Dedicated imager | 1xC6+I, 2xC6+I, 3xC6+I, 1xC15+I, 2xC15+I | watchers without camera watch for 3.0 yr; one imager flies to 300 km at arrival and images concurrently |
| External imaging | 1xC6+ext, 2xC6+ext, 3xC6+ext | no own crater camera; 20/50/80 % of sites imaged externally (S14 Option C) |

Multi-watcher options place all watchers in **one** polar plane, phased equally (180° for two, 120° for three, 90° for four). Section 4.1 shows why.

## 3. Method

All numbers come from calculations in this folder. No weighted scoring is used.

**Coverage (`coverage_n.py`).** This is a re-implementation of the S1 model [3, §2], because the original `coverage.py` is not in the repository. It uses the same orbit, Sun, grid, mosaic and four visibility conditions, extended to several spacecraft. A surface point counts once per time step if any spacecraft watches it, so overlap is not double counted. Validation against `coverage.json`:

| Case | S1 | This model |
|---|---|---|
| 1 watcher, 6 × 16 mm, 3000 km: Φ | 0.0639 | 0.0641 (+0.3 %) |
| 1 watcher, 15 × 25 mm, 3000 km: Φ | 0.0663 | 0.0668 (+0.8 %) |
| 625 km, 16 × 25 mm: Φ / median h/yr | 0.0031 / 21.4 | 0.0032 / 22.9 |
| 1 watcher, 6 × 16 mm: worst-band h/yr | 306 | 351 |

The watched share agrees within 1 %. The worst-band exposure comes out 15 % higher than S1. This is probably caused by a modelling detail of S1 that is not documented, such as the Sun's starting phase. To keep the trade consistent with the SRR, every Φ is scaled to the S1 value (×0.0639/0.0641), and every band exposure is scaled by 306/351. Options are therefore compared as ratios within one model.

**Yield (`yields.py`).** The S14 joint model [3, §S14] is imported unchanged: the same population, detection tables, crater-confirmation curve, association rule and Monte Carlo factor ranges. Pairs scale linearly with watched share × watching time, so only Φ, the timeline and the imaging route change. Without failures, the model reproduces S14 for one watcher: 208 vs 210 pairs (nominal sensor), 75 vs 75 (pessimistic), 271 vs 272 (15 × 25 mm). Two additions:

* **Spacecraft losses (SYS-012).** Each spacecraft fails at an exponential random time. R is the probability of surviving the 3.5-yr mission [TBR]. R is a parameter (1.00 / 0.95 / 0.90 / 0.80), not a sourced value. The reference case is R = 0.90. A watcher that fails stops adding exposure. With a combined camera, pairs need a camera carrier alive through the 2.5–3.0 yr imaging phase. With a dedicated imager, a flash is paired only if the imager is still alive 0.25 yr after it [assumption].
* **Imaging capacity (SYS-003).** Each crater camera images up to 880 [TBR] sites per 6 months. If an option has more sites than its cameras can image, its yield is reduced in proportion.

**Mass (`yields.py`).** This uses the S15 bottom-up allocation [3, §S15]: 20 % margin on payload, 10 % on bus, Isp 300 s, rocket equation, and the same Δv structure (capture + 30 m/s/yr keeping + 40 m/s corrections and disposal, +10 %). It reproduces S15: Option A is 118 kg dry and 190 kg wet, Option C is 77 / 102 kg. New lines [assumptions]:

* watcher bus −0.5 kg per head removed and +0.5 kg per head added;
* 25 mm heads at 0.9 kg, as in the SRR SWaP range [2, §3];
* dedicated imager with 12.1 kg camera, the Option A bus minus watcher items with propulsion 12 kg dry: 97 kg dry. Its Δv is capture directly into 300 km (784 m/s from v∞ = 0.8 km/s) plus 30 m/s/yr for 3.25 yr: 1014 m/s, 137 kg wet.

Watchers without a camera need no lowering. They watch 3.0 yr instead of 2.5 yr within the same 3.5-yr life (SYS-001). A sensitivity case removes this advantage.

**Gates (from the SRR) and selection rule.** The report guide requires criteria with units, derived from requirements [4, p. 4]. The criteria are:

| Gate | Requirement | Criterion |
|---|---|---|
| G1 | MR-003 | worst latitude band ≥ 306 h/yr |
| G2 | MR-001 + SYS-012 | P(≥ 30 pairs) ≥ 0.95 [TBR] at R = 0.90, nominal **and** pessimistic sensor |
| G3 | MSC-001 full success | P(≥ 80 pairs) ≥ 0.90 [TBR] at R = 0.90, nominal **and** pessimistic sensor |
| G4 | programme control | no dependence on an imaging asset outside the project |

**Selection:** among options that pass every gate, take the lowest total launch (wet) mass. Mass is the cost proxy available in the repository. No cited cost model exists yet, so the number of spacecraft and distinct designs is reported next to it. The pessimistic sensor is part of G2 and G3 because the faint-flash performance of the selected sensor "remains unproven" [5, §4]. It is the largest open risk to the pair count.

## 4. Results

### 4.1 Coverage (D1)

| Case | Spacecraft × heads | Φ (raw) | Φ / Φ(1 × 6) | Worst band [h/yr, scaled] |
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

Findings:

1. **Watchers phased within one plane add coverage exactly.** Their footprints (38.8° across) never overlap. Polar planes at different nodes all cross the poles. Unless their phases are staggered, they watch the same polar regions at the same time and lose 17–44 % of the gain. A single plane can also be reached from a single launch, with only a phasing manoeuvre. Every multi-watcher option therefore uses one plane.
2. **Splitting the same heads over more, smaller spacecraft does not pay.** Three watchers with 2 heads each watch the same share as one watcher with 6 heads (0.96×). Their worst band (264 h/yr) fails MR-003, and they weigh 538 kg instead of 190 kg. In S15, the bus (propulsion, ADCS, power, telecom, structure) is 79 % of the combined spacecraft's dry mass, and every extra spacecraft needs another bus and another 629 m/s capture. The concept proposal's "constellation of smaller spacecraft" alternative therefore loses on mass at this altitude.
3. **Larger optics are the cheapest way to add sensitivity.** Fifteen 25 mm heads cost +24 kg over six 16 mm heads, watch the same share, and raise the pessimistic-sensor yield from 72 to 135 median pairs.

### 4.2 Payload split (D2)

The same watcher configurations compared across the three imaging routes (R = 0.90):

| Watchers | Combined | Dedicated imager | External, 50 % access | External, 20 % / 80 % (P80 pes) |
|---|---|---|---|---|
| 1 × 6 heads | 1xA6: 190 kg, P30 0.92/0.91, P80 0.90/0.39 | 1xC6+I: 239 kg, 0.97/0.92, 0.93/0.55 | 1xC6+ext: 103 kg, 0.98/0.92, 0.91/0.19 | 0.00 / 0.68 |
| 1 × 15 heads | 1xA15: 214 kg, 0.92/0.93, 0.91/0.85 | 1xC15+I: 259 kg, 0.98/0.96, 0.94/0.87 | – | – |
| 2 × 6 heads | 2xA6: 380 kg, 0.99/0.99, 0.99/0.92 | 2xC6+I: 342 kg, 0.99/0.97, 0.97/0.91 | 2xC6+ext: 205 kg, 1.00/1.00, 0.99/0.84 | 0.05 / 0.97 |
| 2 × 15 heads | 2xA15: 427 kg, 1.00/0.99, 0.99/0.99 | 2xC15+I: 381 kg, 0.99/0.98, 0.98/0.96 | – | – |
| 2 × 6, one camera | 1A6+1C6: 292 kg, 0.93/0.91, 0.91/0.57 | | | |

Values are P(≥30) and P(≥80), each given as nominal/pessimistic sensor.

Findings:

1. **With one watcher, combining is lighter.** A second bus costs more (+49 kg) than the camera and the 512 m/s lowering. The dedicated imager still raises P(≥30) from 0.92 to 0.97: losing one spacecraft no longer ends the mission, and the watcher gains 0.5 yr of watching.
2. **With two or more watchers, one dedicated imager is lighter than a camera on every watcher.** 2xC6+I weighs 342 kg against 380 kg for 2xA6, and 2xC15+I weighs 381 kg against 427 kg for 2xA15. Only one spacecraft then has to carry the camera and descend.
3. **Putting the camera on only one of several watchers fails.** One camera cannot image the 1465–2200 sites (SYS-003 allows 880 per 6 months), and the camera carrier remains a single point of failure. 1A6+1C6 and 1A6+2C6 fail G2.
4. **External imaging is the lightest option, but it is a bet on someone else's spacecraft.** It fails G4. Its yield also falls to near zero in the pessimistic case if only 20 % of sites can be imaged. No imaging orbiter with ≤ 1 m pixels and a commitment to image about 900–2600 targeted sites in 2031–2034 is identified in the repository. LRO has flown since 2009 [2, §1.4]. This route becomes viable only if such an agreement exists.

### 4.3 Gates and selection

Full table: `data/trade_tables.md`. Figure: `figures/pareto.png` (P(≥80) against total wet mass).

![Pareto](figures/pareto.png)

Options passing all gates at the reference case, by mass:

| Option | Spacecraft (designs) | Wet / dry total [kg] | Median pairs nom / pes | P(≥30) nom / pes | P(≥80) nom / pes |
|---|---|---|---|---|---|
| **2xC6+I** | 3 (2) | 342 / 251 | 457 / 165 | 0.986 / 0.974 | 0.975 / 0.909 |
| 2xA6 | 2 (1) | 380 / 236 | 400 / 144 | 0.995 / 0.994 | 0.993 / 0.921 |
| **2xC15+I** | 3 (2) | 381 / 281 | 592 / 310 | 0.987 / 0.981 | 0.978 / 0.964 |
| 2xA15 | 2 (1) | 427 / 266 | 520 / 271 | 0.996 / 0.994 | 0.995 / 0.988 |
| 3xC6+I | 4 (2) | 444 / 329 | 686 / 248 | 0.990 / 0.981 | 0.982 / 0.957 |
| 3xA4, 3xA6, 4xA6 | 3–4 (1) | 554–760 | | | |

**Every single-spacecraft option fails G2**, including the SRR baseline (1xA6, P(≥30) = 0.92). With one spacecraft, P(≥30) cannot exceed the probability that the spacecraft survives to the end of imaging. 1xA6 also fails G3 in the pessimistic sensor case (P(≥80) = 0.39).

**Sensitivity** (winner = lowest-mass option passing all gates):

| Case | Winner | Runner-up | Third |
|---|---|---|---|
| Reference: R = 0.90, P30 ≥ 0.95, P80 ≥ 0.90 | 2xC6+I (342 kg) | 2xA6 (380 kg) | 2xC15+I (381 kg) |
| R = 1.00 (no losses) | 1xA15 (214 kg) | 1xC15+I (259 kg) | 2xC6+I (342 kg) |
| R = 0.95 | 1xC15+I (259 kg) | 2xC6+I (342 kg) | 2xA6 (380 kg) |
| R = 0.80 | 2xC15+I (381 kg) | 2xA15 (427 kg) | 3xC6+I (444 kg) |
| Watchers without camera watch only 2.5 yr | 2xA6 (380 kg) | 2xC15+I (381 kg) | 2xA15 (427 kg) |
| P80 gate 0.80 | 1xC15+I (259 kg) | 2xC6+I (342 kg) | 2xA6 (380 kg) |
| P80 gate 0.95 | 2xC15+I (381 kg) | 2xA15 (427 kg) | 3xC6+I (444 kg) |
| P30 gate 0.90 | 2xC6+I (342 kg) | 2xA6 (380 kg) | 2xC15+I (381 kg) |
| External imaging allowed (50 % access) | 3xC6+ext (308 kg) | 2xC6+I (342 kg) | 2xA6 (380 kg) |

The winner changes with the survival probability R and with the gate thresholds. Two options pass **all gates in all eight non-external cases**: 2xC15+I (381 kg) and 2xA15 (427 kg). 3xC6+I, 3xA6 and 4xA6 also do, but they are heavier.

### 4.4 Case R = 0.96 (team assumption, 1 Dec 2026)

The team asked for the trade to be rerun with a 3.5-yr survival probability of R = 0.96 per spacecraft. These runs use a separate random stream, so all R = 0.90 results above are unchanged. Full table: `data/trade_tables.md`, section "Option data at R = 0.96".

Single-watcher options at R = 0.96:

| Option | Spacecraft | Wet [kg] | Median pairs nom / pes | P(≥30) nom / pes | P(≥80) nom / pes | Gates |
|---|---|---|---|---|---|---|
| 1xA6, SRR baseline: one combined spacecraft, 6 × 16 mm | 1 | 190 | 204 / 73 | 0.969 / 0.953 | 0.948 / **0.407** | fails G3 |
| 1xA15: one combined spacecraft, 15 × 25 mm | 1 | 214 | 266 / 138 | 0.969 / 0.966 | 0.960 / **0.888** | fails G3 by 0.012 |
| 1xC6+I: one watcher, 6 × 16 mm, plus imager | 2 | 239 | 243 / 87 | 0.989 / 0.966 | 0.967 / **0.602** | fails G3 |
| **1xC15+I: one watcher, 15 × 25 mm, plus imager** | 2 | 259 | 315 / 164 | 0.990 / 0.983 | 0.976 / 0.926 | **passes all** |
| same, watcher watches only 2.5 yr | 2 | 259 | 263 / 137 | 0.988 / 0.983 | 0.967 / 0.890 | fails G3 |
| 2xC6+I (R = 0.90 winner) | 3 | 342 | 482 / 173 | 0.995 / 0.990 | 0.991 / 0.952 | passes all |

| Case at R = 0.96 | Winner | Runner-up | Third |
|---|---|---|---|
| Gates as in the reference case | 1xC15+I (259 kg) | 2xC6+I (342 kg) | 2xA6 (380 kg) |
| Watchers without camera watch only 2.5 yr | 2xC6+I (342 kg) | 2xA6 (380 kg) | 2xC15+I (381 kg) |
| P80 gate relaxed to 0.80 | 1xA15 (214 kg) | 1xC15+I (259 kg) | 2xC6+I (342 kg) |

Findings at R = 0.96:

1. **One watcher is enough.** Every single-watcher option now meets the minimum-success gate G2 (P(≥30) ≥ 0.95 for both sensor cases), including the truly single combined spacecraft. A second watcher is no longer needed for MR-001 or SYS-012.
2. **The binding gate is full success with the pessimistic sensor (G3).** That gate needs the 15 × 25 mm heads. With 6 × 16 mm heads, a single watcher reaches 80 pairs with only 0.41–0.60 probability in the pessimistic sensor case.
3. **The rule selects one watcher plus a separate imager (1xC15+I, 259 kg, 2 spacecraft).** The truly single combined spacecraft 1xA15 (214 kg, 1 spacecraft) has nearly the same science (P(≥80) pessimistic 0.888 vs 0.926) and misses G3 by 0.012. The whole difference comes from the extra 0.5 yr of watching a camera-less watcher gets. If that advantage is removed, the two are equal (0.890 vs 0.888) and 1xA15 is 45 kg lighter with one spacecraft fewer. The choice between them therefore rests on whether the 3.0-yr watch is real, and on whether a second spacecraft design is worth its cost.

## 5. Recommendation

The answer depends on the survival probability R. The team assumption is now R = 0.96 [TBR].

**At R = 0.96 (current team assumption):**

* **One watcher with fifteen 25 mm heads.** The second watcher is not needed.
* **Crater camera:** by the selection rule, fly it on a separate imager (1xC15+I, 259 kg, 2 spacecraft). The truly single combined spacecraft (1xA15, 214 kg) is the close alternative. It meets MR-001 and MR-003 and misses the pessimistic-sensor full-success gate by 0.012. If the team accepts P(≥80) ≥ 0.88 in the pessimistic case, or if the camera-less watcher cannot really watch 3.0 yr, 1xA15 wins: one spacecraft, one design, 45 kg lighter.
* **The SRR baseline as it stands (1xA6, six 16 mm heads) is not sufficient even at R = 0.96.** Its pessimistic-sensor chance of 80 pairs is 0.41. The heads should change to fifteen 25 mm, at +24 kg.
* R = 0.96 has to be substantiated, for example by redundancy inside the spacecraft as SYS-012 requires, or by a reliability block diagram. Below about R = 0.95, the recommendation reverts to the R = 0.90 one below.

**At R = 0.90 (original reference case):**

1. **Replace the single-spacecraft baseline with two watchers in one polar plane, 180° apart.** No single-spacecraft option meets MR-001 with a 0.95 confidence once a spacecraft loss is possible. Doubling watchers doubles coverage exactly, which keeps the full-success sample (80 pairs) above 0.90 confidence even with the pessimistic sensor. Splitting the heads over more, smaller spacecraft is dominated and is not recommended.
2. **Use fifteen 25 mm heads per watcher.** This is the lever that makes the design robust to the unproven faint-flash performance: +15 kg per watcher.
3. **Fly the crater camera on one dedicated imager (2xC15+I, 381 kg, 3 spacecraft) as the robust choice.** It is the lightest option that passes every gate in every sensitivity case. It is 46 kg lighter than two identical combined spacecraft. It removes the 512 m/s end-of-life lowering, and it images sites while watching continues.
4. **Keep 2xA15 (427 kg, two identical spacecraft) as the alternative if one design is cheaper than two.** The 46 kg mass penalty (12 %) has to be weighed against developing and qualifying a second spacecraft design. Section 7 adds that cost criterion: on cost, 2xA15 (or 2xA6) wins.

Effect on the SRR baseline at R = 0.90: 3 spacecraft instead of 1. Total launch mass is about 381 kg instead of about 230 kg, with 122 kg per watcher and 137 kg for the imager, so each fits the 151–250 kg rideshare class assessed in `10_LaunchAndDeployment`. The largest Δv per spacecraft drops from 1.40 km/s to 1.01 km/s. The median pair count rises from about 210 to about 590 (nominal), or from 75 to 310 (pessimistic). The time to 80 pairs falls from about 1.0 yr to about 0.4 yr of watching.

## 6. Limits and open items

* **R [TBR]:** the survival probability is a parameter, not a sourced value, and it decides between one and two watchers (section 4.3). A sourced reliability estimate for small lunar spacecraft, or a reliability block diagram, should replace it. Launch failure is common-mode for spacecraft on one launch and is not modelled.
* **Cost:** section 7 uses a published mass-based CER set. Its absolute values are uncertain, but the ranking rests on one robust feature: each new design pays its development cost once. Operations and ground segment are not costed.
* **False-trigger budget (MR-005):** "< 1 false trigger per hour over all heads" is mission-wide. Section 11.4 sums it over all watchers: every option stays below 1 per hour with the measured sensor (2xA15: 0.52). With the rev-5 nominal sensor (0.39 per 6-head spacecraft), three or more 6-head watchers would exceed it and need higher thresholds, which is not modelled.
* **Dedicated imager orbit:** the 300 km keeping cost (30 m/s/yr) and direct capture into 300 km are assumptions. Low-orbit stability over 3 yr was not simulated (S3 covers only the ellipse).
* **Same-plane deployment:** the phasing Δv to put two watchers 180° apart, and whether both can share one launch, are not computed.
* **Stereo and confirmation:** two watchers seldom see the same flash at once in this layout, so the trade claims no localisation or calibration benefit from simultaneous views.
* **Coverage model:** this is a re-implementation of S1. The watched share agrees within 1 %. Band minima are scaled to the S1 value (section 3).
* **MR-003 threshold (306 h/yr)** was itself set from the single-watcher S1 result, so G1 never limits the single-watcher options.

## 7. Cost as a second criterion (added 2 Dec 2026)

### 7.1 Method

Script: `duration_cost.py`. Tables: `data/duration_cost_tables.md`. All costs are in 2023 US$.

| Element | Relation | Source |
|---|---|---|
| Bus, per design | development (non-recurring) NR = 6.145 m^0.55 $M; first unit T1 = 0.6977 m^0.662 $M; m = bus dry mass with margins [kg] | Arney & Wilhite CER, "uncrewed Earth orbital" [C1, slide 13] |
| Instrument, per design | NR = 3.284 m^0.5 $M; T1 = 0.4651 m^0.7 $M; m = instrument mass with 20 % margin | Arney & Wilhite CER, "scientific instrument" [C1, slide 13] |
| Production of n identical units | cost of unit k = T1 · k^p, p = ln S / ln 2, S = 0.85 (sensitivity 0.95) | learning curve [C1, slides 18–20] |
| Launch, per spacecraft | $350k up to 50 kg + $7,000/kg above (SpaceX rideshare to SSO, Feb 2026); used as a floor because no lunar/TLI price is published; ×2 sensitivity | [C2] |
| Operations, ground segment | not costed: no CER in the sources. More spacecraft cost more to operate, which favours fewer spacecraft beyond what is shown | – |

A new spacecraft design pays its bus development cost once. A second identical spacecraft pays only a production unit. This difference drives the result. The CERs come from a general database, not a small-satellite one, so the absolute totals are indicative only. The ranking is robust to that, because it depends on how many designs and units each option has.

### 7.2 Results

| Option | Spacecraft (designs) | Wet [kg] | Development | Production | Launch (floor) | **Total [$M]** | Gates R = 0.90 / 0.96 |
|---|---|---|---|---|---|---|---|
| 1xA6 (SRR baseline) | 1 (1) | 190 | 97 | 19 | 1.3 | **118** | fail / fail |
| 1xA15 | 1 (1) | 214 | 104 | 21 | 1.5 | **127** | fail / fail by 0.012 |
| 2xA6 | 2 (1) | 380 | 97 | 36 | 2.7 | **136** | pass / pass |
| 2xA15 | 2 (1) | 427 | 104 | 39 | 3.0 | **146** | pass / pass |
| 3xA6 | 3 (1) | 570 | 97 | 51 | 4.0 | **152** | pass / pass |
| 1xC15+I | 2 (2) | 259 | 161 | 32 | 1.8 | **195** | fail / pass |
| 2xC6+I | 3 (2) | 342 | 155 | 41 | 2.4 | **198** | pass / pass |
| 2xC15+I | 3 (2) | 381 | 161 | 45 | 2.7 | **209** | pass / pass |

Lowest mass vs lowest cost among options passing all gates:

| Case | Lowest mass | Lowest cost |
|---|---|---|
| R = 0.90 | 2xC6+I (342 kg, $198M) | **2xA6 (380 kg, $136M)** |
| R = 0.95 / 0.96 | 1xC15+I (259 kg, $195M) | **2xA6 (380 kg, $136M)** |
| R = 0.80 | 2xC15+I (381 kg, $209M) | **2xA15 (427 kg, $146M)** |
| R = 1.00 | 1xA15 (214 kg, $127M) | 1xA15 (214 kg, $127M) |
| R = 0.90, P(≥80) ≥ 0.95 | 2xC15+I (381 kg, $209M) | **2xA15 (427 kg, $146M)** |

Findings:

1. **Cost reverses the payload-split result.** A dedicated imager is a second spacecraft design and adds about $60–70M of development. That is far more than the mass it saves. Every dedicated-imager option costs $186–210M, against $118–152M for one to three identical combined spacecraft. The reversal holds with a 95 % learning curve, with launch cost doubled, and even if the imager bus needs only half its development cost because it reuses the watcher bus. On cost, the crater camera stays on the watcher.
2. **A second identical spacecraft is cheap.** Going from 1xA6 to 2xA6 adds $18M (+15 %), because the development cost is paid only once. That buys the single-point-failure margin (SYS-012) and doubles the pair count.
3. **At R = 0.96, the cost winner is two baseline spacecraft (2xA6, $136M).** The single combined spacecraft with 15 heads (1xA15, $127M) is $9M cheaper but misses the pessimistic full-success gate by 0.012. So under cost, the R = 0.96 choice is between 1xA15, if the team accepts 0.888, and 2xA6, if it does not. The mass-based choice (1xC15+I) is $59–68M more expensive than either.
4. **Launch cost does not discriminate.** At the SSO floor it is about 1–2 % of the total. Even a lunar rideshare price several times higher does not change the ranking, because launch scales with mass and the mass differences between the leading options are under 50 %.

## 8. Shorter observation phase, R = 0.80–0.95 (added 2 Dec 2026)

The observation phase W was shortened from 2.5 yr to 2.0, 1.5 and 1.0 yr. Combined spacecraft still image for 0.5 yr afterwards. Camera-less watchers watch W + 0.5 yr (same total operations time), and as a sensitivity only W. The failure hazard implied by R over 3.5 yr is kept, so a shorter mission is also less exposed to losses. Mass and Δv are recomputed. Full tables: `data/duration_cost_tables.md`.

Winners (all gates, reference thresholds):

| Observation phase | R = 0.95 | R = 0.90 | R = 0.85 | R = 0.80 |
|---|---|---|---|---|
| 2.5 yr, by mass | 1xC15+I | 2xC6+I | 2xA6 | 2xC15+I |
| 2.5 yr, by cost | 2xA6 | 2xA6 | 2xA6 | 2xA15 |
| 2.0 yr, by mass | 2xC6+I | 2xC15+I | 2xC15+I | 2xC15+I |
| 2.0 yr, by cost | 2xA15 | 2xA15 | 2xA15 | 2xA15 |
| 1.5 yr, by mass | 2xC15+I | 2xC15+I | 2xC15+I | 2xC15+I |
| 1.5 yr, by cost | 2xA15 | 2xA15 | 2xA15 | 2xA15 |
| 1.0 yr | 2xC15+I only | 2xC15+I only | 2xC15+I only | none |

P(≥80 pairs) with the pessimistic sensor at R = 0.90:

| Option | 2.5 yr | 2.0 yr | 1.5 yr | 1.0 yr |
|---|---|---|---|---|
| 1xA6 (SRR baseline) | 0.38 | 0.17 | 0.03 | 0.00 |
| 1xA15 | 0.85 | 0.75 | 0.53 | 0.16 |
| 1xC15+I | 0.87 | 0.83 | 0.74 | 0.52 |
| 2xA6 | 0.92 | 0.83 | 0.60 | 0.17 |
| 2xA15 | 0.99 | 0.98 | 0.95 | 0.79 |
| 2xC15+I | 0.96 | 0.96 | 0.95 | 0.92 |
| 3xA6 | 0.99 | 0.97 | 0.90 | 0.61 |

Findings:

1. **Below 2.5 yr, no single-watcher option passes at any R from 0.80 to 0.95.** The full-success gate with the pessimistic sensor fails first. With one 15-head watcher, P(≥80) drops to 0.75 at 2.0 yr. The R = 0.96 single-spacecraft answer therefore holds only for the full 2.5-yr observation phase. *Correction (review, section 11.6):* it also needs the camera-less watcher to keep watching for a sixth half-year. At exactly 2.5 yr of watching, 1xC15+I falls to 0.890 and both single-watcher options fail the gate (section 4.4 table).
2. **The trade does change: shorter missions need more spacecraft, and mostly larger optics.** At 1.5 yr every passing option has two watchers with fifteen 25 mm heads. At 2.0 yr this holds for R ≤ 0.90; at R = 0.95 the lightest passing option is 2xC6+I (six 16 mm heads per watcher). *Correction (review): the earlier text said "every passing option" at 2.0 yr, which the table above contradicts.* 2xA6 drops out (0.83 at 2.0 yr). By cost, the winner moves from 2xA6 to 2xA15 ($146M). By mass, it is 2xC6+I at R = 0.95 and 2xC15+I below.
5. **Scope note (review):** all shorter-phase cases assume that MSC-002/MR-003 (2.5 yr) is changed. They answer "what if", not "what the SRR allows".
3. **At 1.0 yr, only 2xC15+I passes**, and only because its camera-less watchers watch 1.5 yr while the imager works in parallel. Without that extra time, nothing passes at 1.0 yr, and the mission would need three or more watchers or relaxed success criteria.
4. **Rule of thumb from these runs:** two 15-head watchers keep full success at ≥ 0.95 probability (pessimistic sensor) down to about 1.5 yr of observation. One watcher needs the full 2.5 yr and R ≥ 0.95.

## 9. Review of the mission objectives (added 2 Dec 2026)

Each objective and its success criterion (SRR §2.2 [2]) was checked against three questions: does it trace to a stakeholder need, is its number derived from that need, and is it consistent with the other objectives and the design?

| ID | Objective (short) | Traces to | Is the number justified? | Verdict |
|---|---|---|---|---|
| MO-001 | Flash-energy/crater-diameter relation: ≥ 30 pairs (minimum), ≥ 80 (full), with slope ±0.054 / ±0.029, size at 30 kJ +11/−10 % / +7/−6 %, scatter ±13 % | STK-001A/B | **Circular.** The precision values are the S14 simulation results at 30 and 80 pairs [3, §9.3], not a science need. The goal is understood: today only 9 pairs exist [2, §1.4]. But no criterion says what precision the science requires. The SRR's own literature gives a test: the two published anchors give a slope of 0.34 against 0.30 assumed [3]. Separating 0.30 from 0.34 at 2σ needs σ(slope) ≤ 0.02, which needs about 150–200 pairs (0.029 at 80, 0.015 at 240). At 30 pairs (σ = 0.054) the mission cannot distinguish them. The simulation also shows the fitted uncertainty is too optimistic at 30 pairs (50 % coverage against 68 % ideal). | Keep the objective. Derive the thresholds from a stated science question, for example "distinguish a slope of 0.30 from 0.34", which raises full success to about 150–200 pairs. Treat 30 pairs as a demonstration minimum only. |
| MO-002 | Survey the dark side of the entire surface; every latitude band ≥ 306 h/yr over 2.5 yr | STK-002A, STK-003A; §1.3 secondary goal (rates by latitude band, leading vs trailing) | **Partly circular.** 306 h/yr is the worst band of the chosen design (S1), not a need. Whole-surface coverage is the claimed added value over LUMIO and ground networks [2, §1.5], so the objective itself is justified. Its number should come from the rate statistics it serves. With one 6-head watcher, about 1200 flashes in 2.5 yr give roughly 55–90 per 10° band per hemisphere, a 10–13 % counting error, and only about 15–20 in each polar 10° cap (about 25 %) (area × exposure estimate from the S1 model). | Keep. Replace hours with a count target per band (for example ≥ 100 flashes, 10 %), which ties it to the hazard-map stakeholders. Note that pairs cannot be made above 66–72° (MR-009 limits imaging to ±66°), so polar coverage serves the rate objective, not MO-001. |
| MO-003 | ≥ 90 % detection at ≥ 2×10⁴ J (≤ 0.1 s), ≥ 4×10⁴ J (≤ 0.3 s), ≥ 10⁵ J (≤ 1 s); < 1 false trigger/h over all heads | STK-001B, STK-002A, STK-003A/B | **Justified.** 2×10⁴ J matches the energy expected to form a confirmable crater (the S14 imaging cut at 2.03×10⁴ J; 3.15 m at about 30 kJ with α = 0.30) [3]. Longer flashes need more energy for the same event count, which the tiered thresholds reflect. But the sensor model reaches 62 % (nominal) and 20 % (pessimistic) of confirmable-crater flashes, so verification by test (T) is the critical open item [5]. | Keep. Specify whether "< 1 false trigger/h over all heads" is per spacecraft or mission-wide, because a multi-spacecraft architecture changes it (section 6). |
| MO-004 | 95 % error ≤ 0.6 km at nadir and ≤ 1.3 km at 65°; time tag ≤ 10 ms | STK-001A, STK-002A, STK-003A | **Localisation justified, time tag not.** The error region sets the chance of an unrelated crater inside it. With these values S14 gives 0.7 % false pairs, which meets MO-007. The 10 ms time tag has no derivation in the SRR or the simulations. Light time from 3000–3750 km is about 10–13 ms and deterministic. Flash durations are 30 ms to 1 s. Pairing needs only the before/after image dates. The tag matters only for joint analysis with ground observations or seismic data (STK-001B), and that use is not stated. | Keep localisation. Justify the 10 ms from a named use, or relax it (for example ≤ 100 ms for pairing). |
| MO-005 | Flash energy random error ≤ 25 % (1σ) | STK-001A/B | **Weakly justified.** The S14 fits show energy error is not the driver. The intrinsic crater scatter (0.252 in ln D) dominates. The adverse case with 33 % energy scatter still gives σ(slope) = 0.032 at 75 pairs, against 0.029 at 80 nominal [3, §9.3]. 25 % is achievable on paper, but it is the hardest requirement for an event camera, which measures only relative intensity changes [2, §1.5]. | Keep the objective. Derive the number from its effect on the slope (it could relax to about 33 % for about 10 % worse slope precision). Add the missing calibration objective (MR-008 has no parent MO) or merge it here. |
| MO-006 | Image the site in daylight at ≤ 1 m pixel; confirm fresh craters ≥ 3.15 m | STK-001A, STK-002A | **Justified.** 3.15 m = 3.5 pixels × 0.9 m, the confirmation curve tested on real LRO image pairs (S18) [3]. It matches the 30 kJ flash energy of MO-003. | Keep. State explicitly that imaging is limited to ±66° (MR-009), so pairs exclude the polar caps that MO-002 covers. |
| MO-007 | Pair only if exactly one new confirmable crater lies in the 95 % region; false pairs ≤ 1 % | STK-001A/B | **Justified.** S14 gives 0.7 % contamination and shows that ignoring it biases the slope by about a third of its spread [3, §9.3]. | Keep as is. |

Gaps found in the objective set:

* The **secondary goal in §1.3** (impact rates by latitude band, leading vs trailing hemisphere) has no MO of its own. MO-002 covers its exposure but not its statistical target.
* **In-flight energy calibration** (MR-008) has no parent objective, even though it is the key technical challenge.
* **Technology demonstration** of the event camera (STK-003B) has no objective, although a hardware-supplier stakeholder is listed.
* **Mission duration** appears in MO-002 (2.5 yr) and SYS-001 (3.5 yr). Section 8 shows that 2.5 yr is the minimum for a single watcher to reach full success with the pessimistic sensor. It should be recorded as derived from MO-001, not as a free choice.

## 10. Proposed science-aligned MO-001 and MO-002 (added 2 Dec 2026)

Scripts: `objectives.py` (MO-001 thresholds), `ratemodel.py` (MO-002 rate-model precision) and `review.py` (trade re-run). Tables: `data/objectives_tables.md`, `data/review_tables.md`. Section 10.2 was revised the same day: the first proposal (≥ 35 flashes per 10° band) was replaced by a fitted rate model at the team's request, because the 10° width has no science basis. These are proposals for the SRR update. The SRR values stay authoritative until the team adopts them.

### 10.1 MO-001: anchored on the luminous efficiency

**Science need.** The impactor energy behind a flash is uncertain mainly through the luminous efficiency η. Suggs et al. carry an order-of-magnitude range (η = 5×10⁻⁴ to 5×10⁻³) and call it "the largest uncertainty in determination of impactor energy" [6, §4.3 and §6]. STK-001/001A ask for exactly this to be resolved [2]. Flash–crater pairs constrain η through the energy that forms a crater of given size. Converting that to η also needs a crater-scaling rule, whose uncertainty (σ_rule ≥ 0.3 in ln, assumed in S7 [3]) more pairs do not reduce. More pairs are therefore worth having **until the sample's statistical error is small next to that floor**, and not beyond.

**Derivation.** The statistical error in ln E at fixed crater size is sd(a)/α. Here sd(a) is the S14 ensemble spread of the fitted mean ln D at 30 kJ: 0.100, 0.065 and 0.042 at 30, 80 and 240 pairs, interpolated log-log [3, §9.3]. α is 0.30.

| Target | σ(ln η) statistical | Pairs (nominal sensor) | Pairs (adverse sensor) | Total η error above the rule floor |
|---|---|---|---|---|
| Statistical term = floor (minimum) | 0.30 | 38 → **40** | 61 | +41 % |
| Statistical term = ⅔ floor (full) | 0.20 | 98 → **100** | 163 | +20 % |
| Statistical term = ½ floor | 0.15 | 202 | 337 | +12 % |
| Extended goal: slope to ±0.02, which separates α = 0.30 from the anchor-pair value 0.34 at 2σ | – | **150** | 163 | – |

**Proposed text** (replaces MO-001/MSC-001; values [TBR]):

> **MO-001** Determine the empirical relation between emitted flash light energy (600–900 nm) and fresh-crater diameter precisely enough that the impact luminous efficiency is limited by crater-scaling physics, not by sample size.
>
> **MSC-001** Minimum: statistical uncertainty of ln(flash energy) at a given crater diameter ≤ 0.30 (1σ), equal to the smallest assumed crater-rule uncertainty; this needs ≥ 40 verified pairs. Full: ≤ 0.20 (1σ), so the total η uncertainty is no more than 20 % above the crater-rule floor; this needs ≥ 100 verified pairs. Extended goal, not a success criterion: slope uncertainty ≤ 0.02, which needs ≥ 150 pairs.
>
> **MR-001** becomes ≥ 40 verified pairs.

The old 30/80 pairs were close. The change is that the numbers now come from the η science rather than from the simulation's own output. The slope-discrimination goal is kept as an extended goal, because it needs about 150 pairs.

### 10.2 MO-002: a smooth rate model fitted to all flashes

**Why not 10° bands.** The 10° width comes from the mission concept and the S1 coverage study, not from a science need. The stakeholders ask for hazard data "across lunar equatorial and polar exploration zones" [2], and SRR §1.3 asks for rates by latitude and by leading vs trailing hemisphere. The first proposal (≥ 35 flashes in every 10° band) made the 80–90° caps, which hold 0.8 % of the surface and get about 1.5 % of the flashes, decide the whole mission.

**Model.** All detected flashes are fitted with one smooth model of the impact rate:

ln rate(lat, lon) = c0 + c1·sin(lat) + c2·P2(sin lat) + b·cos γ

where γ is the angular distance from the apex of the Moon's orbital motion (0° N, 90° W). The science quantities are the **pole-to-equator contrast** ln(rate at the poles / rate at the equator) = 1.5·c2, and the **apex-to-antapex contrast** ln(rate at apex / rate at antapex) = 2b. c1 is a north–south null test. A P4 term is added for robustness when quoting the pole/equator contrast, so the result does not rely on a purely quadratic latitude profile.

**Precision.** For a Poisson sample the Fisher information is F = N·Σ s_k g_k g_kᵀ over the exposure map (cell share s_k of all detected flashes, gradient g_k of ln rate). Per detected flash the 1σ uncertainty is 3.24 for the pole/equator contrast (with P4; 3.11 without) and 3.81 for the apex/antapex contrast, with the 6 × 16 mm map. The 15 × 25 mm map gives 3.29 and 3.79. Same-plane watchers multiply the map, so only the flash count changes between architectures (`data/rate_model.json`). The uncertainty therefore falls as 1/√N of **all** detected flashes, not of the weakest band.

**Targets.** The same two levels as before: minimum, as precise as today's best ground-based rate ratio (about 17 % counting-only, 145 vs 47 events [5]); full, 10 %.

| Level | σ of both contrasts | Detected flashes needed (pole/equator, apex/antapex) |
|---|---|---|
| Minimum | ≤ 0.17 | ≥ 365 and ≥ 500 → **≥ 500** |
| Full | ≤ 0.10 | ≥ 1 080 and ≥ 1 450 → **≥ 1 450** |

**Proposed text** (replaces MO-002/MSC-002 and MR-003; values [TBR]):

> **MO-002** Measure how the impact-flash rate varies over the lunar surface, from equator to poles and between the leading and trailing hemispheres, by fitting a rate model to all detected flashes, at least as precisely as today's best ground-based rate measurements.
>
> **MSC-002** Minimum: pole-to-equator and apex-to-antapex rate contrasts each determined to ≤ 0.17 in ln (1σ), from flashes detected at all latitudes including both poles. Full: ≤ 0.10 (1σ).
>
> **MR-003** becomes: the mission shall detect at least 500 [TBR] impact flashes over the observation phase, with exposure at every latitude including both poles, verified by analysis with the exposure map and the rate-model fit.

The polar caps still have to be watched (otherwise the pole term is unconstrained), but no single band sets the requirement. The expected size of the contrasts (dynamical models of the impactor population) has not been reviewed in this study; whether 10 % resolves them is an open item for the science team.

### 10.3 Effect on the architecture trade

Gates: MO-001, P(≥ 40) ≥ 0.95 and P(≥ 100) ≥ 0.90 for the nominal and pessimistic sensors at R; MO-002, both contrasts ≤ 0.17 with the nominal sensor. All operations end 3.0 yr into the observation phase (section 11.2). Full tables: `data/review_tables.md`.

| Option | Cost / wet mass | Detected flashes nom / pes / measured | σ apex/antapex nom / pes | P(≥40) nom / pes, R 0.96 | P(≥100) nom / pes / meas, R 0.96 | P(≥100) pes, R 0.90 |
|---|---|---|---|---|---|---|
| 1xA6 (SRR baseline) | $118M / 190 kg | 1 199 / 217 / 2 977 | 0.110 / 0.259 | 0.97 / 0.91 | 0.92 / **0.17** / 0.94 | 0.16 |
| 1xA15 | $127M / 214 kg | 3 078 / 528 / 6 359 | 0.068 / 0.165 | 0.97 / 0.97 | 0.94 / **0.79** / 0.95 | 0.75 |
| 1xC15+I | $195M / 259 kg | 3 694 / 633 / 7 631 | 0.062 / 0.151 | 0.99 / 0.98 | 0.96 / **0.83** / 0.96 | 0.78 |
| 2xA6 | $136M / 380 kg | 2 398 / 433 / 5 953 | 0.078 / 0.183 | 1.00 / 1.00 | 1.00 / **0.85** / 1.00 | 0.82 |
| **2xA15** | **$146M / 427 kg** | 6 157 / 1 056 / 12 718 | 0.048 / 0.117 | 1.00 / 1.00 | 1.00 / 0.99 / 1.00 | 0.98 |
| 2xC6+I | $198M / 342 kg | 2 878 / 520 / 7 143 | 0.071 / 0.167 | 0.99 / 0.99 | 0.99 / **0.87** / 0.99 | 0.82 |
| 2xC15+I | $209M / 381 kg | 7 388 / 1 267 / 15 261 | 0.044 / 0.106 | 0.99 / 0.99 | 0.99 / 0.98 / 0.99 | 0.95 |

| Case | Lowest cost | Lowest mass |
|---|---|---|
| MO-001 + MO-002 minimum, any R from 0.80 to 0.96 | **2xA15 ($146M, 427 kg)** | 2xC15+I (381 kg); 2xA15 at R = 0.80 with a 0.5-yr imaging lag |
| MO-001 + MO-002 full (≤ 0.10), any R | 2xA15 ($146M) | 2xC15+I (381 kg) |
| Pessimistic sensor replaced by the measured IMX636 case, R = 0.96 | **1xA6 ($118M, 190 kg)** | 1xA6 |
| Same, R = 0.90 | 2xA4 ($134M) | 1xC15+I (259 kg) |
| Add SYS-012 single-point failures and the MR-005 false-trigger sum as gates, any R | **2xA15 ($146M, 427 kg)** | 2xA15 |

Findings:

1. **The fitted rate model removes MO-002 as a driver.** With the nominal sensor every option meets the minimum (σ ≤ 0.11) and most meet the full level. Even the SRR baseline has 1 199 detected flashes, more than twice the 500 needed. MO-002 now fails only with the pessimistic sensor (1xA6: 0.26), which is not a gate.
2. **MO-001 full success with the pessimistic sensor is now the only binding gate.** Every single-spacecraft option fails it at R = 0.96 (best: 1xC15+I at 0.83). The cheapest option passing is again 2xA15, at every R from 0.80 to 0.96. 2xA15 also meets the MO-002 full level and the 150-pair extended goal (median 533 nominal, 279 pessimistic).
3. **Whether one spacecraft is enough now depends on the sensor case, not on MO-002.** With the measured IMX636 instead of the rev-5 pessimistic case, 1xA6 passes at R = 0.96 (P(≥100) 0.94) but not at R = 0.90 (P(≥40) 0.93). The sensor trade kept the rev-5 numbers as the reference because the measurement rests on one unit at an unreported temperature; this report follows that choice.
4. **Caveats:** detection efficiency is treated as known and uniform over the surface. In reality it depends on earthshine and range, which vary with selenographic longitude and latitude; the fit must model it, which will inflate the uncertainties somewhat. Counts are detected flashes of all energies. A rate "above a common energy threshold" (SRR §1.3) uses fewer flashes. The η derivation assumes σ_rule = 0.3, the lowest S7 value.

## 11. Response to the external review (2 Dec 2026)

An external review (GPT-6.2 "sol", forwarded by the team) checked the report against the SRR, the simulations and the cost sources, without the scripts. All scripts and result tables are in this folder; `review.py` reproduces every number in this section (`data/review.json`, `data/review_tables.md`). The review predates the revised objectives, so each finding is answered against both the old gates and the revised ones (section 10).

### 11.1 Usable versus geometric exposure (SRR §2.3–2.4, SYS-002)

**Agreed in part.** The 306 h/yr band gate (G1) compared geometric access with a requirement on observing time. Applying the 70 % availability gives 214 h/yr for 1xA6, below 306. Under the revised MO-002 the hours requirement is replaced by a flash count, and the flash counts and pair yields already include availability (the S14 yield model samples 60–80 %, nominal 70 %). So G1 is dropped, not recomputed.

The SRR floor of 35 % is the real issue. At 35 %, flash counts halve: MO-002 minimum still holds for every option with the nominal sensor (1xA6: σ apex/antapex 0.155). MO-001 full does not: **no option reaches P(≥100) ≥ 0.90 with the pessimistic sensor** (best 4xA6 at 0.85, 2xA15 0.80). With the measured sensor instead, 2xA6 ($136M) is the cheapest passing option at R = 0.90–0.96, and 2xA15 at R = 0.80. Single spacecraft fail (1xA6: P(≥100) 0.52 nominal). **Recommendation:** raise SYS-002 to ≥ 60 % [TBR] backed by an operations budget, or accept that the 35 % floor only protects minimum success.

### 11.2 Imaging schedule (S4, SYS-003)

**Agreed.** The earlier model let a dedicated imager photograph each site 0.25 yr after the flash with no end date, so camera-less watchers effectively worked 3.0 yr and the imager 3.25 yr. With a common end of operations at 3.0 yr (2.5 yr watching + 0.5 yr imaging, the combined spacecraft's timeline):

| Option, pessimistic sensor, R = 0.96 | P(≥100), earlier model | End at 3.0 yr, 0.25-yr lag | End at 3.0 yr, 0.5-yr lag |
|---|---|---|---|
| 1xC15+I | 0.87 | 0.83 | 0.78 |
| 2xC6+I | 0.91 | 0.87 | 0.83 |
| 2xC15+I | 0.98 | 0.98 | 0.97 |

Combined spacecraft are unaffected. The lighter imager options lose their margin; 2xC15+I survives. A dated imaging schedule (illumination, slews, downlink, a final window for late flashes) is still needed; these runs bracket it with the 0.25 and 0.5-yr lags.

**Shared target list and staggered descents (2xA6, 2xA15).** The model already lets either camera image any site (shared list). Staggering, with one spacecraft lowering at 2.0 yr and imaging for a full year, costs 10 % of the pairs (2xA6: 411 → 370 median) and lowers P(≥100) pessimistic from 0.85 to 0.78 at R = 0.96. It buys an early end-to-end check of the imaging chain, not yield. It is an operations option, not a reason to change the architecture.

### 11.3 Single-point failures (SYS-012)

**Agreed.** P(≥ 30 pairs) under random losses does not answer SYS-012. Deterministic single failures, with no other losses (nominal / pessimistic sensor, median pairs and P(≥40)):

| Option | Watcher lost at start | Imaging spacecraft lost at start | Imaging spacecraft lost halfway |
|---|---|---|---|
| 1xA6, 1xA15 | 0 (mission lost) | 0 | 104–135 / 37–70 |
| 1xC15+I | 0 | 0 | 136 / 70 |
| 2xA6 | 208 / 74 (1.00 / 0.94) | same | 417 / 149 |
| **2xA15** | **271 / 141 (1.00 / 1.00)** | same | 542 / 282 |
| 2xC6+I, 2xC15+I | 229 / 81, 299 / 155 | **0 (imager is a single point)** | 209 / 74, 272 / 141 |

Any single-spacecraft option fails SYS-012 at architecture level, and so does every dedicated-imager option, because the imager carries the only crater camera. Two identical combined spacecraft are the only layout where any single loss still leaves MO-001 minimum (and, with 15 heads, full success with the pessimistic sensor). If SYS-012 is to be met inside one spacecraft instead, that needs redundant cameras, avionics and propulsion, which the S15 masses do not include. Launch and ground segment remain common-mode for all options.

### 11.4 Six versus fifteen heads, measured sensor, false triggers, slope precision

**Agreed that the 15-head need rests on the sensor case.** With the measured IMX636, fifteen heads add only about 11 % to the median pairs (1xA6 254 vs 1xA15 283), against 90 % with the rev-5 pessimistic case (73 vs 139). With the measured sensor and R = 0.96, six heads on one spacecraft pass MO-001 and MO-002. The decision rule from the sensor trade (switch to 25 mm if the flight sensor gives a six-head median below about 150 pairs) still applies; at architecture level, 2xA15 is the choice that does not wait for that characterisation.

**False triggers (MR-005, mission-wide).** Summed over all watchers with the sensor-trade values (texture edge in 1 % of groups): 1xA6 0.18, 2xA6 0.36, 2xA15 0.52, 4xA6 0.72 per hour, all below 1. With the rev-5 nominal sensor (0.39 per 6-head spacecraft) three 6-head watchers would exceed it.

**Slope and scatter.** The revised MO-001 replaces the slope and scatter criteria by the η criterion; the slope is kept as the extended goal (±0.02 at 150 pairs). At the median sample, the slope uncertainty is 0.016 for 1xA6 and 0.009 for 2xA15 (nominal sensor, S14 curve). The scatter precision was not re-derived; it scales like the slope in S14.

### 11.5 Cost

**Agreed that the gap is provisional.** Two variants were run: a common bus for the dedicated imager (25 % of a new bus NR for delta qualification), and a lunar launch priced at 3× and 5× the SSO rideshare rate. A common bus cuts every imager option by about $52M (1xC15+I $143M, 2xC15+I $157M). The only one that becomes cheaper than 2xA15 ($146M), 1xC15+I, fails MO-001 full success with the pessimistic sensor. Launch ×5 raises 2xA15 to $158M and does not change any ranking. The cost winner under the revised gates is 2xA15 in all five variants. Operations are still not costed; they scale with the number of spacecraft and do not favour the imager options either.

### 11.6 Corrections

* Section 8, finding 2 claimed every passing 2.0-yr option has fifteen heads; at R = 0.95 the table selects 2xC6+I. Corrected in place.
* The R = 0.96 one-watcher answer needs both the full 2.5-yr phase and the sixth half-year of watching by the camera-less watcher. Without it (and with the consistent end of operations of 11.2) both single-watcher options fail. Stated in section 8 and in the current answer at the top.
* The shorter-phase cases assume MSC-002/MR-003 are changed. Stated in section 8.

### 11.7 Candidates to carry

The review suggests carrying 1xA15 (single spacecraft), 2xA6 (cost-led) and 1xC15+I (concurrent imaging). With the revised objectives and the checks above, **2xA15 is the recommended baseline**: cheapest passing option at every R, the only one that passes SYS-012 and the false-trigger sum, and robust to the imaging-schedule and cost variants. **1xA6/1xA15 stay as the single-spacecraft fallback** if the flight-sensor characterisation confirms the measured IMX636 and R ≥ 0.96 can be substantiated with internal redundancy. 1xC15+I is no longer competitive: it fails MO-001 full with the pessimistic sensor, depends on the imager as a single point of failure, and costs $195M.

## References

[1] Spacecraft Systems Chair, TUM, "Lunar impact flash monitoring with an event camera," concept proposal, Space Mission Design AY 2026–2027, pp. 16–17 (`00_OrganizationalMatters/LETO_ProjectDescription`).
[2] LETO team, "LETO: Lunar Event-camera Transient Observatory — System Requirements Report," 20 Nov. 2026 (`00_OrganizationalMatters/LETO_SystemRequirementsReport/LETO__SRR.pdf`).
[3] LETO team, "Simulations behind the impact-energy conversion proposal," rev. 5, 11 Nov. 2026 (`02_SubSystems/01_Payload/simulation_explorer/simulation.md`), sections S1, S5, S14, S15.
[4] Spacecraft Systems Chair, TUM, "Space Mission Design — Report Guide WS26/27," p. 4, "Trade-off Analysis" (`00_OrganizationalMatters/LETO_ReportGuidelines`).
[5] LETO team, "Lunar impact D01–D04 research," 28 Oct. 2026, §4 (`02_SubSystems/09_MissionAnalysis/supporting_studies/outputs/d01_d04_research_2026-10-28`).
[6] R. M. Suggs, D. E. Moser, W. J. Cooke, and R. J. Suggs, "The flux of kilogram-sized meteoroids from lunar impact monitoring," Icarus, vol. 238, pp. 23–36, 2014, doi: 10.1016/j.icarus.2014.04.032 (`01_ExternalResources/AB_SupervisorSelectedResources`).
[C1] Univ. of Maryland Space Systems Lab, "Cost estimation," ENAE 483/788D Lecture 07, 17 Sep. 2024, slides 13, 16, 18–20 (Arney & Wilhite CERs, 2023 $; learning curve). https://spacecraft.ssl.umd.edu/academics/483F24/483F24L07.costing/483F24L07.costing.pdf
[C2] New Space Economy, "SpaceX rideshare pricing as of February 2026," 27 Feb. 2026 (secondary source; $350k up to 50 kg and $7,000/kg to SSO; no TLI price). https://newspaceeconomy.ca/2026/02/27/spacex-rideshare-pricing-as-of-february-2026-what-it-costs-whats-included-and-how-buyers-budget-a-mission/
