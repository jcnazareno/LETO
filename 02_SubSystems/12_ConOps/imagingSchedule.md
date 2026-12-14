# Imaging schedule and communication

Preliminary imaging and data-return sizing for Architecture A (SYS-003, SYS-011). See the [mission baseline](missionBaseline.md), [mission sequence](missionSequence.md), [equipment states](equipmentStates.md) and [availability budget](availabilityBudget.md). SYS-003 schedule verification (S), target access, link performance and storage remain open.

## Inputs and traceability

| Input | Working value | Basis |
|---|---|---|
| Imaging duration | 0.10–0.15 years (approx. 37–55 days) | [12 December team brief][brief]; use rounded days for preliminary sizing |
| Imaging orbit | 130–180 km, circular polar; period 2.0–2.1 h | Team brief |
| Site capacity | 880 sites [TBR], two acquisitions/site | [SYS-003][sys]; one-month requirement remains open for reconciliation with 37–55 days |
| Detector | GSENSE6060BSI, 6,144 × 6,144 pixels | 12 December run as reported in team brief |
| Image footprint | Approx. 4.5 × 4.5 km in newer configuration | Team brief |
| Image product | Full-frame sensitivity, two acquisitions per site | SYS-003 and MR-006 / MR-009 / MR-010 interfaces. Crop and compression remain [TBR]. |
| Data depth and compression | 12 bits/image pixel, compression 2:1 | [Orbit trade assumptions][assumptions]; model starting values, not a confirmed detector format |
| Effective bits per site pixel | 12 for two 2:1-compressed images; 24 for two uncompressed images | Derived conditional cases from the above. The model's 6-bit default already includes repeat count for one compressed image. |
| Observation payload data | 0.03 Gbit/day | 9 December starting value in team brief |
| Imaging payload data | 2.9 Gbit/day for one image per site | 9 December starting value in team brief; older detector and acquisition basis |
| Housekeeping and calibration | 0.50 Gbit/day | Team brief, assumed |
| Downlink | 2 Mbit/s, 80% efficiency, 4 h/day; 23.04 Gbit/day usable | [Orbit trade calculation reference][calc]; starting link assumption |
| Pointing capacity | 720 sites/day, six useful hours/day at 30 s/site | Orbit trade calculation reference; preliminary capacity parameter |

Use 37 days for the daily acquisition and downlink sizing case and 55 days for endurance sensitivity. The one-month SYS-003 criterion remains open for reconciliation. Retain two acquisitions per site pending clarification; one frame covers the flash error region.

## Acquisition schedule

The 880-site allocation gives 1,760 images for two acquisitions per site.

| Imaging phase | Average sites/day | Average images/day | Approx. orbit count/day |
|---|---:|---:|---:|
| 37 days | 23.78 | 47.57 | 11.43–12.00 |
| 55 days | 16.00 | 32.00 | 11.43–12.00 |

Orbit counts follow the 2.0–2.1 h period. Target access remains to be established. The exact year fractions give 36.525 and 54.7875 days; the table uses rounded briefing durations.

### Nominal sequence

1. Science Operations delivers the validated flash catalogue with location, uncertainty, event time, quality flags and available before-image references.
2. Mission Analysis supplies target access, illumination and pointing geometry for the selected imaging orbit.
3. Mission Operations assembles the target list and acquisition windows subject to instrument readiness, attitude slew/settling, storage, power and thermal constraints.
4. Acquire the scheduled images and record timing, attitude and quality metadata. Store and return the image products within the approved contact schedule.
5. Compare with usable before-images. Apply MR-011 and MSC-007: accept a verified pair only when a single new confirmable crater lies within the 95% flash error region. Record inconclusive cases for review, reacquisition or exclusion.

The [operational scenario](operationalScenarios.md) records the event-to-pair sequence. The schedule must distinguish acquired sites and images from verified science pairs. Retain the SYS-003 acquisition count separately from the verified-pair yield.

### Pointing allocation

The orbit trade assumes 30 s/site and six useful hours/day. At 880 sites this gives 26,400 s (7.33 h), or 0.198 h/day over 37 days and 0.133 h/day over 55 days. Confirm coverage of both acquisitions, slew, settling and readout in the pointing allocation. Actual access and pointing feasibility remain open.

## Data-volume calculation

For full-frame products with $N_x=N_y=6144$, two acquisitions/site and effective bits per site pixel $b_{\mathrm{site}}$,

$$
G_{\mathrm{site}}=\frac{N_x N_y b_{\mathrm{site}}}{10^9},
\qquad
G_{\mathrm{day}}=\frac{880G_{\mathrm{site}}}{D}+G_{\mathrm{HK}},
$$

where $D$ is the imaging duration in days and $G_{\mathrm{HK}}=0.50$ Gbit/day. Decimal Gbit and Mbit are used. For two nominal 12-bit images, conditional 2:1 compression gives $b_{\mathrm{site}}=12$; uncompressed gives $b_{\mathrm{site}}=24$. The effective bits/site already account for both acquisitions.

| Image product | Gbit/site | Gbit for 880 sites |
|---|---:|---:|
| Two full-frame images, 12-bit, 2:1 compression | 0.4530 | 398.63 |
| Two full-frame images, 12-bit, uncompressed | 0.9060 | 797.25 |

Full-frame products give the pre-crop data-volume sensitivity. Payload and OBDH: confirm data format (including the model's 12-bit assumption), compression, crop definition, metadata, overhead and reserve.

## Contact and downlink sizing

At the trial efficiency $\eta=0.8$ and gross rate $R=2$ Mbit/s,

$$
t_{\mathrm{contact,h}}=\frac{1000G_{\mathrm{day}}}{3600R\eta},
\qquad
R_{\mathrm{req}}=\frac{1000G_{\mathrm{day}}}{3600\times4\times\eta}.
$$

Daily transfer time and required gross rate at 4 h/day, including assumed housekeeping/calibration data. Additional transmission reserve remains TBD.

| Case | Duration (days) | Total data (Gbit/day) | Contact time at 2 Mbit/s (h/day) | Required gross rate at 4 h/day (Mbit/s) |
|---|---:|---:|---:|---:|
| Observation (brief starting values) | — | 0.53 | 0.092 | 0.046 |
| Imaging, two compressed full frames | 37 | 11.27 | 1.96 | 0.979 |
| Imaging, two compressed full frames | 55 | 7.75 | 1.35 | 0.673 |
| Imaging, two uncompressed full frames | 37 | 22.05 | 3.83 | 1.914 |
| Imaging, two uncompressed full frames | 55 | 15.00 | 2.60 | 1.302 |

The 37-day uncompressed case uses approx. 95.7% of the assumed 23.04 Gbit/day capacity, leaving approx. 0.99 Gbit/day before additional overhead, reserve and missed contacts. The compressed case depends on science acceptance of the image product. Use the uncompressed full-frame case for high-data sensitivity under the assumed bit depth. Link closure requires the selected data format and contact profile.

### Briefing data comparison

The 9 December starting estimate is 2.9 Gbit/day imaging payload data for one acquisition. For the same acquisition schedule and image product, two acquisitions would give 5.8 Gbit/day payload data, or 6.3 Gbit/day including the assumed housekeeping. At 4 h/day and 80% efficiency this gives a required gross rate of 0.547 Mbit/s, consistent with the briefing's approx. 540 kbit/s estimate. Retain this estimate as the 9 December reference. The GSENSE6060BSI cases use the newer detector dimensions and the SYS-003 workload.

## Storage and operational scheduling

For acquisition and contact interval $k$,

$$
B_{k+1}=\max(0,B_k+G_k-C_k),
$$

where $B_k$ is stored data at interval start, $G_k$ is generated data and $C_k$ is successfully returned data, in consistent units. Evaluate backlog at acquisition/contact event boundaries or a sufficiently fine time step. Size storage from the maximum backlog, accounting for data protection, housekeeping, retransmission and reserve. Contact timing and outages remain open.

Evaluate separate and concurrent science/communication cases from [equipment states](equipmentStates.md) and [availability budget](availabilityBudget.md). Include link readiness, slews, settling, eclipse and power/thermal readiness in the schedule. No contact is credited in the seven-day safe-mode endurance case (SYS-006). Safe-mode data retention and later return require an agreed housekeeping and recovery profile.

## Open interfaces and verification

| Interface | Input needed | Use |
|---|---|---|
| Mission Analysis | Time-tagged target access, illumination and orbit history at 130–180 km; validated target catalogue | Feasible acquisition windows and complete schedule |
| Payload | Image format and acquisition count, compression/crop acceptance, exposure/readout, before-image coverage and calibration | Per-site data and acquisition duration |
| ADCS | Slew/settling and pointing capability, concurrent contact attitude feasibility | Site schedule and science interruptions |
| OBDH | Storage allocation, processing/compression throughput, metadata, protection and reserve | Maximum backlog and data flow |
| Telecom / Ground | Ground station, contact opportunities, effective rate, link margin, overhead and retransmission policy, missed-contact case | Link budget and data return schedule |
| EPS / Thermal | Mode and concurrent-operation loads, eclipse/recharge schedule and thermal readiness | Acquisition and transmission constraints |
| Systems / ConOps | Agree imaging duration and frame wording in SYS-003; reconcile schedule with subsystem budgets | Requirement verification |

Close SYS-003 with a time-tagged schedule demonstrating 880 sites and the agreed acquisition count within the applicable requirement duration. Check actual orbit access, image quality, pointing, storage, contact return and safe-mode/engineering interruptions. SYS-011 requires the Telecom link budget and communications architecture. Both verifications remain open.

[brief]: https://github.com/jcnazareno/LETO/blob/jc/00_OrganizationalMatters/LETO_Meetings/LETO_MissedMeetings/LETO%201xA%20team%20brief.md
[sys]: ../../00_OrganizationalMatters/LETO_SystemRequirements/systemRequirements.xlsx
[calc]: ../09_MissionAnalysis/orbit_trade_explorer/CALCULATIONS.md
[assumptions]: ../09_MissionAnalysis/orbit_trade_explorer/leto_orbit/assumptions.py
