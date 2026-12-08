# Mission sequence

## SRR reference architecture

The sequence below describes architecture A, the combined spacecraft. The submitted SRR gives a 2.5-year observation phase and a six-month imaging phase in SYS-002 and SYS-003. The intermediate report and Phase B system requirements workbook retain those durations. The operational order is a proposed definition for §7.1. Detailed planning, phase durations outside science and acceptance criteria remain TBD.

## Mission timeline and duration verification

Figure 7.1a shows the SRR reference sequence. Blocks represent phase order. Dates and non-science durations remain TBD.

```mermaid
flowchart LR
    CO["Launch, transfer and commissioning — Duration TBD"] --> OBS["Flash observation — 2.5 years"]
    OBS --> TR["Orbit lowering and imaging checkout — Duration TBD"]
    TR --> IMG["Crater imaging — 0.5 years"]
    IMG --> EOL["End of life — Duration TBD"]
```

**Figure 7.1a.** Reference sequence for a combined spacecraft, with working science phase durations.

**SYS-001 (A: mission timeline).** The combined spacecraft shall operate for at least 3.5 years [TBR] after launch. The two named science phases total 3.0 years. A schedule ending at exactly 3.5 years leaves 0.5 years for all other phases combined. Closure requires a dated timeline with the actual transfer, commissioning, orbit lowering, imaging checkout and end-of-life intervals, and a consistent definition of the operational end point. A longer schedule changes the duration-dependent budget inputs.

**SYS-007 interface.** Provide the dated phase and orbit history to the radiation analysis. The current requirement uses 3.5 years [TBR] and a dose design margin of 2 [TBR]. The radiation analysis must reconcile the selected timeline with those inputs.

| Phase | Spacecraft activity | Ground activity and phase exit |
|---|---|---|
| Deployment and commissioning, duration TBD (SYS-004 interface) | Establish communications, attitude and power-positive operation. Check navigation, timing and payload readiness. | Confirm spacecraft health and approve entry into observation. Launch-provider constraints and their verification remain with the Launch and Deployment and Structures work. |
| Flash observation, 2.5 years | Detect and time-tag candidate lunar flashes. Record the event data and associated attitude and timing information. Calibrate and downlink according to the operations schedule. | Validate and localise candidate events. Convert validated locations and their uncertainties into imaging targets. |
| Transfer and imaging checkout, duration TBD | Execute the approved orbit-lowering sequence and prepare the crater camera. | Verify the new orbit and camera readiness. Schedule targets using orbit access, illumination and the applicable imaging constraints. |
| Crater imaging, six months | Acquire scheduled images and associated pointing and timing metadata. Downlink the image products. | Compare the images with archived reference imagery and verify the association of each fresh crater with the corresponding flash. |
| End of life, duration TBD (SYS-009) | Execute the approved disposal and passivation sequence. | Verify the end-of-life state and complete the science archive. Disposal plan and lunar debris-mitigation evidence TBD. See the Phase B report SYS-009. |

## Science operations

The proposed science operations function produces a target record from each validated flash. The [operational interfaces](operationalInterfaces.md) define the functional roles and products exchanged with Mission Operations and the ground station. The proposed minimum record contains an event ID, event time, location, localisation uncertainty and quality flags. Mission planning uses the record to schedule imaging. Image processing evaluates the after-image against the reference before-image, and the science team verifies each association against the report’s mission success criteria. The target-selection rule and operational ownership remain TBD.

## Architecture alternatives

| Option | Imaging path | Operational advantage | Operational constraint |
|---|---|---|---|
| A. Combined spacecraft | The same spacecraft lowers orbit and images the targets. | A single spacecraft and mission operations chain. | Imaging waits for orbit lowering and readiness. |
| C+I. Watcher and dedicated imager | The watcher stays in its observation orbit. Ground schedules validated targets for the dedicated imager. | Observation can continue during imaging. | Two spacecraft schedules and a target transfer must be coordinated. |
| C+ext. Watcher and external imaging | Ground requests imaging through the external provider. | Flight operations remain focused on observation. | Access, delivery delay and data acceptance depend on the provider. |

Architecture A is the submitted SRR reference for the detailed sequence. The pitch trade shows C+I with higher median pair yield and lower wet mass, while A has lower estimated cost. The §7.1 sequence and §7.2 transitions require revision for separate spacecraft if C+I is selected.

The §7.1 sequence and the SYS-003 imaging schedule require reconciliation after architecture selection. The submitted SRR, intermediate report and Phase B system requirements workbook share the SYS-003 working criterion of 880 sites [TBR], two frames per site within six months. The pitch crater-imager slide states one frame per site. Confirm whether that describes target coverage within one frame or a proposed change to the number of acquisitions. Retain the SYS-003 requirement until an update is approved. The schedule requires access windows, pointing and settling time, image size, storage and downlink.

Proposed responsibility for SYS-003 simulation: Mission Analysis supplies access and attitude geometry, ConOps assembles the schedule, and Payload, ADCS, Telecom and OBDH provide acquisition, settling, storage and downlink constraints. The team must confirm the verification owner.

The SYS-003 schedule records target coverage and acquisitions separately from verified science pairs. Include target access and illumination, coverage of the localisation uncertainty and availability of usable reference imagery. Pair acceptance follows MR-011 and MSC-007. If the returned imagery or association is inconclusive, record a candidate reacquisition or exclusion from the verified sample. Scheduling and disposition rules remain TBD.
