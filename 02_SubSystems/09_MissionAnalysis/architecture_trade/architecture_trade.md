# Mission architecture trade: number of spacecraft and payload split

Draft for team review, 1 December 2026. Analysis code and data are in this folder (see `README.md`). Updated the same day with the team's survival assumption R = 0.96 (section 4.4 and section 5).

**Short answer at R = 0.96:** one watcher spacecraft is sufficient, if it carries fifteen 25 mm heads. By the selection rule, the crater camera flies on a separate imager (2 spacecraft, 259 kg). A truly single combined spacecraft (214 kg) is within 0.012 of passing every gate and is the alternative.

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
4. **Keep 2xA15 (427 kg, two identical spacecraft) as the alternative if one design is cheaper than two.** The 46 kg mass penalty (12 %) has to be weighed against developing and qualifying a second spacecraft design. The mass-based numbers here cannot settle that. A cost model (for example SSCM/learning-curve methods from SMAD) is needed before the selection is final.
Effect on the SRR baseline at R = 0.90: 3 spacecraft instead of 1. Total launch mass is about 381 kg instead of about 230 kg, with 122 kg per watcher and 137 kg for the imager, so each fits the 151–250 kg rideshare class assessed in `10_LaunchAndDeployment`. The largest Δv per spacecraft drops from 1.40 km/s to 1.01 km/s. The median pair count rises from about 210 to about 590 (nominal), or from 75 to 310 (pessimistic). The time to 80 pairs falls from about 1.0 yr to about 0.4 yr of watching.

## 6. Limits and open items

* **R [TBR]:** the survival probability is a parameter, not a sourced value, and it decides between one and two watchers (section 4.3). A sourced reliability estimate for small lunar spacecraft, or a reliability block diagram, should replace it. Launch failure is common-mode for spacecraft on one launch and is not modelled.
* **Cost:** total mass and spacecraft/design counts are proxies only. No cost model is in the repository.
* **False-trigger budget (MR-005):** "< 1 false trigger per hour over all heads" was set for one spacecraft. Two watchers with 15 heads each have 30 heads. If the budget is mission-wide, each head needs a higher threshold and the yield drops somewhat. If it applies per spacecraft, nothing changes. The detection tables used here were derived for 6 and 15 heads.
* **Dedicated imager orbit:** the 300 km keeping cost (30 m/s/yr) and direct capture into 300 km are assumptions. Low-orbit stability over 3 yr was not simulated (S3 covers only the ellipse).
* **Same-plane deployment:** the phasing Δv to put two watchers 180° apart, and whether both can share one launch, are not computed.
* **Stereo and confirmation:** two watchers seldom see the same flash at once in this layout, so the trade claims no localisation or calibration benefit from simultaneous views.
* **Coverage model:** this is a re-implementation of S1. The watched share agrees within 1 %. Band minima are scaled to the S1 value (section 3).
* **MR-003 threshold (306 h/yr)** was itself set from the single-watcher S1 result, so G1 never limits the single-watcher options.

## References

[1] Spacecraft Systems Chair, TUM, "Lunar impact flash monitoring with an event camera," concept proposal, Space Mission Design AY 2026–2027, pp. 16–17 (`00_OrganizationalMatters/LETO_ProjectDescription`).
[2] LETO team, "LETO: Lunar Event-camera Transient Observatory — System Requirements Report," 20 Nov. 2026 (`00_OrganizationalMatters/LETO_SystemRequirementsReport/LETO__SRR.pdf`).
[3] LETO team, "Simulations behind the impact-energy conversion proposal," rev. 5, 11 Nov. 2026 (`02_SubSystems/01_Payload/simulation_explorer/simulation.md`), sections S1, S5, S14, S15.
[4] Spacecraft Systems Chair, TUM, "Space Mission Design — Report Guide WS26/27," p. 4, "Trade-off Analysis" (`00_OrganizationalMatters/LETO_ReportGuidelines`).
[5] LETO team, "Lunar impact D01–D04 research," 28 Oct. 2026, §4 (`02_SubSystems/09_MissionAnalysis/supporting_studies/outputs/d01_d04_research_2026-10-28`).
