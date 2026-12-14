# Imaging altitude and tracker-load screen

The 130 km cases extend `imaging_gsense6060_st16rt2_180km_screen.json`. The Dec 12 team brief gives an imaging altitude range of 130–180 km. The first 130 km case changes only the altitude-dependent lunar inputs. The tracker-load case then changes only the three tracker dissipations. A further combined sensitivity reduces the trial in-plane panel conductance to examine the alignment interface; it is not a physical worst-case bound.

| Case | Altitude | ST-16RT2 heat per head | Purpose |
|---|---:|---:|---|
| `imaging_gsense6060_st16rt2_180km_screen` | 180 km | 0.5 W | Existing team-load reference; archived Simscape run |
| `imaging_gsense6060_st16rt2_130km_screen` | 130 km | 0.5 W | Lower-altitude lunar exposure with the same equipment loads |
| `imaging_gsense6060_st16rt2_130km_tracker_1W_screen` | 130 km | 1 W | Tracker ICD upper-heat sensitivity, not an approved LETO load |
| `imaging_gsense6060_st16rt2_130km_spreading_low_tracker_1W_screen` | 130 km | 1 W | Trial low panel spreading combined with upper tracker heat; run recorded |

For a nadir-facing uniform lunar disk, `F = (R/(R+h))^2` with `R = 1737.4 km`. The ratio `F(130 km)/F(180 km)` is 1.054267302. The Moon-facing panel's prescribed lunar IR changes from 1077.590846 to 1136.068794 W/m² and lunar albedo from 134.563207 to 141.865590 W/m². Direct solar and radiator illumination remain zero as in the 180 km trial. These environmental numbers are a controlled altitude sensitivity, not a time-resolved orbital hot case. The radiator's zero incident load is an optimistic exposure assumption.

From `02_SubSystems/02_Thermal/simscape/` in MATLAB:

```matlab
[base180, check180] = runLetoMissionCase("imaging_gsense6060_st16rt2_180km_screen");
[base130, check130] = runLetoMissionCase("imaging_gsense6060_st16rt2_130km_screen");
[head130, checkHead] = runLetoMissionCase("imaging_gsense6060_st16rt2_130km_tracker_1W_screen");
[spread130, checkSpread] = runLetoMissionCase("imaging_gsense6060_st16rt2_130km_spreading_low_tracker_1W_screen");

disp(base130(:,["names","temperature_C","residual_W"]));
disp(head130(:,["names","temperature_C","residual_W"]));
disp(check130);
disp(checkHead);
disp(spread130(:,["names","temperature_C","residual_W"]));
disp(checkSpread);
```

## Recorded temperatures

The three 130 km values below come from the [archived MATLAB outputs](evidence/imaging-130km-current-equipment/README.md) supplied on 14 Dec 2026; the 180 km values come from the archived run. Temperatures are rounded to 0.01 °C. All four simulations reached 60,000 s and passed the steady heat-balance residual check against 1 × 10⁻⁶ W. The largest of their printed residuals was 4.54 × 10⁻¹⁰ W (180 km). The 130 km low-spreading run also reported a full-precision mount difference of +23.3751 K.

| Case | Moon face (°C) | Camera mount (°C) | Tracker mount (°C) | Imager assembly (°C) | Each tracker head (°C) | Tracker mount − camera mount (K) |
|---|---:|---:|---:|---:|---:|---:|
| 180 km, 0.5 W/head | 63.48 | 38.14 | 49.93 | 54.14 | 50.93 | 11.79 |
| 130 km, 0.5 W/head | 68.60 | 42.29 | 54.52 | 58.29 | 55.52 | 12.23 |
| 130 km, 1 W/head | 69.04 | 42.82 | 55.28 | 58.82 | 57.28 | 12.46 |
| 130 km, 1 W/head, trial low spreading | 70.40 | 39.35 | 62.73 | 55.35 | 64.73 | 23.38 |

The 130 km baseline increases the imager assembly by 4.15 K and each tracker head by 4.59 K relative to the 180 km baseline. Raising the tracker heat at 130 km increases the imager by another 0.53 K and the heads by 1.76 K. The simple conductive drops check the local paths: the 8 W imager is 16 K above its mount at 0.5 W/K; a tracker is 1 K above its mount at 0.5 W and 2 K above at 1 W. These checks do not validate the assumed geometry or external exposure.

The 8 W imager assembly load is a team assumption. The 0.5 W per tracker is the Dec 12 team allocation; 1 W per tracker comes from the ST-16RT2 ICD normal-operation upper heat figure. Panel area and material, mount placement, conductances, coating properties, radiator area and sky view are trial values. The simulation treats the GSENSE6060BSI assembly and each tracker head as lumped nodes. Published GSENSE sensor and ST-16RT2 detector temperature limits do not directly apply to these model nodes until Payload and ADCS provide the internal thermal paths and reference points.

## Structures interface for the Dec 16 CAD

Provide a **provisional 0.50 m² shared radiator** for accommodation study. Structures' question list reports 0.53 m² geometric area for one sidewall; available unobstructed radiator area, solar-array/antenna conflicts and space view are not confirmed. Do not book the 0.03 m² difference as margin. The case radiator receives no incident environmental flux and no OBC or other bus dissipation; it cannot confirm the area required for the complete spacecraft. No separate camera radiator, strap, heat pipe, louver or heater-box envelope has been sized or selected.

The current 130 km baseline gives 12.23 K for tracker mount minus camera mount. Raising the tracker heat gives 12.46 K. Combining 1 W/head with a lower trial in-plane conductance of 0.948683298 W/K gives **23.3751 K**. This is the largest difference in this limited set, **not an upper bound** on the installed spacecraft or a temperature requirement. The three tracker heads are attached to a single trial mount node; actual tracker positions and unequal exposures have not been represented. The earlier 180 km in-plane sensitivity gave 4.76–22.12 K at the team tracker load.

For preliminary CAD, Structures can assess whether a 0.50 m² radiator area fits on a space-viewing face and use 12.46 K (baseline conductance) and 23.38 K (trial low spreading) to examine layout and alignment sensitivity. The radiator outline and keep-outs remain to be defined. Thermal needs actual panel stack-up, mount locations and conductance estimates in return. Structures must convert temperatures and the material/geometry model into angular misalignment. No STR-006 verdict follows from the temperature differences alone.

At 130 km the trial low-spreading tracker head node reaches 64.73 °C and the imager assembly node reaches 55.35 °C. Published GSENSE6060BSI sensor and ST-16RT2 detector limits have different reference points; these node temperatures are **risk flags**, not equipment compliance verdicts. The same case assumes zero incident load on the radiator. Confirm installed-unit limits, internal thermal paths and radiator exposure before sizing or selection.

Structures' `Q-TH-01` on the `jc` branch asks for radiator face/area, mount gradient and thermal hardware reservation; its older SRR-derived CAD script is not geometry for the current imager and three trackers.

Sources: Dec 12 LETO 1xA team brief (`jc` branch, `00_OrganizationalMatters/LETO_Meetings/LETO_MissedMeetings/`); ST-16RT2 ICD as listed in `thermalTemperatureLimits.md`; the archived 180 km case and evidence in `simscape/evidence/imaging-180km-current-equipment/`. The cases retain the assumptions and source comments of that 180 km case.

The [evidence folder](evidence/imaging-130km-current-equipment/README.md) contains the generated `.slx` files, input snapshots, result/check/gradient CSVs and Excel reports. Reconcile any report numbers against those saved results when inputs change.
