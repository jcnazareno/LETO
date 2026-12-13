# Mission baseline

Phase B sizing inputs for the mission sequence, equipment states and subsystem budgets in report §§7.1–7.2 and 9.2. The [12 December team brief][brief] defines the combined spacecraft (1xA) as the working architecture for the subsystem design.

## Inputs and traceability

| Source | Role |
|---|---|
| [12 December team brief][brief] | Working sizing inputs. The brief gives ranges spanning the 9 December fast run and the 12 December full-fidelity run, and identifies the latter as the newer baseline. |
| [Phase B system requirements][sys] | Working verification criteria. Retain TBR values and record approved changes in report §4.2. |
| [Spacecraft layout sketch][sketch] | Illustrative layout supplied separately by the team. The sketch represents the earlier 2,700/180 km configuration with eight event-camera heads and the GMAX3265 imager. Dimensions and sizing estimates are provisional. |
| [Submitted SRR](../../00_OrganizationalMatters/LETO_SystemRequirementsReport/LETO__SRR.pdf) and midterm pitch | Historical mission and requirement values. |

Use the team brief for current sizing. Select the governing end of each range for the quantity being assessed and evaluate both ends where the governing case depends on the operating conditions. Combinations of independent extrema are sensitivity cases. The full 12 December input record remains to be reconciled with the briefing ranges.

## Mission and orbit inputs

| Quantity | Working value | Sizing condition |
|---|---|---|
| Architecture | One combined watcher/imager | A |
| Observation orbit | Circular polar, 2,700–2,800 km | Both altitudes |
| Imaging orbit | Circular polar, 130–180 km | Both altitudes |
| Observation duration | 3.6–3.7 years | 3.7 years for accumulated observation loads. Evaluate both for yield and availability. |
| Imaging duration | 0.10–0.15 years (approx. 37–55 days) | 37 days for daily acquisition and data demand. 55 days for endurance. |
| Observation orbit period | 7.4–7.6 h | Both ends for orbit-average energy |
| Imaging orbit period | 2.0–2.1 h | Both ends for orbit-average energy |
| Longest observation eclipse | 57 min | Eclipse energy case |
| Longest imaging eclipse | 45–46 min | 46 min for eclipse energy |
| Dry mass | 98–113 kg | 113 kg for high-mass sensitivity |
| Wet mass | 165–180 kg | 180 kg for high-mass sensitivity |
| EOL power sizing | 3.8 years | Confirm against the mission timeline |
| Safe-mode endurance | At least 7 days [TBR] without ground contact | 168 h (SYS-006) |

Thermal exposure depends on geometry, attitude, illumination and surface properties. At equal lunar radiance and nadir orientation, the lower altitude gives the greater incident lunar IR. Evaluate both altitude endpoints with the applicable hot and cold conditions.

## Equipment inputs

| Equipment | Working value | Input or decision needed |
|---|---|---|
| Event-camera heads | 6–8 IMX636 heads, 1 W per head | Payload: confirm head count and mode dissipation. Evaluate 6 W and 8 W total loads. |
| Crater imager | GSENSE6060BSI in the 12 December run, approx. 8 W while imaging (assumed) | Payload: confirm assembly dissipation and temperature limits. |
| Flight computer | Proposed RT PolarFire FPGA and GR740, 23 W while observing with eight heads (20% margin included). Camera processor off during imaging. | OBDH and Payload: confirm hardware, heat split and mode loads. |
| Reaction wheels | Four RWP500-class wheels, 2 W each observing, 4 W each imaging, 25 W peak per wheel | ADCS: confirm 8 W and 16 W nominal totals and concurrent slew loads. |
| Star trackers | Three ST-16RT2, 0.5 W each | ADCS: confirm mode states and heat split (1.5 W if all powered). |
| Attitude thruster valves | Eight thrusters, 8–13 W per active valve | Propulsion and ADCS: confirm active valve count and firing duration. Use 13 W per valve for peak load. |
| Sun sensors and IMU | Selection and sizing TBD | ADCS: confirm geometry and power. |
| Battery | Sketch: 400 Wh Li-ion | EPS: select pack, confirm geometry, dissipation and charge, discharge and survival limits. |
| Solar arrays | Sketch: two 0.70 × 0.80 m wings (1.12 m² total), approx. 260 W EOL generation | EPS and Structures: confirm array sizing, geometry, coatings, orientation and efficiency. |
| High-gain antenna | Sketch: 0.30 m X-band dish, two-axis gimbal | Telecom: select antenna. Structures and ADCS: confirm mounting, gimbal and pointing. |
| Transmitting equipment | Sketch: approx. 45 W during transmission (listed against the antenna) | Telecom: confirm transmitter and amplifier selection, electrical load and RF output. |
| Low-gain antennas | Sketch: two X-band patches on ±Z | Telecom and Structures: confirm selection and placement. |
| PCDU and radio | Sketch: approx. 15 W combined | EPS and Telecom: confirm individual loads and avoid overlap with the transmitting equipment estimate. |
| Spacecraft power, observation | Sketch: approx. 125 W | EPS: reconcile the per-mode power budget. |

Electrical loads feed the EPS budget. Confirm dissipated heat, exported energy, standby loads and margin treatment before assigning thermal node inputs.

## Layout inputs

| Item | Sketch value | Interface |
|---|---|---|
| Bus envelope | 0.80 × 0.80 × 0.90 m | Structures: confirm dimensions, panel material and thickness. Radiator areas TBD. |
| Camera mounting | Moon-facing top deck (+Z) | Payload and Structures: confirm mount footprints, orientation and baffles. |
| Flight computer | 200 × 160 × 120 mm (also in team brief), lower bay | OBDH and Structures: confirm enclosure and thermal path. |
| Propellant tanks | Four spherical tanks, Ø312 mm, 15.9 L each. MMH/MON-3 illustrated. | Propulsion and Structures: confirm propellant, selection, geometry and limits. |
| Helium tank | Ø160 mm | Propulsion and Structures: confirm sizing and mounting. |
| Reaction wheel positions | Four wheels near centre of mass, 100 mm offset | ADCS and Structures: confirm mounts. |
| Solar-wing envelope | 0.70 × 0.80 m each | EPS and Structures: confirm deployment and interfaces. |
| Crater imager envelope | Ø150 × 360 mm | Payload and Structures: revise for the newer optics. |

Use these dimensions for preliminary layout only. Confirm selected component dimensions, panel geometry, coatings and conductances before passive thermal sizing.

## Requirement reconciliation

| ID | Phase B working requirement | Sizing and verification |
|---|---|---|
| SYS-001 | At least 3.8 years [TBR] after launch | Establish launch-to-EOL timeline. |
| SYS-002 | At least 70% [TBR] availability during 3.7 years of observation | Availability budget for 3.7 years and 3.6-year sensitivity. |
| SYS-003 | Capacity for 880 sites [TBR], two frames per site within one month | Use 37–55 days for preliminary sizing. Reconcile the one-month criterion before verification. |
| SYS-005 | Six operating modes [TBR] | See [operating modes](operatingModes.md). Confirm states and transitions for 1xA. |
| SYS-006 | At least seven days [TBR] in safe mode without ground contact | Joint Thermal and EPS case with agreed attitude and eclipse/recharge history. |
| SYS-007 | Radiation exposure over 3.7 years [TBR], dose margin 2 [TBR] | Reconcile with the lifetime requirement and actual timeline. |
| SYS-008 | Autonomous recovery from specified electronic faults | Define recovery logic and readiness criteria. |

### Observation availability

At 365.25 days/year, the available SYS-002 loss allowances are:

| Observation phase | Phase time | Maximum unavailable time at 70% |
|---|---:|---:|
| 3.6 years | 31,557.6 h | 9,467.28 h |
| 3.7 years (SYS-002) | 32,434.2 h | 9,730.26 h |

Estimate operational losses from the [availability budget](availabilityBudget.md) using the applicable phase duration.

### Imaging schedule

SYS-003 gives 880 sites [TBR] and two acquisitions per site (1,760 images). Use the rounded briefing duration for preliminary schedule and data sizing.

| Imaging phase | Average sites/day | Average images/day |
|---|---:|---:|
| 37 days | 23.78 | 47.57 |
| 55 days | 16.00 | 32.00 |

Use the shorter duration for daily acquisition and downlink sizing. The exact year fractions are 36.525 and 54.7875 days, giving 48.19 and 32.12 images/day for calculations using years. The one-month criterion remains open for SYS-003 verification. One camera field of view covers the flash error region. Retain two acquisitions per site until the requirement wording is agreed. Check the target schedule against orbital access, illumination, settling, storage and downlink constraints.

### Mission duration

Independent endpoint combinations give 3.70–3.85 years of science phases. At a 3.8-year total, the extremes leave 0.10 years for other phases or exceed the total by 0.05 years before those phases. SYS-001 gives a minimum lifetime. Establish a consistent timeline with launch and transfer, lunar capture, commissioning, orbit lowering and imaging checkout, and disposal before finalising the lifetime, radiation and EOL power budgets.

## Open interfaces

- Mission Analysis: confirm the full 12 December configuration and phase durations.
- Systems and Payload: reconcile the one-month imaging criterion with the 37–55 day sizing range and clarify acquisition count.
- ConOps and affected subsystems: establish equipment states, attitude, eclipse and recharge history, and communication concurrency.
- Subsystem owners: confirm selected hardware geometry, dissipation and applicable temperature limits.
- EPS, Structures and Telecom: reconcile the phase timeline and sizing inputs for the 16 December CAD, power and link budget deliverables.

[brief]: https://github.com/jcnazareno/LETO/blob/jc/00_OrganizationalMatters/LETO_Meetings/LETO_MissedMeetings/LETO%201xA%20team%20brief.md
[sys]: ../../00_OrganizationalMatters/LETO_SystemRequirements/systemRequirements.xlsx
[sketch]: references/spacecraftLayoutReference.png
