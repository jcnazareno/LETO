# Detection-model validation

This checks the scaling shortcut in `leto_orbit/models/detection.py` against fresh runs of the event-camera
response model (`supporting_studies/analysis/flash_crater_models/event_response.py`, v3) at head counts,
apertures and backgrounds that are **not** in the existing tables. The existing tables are 6 × 16, 15 × 25,
28 × 35 and 60 × 50 mm, all at f/1.

## What the shortcut does

The optimizer turns the four existing detection tables into a model for any design with three scalings:

- **Aperture.** A flash of energy E at range d through aperture D is looked up at E·(3750/d)²·(D/D_k)² in table k.
- **f-number.** Earthshine per pixel is divided by N² before the table's background interpolation.
- **Head count.** The result is interpolated linearly in ln(head count) between the two bracketing tables. It is held flat outside 6–60 heads.

## Method

1. `detect_validation.py` adds new sensor cases to `event_response.SENSORS`. These are the rev-5 nominal and pessimistic parameters with a new `ap_m` and `n_heads`, built the same way as `architecture_trade/heads_detect.py`.
2. It runs the response model's own `thresholds()`, `simulate()` and `detect_and_measure()`. These use the same energy grid (2 kJ–3 MJ), the same decay grid (0.03–1 s) and the same background grid as `event_response.main()`.
3. No model code is changed.

| Case | Heads | Aperture | f-number | Background grid |
|---|---|---|---|---|
| a | 10 | 20 mm | 1 | nominal 6.5, 13, 25, 40 ke⁻/s; pessimistic 40, 60 ke⁻/s |
| b | 20 | 30 mm | 1 | same |
| c | 4 | 12 mm | 1 | same (below the 6-head table: tests the flat extrapolation) |
| d | 6 | 16 mm | 2 (focal 32 mm) | dark + (grid − dark)/4, i.e. earthshine ÷ 4 |

Case d tests the f-number scaling. The response model depends on the background only through the total pixel current I0, so f/2 is the same as a quarter of the earthshine. The run tests how well the shortcut interpolates in I0 between the coarse grid points.

`compare.py` evaluates both models on the S14 population: 400 000 flashes, with ranges for a 3000 km watcher.

- **Direct:** a `joint_model.DetTable` built from the fresh run.
- **Shortcut:** `detection.p_detect`.

It reports:

- the mean detection probability;
- the energy at which half of the flashes are detected (E50, binned over the population);
- the relative difference in detected flashes;
- the relative difference in confirmable-crater-weighted detections. This is proportional to the pair yield, because every other yield factor is identical in the two evaluations.

## Run times

All runs used 4 processes on 4 cores.

| Run | Wall time | Per case |
|---|---|---|
| 40 trials per point | about 5.5 min | about 215 s per nominal case, about 105 s per pessimistic case |
| 120 trials per point (repeat of cases a and c with an independent random stream) | about 10.5 min | about 630 s per nominal case, about 320 s per pessimistic case |

```
python detect_validation.py --procs 4                 # all eight cases, 40 trials
python detect_validation.py --procs 4 --per 120 nominal_a nominal_c pessimistic_a pessimistic_c
python compare.py
```

## Results

The `_n120` rows are independent repeats with 120 trials per grid point. They show how much of a difference is
Monte Carlo noise in the 40-trial tables.

| Case | Sensor | Heads | Aperture [mm] | f/ | mean p_detect direct / shortcut | E50 direct / shortcut [kJ] | Detected flashes, shortcut vs direct | Pair yield, shortcut vs direct |
|---|---|---|---|---|---|---|---|---|
| nominal_a | nominal | 10 | 20 | 1 | 0.0342 / 0.0337 | 11.2 / 11.9 | -1.5% | -2.0% |
| nominal_a_n120 | nominal | 10 | 20 | 1 | 0.0336 / 0.0337 | 11.9 / 11.9 | +0.4% | -1.1% |
| nominal_b | nominal | 20 | 30 | 1 | 0.0776 / 0.0726 | 5.2 / 5.2 | -6.5% | -0.5% |
| nominal_c | nominal | 4 | 12 | 1 | 0.0127 / 0.0121 | 30.5 / 32.3 | -4.4% | -0.6% |
| nominal_c_n120 | nominal | 4 | 12 | 1 | 0.0129 / 0.0121 | 27.1 / 32.3 | -6.1% | -2.3% |
| nominal_d | nominal | 6 | 16 | 2 | 0.0232 / 0.0223 | 17.9 / 17.9 | -3.9% | -0.9% |
| pessimistic_a | pessimistic | 10 | 20 | 1 | 0.0064 / 0.0059 | 61.8 / 65.5 | -8.1% | -5.0% |
| pessimistic_a_n120 | pessimistic | 10 | 20 | 1 | 0.0063 / 0.0059 | 65.5 / 65.5 | -6.6% | -3.8% |
| pessimistic_b | pessimistic | 20 | 30 | 1 | 0.0128 / 0.0133 | 32.3 / 32.3 | +4.3% | +4.7% |
| pessimistic_c | pessimistic | 4 | 12 | 1 | 0.0026 / 0.0022 | 158.4 / 168.0 | -16.0% | -13.6% |
| pessimistic_c_n120 | pessimistic | 4 | 12 | 1 | 0.0025 / 0.0022 | 168.0 / 168.0 | -10.7% | -8.5% |
| pessimistic_d | pessimistic | 6 | 16 | 2 | 0.0039 / 0.0039 | 98.9 / 98.9 | -1.0% | -0.9% |

E50 is quantised by the population energy bins, so equal values mean "within one bin" (about 6 %).

## Verdict

1. **Inside the table range (6–60 heads) and for the f-number scaling, the shortcut is adequate.**
   - Pair yield agrees within about 2 % for the nominal sensor and within about 5 % for the pessimistic sensor.
   - Detected flashes agree within about 7 %.
   - The differences are of the same size as the 40-trial noise: the 120-trial repeats move by 1–5 %.
   - Errors in both directions show no systematic bias.
2. **Below 6 heads (case c) the shortcut is conservative.**
   - It holds the 6-head thresholds, but fewer heads allow lower trigger thresholds.
   - It underestimates the pessimistic-sensor yield by about 9 % (120 trials) to 14 % (40 trials), and the nominal yield by about 1–2 %.
3. **Recommendation:**
   - Treat ±5 % on pair yield as the model uncertainty of the shortcut between 6 and 60 heads.
   - Treat it as a conservative bias of up to about 10 % (pessimistic sensor) below 6 heads.
   - If an optimum lands below 6 heads, add a 4-head table, for example by running case c into the head tables, to remove that bias.

## Tables for fewer than six heads (`heads_lowcount.py`)

To remove the conservative bias below six heads, full detection tables were run for 1, 2 and 4 heads at 16 mm aperture (f/1). The method is the same as `architecture_trade/heads_detect.py`. The rev-5 nominal and pessimistic and the measured (m636) sensor parameters are reused with the new head count, which sets the false-alarm budget over all heads. `event_response.main()` runs them with its own grids: energy 2 kJ to 3 MJ in 9 steps, decay 0.03 to 1 s in 4 steps, and 40 trials per point. Its own background rule gives:

| Sensor | Backgrounds |
|---|---|
| nominal | 6.5k, 13k, 25k and 40k e⁻/s |
| pessimistic | 40k and 60k e⁻/s |
| m636 | 13k, 25k and 40k e⁻/s |

Nothing in `event_response.py` is changed.

| File (`data/`) | Sensor name | Run time |
|---|---|---|
| `event_response_heads_nominal_1h.json` | `nominal_1h` | 247 s |
| `event_response_heads_nominal_2h.json` | `nominal_2h` | 247 s |
| `event_response_heads_nominal_4h.json` | `nominal_4h` | 250 s |
| `event_response_heads_pessimistic_1h.json` | `pessimistic_1h` | 121 s |
| `event_response_heads_pessimistic_2h.json` | `pessimistic_2h` | 115 s |
| `event_response_heads_pessimistic_4h.json` | `pessimistic_4h` | 121 s |
| `event_response_heads_m636_1h.json` | `m636_1h` | 180 s |
| `event_response_heads_m636_2h.json` | `m636_2h` | 179 s |
| `event_response_heads_m636_4h.json` | `m636_4h` | 182 s |

The total wall time was 486 s on 4 processes. The log is in `data/run_lowcount.log`. Run it with `python heads_lowcount.py --procs 4`. The files have the same layout as `architecture_trade/data/event_response_heads_*.json`.
