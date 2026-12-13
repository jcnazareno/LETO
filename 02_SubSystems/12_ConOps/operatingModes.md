# Operating modes and transitions

The six mode names originate in submitted SRR SYS-005 [TBR] and are retained in the intermediate report and Phase B system requirements workbook. The entry and exit conditions, activities and transitions are proposed for Phase B review. Mode concurrency, actual equipment states and thresholds remain TBD.

| Mode | Entry condition | Activity and interfaces | Exit condition |
|---|---|---|---|
| Flash observation | Observation window and payload, timing and pointing readiness | Collect and time-tag events. Buffer science and quality data. Payload, ADCS and OBDH define the valid observation conditions. | Acquisition stops when the window closes. Transition when another activity is authorised or a fault triggers safing. |
| Calibration | Scheduled calibration with a ready payload | Run the calibration sequence. Record temperature, timing and calibration outputs. Payload and Thermal define the stability and drift limits. | Return to flash observation after calibration when ready. An imaging calibration transition is a candidate [TBR] pending the Payload procedure. |
| Crater imaging | Scheduled target access and imaging readiness | Point, settle and acquire imagery. Store images and quality metadata. ADCS and Payload define settling and acquisition conditions. | Imaging sequence completes or conditions require interruption. |
| Orbit manoeuvre | Approved manoeuvre and attitude, power and thermal readiness | Configure propulsion and attitude control. Execute the burn and record telemetry. Propulsion and EPS define preheat and load profiles. | Confirm orbit and spacecraft readiness after the burn. Return to the science phase after station-keeping [TBR]. Enter imaging after the orbit-lowering and imaging readiness checks. |
| Communication | Contact opportunity and link readiness | Support spacecraft commanding, health monitoring, navigation and mission-data return under SYS-011. Telecom and OBDH define contact and buffer constraints. | Contact ends or exchange completes. Concurrent valid observation remains TBD. |
| Safe | Protective trigger or invalid spacecraft state | Shed nonessential loads and maintain essential power, attitude and thermal functions. EPS, ADCS, OBDH and Thermal define essential equipment and limits. | Verified health, energy, attitude and thermal readiness permit return to an authorised mode. |

## Candidate transition diagram

```mermaid
flowchart TD
    OBS[Flash observation] -->|Calibration scheduled| CAL[Calibration]
    CAL -->|Observation calibration complete and ready| OBS
    IMG -.->|Imaging calibration if required TBR| CAL
    CAL -.->|Imaging calibration complete and ready TBR| IMG
    OBS -->|Approved orbit lowering| MAN[Orbit manoeuvre]
    OBS -.->|Observation station-keeping or unloading TBR| MAN
    IMG -.->|Imaging station-keeping or unloading TBR| MAN
    MAN -.->|Observation-phase engineering complete and ready TBR| OBS
    MAN -->|Imaging phase and readiness confirmed| IMG[Crater imaging]
    OBS -->|Contact and link ready| COM[Communication]
    IMG -->|Contact and link ready| COM
    COM -->|Contact complete and observation eligible| OBS
    COM -->|Contact complete and imaging eligible| IMG
    OBS -->|Protection trigger| SAFE[Safe]
    CAL -->|Protection trigger| SAFE
    MAN -->|Protection trigger| SAFE
    IMG -->|Protection trigger| SAFE
    COM -->|Protection trigger| SAFE
    SAFE -->|Recovery checks pass in observation phase| OBS
    SAFE -->|Recovery checks pass in imaging phase| IMG
```

**Figure 7.2a.** Candidate transitions among the six SYS-005 modes for the combined-spacecraft reference. Dashed edges identify proposed engineering and imaging calibration transitions.

Arrows show candidate transitions [TBR]. Commissioning and disposal are mission phases shown in Figure 7.1a. Recovery and contact exits require a valid mission phase and entry conditions for the destination mode. If readiness checks fail after a fault, safe mode continues. Command reception and restricted housekeeping while remaining in Safe are proposed [TBR]. A transition from Safe to nominal Communication requires an agreed recovery design. The observation-to-imaging transition represents the combined-spacecraft reference. The nominal diagram shows communication as a transition for review. Where telemetry and valid science can run together, the mode schedule should record the concurrency and its power, pointing and data implications.

## Inter-window operation

Outside a geometrically valid science window, the spacecraft stays in its current science mode with acquisition inhibited [TBR]. Geometry sets the windows. The five operational losses are accounted for in the [availability budget](availabilityBudget.md). Confirm the idle or standby equipment states, power and thermal loads, and data handling during the gap. If a distinct standby state is required, update the mode diagram and the budget cases.

## Engineering and degraded operations

**Momentum unloading [TBR].** The ADCS pitch appendix proposes reaction-wheel unloading using propulsion and lists ADC-007 as no more than one unloading per seven days [TBD] in each orbit. Pending agreement on the implementation, propulsion-assisted unloading is represented as an engineering activity in Orbit manoeuvre. Resume the active science phase after pointing and payload readiness checks. The cadence limit does not establish a scheduled event rate. Charge interrupted observation to the momentum-unloading row in SYS-002 and merge overlapping loss intervals.

**Single-fault operations (SYS-012).** PAY-011 and ADC-008 in the pitch appendices trace camera-head and ADCS equipment losses to SYS-012. After isolation and reconfiguration, a degraded configuration may resume in the applicable science mode if the remaining hardware meets the mode entry and science criteria [TBR]. Record interruption until valid observation resumes. The redundancy allocation, retained performance and release conditions require verification.

## Proposed safe-mode equipment states

This allocation is a starting point for the seven-day SYS-006 thermal and EPS simulation. Confirm the selected units and operating states before using these rows as run inputs.

| Equipment or function | Proposed state | Input required for simulation |
|---|---|---|
| EPS and battery management | Powered | Essential draw, charging limits and eclipse profile |
| OBDH, watchdog and fault monitoring | Powered | Essential processing draw and recovery load profile |
| ADCS sensors and actuators | Minimum set powered or cycled | Selected sensors and actuators, attitude, duty cycle and heat dissipation |
| Thermal survival heaters | Thermostatically enabled where required | Heater rating, thresholds, duty and electrical allocation |
| Telecom | Command reception and restricted housekeeping as required | Receiver and transmitter states, acquisition schedule and draw |
| Event cameras and crater camera | Off unless a recovery activity needs a unit | Standby or off-state dissipation and survival limits |
| Propulsion | Firing inhibited. Survival conditioning as required | Tank, line and valve limits and associated heater states |

**SYS-006 verification (S).** ConOps defines the equipment state, recovery scenarios and attitude timeline with the affected subsystems. EPS and Thermal simulate the resulting seven-day no-contact cases. Required evidence includes power and energy margins and critical temperatures against their allowable ranges. Simulation remains open.

## Fault response and verification

- **SYS-006** requires at least seven days [TBR] of safe-mode endurance without contact. Record essential loads, attitude, heater states, charging conditions and environmental history for EPS and Thermal analysis.
- **SYS-008** requires recovery without ground contact from the specified electronic faults. Define fault detection, isolation, reset or reconfiguration, health checks and release conditions with OBDH, EPS and the equipment owners. For a suspected latch-up, flag the affected unit, isolate its power where supported, and attempt a controlled restart. For a functional interrupt, use the approved reset or reconfiguration path. Release requires successful unit health checks and the destination mode’s power, attitude and thermal readiness checks. Thresholds, retry limits and unit-specific fallback states remain TBD.
- **SYS-002** starts from the submitted SRR value of 35% [TBR]. The intermediate report and the Phase B system requirements workbook both list 70% [TBR] as the Phase B working target over 2.5 years. At 365.25 days per year the Phase B target allows 6,574.5 h unavailable out of 21,915 h. The actual availability remains TBD. See the [availability budget](availabilityBudget.md) for loss categories, scheduling inputs and the downlink sensitivity.
- **SYS-003** requires an imaging schedule. Trace contact and acquisition windows, settling, storage, downlink and any external imaging latency to the selected architecture.

## Budget reconciliation

Mode states, transition loads and concurrence assumptions are inputs to the power, thermal, pointing and data budgets. Compare the returned budget results against the mode definitions before closing §7.2. The [interface and reconciliation table](operationalInterfaces.md#budget-reconciliation) identifies the required evidence and its effect on mode entry or duration.
