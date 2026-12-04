# Architecture trade: number of spacecraft and payload split

Trade-off between one and several watcher spacecraft (coverage) and between a combined crater camera, a
dedicated imager and external imaging (payload split). Report: `architecture_trade.md`.

## Files

| File | Purpose |
|---|---|
| `coverage_n.py` | S1 dark-surface coverage model, re-implemented and extended to N spacecraft (union of watched points) |
| `run_coverage.py` | Runs the coverage cases (`CASES`) and writes `data/coverage_cases.json` (about 25 s per spacecraft-year per core) |
| `yields.py` | Pair yield (S14 joint model imported unchanged), spacecraft losses, imaging capacity and S15-style mass per architecture; writes `data/trade_results.json` |
| `duration_cost.py` | Cost model (Arney & Wilhite CERs, learning curve, rideshare launch floor) and shorter observation phases (1.0–2.5 yr, R = 0.80–0.95); writes `data/duration_cost.json` and `data/duration_cost_tables.md` |
| `bands.py` | Band-resolved exposure (10° latitude bands, area-weighted; leading/trailing hemispheres); writes `data/band_exposure.json` |
| `objectives.py` | MO-001 pair thresholds from the η science (report section 2.1); also writes the superseded per-band MO-002 tables (`data/objectives.json`, `data/objectives_tables.md`) |
| `ratemodel.py` | MO-002 as a fitted rate model: per-flash precision of the pole/equator and apex/antapex contrasts from the exposure map (Poisson Fisher information); writes `data/rate_model.json` |
| `trade.py` | **Final trade behind the report**: one timeline for all options, proposed and SRR gates, sensor cases (incl. measured IMX636), availability, imaging lag, staggered descents, single-point failures, false-trigger sum, cost variants and shorter phases; writes `data/trade_final.json` and `data/trade_final_tables.md` |
| `heads_detect.py` | Detection tables for 28 × 35 mm and 60 × 50 mm heads (rev-5 and measured sensor parameters with the new aperture and false-alarm budget); writes `data/event_response_heads_*.json` (about 2–40 min per case) |
| `heads.py` | Yields, mass, cost and false triggers for 1–2 spacecraft with 6, 15, 28 or 60 heads (report section 5.9); writes `data/heads.json` and `data/heads_tables.md` |
| `decide.py` | First-draft gates (SRR as written) and selection by mass; writes `data/trade_tables.md` and `figures/pareto.png` (superseded by `trade.py`, kept for traceability and the external-imaging runs) |

## Inputs

* `../supporting_studies/analysis/flash_crater_models/joint_model.py` and its data in
  `../supporting_studies/data/flash_crater_models/` (`event_response.json`, `observed_background_samples.npz`).
* Requirement values from the SRR (MR-001, MR-003, SYS-001, SYS-003, SYS-012) and S15 mass allocations, as
  constants in `yields.py` and `decide.py`.

## Run

```
pip install -r requirements.txt
python run_coverage.py --procs 4     # about 5 min on 4 cores
python yields.py                     # about 15 s
python decide.py
python duration_cost.py               # about 15 s
python bands.py                      # band exposure
python objectives.py                 # revised MO-001/MO-002 thresholds and trade
python ratemodel.py                  # about 10 min
python trade.py                      # about 20 s, final tables for the report
python heads_detect.py               # optional: more-heads detection tables (all six cases)
python heads.py                      # more-heads comparison
```

Random seeds are fixed (`yields.py`: 20261201, `trade.py`: 20261206), so results repeat exactly. `review.py` and its `data/review*` outputs are the intermediate review run, superseded by `trade.py`.
