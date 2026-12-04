# LETO orbit trade optimizer

This is the successor of the orbit trade explorer (v2, kept in `legacy/`). The explorer showed results for one
set of slider values. The new version is a Python package, `leto_orbit`, that runs the project's simulations
live and finds the best design for each architecture.

**What it does.** You set the **fixed assumptions**, choose which **design variables** are free and within
what range, and pick the **architectures** to compare. For each architecture the optimizer then searches for
the **cheapest design that passes every gate**, which is a local optimum. The gates are the revised objectives
of the architecture trade: P(≥ 40 pairs) ≥ 0.95, P(≥ 100 pairs) ≥ 0.90 and ≥ 500 flashes for MO-002, plus
the engineering gates listed below.

**How it computes.** Every number comes from the existing simulations: S1 coverage (via the architecture
trade's `coverage_n.py`), the event-camera response model, the S14 joint yield model, the S15 mass method and
the trade's cost CERs. Each simulation result is stored in `cache/`, so later runs never repeat a calculation.

Three architectures are active:

* **A** is the combined spacecraft.
* **C+ext** is a watcher whose craters are imaged by an external orbiter.
* **C+I** is a split architecture with two spacecraft (the trade's 1xC6+I): a **watcher** with the event
  cameras and a **dedicated imager** with the crater camera. See below.

Options with several identical watchers are left for follow-up work. `leto_orbit/architectures.py` explains
how to add them.

### C+I: watcher + dedicated imager

The timeline is the one the architecture trade uses for its dedicated-imager options (`trade.py`):

* The watcher stays in the watch orbit for the whole mission and never lowers. Its "observation phase"
  variable is therefore also the mission length. The trade's 1xC6+I watches for 3.0 yr (a 2.5 yr observation
  phase plus 0.5 yr).
* The imager is captured directly into the imaging orbit h2 on arrival and stays there. It images each flash
  site a fixed delay after the flash (assumption *Delay from a flash to its imaging*, 0.25 yr). Flashes in the
  last 0.25 yr are not imaged. The imaging capacity is derived as for A (`models/capacity.py`), over the mission length minus the delay.
  The imaging access by latitude is computed over the delay window: at 300 km it is 93.8 %, against 94.0 % over
  0.5 yr.
* Each spacecraft is sized on its own, as sheet 03 of the team workbook prescribes for split buses (Note 2).
  Each has its own payload (the watcher carries the heads and processing, the imager only the crater camera),
  its own delta-v (watcher: capture at h1 + keeping; imager: capture at h2 + low-orbit keeping over the mission)
  and, with the workbook mass models, its own bus mass from its own payload. Masses and costs are summed. Each spacecraft
  pays its own bus development, and each is launched on its own rideshare.
* Reliability: with failures inside the pair gates, the watcher and the imager fail independently, as in the
  trade. With the separate reliability gate, the assumption *Reliability gate with two spacecraft* chooses
  whether REL checks each spacecraft (the default) or both together.
* Check: with the trade's settings (S15 mass, failures inside the pair gates, R = 0.96) the model gives
  223 / 80 median pairs (nominal / pessimistic) and 1441 flashes. The trade gives 223 / 80 and 1439
  (`tests/test_reproduce.py`).

### Cost model switch

The assumption *Cost model* (group "Cost model" in the app) selects how cost is calculated:

* **Arney & Wilhite CERs (trade)**, the default: the architecture trade's mass-only CERs for bus and instruments
  (2023 $, `architecture_trade/duration_cost.py`, source C1), the rideshare launch floor and operations at
  11 % of development + production cost per year.
* **NASA QuickCost 5.0** (`leto_orbit/models/quickcost.py`): one CER per spacecraft for bus + instruments,
  DDT&E + one flight unit including project management, systems engineering and S&MA, from dry mass, total
  power, operating life, start of design, destination class, instrument complexity and new-design factors
  (2004 $, escalated to 2023 $ with the GDP price index). Ground systems 6 % and MO&DA 5 % per year of that,
  as QuickCost does; the same rideshare launch floor, because QuickCost's launch CER is not published.
  QuickCost 6.0 (2016) is newer, but only its plots were published, not its coefficients, so 5.0 is the most
  recent version that can be implemented from public sources. Its inputs (all TBR) are in the same group:
  lunar counted as planetary, ATP 2027 (an extrapolation beyond its ~2011 data), median complexity, bus 0.6,
  instruments 0.8, and power from QuickCost's own power CER unless a value is entered.


```
pip install -r requirements.txt
cd 02_SubSystems/09_MissionAnalysis/orbit_trade_explorer
python -m leto_orbit serve                 # then open http://localhost:8765
python -m leto_orbit optimize              # same optimizer from the command line
python -m leto_orbit optimize --full       # confirm optima with the full-resolution coverage step
python -m leto_orbit evaluate --arch A --set h1_km=3500 cols=3   # one design, step by step
python -m leto_orbit assumptions > ASSUMPTIONS.md                # regenerate the assumptions table
python -m pytest tests                     # reproduction checks against the trade
```

The app shows every step as it happens: which model ran, whether the result came from the cache, and every
evaluated design with its cost and the gates it fails. For each optimum it shows:

* the design,
* the gate margins (binding gates are highlighted),
* the cost and mass breakdown,
* a table of every one-step move away from the optimum, with what each move costs or which gate it breaks. This
  table is the evidence that the design is a local optimum.

All assumptions can be edited in the UI. The **Download assumptions** button writes the table with the values
actually used. `ASSUMPTIONS.md` lists the defaults with their sources.

## Model chain (one evaluation)

| Step | What | Source model | Time (cold / cached) |
|---|---|---|---|
| 1 | Orbits, localisation (MR-006), crater-camera GSD, SNR, diffraction and frame fit | explorer v2 formulas (`models/geometry.py`) | instant |
| 2 | Watched share, worst-band hours, range distribution and MO-002 per-flash precision | `coverage_n.py` geometry on the `bands.py` grid, Fisher information from `ratemodel.py` | 9 s (screen) / 64 s (full) |
| 3 | Imaging access by latitude for the imaging altitude and phase length | explorer v2 access simulation, vectorised | 2 s |
| 4 | Pairs, flashes and sites for each sensor case | S14 `joint_model.py` with this design's ranges, detection, error radius, GSD and access | 2 s per case |
| 4b | Crater-camera imaging capacity: min(downlink data limit, pointing-agility limit) over the imaging phase; yield is scaled down when more sites are detected than that (A and C+I). Replaces the SRR SYS-003 [TBR] value (880 sites per 6 months) | `models/capacity.py` | instant |
| 5 | Spacecraft failures (constant rate per year) | the trade's failure Monte Carlo, 20 000 draws | instant |
| 6 | Mass (S15), delta-v, power, star tracker, cost (Arney & Wilhite CERs, launch floor, operations) | `yields.py`, `duration_cost.py` | instant |
| 7 | False triggers over all heads (MR-005) | `event_response.thresholds()` and `texture_check()` for this head count, background and pixel speed | 6 s, only if all other gates pass |

### What was generalised, and how it was checked

| Item | In the trade | Here | Check |
|---|---|---|---|
| Watch altitude, focal length, layout | four fixed layouts at 3000 km | any value | coverage is the trade's model; `tests/` reproduces its numbers |
| Range to each flash | S14 sample at 3000 km | exposure-weighted range distribution from this design's coverage run, assigned by quantile | reproduces S14 at 3000 km |
| Detection probability | tables for 6×16, 15×25, 28×35 and 60×50 mm at f/1 | aperture² and 1/N² scaling, interpolation in ln(head count); new tables for 1, 2 and 4 heads | fresh simulations at 10×20 mm, 20×30 mm, 4×12 mm and f/2 agree within about ±5 % in pair yield (`validation/README.md`) |
| MO-002 precision | per-flash σ for 6×16 and 15×25 mm | computed from every design's exposure map | 3.2424 / 3.8073 equals `rate_model.json` exactly |
| Event-camera head mass | 0.9 kg flat | 0.5 kg fixed + lens scaled with SMAD (K R³, 0.4 kg at 25 mm) | 0.9 kg at 25 mm by construction |
| Crater camera | TriScape200 fixed | focal length, aperture and detector free; mass scaled with SMAD from 12.1 kg at 190 mm | TriScape200 values reproduce the explorer (GSD 0.90 m, SNR 15-16) |
| Orbit keeping | 30 m/s/yr everywhere | 30 m/s/yr in the watch orbit; low orbit max(30, 130 (50 km/h₂)^0.82) | joins LRO (50 km) to the S15 allocation (300 km) |
| Spacecraft mass | S15 bottom-up, no system margin | switch: team workbook parametric models (default: bus mass interpolated in payload between Ekpo, Lunar Trailblazer and LADEE; or one fixed ratio, or the workbook's switch by payload mass at 15 / 30 kg; ESA margins incl. 20 % system margin) or S15 | `tests/` reproduces the workbook (20 kg, 1400 m/s, 300 s: ratio 3.93, 132.5 kg dry) |
| Power | not traded | +1 W per head above six, star-tracker power, 0.13 kg/W | S15 power-subsystem ratio |
| Operations cost | not costed | 11 % per year of development + production cost | NASA life-cycle cost paper (OPS1) |
| Survival | R over 3.5 yr | constant rate per year (0.97035 = 0.90 over 3.5 yr) | identical at 3.5 yr |

**Reproduction of the trade.** With failures inside the pair gates and the S15 mass model (the trade's settings), the trade's 1xA6 design at R = 0.90 gives:

| | Trade (`heads.json`) | This package |
|---|---|---|
| Median pairs, nominal sensor | 199 | 199 |
| P(≥ 40), nominal sensor | 0.924 | 0.927 |
| P(≥ 100), nominal sensor | 0.873 | 0.875 |
| Median pairs, pessimistic sensor | 72 | 72 |
| P(≥ 40), pessimistic sensor | 0.868 | 0.871 |
| P(≥ 100), pessimistic sensor | 0.168 | 0.170 |
| Detected flashes | 1199 | 1201 |
| MO-002 σ (pole/equator, apex/antapex) | 0.094 / 0.110 | 0.094 / 0.110 |
| False triggers (measured sensor) | 0.18/h | 0.18/h |
| Wet mass (S15 mass model) | 190 kg | 187 kg (lighter 16 mm heads under the SMAD lens scaling) |

## Optimizer

The search method is described in `leto_orbit/optimizer.py`:

1. Draw a scrambled Halton screening sample over the bounds.
2. Run a compass search from the best three screening designs, one variable at a time and on each variable's
   step grid.
3. Halve the step sizes whenever no move helps.
4. Build a neighbour table at the end as the local-optimality check.

Feasible designs are ranked by cost. Infeasible designs are ranked by their summed relative gate violation.
Evaluations run on four processes.

Runs are stored in `cache/runs/` and keyed by the full configuration. Stage results (coverage, access, yield,
false triggers) are stored in `cache/*.jsonl` and keyed by their exact inputs and model version. Commit the
cache so that teammates reuse your runs.

### Checking for other optima

The screening sample is set by the assumption *Screening sample seed*. With *Add optima of earlier stored runs*
switched off, a run depends only on its seed and settings. Running two or three seeds and comparing the optima is
a cheap check on whether the search found more than a local optimum. Each seed is stored as its own run, and
designs that were already evaluated come from the cache.

### Fixes after the external review (3 Dec 2026, of commit 53c53b2)

1. **One target-selection rule.** S14 applied the imaging energy cut to sites and false pairs but not to true
   pairs, so pairs were counted at sites that are never imaged. The cut now applies to all three, and the cut is a
   design variable (*Imaging cutoff*, relative to S14) for A and C+ext. Since a lower cut costs C+ext nothing
   otherwise, the external orbiter has a site allocation (assumption, 1000 sites [TBR]).
2. **Full-resolution confirmation of a shortlist.** `--full` re-checks the optimum, the best 5 screening results
   and the optimum's neighbours within 5 % of passing, and reports the cheapest that passes there.
3. **Mass-model sensitivity.** Every run re-prices each optimum under the interpolated workbook model, the stepped
   workbook model and S15, shown as extra rows in the comparison table.
4. **Pixel scale at the steering limit.** Crater confirmation uses the radial pixel scale at the steering limit
   (about 1.05 m for 0.90 m at nadir at 20 deg from 300 km), not the nadir value. (The MR-002 and MR-009 gates the
   review asked for were removed by team decision; false pairs are subtracted from the pair count instead.)
5. **Pins and bounds.** The f-number repair only moves free variables inside their bounds; otherwise the new gate
   FNUM fails. Grid rounding never leaves the bounds. The run key includes the architectures, the evaluation budget
   and the warm-start designs.

The trade reproduction test now restores the trade's own rules (pairs at all located sites, nadir pixel scale) to
check the model against the trade; with the corrected rules the same 1xA6 design gives fewer pairs.

### Changes of 3 Dec 2026 (evening)

* **Watch-orbit keeping is derived per altitude** (`models/keeping.py`, study `validation/keeping_study.py`,
  table `validation/data/keeping.json`, figure `validation/keeping.png`). Circular polar orbits from 100 to
  30000 km were propagated for 1-5 yr with J2, J3, C22, the Earth (6.68 deg) and the Sun tide, with a deadband
  eccentricity controller. The result is 5.1 m/s/yr at 3000 km (S2: 0-9), 26 at 7000 km and about 200 at 30000 km.
  Below about 1500 km the LRO-based low-orbit law is larger and is used. Values above 15000 km are indicative only,
  and the orbit plane is not controlled. The watch altitude range is now 100-30000 km.
* **Diffraction enters the yield.** The DIFF gate is gone. The confirmation pixel scale is the steered GSD times
  max(1, sqrt(1 + r^2) / sqrt(1 + r0^2)), with r = Airy radius / GSD and r0 = 1.39 for the optics behind S14's k = 3.5.
* **Centroiding error scales per flash** as 1/sqrt(signal) from the value at the median detected flash.
* **The false-trigger gate (MR-005) is replaced** by a watch-phase data check: (false triggers + detected flashes)
  per day x data per trigger + housekeeping, against the daily downlink.
* **Removed gates:** HEADS, LIFE and MASS, with their assumptions. Star tracker is free by default. 7 more crater-camera
  detectors. Fastest crater-camera f-number is f/1.
* **Every model constant is an editable assumption**, listed below the tuning assumptions as "Model constants
  (likely fixed)": the S14 relation, rates and Monte Carlo ranges, radiometry, mass-model details and margins, the
  S15 bus allocations, the cost estimating relations and launch prices. Not exposed: physical constants (lunar
  radius, GM), the precomputed event-camera detection tables and the coverage grid, which need new simulations.

## Limits

* Spacecraft mass comes either from the workbook's reference missions or from the S15 allocations. Neither
  sizes structure, thermal or tanks bottom-up. The default interpolates the bus mass between the three
  reference missions, because the workbook's switch at 15 kg and 30 kg makes the bus lighter when the payload
  grows, which the optimizer exploited (a larger crater camera to cross 15 kg). The switch is still selectable.
* The archive (before-image) GSD is a fixed assumption (0.9 m). It caps the value of a better crater camera.
* Imaging capacity uses a placeholder downlink (2 Mbit/s, 4 h/day, TBR) until the telecom link budget exists, and
  assumes onboard storage can buffer the whole imaging phase. With cropping to the localisation box, data volume
  rarely limits a single camera at these defaults; with full frames or a slower link it does.
* Detection tables at f-numbers far from f/1 are reached by background scaling and clamped at the edges of the
  simulated background grid.
* SRR values removed as gates or inputs (3 Dec 2026): MR-006 localisation (its consequences are modelled: false
  pairs are subtracted from the pair count, the error region must fit one frame of the own camera (A) or of an
  LROC NAC-class external camera (C+ext), and it sets the crop size for data volume), MR-009 GSD (GSD enters the
  yield through the crater-confirmation size k x max(new GSD, archive GSD)), and SYS-003 imaging capacity (now
  derived). The LIFE gate (SYS-001, 3.5 yr) is off by default because REL already limits mission length.
* SRR-derived values still in use: G1/G2/G3 thresholds (the science objective, as revised by the team), R = 0.90 over
  3.5 yr in the failure rate and REL gate (SYS-001), and G5 false triggers < 1/h (MR-005).
* False pairs are subtracted using the nominal-scenario false/true ratio for each design, not per Monte Carlo draw.
* Single-point-failure gate G4 (SYS-012) and the external-asset gate G6 are not applied to single spacecraft
  (`assumptions.NOT_APPLIED`).
* With R = 0.90 over 3.5 yr, a single spacecraft has P(no failure in 1.7 yr) = 0.95. G1 at 0.95 is therefore only
  reachable with short missions or very high yields. This is a property of the gates, not of the search.

## Files

| Path | Content |
|---|---|
| `orbit_trade_explorer.html` | the app's user interface (served by `python -m leto_orbit serve`) |
| `leto_orbit/assumptions.py` | fixed assumptions, design variables, gates (with sources) |
| `leto_orbit/architectures.py` | architecture definitions (A, C+ext, C+I) |
| `leto_orbit/evaluate.py` | one design through all stages |
| `leto_orbit/optimizer.py` | search, local-optimality check, stored runs |
| `leto_orbit/models/` | coverage, detection, science (yield), geometry, mass and cost, hardware catalogues |
| `leto_orbit/server.py` | local web server and JSON API |
| `cache/` | stored stage results and runs |
| `validation/` | fresh detection simulations that check the scaling, plus the 1, 2 and 4 head tables |
| `tests/` | reproduction tests |
| `legacy/` | explorer v2 (HTML), its walkthrough and assumptions table |
