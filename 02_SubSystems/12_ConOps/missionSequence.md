# Mission sequence

## Working architecture

The [mission baseline](missionBaseline.md) defines the combined spacecraft (1xA) as the working architecture for Phase B sizing. The 12 December team brief proposes seven mission phases. The submitted SRR and midterm pitch retain their historical durations for traceability. Phase durations outside science and the readiness criteria remain TBD.

## Mission timeline and duration verification

Figure 7.1a shows the working mission sequence. Blocks represent phase order and the ranges in the mission baseline. The launch date and non-science durations remain TBD.

```mermaid
flowchart TD
    LT["Launch and transfer — duration TBD"] --> LC["Lunar capture — duration TBD"]
    LC --> CO["Commissioning — duration TBD"]
    CO --> OBS["Flash observation — 3.6–3.7 years"]
    OBS --> TR["Orbit lowering and imaging checkout — duration TBD"]
    TR --> IMG["Crater imaging — approx. 37–55 days"]
    IMG --> EOL["Disposal — duration TBD"]
```

**Figure 7.1a.** Working mission sequence for the combined spacecraft. Dates and non-science durations remain open.

### Duration assumptions

| Source | Operating lifetime | Observation | Imaging |
|---|---|---|---|
| Submitted SRR | At least 3.5 years [TBR] | 2.5 years | Six months |
| Midterm pitch | Total duration open | 3.6 years | 0.1 years |
| Phase B system requirements | At least 3.8 years [TBR] | 3.7 years | One month |
| 12 December team brief (sizing) | 3.8 years for EOL power sizing | 3.6–3.7 years | 0.10–0.15 years (approx. 37–55 days) |

**SYS-001 (A: mission timeline).** Use the briefing ranges for preliminary sizing. The independently combined science endpoints total 3.70–3.85 years. At exactly 3.8 years, the shorter combination leaves 0.10 years (36.525 days) for all other phases; the longer combination already exceeds 3.8 years by 0.05 years. These are endpoint sensitivities. Confirm the paired design inputs and phase durations before closing SYS-001. The lifetime criterion is a minimum; the agreed timeline may extend beyond 3.8 years.

**SYS-007 interface.** Provide the phase and orbit history to the radiation analysis. The current system workbook specifies 3.7 years [TBR] and a dose design margin of 2 [TBR]. Reconcile that duration with SYS-001 and the actual mission timeline. EPS uses 3.8 years for preliminary EOL sizing per the team brief.

### Mission phases

| Phase | Duration and entry condition | Spacecraft activity | Ground activity and phase exit |
|---|---|---|---|
| Launch and transfer | TBD. Launch after mission and provider readiness. | Launch, separation, deployment as authorised, establish a power-positive attitude and execute transfer operations. Maintain essential communications and thermal control. | Confirm separation, spacecraft health and navigation. Approve lunar capture when the transfer and capture conditions are met. SYS-004 interface. |
| Lunar capture | TBD. Arrival and capture readiness confirmed. | Execute the approved capture manoeuvre and establish the working 2,700–2,800 km circular polar observation orbit. | Confirm the achieved orbit, attitude and spacecraft health before commissioning. Capture approach and burn plan remain TBD. |
| Commissioning | TBD. Capture complete and spacecraft stable. | Check deployed hardware, attitude, power, timing, communications and payload readiness. Calibrate the event-camera system. | Validate spacecraft and payload readiness. Authorise observation when the applicable entry criteria are met. |
| Flash observation | 3.6–3.7 years for sizing. Commissioning and observation readiness complete. | Detect and time-tag candidate flashes. Record data with attitude and timing information. Perform scheduled calibration, communication and orbit maintenance. | Validate and localise events, maintain the imaging target catalogue and monitor SYS-002 availability. Authorise orbit lowering after the observation phase and transfer readiness checks. |
| Orbit lowering and imaging checkout | TBD. Observation phase complete and manoeuvre readiness confirmed. | Execute the approved orbit lowering, establish the working 130–180 km circular polar imaging orbit, and prepare the crater imager. | Confirm orbit, pointing and imaging readiness. Release the target schedule using access, illumination and equipment constraints. |
| Crater imaging | Approx. 37–55 days for sizing. Imaging orbit and payload readiness confirmed. | Acquire scheduled imagery and associated pointing and timing metadata. Return image products. Perform required engineering activities. | Compare imagery against reference before-images and verify flash–crater associations. Complete the approved acquisition and data-return plan before disposal. |
| Disposal | TBD. Science operations complete and disposal readiness confirmed. | Execute the approved disposal and passivation sequence. | Verify the end-of-life state and complete the science archive. Disposal plan and lunar debris-mitigation evidence remain open (SYS-009). |

The phase entry and exit conditions are proposed [TBR]. Confirm the detailed thresholds with the affected subsystems. The proposed sequence does not allocate unverified phase durations or specify additional spacecraft modes. The [six operating modes](operatingModes.md) apply within the mission phases. The phase and mode equipment states will provide the power and thermal case inputs.

## Subsystem interfaces

| Phase | Input needed for next activities |
|---|---|
| Launch and transfer | Launch and Deployment: separation and deployment sequence, transfer duration and trajectory. EPS, ADCS and Thermal: initial power, attitude and thermal conditions. |
| Lunar capture | Mission Analysis and Propulsion: capture approach, duration, burn plan and orbit insertion. |
| Commissioning | Payload, ADCS, EPS, Thermal, Telecom and OBDH: checkout activities, equipment states and readiness criteria. |
| Flash observation | Mission Analysis and ADCS: attitude and eclipse history (maximum 57 min per brief). Payload, EPS and Telecom: operating loads, calibration and contact schedule. ConOps: availability budget. |
| Orbit lowering and imaging checkout | Mission Analysis and Propulsion: transfer duration and manoeuvre plan. Payload and Thermal: imager readiness and event-camera idle conditions. |
| Crater imaging | Mission Analysis and ADCS: access, illumination, pointing and settling. EPS and Thermal: imaging loads and eclipse history (maximum 46 min). Telecom and OBDH: image data, storage and return schedule. |
| Disposal | Mission Analysis, Propulsion and Ground Segment: disposal trajectory, passivation and end-of-life verification. |

## Science operations

The proposed science operations function produces a target record from each validated flash. The [operational interfaces](operationalInterfaces.md) define the functional roles and products exchanged with Mission Operations and the ground station. The proposed minimum record contains an event ID, event time, location, localisation uncertainty and quality flags. Mission planning uses the record to schedule imaging. Image processing evaluates the after-image against the reference before-image, and the science team verifies each association against the report’s mission success criteria. The target-selection rule and operational ownership remain TBD.

## Architecture trade reference

| Option | Imaging path | Operational advantage | Operational constraint |
|---|---|---|---|
| A. Combined spacecraft | The same spacecraft lowers orbit and images the targets. | A single spacecraft and mission operations chain. | Imaging waits for orbit lowering and readiness. |
| C+I. Watcher and dedicated imager | The watcher stays in its observation orbit. Ground schedules validated targets for the dedicated imager. | Observation can continue during imaging. | Two spacecraft schedules and a target transfer must be coordinated. |
| C+ext. Watcher and external imaging | Ground requests imaging through the external provider. | Flight operations remain focused on observation. | Access, delivery delay and data acceptance depend on the provider. |

Architecture A is the working sizing selection. C+I and C+ext remain records of the earlier architecture comparison.

## Imaging schedule and pair verification

The current SYS-003 criterion is 880 sites [TBR], two frames per site within one month. Use the team brief's 37–55 day range for preliminary sizing. The [mission baseline](missionBaseline.md#imaging-schedule) records the acquisition rates. The one-month requirement remains open for reconciliation. One camera field of view covers the flash error region; the two frames describe acquisitions at the same site. Retain two acquisitions until the requirement wording is agreed.

Proposed responsibility for SYS-003 simulation: Mission Analysis supplies access and attitude geometry, ConOps assembles the schedule, and Payload, ADCS, Telecom and OBDH provide acquisition, settling, storage and downlink constraints. The team must confirm the verification owner.

The SYS-003 schedule records target coverage and acquisitions separately from verified science pairs. Include target access and illumination, coverage of the localisation uncertainty and availability of usable reference imagery. Pair acceptance follows MR-011 and MSC-007. If the returned imagery or association is inconclusive, record a candidate reacquisition or exclusion from the verified sample. Scheduling and disposition rules remain TBD.
