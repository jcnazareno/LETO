# Appendix B — Operational scenarios

## B.1 Nominal flash-to-crater sequence

Reference case A uses the combined spacecraft. T₀ is the time of a flash recorded during a valid observation window. Δ terms are elapsed times from T₀ and remain to be determined from the contact, transfer and imaging schedules. Each milestone depends on completion of the preceding operation. The sequence covers one target.

| Time | Spacecraft or environment event | Operator activity and exit evidence |
|---|---|---|
| T₀ | An impact flash occurs within the dark lunar area being observed. The payload records event, timing and attitude data. | The event is buffered on board with the metadata required for validation. |
| T₀ + Δcontact | A permitted ground contact opens and the spacecraft downlinks the event record. | Ground receives a complete record and routes it to Science Operations. |
| T₀ + Δvalidation | Ground processing establishes the flash location and uncertainty. | Science Operations accepts the event and adds it to the imaging target catalogue. |
| T₀ + Δplan | Mission planning identifies viable post-transfer imaging passes with suitable illumination and pointing. | Mission Operations approves a target and acquisition window subject to storage, power and thermal constraints. |
| T₀ + Δready | The spacecraft reaches the imaging orbit and completes readiness checks. | Mission Operations confirms the orbit and payload state and updates or releases the imaging commands. |
| T₀ + Δimage | The scheduled access window opens. The spacecraft points, settles and collects the image pair. | Acquisition metadata and quality checks support acceptance of the observation. |
| T₀ + Δreturn | A subsequent ground contact returns the image products. | Image processing checks data completeness and registers the images against earlier imagery. |
| T₀ + Δpair | Science validation assesses the fresh crater and flash association. | The verified pair and its supporting record enter the science archive if the mission criteria are met. |

The schedule inputs are contact opportunities, event validation latency, the orbit-lowering plan, target visibility and illumination, spacecraft settling, image storage and downlink, and image review turnaround. The SYS-003 schedule must test the set of targets across the imaging phase. The elapsed time for one target depends on its event date and acquisition opportunities.
