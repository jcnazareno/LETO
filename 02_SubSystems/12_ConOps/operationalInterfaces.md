# Operational interfaces and constraints

Proposed operational roles for report §§7.1–7.2. Ground segment staffing and assignments remain TBD.

## Roles and products

| Function | Operational output | Receiving function |
|---|---|---|
| Ground station and network operations | Received science, navigation and housekeeping telemetry. Uplink and contact status. | Mission Operations |
| Mission Operations | Contact and command schedule, spacecraft health status, delivered telemetry and approved command products | Ground station, Flight Dynamics and Science Operations |
| Flight Dynamics and mission planning | Orbit and target-access predictions, manoeuvre plan and imaging schedule | Mission Operations and Science Operations |
| Science Operations | Validated event catalogue with localisation uncertainties and a ranked target list | Flight Dynamics and mission planning |
| Image processing and science validation | Registered before/after imagery and verified flash–crater pairs | Science Operations and science archive |

## Functional flow

Figure 7.1b shows a nominal operational scenario for the combined spacecraft. Lunar darkness bounds flash observation. Target illumination and orbital access bound crater imaging. Items with invalid timing, localisation or image quality remain outside the verified sample pending review.

```mermaid
flowchart TD
    EVT["Spacecraft records flash, attitude and time"] --> DL["Ground receives and routes event data"]
    DL --> VAL["Science Operations validates and localises"]
    VAL --> PLAN["Mission planning schedules crater imaging"]
    PLAN --> CMD["Mission Operations releases imaging commands"]
    CMD --> IMG["Spacecraft images target and downlinks data"]
    IMG --> PAIR["Science validation checks before/after imagery and confirms pair"]
```

**Figure 7.1b.** Data and command flow from flash detection to pair verification. Architecture A adds orbit lowering and imaging checkout before the imaging window opens.

## Operational constraints and support

See [Scenario B.1](operationalScenarios.md#b1-nominal-flash-to-crater-sequence) for the corresponding timed sequence and the scheduling inputs that remain open.

- Mission Operations authorises command loads after spacecraft health and mode-readiness checks. Ground contact, payload readiness, illumination, pointing and thermal constraints limit the science windows.
- Engineering activities include station-keeping, momentum unloading, ephemeris updates and calibration. Schedule them within available windows. Record interruptions to valid observation against SYS-002 using the union of loss intervals.
- Essential fault handling and safe-mode functions remain available during the no-contact interval specified by SYS-006. Ground staffing, contact coverage, escalation arrangements, command approval roles and science archive ownership are open support allocations.
- Launch services and disposal verification interfaces are defined with Launch and Deployment, Mission Analysis, Propulsion and Ground Segment. The end-of-life plan traces to SYS-009.

## Budget reconciliation

| Budget or interface | Evidence returned to ConOps | Effect on operations |
|---|---|---|
| EPS | Mode power, simultaneous loads and energy through eclipse and safe mode | Confirm powered states, allowable mode durations and transition margins |
| Thermal | Hardware temperature limits, predicted temperature excursions, and heater peak W and Wh | Confirm warm-up, recovery and mode inhibit conditions |
| ADCS | Pointing and settling limits, attitude changes and wheel unloading cadence | Confirm acquisition windows and whether communications can overlap science |
| Telecom and OBDH | Contact time, valid data rate, storage occupancy and outage recovery | Confirm scheduling feasibility, concurrent downlink and valid science under SYS-002 |
| Mission Analysis | Phase timing, contact geometry, eclipse and manoeuvre history | Confirm timeline assumptions and governing cases |

The submitted SRR specifies sufficient communications for commanding, health monitoring, navigation and science return under SYS-011. The [Phase B system workbook](../../00_OrganizationalMatters/LETO_SystemRequirements/systemRequirements.xlsx) leaves a numeric capacity blank in the phrase `of Gbps/day` and names all collected crater images plus flash-localisation and characterisation data. Derive a daily data volume in Gbit/day and an in-contact throughput in Mbit/s using the product list, contact time and link efficiency. Include the imaging phase and outage recovery in the link and buffer checks.

Budget reconciliation remains open. Revise any mode or timeline entry that exceeds an agreed limit before verifying §7.2.
