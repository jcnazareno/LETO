# Equipment states and mode loads

Proposed equipment states for Architecture A and report §§5.2–5.3, 7.2 and 9.2. See the [mission baseline](missionBaseline.md), [mission sequence](missionSequence.md) and [operating modes](operatingModes.md). Equipment states, duty cycles and loads remain [TBR]. Preliminary power and equipment values follow the [12 December team brief][brief].

## Basis of equipment-state allocation

The brief specifies the active science payload, proposed processing architecture, unpowered spare cards, event processor off during imaging and nominal wheel powers. The [operating modes](operatingModes.md#proposed-safe-mode-equipment-states) define the proposed safe-mode functions. Detailed state allocations, duty cycles and inactive-payload power remain [TBR].

The sketch in the mission baseline gives the provisional 400 Wh battery, 260 W EOL array, approx. 45 W transmitting equipment and approx. 15 W combined PCDU/radio estimates. Electrical subtotals use the referenced working loads.

## State convention

| State | Meaning |
|---|---|
| ON | Powered for the indicated activity. |
| OFF | Function inhibited and proposed unpowered. Confirm residual or standby dissipation and survival conditioning. |
| STBY | Available for activation or readiness checks. Power TBD unless documented. |
| COND | Powered or cycled when required by the phase, mode or equipment readiness criteria. Duty and load TBD. |
| CTRL | Regulated or thermostatically controlled. Actual power depends on charging, heat demand or another control condition. |
| TBD | State or selected hardware remains open. |

Equipment state and dissipation are separate inputs. Confirm OFF-state residual heat and survival conditioning. COND and CTRL require command conditions, duration and concurrent loads. Unconfirmed loads remain TBD.

## Equipment states by operating mode

Nominal acquisition states and supporting activities [TBR]. Communication represents a separate contact with acquisition paused; concurrent operation is a separate case.

| Equipment or function | Flash observation | Calibration | Crater imaging | Orbit manoeuvre | Communication | Safe |
|---|---|---|---|---|---|---|
| IMX636 event-camera heads | ON | COND | OFF | STBY | STBY | OFF |
| GSENSE6060BSI crater imager | OFF | COND | ON | COND | STBY | OFF |
| Camera processor (RT PolarFire) | ON | COND | OFF | STBY | COND | OFF |
| Main computer (GR740) and essential OBDH | ON | ON | ON | ON | ON | ON |
| Unpowered spare processor cards | OFF | OFF | OFF | OFF | OFF | OFF |
| Reaction wheels | ON | COND | ON | COND | COND | COND |
| Star trackers | ON | ON | ON | COND | COND | COND |
| Sun sensors and IMU | COND | COND | COND | COND | COND | COND |
| Main propulsion firing function | OFF | OFF | OFF | COND | OFF | OFF |
| Attitude thruster firing function | OFF | OFF | OFF | COND | COND | OFF |
| Propulsion survival conditioning | CTRL | CTRL | CTRL | CTRL | CTRL | CTRL |
| EPS/PCDU and battery management | ON | ON | ON | ON | ON | ON |
| Battery charge/discharge | CTRL | CTRL | CTRL | CTRL | CTRL | CTRL |
| Solar-array generation and drive | CTRL | CTRL | CTRL | CTRL | CTRL | CTRL |
| Telecom receiver | COND | COND | COND | COND | ON | COND |
| Telecom transmitter and antenna drive | OFF | OFF | OFF | COND | ON | COND |
| Thermal sensing and control | ON | ON | ON | ON | ON | ON |
| Survival and operational heaters | CTRL | CTRL | CTRL | CTRL | CTRL | CTRL |

Payload calibration powers only the equipment required for the procedure. Crater-imager activation during orbit lowering is limited to approved checkout after the relevant readiness conditions. Proposed OFF in Safe for the FPGA assumes that the essential GR740/OBDH functions can operate independently; confirm with OBDH. Restricted housekeeping transmission or reception in Safe is conditional on link availability and energy budget; the no-contact endurance case does not assume a ground exchange. Propulsion firing remains inhibited in Safe under the existing mode definition. An authorised recovery manoeuvre requires exit from Safe and applicable readiness checks. Exact essential ADCS subset and control strategy remain TBD. A payload needed for a recovery activity may be enabled under an approved procedure, subject to available power and temperature readiness. The safe-mode row describes the proposed baseline without such a checkout.

## Proposed operating rules and rationale

Proposed operating rules [TBR] and associated rationale. Explicit briefing decisions are identified in the Basis column.

| Proposed rule | Rationale | Basis | Input required for acceptance |
|---|---|---|---|
| Operate the event cameras during valid flash-observation windows. Keep the crater imager inactive. | Avoid idle imager load while maintaining survival conditions for the imaging phase. | Team brief defines the active payload. Inactive equipment state proposed. | Payload: confirm power-off versus standby, restart time, survival limits and observation readiness. |
| Operate the crater imager during scheduled acquisitions. Keep the event-camera heads inactive and switch the event processor off. | The imager supplies crater products. Event processing is inactive during this phase. | Processor OFF is explicit in the brief; event-head state proposed. | Payload/OBDH: confirm independent power switching, camera thermal conditioning, acquisition and processing duties. |
| Retain the applicable payload in powered-ready or standby between science windows. Evaluate both cases. | Standby reduces electrical load but may increase heater demand or warm-up time. Retain both cases for sizing. | Proposed inter-window operating rule. | Payload/Thermal: required restart latency, warm-up power/temperature, permitted drift and standby dissipation. Mission Analysis: window history. |
| Power the main OBDH and EPS functions throughout active spacecraft operations after separation. Leave spare processing cards unpowered until needed. | Maintain command, fault-monitoring, housekeeping and energy-management functions. Limit spare-card load. | Spare cards unpowered in brief; active main functions proposed. | OBDH/EPS: essential hardware, watchdog, redundant-unit switching, mode loads and survival limits. |
| Use the nominal ADCS configuration during science and an activity-dependent set during checkout, engineering and Safe. | Science pointing and power-positive recovery require different equipment sets and duty cycles. | Team brief nominal hardware; Proposed safe-mode equipment allocation. | ADCS: actual wheel and sensor count, mode attitude, duty/load profile, settling requirements and essential recovery configuration. |
| Enable the applicable payload and processing chain for calibration only when required. | Calibration requires controlled measurement and stable temperatures; unused equipment may remain idle. | Proposed calibration activity. | Payload/Thermal/OBDH: calibration procedure, cadence, duration, stability allocation and power states. |
| Retain separate observation/communication and concurrent observation/communication cases. | Separate contacts may lose valid science time. Concurrent contact may preserve science time but adds electrical loads, heat and pointing/data constraints. | Proposed communication concurrency cases; SYS-002 and SYS-011. | Telecom/ADCS/Payload/EPS/OBDH: contact schedule, transmitter duty, antenna pointing, valid detection performance, simultaneous load and storage capacity. |
| Maintain survival conditioning during inactive phases; enable operational heating only when required. | Inactive components can still approach their cold limits; thermal conditioning can be required before activation or charging. | Existing TH-002, TH-005 and proposed TH-011. | Thermal/EPS/equipment owners: applicable temperature limits, selected heater ratings, control deadbands, electrical allocation and start-readiness thresholds. |
| During Safe, shed science acquisition, retain essential OBDH/EPS and condition/cycle ADCS and Telecom as required. Allow recovery checkout only after applicable readiness checks. | Maintain essential health, power and attitude functions and hardware survival for SYS-006. | Proposed safe-mode equipment allocation; SYS-006 and SYS-008. | EPS/ADCS/OBDH/Telecom/Thermal: essential-state list, independent event processor switching, fault recovery logic, attitude, receive/housekeeping states, heater and battery limits. |
| Maintain the applicable operating state during eclipse unless EPS or readiness constraints require load shedding. | Eclipse changes energy supply and temperature history. Mode-dependent loads and post-eclipse recharge must be represented together. | Mission-baseline eclipse bounds; proposed operating rule. | Mission Analysis/ADCS/EPS: eclipse timing, attitude, allowable states, battery state of charge and charge schedule. |

Confirm duty cycles and evaluate power and thermal implications before closing the mode allocations.

## Mission phase equipment states

See [mission sequence](missionSequence.md) and [operating modes](operatingModes.md) for phase order and applicability. Apply the mode-state table during scheduled activities within each phase.

| Mission phase | Payload / camera processor | OBDH, ADCS and EPS | Propulsion | Telecom | Thermal |
|---|---|---|---|---|---|
| Launch and transfer | Cameras OFF; camera processor OFF, checkout as authorised | Pre-separation state TBD. After separation essential OBDH and EPS ON, ADCS conditional | Transfer preparation and firing only as authorised | Low-gain link candidate; state and load TBD | Provider thermal profile before separation; survival and deployment conditions thereafter |
| Lunar capture | Cameras OFF or STBY pending readiness; camera processor OFF | OBDH and EPS ON; attitude control and sensors as required | Capture activity as authorised; associated conditioning enabled | Command/telemetry as permitted by attitude and contact | Capture attitude and transient heat loads; preheat and survival as required |
| Commissioning | Checkout and calibration of applicable camera and processing chain; other payload OFF/STBY | Power, navigation, pointing and computing checkout | Survival conditioning; engineering activity if required | Command and checkout contacts | Warm-up, temperature sensing and survival conditioning |
| Flash observation | IMX636 and event processor ON in valid windows; crater imager OFF | Main computer, EPS, observation ADCS ON; inter-window states TBD | Survival conditioning; maintenance via Orbit manoeuvre | Scheduled separate or concurrent communication | Observation heat rejection, idle crater-imager survival, eclipse/recharge |
| Orbit lowering and imaging checkout | Event cameras and processor OFF; crater imager OFF/STBY until checkout authorised | OBDH and EPS ON, manoeuvre and checkout ADCS | Lowering activity as authorised; survival/preheat as required | Conditional on contact and manoeuvre constraints | Transfer exposure, conditioning and imaging readiness |
| Crater imaging | Crater imager ON for acquisition; event cameras and event processor OFF | Main computer, EPS, imaging ADCS ON | Survival conditioning; maintenance via Orbit manoeuvre | Scheduled return of imagery; concurrency TBD | Imaging heat rejection, idle event-camera survival, eclipse/recharge |
| Disposal | Science acquisition OFF; camera processor OFF | Essential OBDH, EPS and ADCS until passivation | Approved disposal activity, then passivation | Final telemetry and data exchange as applicable | Maintain required equipment temperatures until passivation; final states TBD |

Non-science durations, exact duty cycles, contact allocations and phase transitions remain TBD. The end-of-life state is established by the approved disposal and passivation plan (SYS-009).

## Preliminary electrical loads

Initial EPS load inputs from the brief and sketch. Confirm the dissipated fraction, margin treatment and thermal reference location for each unit.

| Equipment | Observation | Imaging | Other modes / key interface | Source |
|---|---:|---:|---|---|
| Event-camera heads | 6–8 W (6–8 × 1 W) | OFF, residual TBD | Calibration, warm-up and idle states TBD | Team brief |
| Crater imager | OFF, residual TBD | Approx. 8 W while acquiring | Checkout and standby loads TBD | Team brief, assumed |
| Flight computer (combined) | 23 W with 8 heads, incl. 20% margin | FPGA off; GR740/other draw TBD | Safe essential load and processing split TBD | Team brief, sizing |
| Reaction wheels (four) | 8 W if four powered at 2 W each | 16 W if four powered at 4 W each | 25 W peak per wheel; actual concurrency and duration TBD | Team brief |
| ST-16RT2 trackers (three) | 1.5 W if all powered | 1.5 W if all powered | Minimum tracker/sensor set in Safe TBD | Team brief |
| Sun sensors / IMU | TBD | TBD | Essential subset and loads TBD | Team brief |
| Propulsion | Survival/maintenance loads TBD | Survival/maintenance loads TBD | Conditioning, valve electrical loads and duty supplied by Propulsion/ADCS | Team brief |
| PCDU/radio | Combined approx. 15 W, illustrative | Individual loads TBD | Separate PCDU and radio in budget | Sketch |
| Transmitting equipment | Approx. 45 W during transmission, illustrative | Same estimate pending link design | Actual transmitter electrical draw and RF output TBD | Sketch |
| Battery losses and array drive | TBD | TBD | Pack sizing, efficiency, charge state and drive loads TBD | EPS |
| Thermal heaters and control | TBD | TBD | Use passive baseline and assess heater demand per case | Thermal |

**Partial electrical loads.** Observation: 40.5 W (8 + 23 + 8 + 1.5 W). Imaging: 25.5 W (8 + 16 + 1.5 W), with computer load TBD. The observation subtotal includes computer maturity margin; the imaging subtotal uses an assumed imager load. Remaining equipment, control loads and system margin are open. Reconcile the combined PCDU/radio and transmitter estimates with EPS and Telecom before including them in the budget.

## Additional operating cases

| Case | Equipment state and budget treatment |
|---|---|
| Observation between valid geometrical windows | Acquisition inhibited within Flash observation [TBR]. Compare powered-ready and standby/lower-dissipation cases; confirm restart and warm-up limits. |
| Separate transmission | Use Communication with science acquisition paused. Account for pointing, contact and readiness intervals under SYS-002. |
| Concurrent observation and transmission | Retain nominal Flash observation state and activate the applicable communication chain. Use simultaneous loads only after pointing, thermal, data, power and payload readiness checks. |
| Concurrent imaging and transmission | Retain as a conditional scheduling case [TBR]. Confirm image storage and antenna/pointing compatibility before crediting concurrent data return. |
| Eclipse during science or engineering | Apply the applicable mode state and zero solar electrical generation during the actual shadow interval. The longest observation and imaging eclipses in the brief are 57 and 46 min. Record battery discharge, heater demand, state changes and recharge. |
| Seven-day Safe | Apply the Safe row during 168 h without ground contact. Use an agreed attitude and illumination/eclipses, essential loads, survival conditioning, battery charging limits and recovery checks. |
| Heater fault or degraded hardware | Apply the applicable phase/mode state and fault case. Assess temperature limits and resulting operational restrictions. |

The previous fixed-cold Thermal screen for SYS-006 gives 25 W peak and 4,106.44 Wh for two trial heaters. Heater and battery requirements for Architecture A remain open. See [Thermal ConOps interface](../02_Thermal/thermalConOpsInterface.md).

## Open interfaces and budget reconciliation

The [Structures open interface list][struct] (Q-MA-01/02, Q-PL-01/02, Q-PW-01/02, Q-TC-01, Q-TH-01, Q-AD-01, Q-OB-01 and Q-SY-01) identifies the current CAD and budget inputs. Subsystem inputs for the equipment states and thermal network. Individual assignments remain with the team.

| Subsystem | Inputs required | Use / output |
|---|---|---|
| Mission Analysis | Full 12 December configuration; phase durations and dated orbit/attitude/eclipse history; target access and illumination windows | Phase schedule, BOL/EOL cases, availability and imaging schedule |
| Systems | Agreed mission duration, SYS-003 imaging duration/acquisition count, common body axes and terminology, allocations and margin policy | Consistent timeline, equipment geometry and verification criteria |
| Payload | Final head count, imager variant, housing/baffle dimensions and mount footprints; power by state (W), duty, warm-up and calibration times (s/min); operating/survival temperatures (°C), reliable detection band and temperature stability | Acquisition-state matrix, thermal loads and allowable ranges, calibration and imaging schedules |
| OBDH | Flight computer selection and enclosure dimensions/mass; GR740/FPGA and spare-card load split by mode (W), standby and safe loads; data volume/storage and processor concurrency; fault triggers, retry limits and recovery checks | Power and thermal loads, data budget, safe-mode recovery |
| ADCS | Actual sensors and actuators active by mode; nominal, slew and essential safe loads (W) and duty; tracker/IMU/sensor placements, pointing, settling and unloading durations/cadence; attitude timeline; simultaneous downlink compatibility | Mode schedule, exposure, alignment temperature inputs, availability loss and slew loads |
| EPS | Battery cell/pack and PCDU selection, dimensions/mass; charge/discharge limits and efficiency; array geometry, coatings, generation and drive loads; EPS losses; per-mode electrical allocations, heater peak/energy allocation, eclipse/recharge/SoC history | Phase power/energy budget, thermal dissipation, heater and recharge checks |
| Telecom and Ground | Selected antenna and transceiver/PA geometry; receiver/transmitter and antenna-drive loads (W), RF output, duty and contact duration; ground station, usable data rate, data return schedule and concurrent pointing | Link budget and calibration and imaging schedules; thermal dissipation and concurrent loads |
| Propulsion | Selected equipment, tank/line/valve dimensions and allowable temperatures; conditioning functions, electrical demand and duration when authorised; allocation boundary with ADCS/EPS | Survival and preheat loads, phase and mode readiness inputs |
| Structures | Agreed bus axes, panel geometry/material/thickness, equipment locations and contact interfaces; candidate radiator area and faces (Concept 2 side-wall area approx. 0.53 m² [TBR]); mounting constraints and alignment allocation | Thermal network geometry and STR-006 interface; Thermal returns radiator size/placement, mount temperatures and thermal hardware dimensions/mass (Q-TH-01) |
| Launch and Deployment | Provider selection, separation sequence and pre-separation equipment restrictions, thermal profile and hold durations | Launch phase state and TH-006 case |
| Thermal / ConOps | Sourced limits and heat-load allocation, proposed component states, cold/hot and safe cases, readiness thresholds and schedule, then return predicted temperatures and heater loads to EPS/Structures | Thermal result and power budget integration; SYS-002/006/008 verification inputs |

The [Power workbook][eps] mode-budget rows remain open. Reconcile equipment states, loads, duty cycles and heat dissipation with EPS and Thermal before closing the integrated budget. The availability and imaging schedules use these inputs for SYS-002 and SYS-003; safe-mode and recovery cases trace to SYS-006 and SYS-008.

[brief]: https://github.com/jcnazareno/LETO/blob/jc/00_OrganizationalMatters/LETO_Meetings/LETO_MissedMeetings/LETO%201xA%20team%20brief.md
[eps]: ../03_Power/LETO%20Power%20Subsystem.xlsx
[struct]: https://github.com/jcnazareno/LETO/blob/jc/02_SubSystems/05_Structure/05Z_StructuresMiscellaneous/Appending%20Questions.txt
