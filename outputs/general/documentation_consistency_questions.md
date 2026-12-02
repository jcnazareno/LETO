# LETO documentation consistency decisions

**2 December 2026 (Europe/Berlin).** This LETO copy carries the stable IDs and answers from the 26 November SMD review record. The original workspace is on an unmounted volume. Reconcile this record with the original queue when that workspace is available. The [submitted SRR](../../00_OrganizationalMatters/LETO_SystemRequirementsReport/LETO__SRR.pdf) remains the authority for printed requirements.

<a id="a5"></a>
## A5 — Imaging architecture

**Awaiting user decision.** The SRR §3 describes a single spacecraft carrying both payloads and lowering its orbit for crater imaging. The [revision-5 simulation record](../../02_SubSystems/01_Payload/simulation_explorer/simulation.md#5-s4-imaging-access) also screens external crater imaging. The [GMAT assumptions](../../02_SubSystems/09_MissionAnalysis/gmat_lunar_setup/outputs/ASSUMPTIONS.md) use the onboard two-phase configuration as a study fixture. The reference choice changes mass, propulsion and reliance on external observing time.

- **A.** Keep Option A (onboard imaging) as the reference and Option C (external imaging) as the alternative.
- **B.** Use Option C as the reference and Option A as fallback, with external access, cost and lifetime to establish.
- **C.** Defer selection pending the Phase B architecture trade.

<a id="a6"></a>
## A6 — Event-camera heads

**Awaiting user decision.** The SRR §3 carries IMX636 with 6–15 heads and 16–27 mm optics, while §4.2 sizes the reference budget with six heads. The [sensor trade §5.3](../../02_SubSystems/01_Payload/sensor_trade/sensor_trade.md#53-six-16-mm-or-fifteen-25-mm-heads) compares two configurations. The choice sets reference exposure, sensitivity, calibration and resource assumptions.

- **A.** Use six 16 mm f/1 heads as the reference.
- **B.** Use fifteen 25 mm f/1 heads as the reference, with matched coverage, sensitivity and resource justification.
- **C.** Defer selection pending the matched payload and orbit trade.

<a id="srr-06"></a>
## SRR-06 — Crater-imaging pixel scale

**Awaiting user decision.** MSC-006 in the SRR §2.2 prints ≤1 m [TBR], while MR-009 in §2.3 prints “at least 1 m [TBR].” The [supplied LaTeX working copy](../../LETO_Full_Course_Report_Template/chapters/03_mission_requirements_and_design_drivers.tex) uses “at most” and the [template discrepancy table](../../LETO_Full_Course_Report_Template/README.md#requirements-to-reconcile) records both wordings. The direction determines which optics and geometry satisfy the imaging requirement.

- **A (recommended).** Confirm ≤1 m/pixel [TBR] as the intended MR-009 limit and correct the next controlled issue. This aligns with MSC-006 and the working optical trade.
- **B.** Defer the formal direction until the matched optical and coverage trade. Preserve the printed wording and carry ≤1 m/pixel [TBR] as the working trade input.

<a id="srr-07"></a>
## SRR-07 — Status of the 10 ms limit

**Awaiting user decision.** The SRR §2.2 MSC-004 marks ≤10 ms [TBR]. Section 2.3 MR-007 prints the same limit without a TBR marker and specifies analysis and test. The status sets how Phase B allocates the time-tag error budget.

- **A.** Confirm the unmarked MR-007 limit and align MSC-004 in the next controlled issue.
- **B.** Keep ≤10 ms provisional and add the TBR marker to MR-007 at the next controlled issue.

<a id="srr-08"></a>
## SRR-08 — Geographic scope of crater matching

**Awaiting user decision.** The SRR §1.5 describes locating and matching flashes to craters and states “It will do so over the entire surface of the Moon.” Section 2.3 MR-003 requires whole-surface flash surveying, while MR-009 specifies follow-up between 66° S and 66° N [TBR]. Required polar pairing affects archive access, scheduling, imaging and yield.

- **A (recommended).** Clarify §1.5 so whole-surface scope applies to the flash survey and follow-up uses the MR-009 band. The wording would align with the detailed requirements and preserve both-pole flash surveying.
- **B.** Require whole-surface crater follow-up too. Revise MR-009 and assess polar archive access, imaging opportunities and yield.

## Recorded decisions

| ID | Decision and authority |
| --- | --- |
| A1 | Supporting systems are permitted where necessary. |
| A2 | **B.** Cooperative coverage is permitted when named observers, compatible recording conditions, documented availability and demonstrated whole-surface coverage can be traced. |
| A3 | The educational feasibility evidence is sizing, component selection and simulation, with research-grounded first-principles physics and existing sensor data for payload science. New hardware experiments are outside the educational gate. |
| A4 | SRR §§1.3 and 2.2 record the 600–900 nm flash-energy/fresh-crater-diameter relation as primary. Carry selection correction and natural scatter in the science analysis and report luminous efficiency conditional on the adopted crater law. |
| A7 | SRR §1.3 carries the two secondary flash-rate analyses by latitude and by leading/trailing hemisphere, corrected for time, area and detection efficiency. |
| SRR-01 | Use the 229.8 kg forward launch case in §4.2 and retire the approximately 80 kg wet-propulsion ceiling as a sizing constraint. |
| SRR-02 | Keep the near-300 km optics and 260 km power fixtures separate. Preserve the 9.3 kg camera analogy in §3 and the 12.1 kg mass-budget allocation in §4.2 with their own configurations. |
| SRR-03 | Retain MR-004 as printed (≥90% at ≥20 kJ and decay ≤0.1 s). MSC-003 separately adds the common ≤6.5 × 10³ e⁻/s/pixel [TBR] background condition and additional energy/decay cases. |
| SRR-04 | Verify before–flash–after ordering and a single new confirmable crater in the 95% region. Check the ≤1% false-pair limit among accepted pairs. |
| SRR-05 | Require calibrated flash products in the science return. Trade calibration method and event-snippet retention separately. |

SRR-01–05 were confirmed on 22 November 2026 in the SMD decision record.
