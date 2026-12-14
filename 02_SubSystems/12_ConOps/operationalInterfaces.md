# Operational interfaces and constraints

Proposed operational roles for Architecture A and report §§7.1–7.2. See the [mission baseline](missionBaseline.md), [equipment states](equipmentStates.md) and [imaging schedule](imagingSchedule.md). Ground segment staffing and assignments remain TBD.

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

**Figure 7.1b.** Data and command flow from flash detection to pair verification. Orbit lowering and imaging checkout precede the imaging window. The 37–55 day sizing range and two-acquisition workload are recorded in the [imaging schedule](imagingSchedule.md).

## Operational constraints and support

See [Scenario B.1](operationalScenarios.md#b1-nominal-flash-to-crater-sequence) for the corresponding timed sequence and the scheduling inputs that remain open.

- Mission Operations authorises command loads after spacecraft health and mode-readiness checks. Ground contact, payload readiness, illumination, pointing and thermal constraints limit the science windows.
- Engineering activities include station-keeping, momentum unloading, ephemeris updates and calibration. Schedule them within available windows. Record interruptions to valid observation against SYS-002 using the union of loss intervals in the [availability budget](availabilityBudget.md).
- Essential fault handling and safe-mode functions remain available during the no-contact interval specified by SYS-006. Ground staffing, contact coverage, escalation arrangements, command approval roles and science archive ownership are open support allocations.
- Launch services and disposal verification interfaces are defined with Launch and Deployment, Mission Analysis, Propulsion and Ground Segment. The end-of-life plan traces to SYS-009.

## Budget reconciliation

The preliminary [equipment states](equipmentStates.md) allocate functions by phase and mode. The [availability budget](availabilityBudget.md) assesses separate and concurrent communication sensitivities, and the [imaging schedule](imagingSchedule.md) provides acquisition and data-return workload. Confirm the allocations against the selected hardware and operating timeline.

| Budget or interface | Evidence returned to ConOps | Effect on operations |
|---|---|---|
| EPS | Phase/mode power, simultaneous loads, charge and discharge profiles, energy through eclipse and safe mode | Confirm powered states, allowable mode duration and recharge conditions |
| Thermal | Operating and survival temperatures, hot/cold predictions, heater peak power (W) and energy (Wh), thermal hardware sizing | Confirm warm-up, recovery, battery charging and mode inhibit conditions |
| Structures | Agreed axes, equipment geometry, panel properties, mounts, radiator faces and alignment allocation | Thermal returns radiator and heater envelope/mass and camera-to-tracker mount temperatures for CAD and STR-006 |
| Payload | Confirmed camera format, acquisition count, calibration, warm-up and power states | Confirm observation and imaging readiness, acquisition workload and calibration losses |
| ADCS | Pointing and settling limits, attitude changes and wheel unloading cadence | Confirm acquisition windows and whether communications can overlap science |
| Telecom, Ground and OBDH | Station, contact windows, achievable rate, link margin, onboard storage and backlog, outage recovery | Verify data return (SYS-011), imaging schedule (SYS-003) and valid concurrent science (SYS-002) |
| Mission Analysis | Phase timing, target access, contact geometry, attitude and eclipse history | Confirm timeline assumptions and governing cases |
| OBDH and affected subsystems | Fault detection, isolation, retry/reconfiguration and health checks | Confirm SYS-008 autonomous recovery and release criteria |

Budget reconciliation remains open. Revise any mode or timeline entry that exceeds an agreed limit before verifying §7.2.
