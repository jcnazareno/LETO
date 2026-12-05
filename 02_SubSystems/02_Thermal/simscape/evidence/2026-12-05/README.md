# MATLAB run evidence — 5 December 2026

These are the files returned from the MATLAB rerun of the Simscape package. The archived inputs and generated models belong to the same timestamped runs as their output reports.

| Run | Checks | Key result |
|---|---|---|
| [Two-node benchmarks](letoBenchmarkVerification_20261205_172605_436.csv) | Both temperature errors ≤0.01 K and nodal residuals <1 × 10⁻⁶ W | Both passed. Doubling conductance reduced the camera–plate difference from 2 K to 1 K. |
| [Crater imaging](leto_imaging_optical_panel_260km_20261205_172608_109_report.xlsx) | 60,000 s reached, maximum nodal residual 5.68 × 10⁻¹⁴ W | TriScape200 +40.52 °C, both Terma heads +43.47 °C. |
| [Observation A](leto_observation_optionA_shared_radiator_20261205_172618_314_report.xlsx) | 60,000 s reached, maximum nodal residual 2.84 × 10⁻¹⁴ W | IMX636 −55.11 °C. |
| [Observation B](leto_observation_optionB_dedicated_radiator_20261205_172619_646_report.xlsx) | 60,000 s reached, maximum nodal residual 5.37 × 10⁻¹⁴ W | IMX636 −89.78 °C. |
| [Observation C](leto_observation_optionC_active_cooling_20261205_172621_324_report.xlsx) | 60,000 s reached, maximum nodal residual 5.68 × 10⁻¹⁴ W | IMX636 −42.21 °C. Already below the trial setpoint with the cooler off. |

Use the per-run `_inputs.json`, `_checks.csv` and `_results.csv` for report reconciliation. The model definition and input register list which spacecraft values are still placeholders. The simulated elapsed time for these spacecraft runs is a numerical settling interval.

The current source adds case reporting metadata and transient reporting. The files in this directory retain the original input snapshots and outputs. The archived spacecraft heat loads, conductances and radiative inputs remain the numerical basis for the steady screening cases.
