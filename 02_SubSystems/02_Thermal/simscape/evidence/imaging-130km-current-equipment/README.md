# Current-equipment imaging screen at 130 km

MATLAB Simscape runs supplied on 14 December 2026 for the 130 km end of the Dec 12 team brief's 130–180 km imaging range. Each case has eight thermal-mass nodes and eight conductive links, ran for 60,000 s, and passed the steady heat-balance check with a 10⁻⁶ W limit.

| Case | Imager assembly (°C) | Tracker heads (°C) | Tracker mount − camera mount (K) | Maximum residual (W) |
|---|---:|---:|---:|---:|
| [130 km, 0.5 W/head](../../cases/imaging_gsense6060_st16rt2_130km_screen.json) | 58.29 | 55.52 | 12.2321 | 1.9435 × 10⁻¹⁰ |
| [130 km, 1 W/head](../../cases/imaging_gsense6060_st16rt2_130km_tracker_1W_screen.json) | 58.82 | 57.28 | 12.4654 | 1.9446 × 10⁻¹⁰ |
| [130 km, 1 W/head, trial low spreading](../../cases/imaging_gsense6060_st16rt2_130km_spreading_low_tracker_1W_screen.json) | 55.35 | 64.73 | 23.3751 | 1.9440 × 10⁻¹⁰ |

The saved `gradients.csv` files report **camera mount minus tracker mount**, the negative of the positive differences above. Their full-precision values were used in this table. The saved input snapshots are byte-identical to their case JSON files. For each run, this folder holds the generated `.slx`, input snapshot, results CSV, gradients CSV, checks CSV and Excel report. The generated outputs were moved from the MATLAB working folder without changing their filenames.

The 130 km forcing scales the historical 180 km uniform-disk lunar IR and albedo inputs by 1.054267302. The 8 W imager assembly load, panel geometry, coatings, joint conductances, 0.50 m² shared radiator and zero incident radiator flux remain provisional. The 1 W/head case uses the ST-16RT2 ICD upper internal heat figure as a sensitivity. Low spreading is a trial 0.948683298 W/K in-plane panel link, not a measured lower bound.

See [imaging130km.md](../../imaging130km.md) for the comparison with 180 km, equipment-limit caveats and Structures interface. The case temperatures do not establish detector temperature, STR-006 angular misalignment or a confirmed radiator area.
