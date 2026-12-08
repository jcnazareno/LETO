# Flash-observation availability budget

SYS-002 is verified by an availability budget. The submitted SRR specified 35% [TBR]. The intermediate report and the Phase B requirements workbook used for this draft specify 70% [TBR] over the 2.5-year observation phase. At 365.25 days per year the phase is 21,915 h and the maximum unavailable time at the working threshold is 6,574.5 h.

| Budget item | Contribution (h) or availability (%) | Data needed |
|---|---:|---|
| Manoeuvres | TBD | Counts, burn durations and intervals when valid observation is inhibited before and after each burn |
| Momentum unloading | TBD | Unloading cadence and observation interruption per event |
| Calibration | TBD | Calibration cadence, duration and interruption to valid science |
| Communication | TBD | Contacts, transmit duration, slew time and the overlap with valid flash observation |
| Safe-mode recovery | TBD | Fault, isolation, reconfiguration and recovery scenarios. Count time until valid observation resumes. |
| Total unavailable time | TBD | Duration of the union of loss intervals within the observation phase |
| Availability | TBD | 1 − total unavailable time / 21,915 h |

The allowance sets the maximum loss at the 70% target. Use an operating schedule or a justified time-loss model to estimate the five losses. Count overlapping intervals once.

## Communication sensitivity

The submitted SRR §4 Appendix, C: Estimated Power Budget, uses a 25% X-band transmitter duty assumption for its power calculation. If the transmitter operated for 25% of the entire observation phase and every transmitting hour displaced valid observation, the associated loss would be 5,478.75 h, or 83.3% of the allowable downtime. The remaining allowance would be 1,095.75 h before the other losses. This calculation provides neither a contact-time estimate nor a verified downtime bound. Actual communication downtime depends on the contact schedule and whether power, pointing and data handling permit valid observation during downlink.

## Mission Analysis and SYS-002 interpretation

Mission Analysis uses availability as a verified-pair yield input. The [orbit trade](../09_MissionAnalysis/orbit_trade_explorer/README.md) uses 0.70 as a modelling assumption for the working case. Use the schedule estimate to update or bound the S14 availability factor only after confirming that both use the same time basis, loss categories and treatment of geometric coverage.

**Proposed interpretation of SYS-002 [TBR].** Charge downtime to the five operational loss categories in the table. Lunar illumination and the emission-angle limit determine geometric coverage in Mission Analysis. Keep them out of the operational loss budget so the yield model accounts for them once. For simultaneous communications and observation, charge only the time during which downlink prevents valid observation under the agreed pointing, power, payload and data criteria. Use the same convention in the schedule and yield model, and record any approved clarification in report §4.2.
