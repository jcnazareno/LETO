# Seven-day fixed cold safe-mode screen

Two Simscape transient runs use the proposed safe-mode equipment states with current IMX636 and GSENSE6060BSI payload names. Both impose constant zero solar, lunar IR and albedo loads for 604,800 s and retain trial capacitances, equipment dissipation, conductances and +5/+10 °C battery thermostat. Battery heater rating varies between 15 and 17 W; the 10 W propulsion valve proxy heater is unchanged.

| Battery heater | Battery minimum | Battery maximum | Combined peak heater power | Heater energy over seven days |
|---:|---:|---:|---:|---:|
| 15 W | +3.4464 °C | +15.0746 °C | 25 W | 4106.437 Wh |
| 17 W | +5.0000 °C | +15.0746 °C | 27 W | 4203.951 Wh |

Both runs reached the requested 604,800 s. The checks record **Not evaluated for transient** and `NaN` for steady heat-balance residual; run completion does not verify transient energy conservation. The complete result CSVs, check CSVs, saved `.slx` models, input snapshots and Excel reports are stored here. The input snapshots are byte-identical to their corresponding [case JSON files](../../cases/safe_mode_7day_current_equipment_cold_bound_battery15W.json).

In the 17 W trial the battery reaches the +5 °C thermostat switch-on level, but does not stay above the earlier VES16 candidate +10 °C charge reference. That reference applies only after EPS confirms the battery selection and temperature control point. The idle camera nodes reach approximately −76 °C without dedicated heating; assembled-equipment survival limits are unresolved. The peak and energy numbers cover only the two trial heaters.

The mission baseline cites a 57-minute maximum observation eclipse, not a seven-day eclipse history. These constant-cold cases omit array generation, EPS state of charge, charger control, realistic illumination and equipment heat by time. An orbital safe-mode simulation and independent transient check are still required before SYS-006 can be assessed.
