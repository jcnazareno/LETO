# Appendix B — Operational scenarios

## B.1 Nominal flash-to-crater sequence

Architecture A uses the combined spacecraft for observation and subsequent crater imaging. T₀ is the time of a flash recorded during a valid observation window. Δ terms are elapsed times from T₀ and remain to be determined from the contact, transfer and imaging schedules. Each milestone depends on completion of the preceding operation. The sequence covers one target. The elapsed times remain TBD; see [mission sequence](missionSequence.md) and [imaging schedule](imagingSchedule.md).

| Time | Spacecraft or environment event | Operator activity and exit evidence |
|---|---|---|
| T₀ | An impact flash occurs within the dark lunar area being observed. The payload records event, timing and attitude data. | The event is buffered on board with the metadata required for validation. |
| T₀ + Δcontact | A permitted ground contact opens and the spacecraft downlinks the event record. | Ground receives a complete record and routes it to Science Operations. |
| T₀ + Δvalidation | Ground processing establishes the flash location and uncertainty. | Science Operations accepts the event and adds it to the imaging target catalogue. |
| T₀ + Δplan | Mission planning identifies viable post-transfer imaging passes with suitable illumination and pointing. | Mission Operations approves a target and acquisition window subject to storage, power and thermal constraints. |
| T₀ + Δready | The spacecraft reaches the imaging orbit and completes readiness checks. | Mission Operations confirms the orbit and payload state and updates or releases the imaging commands. |
| T₀ + Δimage | The scheduled access window opens. The spacecraft points, settles and acquires the two images per site under the working SYS-003 criterion. Use a further access window if required. | Acquisition metadata and quality checks support acceptance of the observation. |
| T₀ + Δreturn | One or more subsequent ground contacts return the image products. | Image processing checks data completeness and registers the images against earlier imagery. |
| T₀ + Δpair | Science validation assesses the fresh crater and flash association. | Accept only a single new confirmable crater in the 95% flash error region (MR-011, MSC-007). Archive the verified pair and supporting record. |

The schedule inputs are contact opportunities, event validation latency, the orbit-lowering plan, target visibility and illumination, spacecraft settling, image storage and downlink, and image review turnaround. The SYS-003 schedule must test the target set over the 37–55 day sizing range and reconcile the one-month verification criterion. Use two acquisitions per site pending wording clarification. The elapsed time for one target depends on its event date and acquisition opportunities.


## B.2 Communication during observation

A scheduled contact may interrupt valid observation or take place concurrently [TBR]. Apply the [equipment states](equipmentStates.md) and [availability budget](availabilityBudget.md).

| Event | Separate contact | Concurrent contact |
|---|---|---|
| Contact preparation | Suspend acquisition as required for pointing and link readiness. | Maintain valid science if readiness and pointing criteria are satisfied. |
| Data return | Transmit buffered data and housekeeping. | Continue science and transmit buffered data subject to subsystem constraints. |
| Contact exit | Restore observation attitude, readiness and acquisition. | Confirm retained science validity and normal equipment state. |
| Availability | Record interruption until valid science resumes. | Record intervals where contact prevents valid science. |

Confirm the contact duration, equipment load, data handling and readiness conditions with the applicable subsystems.

## B.3 Safe-mode endurance and recovery

The [operating modes](operatingModes.md) define the proposed fault handling and equipment states. SYS-006 requires at least seven days [TBR] without ground contact; SYS-008 requires autonomous recovery from specified electronic faults.

| Event | Spacecraft activity | Evidence needed |
|---|---|---|
| Protection trigger | Enter Safe, retain current phase information and shed nonessential loads. | Fault identification and protected state. |
| No-contact endurance | Maintain essential power, attitude, housekeeping and survival thermal functions. | Joint EPS and Thermal timeline including eclipses, charging conditions, equipment temperatures and heater demand. |
| Recovery | Execute authorised isolation, reset or reconfiguration and health checks. | Approved retry and readiness logic (SYS-008). |
| Resume phase activity | Return to an authorised mode when applicable health, energy, attitude and thermal criteria are met. | Record the interruption until valid observation resumes, if in the observation phase. |

SYS-006 sets the 168 h endurance condition. Fault occurrence, recovery duration and readiness thresholds remain TBD.
