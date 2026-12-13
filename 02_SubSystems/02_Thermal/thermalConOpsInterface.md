# Thermal inputs from ConOps

The [operating modes](../12_ConOps/operatingModes.md) define the proposed spacecraft states and transitions under SYS-005. Mode states, concurrence and recovery thresholds remain subject to review. The case inputs below connect report §7.2 to the thermal and EPS verification in §§5.3 and 9.

| Mode or state | Available thermal evidence | Input or case still required |
|---|---|---|
| Flash observation | Steady A/B/C dark-side screens at 3,000 km with a 2 W trial IMX636 assembly load | Agreed observation orbit, active head count, per-head and electronics heat, attitude and exposure history, and TH-003 science band |
| Crater imaging | Twelve converged 5 W reference and concept screens at 260 and 180 km with matched thermal inputs | Selected imager and heat path, operating and standby loads, acquisition dwell and cadence, applicable limits and imaging-mode bus heat |
| Inter-window operation | ConOps proposes inhibiting acquisition in the current mode [TBR] | Powered or standby equipment, residual loads, dwell times and restart temperatures for recovery and survival assessment |
| Calibration | Steady case can provide a starting temperature | Payload calibration sequence, heat loads, actual time history and allowable temperature drift for TH-004 |
| Orbit manoeuvre | Candidate readiness interface in ConOps | Selected hardware, preheat and valve loads versus time, relevant limits, attitude changes and mode interlocks |
| Communication | Preliminary contact and throughput assumption | Transmit and receive loads, attitude, duty and overlap with science. Use concurrent loads where downlink can continue during valid observation. |
| Safe | Proposed equipment allocation in ConOps. Single-heater fixture verified in MATLAB. | Governing seven-day no-contact thermal and EPS simulations with shared equipment, attitude, eclipse and recharge histories. The fixed-cold screen has completed. |

## SYS-006 shared scenario

Use the proposed safe-mode allocation to define one timeline for EPS and Thermal. Confirm the pre-fault state and initial node temperatures, essential power use and local heat dissipation, attitude and environmental flux, duration of eclipse and charging windows, and recovery conditions. Include selected battery, payload and propulsion nodes where applicable. Record physical heat capacities, heat paths, allowable temperatures and heater ratings and thresholds. Use the same heater and equipment events in both analyses and reconcile the coincident power demands and available energy.

The no-contact case runs for 604,800 s [TBR]. It includes generation and charging when the timeline permits. Thermal evidence comprises critical temperature extrema and margins plus coincident heater peak W and energy Wh. EPS evidence comprises energy and charging margins across the same timeline. The existing constant-load screens do not cover the seven-day mission case. Time-varying loads and exposure and an independent transient verification check must be in place before using that case for compliance.

## Heater reporting acceptance test

From the Simscape folder:

```matlab
[results, checks] = runLetoMissionCase("benchmark_heater");
```

The test fixture is independent of spacecraft assumptions. It must reach 10,000 s. Its analytical peak is 25.000 W and the finite-run heater energy is 46.2132 Wh. The first switch-on is at 122.52 s. The steady residual is inapplicable. The archived MATLAB run returned 25.000 W and 46.213227961 Wh. See [heater benchmark evidence](simscape/evidence/heater-benchmark/README.md). Multiple-heater coincidence and the mission transient require their own checks.

## Seven-day constant cold screen

The runnable `safe_mode_7day_constant_cold_screen` case uses constant placeholder equipment heat and radiative exposure, a common 15 °C starting temperature and two trial thermostats. It exercises temperature extrema and coincident heater reporting over the SYS-006 duration. The VES16 cell discharge band of 0 to +40 °C is a candidate reference [TBC]. Charging readiness, pack survival and inactive valve limits remain open.

```matlab
[results, checks] = runLetoMissionCase("safe_mode_7day_constant_cold_screen");
```

Check `endTimeReached`, the battery and critical-node extrema, `peakHeater_W` and `heaterEnergy_Wh`. Review heater switching traces before relying on coincident peak power. The model omits eclipse and recharge cycling, battery state of charge, confirmed mode heat loads and selected propulsion hardware. These inputs and EPS analysis are required for SYS-006. The MATLAB screen completed seven days. Peak heater demand was 25.00 W and integrated demand was 4,106.44 Wh. Results and inputs are archived with the [fixed cold-exposure evidence](simscape/evidence/safe-mode-constant-cold/README.md). The reported loads cover the two trial heaters. Coordinate the TH-007 peak power and TH-008 heater energy allocations with EPS using the agreed safe-mode timeline and the full set of protected equipment. Both allocations remain TBD. SYS-006 remains open.

The fixed cold-exposure screen places the battery below the candidate +10 °C charge minimum while remaining above the candidate 0 °C discharge floor. For TH-011 and SYS-006, compare battery temperature with the charge window during the EPS recharge opportunities in the shared safe-mode timeline.
