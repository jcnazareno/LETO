# Flash-observation availability budget

SYS-002 is verified by an availability budget (A). The [Phase B system requirements][sys] specify at least 70% [TBR] availability during 3.7 years of observation. The [12 December team brief][brief] gives 3.6–3.7 years for preliminary sizing under Architecture A. See the [mission baseline](missionBaseline.md), [mission sequence](missionSequence.md), [operating modes](operatingModes.md) and [equipment states](equipmentStates.md).

## Time allowance

At 365.25 days/year, the maximum operational loss at the 70% target is 30% of the observation phase.

| Case | Observation duration | Phase time (h) | Minimum available time (h) | Maximum unavailable time (h) |
|---|---:|---:|---:|---:|
| SYS-002 requirement | 3.7 years | 32,434.2 | 22,703.94 | 9,730.26 |
| Briefing sensitivity | 3.6 years | 31,557.6 | 22,090.32 | 9,467.28 |

The 3.7-year case follows SYS-002. For a fixed absolute loss, the 3.6-year sensitivity gives the smaller allowance. The submitted SRR specified 35% [TBR] over 2.5 years; it remains the historical reference.

## Availability calculation

For observation duration $T$ and operational loss interval sets $I_j$ clipped to that phase,

$$
T_{\mathrm{loss}}=\left|\bigcup_j I_j\right|,
\qquad
A=1-\frac{T_{\mathrm{loss}}}{T}.
$$

Use the union of unavailable intervals to avoid double counting overlapping activities. Count the time from interruption until valid observation resumes, including applicable pointing, settling, temperature readiness and restart intervals. Simultaneous activity is credited only while the observation criteria are met.

| Loss category (SYS-002) | Contribution (h) | Input required |
|---|---:|---|
| Manoeuvres | TBD | Mission Analysis, Propulsion and ADCS: observation-phase manoeuvre dates, duration and readiness interruptions. Exclude transfer and lowering outside the observation phase. |
| Momentum unloading | TBD | ADCS: scheduled unloading events, acquisition interruption and recovery per event. |
| Calibration | TBD | Payload and ADCS: calibration frequency, duration, valid-observation interruption and warm-up/settling conditions. |
| Communication | TBD | Telecom, Ground, OBDH, ADCS and EPS: contact schedule, transmission, pointing and recovery times; concurrent observation feasibility. See screening cases below. |
| Safe-mode recovery | TBD | OBDH, EPS, ADCS, Thermal and ConOps: fault scenarios, occurrence estimate, interruption and recovery durations. |
| Total unavailable time | TBD | Union of applicable intervals. |
| Availability | TBD | $1-T_{\mathrm{loss}}/T$. Compare with 70% [TBR]. |

Record start and end times for each loss interval. Where only cadence and duration are available, estimate event count × interruption duration. The overlap correction remains open pending the dated schedule. Event rates and interruption durations remain TBD.

ADC-007 in the ADCS pitch appendix gives an unloading cadence no more frequent than once per seven days [TBD]. This is a candidate requirement, with actual event count and duration open. SYS-006 requires seven-day no-contact endurance [TBR]; it does not specify the duration or frequency of a safe-mode recovery event.

## Communication sensitivity

The [team brief][brief] gives observation starting values from the 9 December run: 0.03 Gbit/day payload data and 0.50 Gbit/day assumed housekeeping/calibration, giving 0.53 Gbit/day total. The [orbit trade calculation reference][calc] gives a working daily downlink capacity of 23.04 Gbit/day from 2 Mbit/s, 4 h/day and 80% efficiency. These are starting assumptions for the link budget; confirm ground station, contact windows, data generation and feasible rate with Telecom and OBDH.

At effective rate $R_{\mathrm{eff}} = 2\times 0.80=1.6$ Mbit/s, the ideal daily data transfer duration is

$$
t_{\mathrm{tx}}=\frac{0.53\times 10^3}{1.6}=331.25\ \mathrm{s/day}\approx5.52\ \mathrm{min/day}.
$$

This transfer estimate excludes setup, slew, readiness, contact fragmentation and reserve. Link rate and contact feasibility remain [TBR].

| Communication case | Assumption | 3.7-year loss (h) | 3.6-year loss (h) |
|---|---|---:|---:|
| Data-volume transfer only | Entire calculated transmit time displaces valid observation each day | 124.35 | 120.99 |
| Full contact interruption | Entire assumed 4 h/day contact displaces valid observation each day | 5,405.70 | 5,259.60 |
| Fully concurrent | Valid observation continues throughout contact, including applicable transitions | 0.00 | 0.00 |

The full-contact sensitivity uses the assumed contact duration; actual contacts and transition times remain TBD. Zero loss requires the concurrent equipment state, pointing, payload performance, data, power and thermal criteria to be met. Compute the communication loss from the agreed schedule.

| Case | Communication-only availability (%) | Remaining 3.7-year loss allowance (h) | Remaining 3.6-year loss allowance (h) |
|---|---:|---:|---:|
| Data-volume transfer only | 99.62 | 9,605.91 | 9,346.29 |
| Full contact interruption | 83.33 | 4,324.56 | 4,207.68 |
| Fully concurrent | 100.00 | 9,730.26 | 9,467.28 |

The remaining allowance covers the other operational losses, including transition times omitted by the communication sensitivities. SYS-002 verification remains open.

## Proposed scheduling cases

Use separate and concurrent communication schedules as defined in [equipment states](equipmentStates.md). For separate contacts record loss from observation interruption through readiness for resumed acquisition. For concurrent contacts record any intervals where science is invalid due to pointing, power, temperature or data constraints. Compare the resulting loss budgets against the 3.7-year requirement and 3.6-year sensitivity. The contact and imaging schedule supplies the dates and applicable intervals.

## Mission Analysis and SYS-002 interpretation

Mission Analysis uses availability as a verified-pair yield input. The [orbit trade](../09_MissionAnalysis/orbit_trade_explorer/README.md) uses 0.70 as a modelling assumption. Use the schedule estimate to update or bound the S14 availability factor only after confirming that both use the same time basis, loss categories and treatment of geometric coverage.

**Proposed interpretation of SYS-002 [TBR].** Charge downtime to the five operational loss categories. Lunar illumination and emission-angle limits determine geometric coverage in Mission Analysis. Keep geometric exclusions out of the operational loss budget so the yield model accounts for them once. Confirm how operational interruptions overlapping those exclusions are treated before replacing the S14 factor. Record the approved convention in report §4.2.

## Open interfaces and verification

- Mission Analysis and ADCS: observation-window history, manoeuvre and unloading schedule, associated pointing and settling intervals.
- Payload: calibration schedule, valid detection conditions and readiness after interruption.
- Telecom, Ground and OBDH: validate 0.53 Gbit/day input, effective rate, contact opportunities, storage, and contact-associated interruptions.
- EPS and Thermal: power and temperature readiness during separate and concurrent contact and after eclipse.
- OBDH and Systems: fault occurrence/recovery model, safe-mode release criteria and agreed availability definition.

Complete the dated loss schedule and evaluate the union of interruptions against the SYS-002 target. Review coverage treatment with Mission Analysis before updating predicted science yield.

[sys]: ../../00_OrganizationalMatters/LETO_SystemRequirements/systemRequirements.xlsx
[brief]: https://github.com/jcnazareno/LETO/blob/jc/00_OrganizationalMatters/LETO_Meetings/LETO_MissedMeetings/LETO%201xA%20team%20brief.md
[calc]: ../09_MissionAnalysis/orbit_trade_explorer/CALCULATIONS.md
