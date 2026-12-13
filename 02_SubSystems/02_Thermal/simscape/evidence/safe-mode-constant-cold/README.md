# Seven-day fixed cold-exposure screening

[MATLAB report](leto_safe_mode_7day_constant_cold_screen_report.xlsx) · [Run checks](leto_safe_mode_7day_constant_cold_screen_checks.csv) · [Input snapshot](leto_safe_mode_7day_constant_cold_screen_inputs.json)

The eight-node transient completed 604,800 s. Logged coincident heater peak was **25.00 W** and integrated heater demand was **4106.44 Wh**, equivalent to **24.44 W** average over seven days. The case uses zero incident solar and lunar flux, an ideal 0 K sink, and constant trial loads and conductances. This is a fixed cold-exposure sensitivity. The transient run reports extrema and heater demand. Automatic hardware limit checks and a steady heat-balance residual are outside the scope of this run.

| Node | Minimum (°C) | Maximum (°C) |
|---|---:|---:|
| bus_radiator | -76.55 | +15.00 |
| battery | +3.45 | +15.07 |
| eps_obdh | -69.05 | +15.97 |
| adcs_essential | -71.55 | +15.34 |
| telecom_receiver | -74.05 | +15.12 |
| event_camera_idle | -76.55 | +15.00 |
| crater_imager_idle | -76.55 | +15.00 |
| propulsion_valve_proxy | +5.00 | +15.00 |

Only the battery and propulsion valve proxy have dedicated heaters in this case. The unheated electronics and idle payload reach minima between −76.55 °C and −69.05 °C. These temperatures identify nodes to assess once the equipment and applicable limits are confirmed. The historical TriScape200 survival floor and Terma T1 qualification floor are useful context, with different hardware and reference points from the modelled idle imager and essential ADCS nodes.

The reported power and energy cover the two trial heaters under fixed cold exposure. Total mission heater demand depends on the approved equipment, thermal paths, exposure and control settings. Use the results in the EPS discussion of the TH-007 peak power and TH-008 heater energy allocations. Both allocations remain TBD.

The heaters used **97.8%** of their combined continuous-on energy (4,200 Wh). The final battery and valve proxy temperatures are below their +10 °C switch-off thresholds. Review individual heater command traces to establish switching history.

The battery settled at **+3.45 °C**, above the candidate VES16 cell discharge floor of 0 °C and below the candidate +10 °C charge minimum. Under TH-011, this temperature would inhibit charging if the candidate minimum is adopted. Check whether the battery reaches the charge window during the periods when EPS can supply recharge power.

With the bus temperature held fixed, the trial battery-to-bus conductance of 0.2 W/K implies a 5 K/W sensitivity. The heater rating for an equilibrium at +10 °C is approximately **16.31 W** (15 W plus 1.31 W). A coupled rerun is required to assess switch-off, cycling and peak load. Applicable equipment, pack, and inactive propulsion and payload limits remain open.

This run records preliminary thermal evidence for TH-002, TH-005, TH-007 and TH-008. SYS-006 needs the agreed safe-mode equipment states, attitude and eclipse/recharge history, approved limits, and a matching EPS energy and charging assessment. Heater energy here is cumulative demand for the fixed exposure case.
