# Concept of operations

Phase B working definition for report §§7.1–7.2. Architecture A (1xA) is the working sizing case per the 12 December team brief. One spacecraft performs sequential flash observation and crater imaging. The earlier architecture trade remains traceable in the mission sequence. Final design and requirement verification remain open.

| File | Scope |
|---|---|
| [missionBaseline.md](missionBaseline.md) | Sizing inputs, source precedence, equipment and layout references, and requirement reconciliation |
| [missionSequence.md](missionSequence.md) | Mission phases, spacecraft and ground activities, and the flash-to-crater imaging workflow |
| [operatingModes.md](operatingModes.md) | SYS-005 modes, proposed transitions, safe-mode recovery and operations verification |
| [equipmentStates.md](equipmentStates.md) | Proposed phase/mode states, preliminary power inputs and subsystem decisions |
| [operationalInterfaces.md](operationalInterfaces.md) | Proposed ground roles, functional flow, maintenance and budget reconciliation |
| [availabilityBudget.md](availabilityBudget.md) | SYS-002 allowance, loss categories and conditional downlink sensitivity |
| [imagingSchedule.md](imagingSchedule.md) | Acquisition workload, image volume, contact requirements and storage interfaces (SYS-003/011) |
| [operationalScenarios.md](operationalScenarios.md) | Appendix B flash-to-crater, communication and safe-mode scenarios |
| [glossary.md](glossary.md) | Appendix A operational terms and abbreviations |

## Inputs and traceability

| Source | Role in ConOps |
|---|---|
| [Submitted SRR](../../00_OrganizationalMatters/LETO_SystemRequirementsReport/LETO__SRR.pdf) | Starting point. Establishes the combined-spacecraft reference sequence and the originally submitted system requirements. |
| LETO Phase B report §§3.6, 4.1–4.2 and 7.1–7.2 | Intermediate report snapshot. Carries the working requirements and specifies how the ConOps and its traceability are to be presented. |
| [Repository system requirements](../../00_OrganizationalMatters/LETO_SystemRequirements/systemRequirements.xlsx) and [orbit trade](../09_MissionAnalysis/orbit_trade_explorer/README.md) | Working Phase B requirements and orbit/architecture analysis. Reconcile the applicable versions when inputs change. |
| [LETO Mid-Term Pitch](https://github.com/jcnazareno/LETO/blob/jc/00_OrganizationalMatters/LETO_MidTermPitch/LETO_MidTermPitch.pdf) | Historical presentation reference for the architecture comparison, durations and acquisition wording. |
| [12 December team brief](https://github.com/jcnazareno/LETO/blob/jc/00_OrganizationalMatters/LETO_Meetings/LETO_MissedMeetings/LETO%201xA%20team%20brief.md) | Working selection of 1xA and sizing ranges. Use governing endpoint cases and retain open requirement discrepancies. |
| [Spacecraft layout sketch](references/spacecraftLayoutReference.png) | Illustrative equipment layout and provisional dimensions. |

Where sources differ, retain the SRR value for traceability and identify the applicable Phase B working value and its approval status. Retain [TBR] and TBD values and distinguish the working sizing selection from requirement verification. Record approved changes in report §4.2.

## Working baseline and verification status

| Requirement / interface | Working basis | Remaining evidence |
|---|---|---|
| SYS-001, SYS-007 | Minimum operating lifetime 3.8 years [TBR]; radiation duration 3.7 years [TBR] with dose margin 2 [TBR] | Dated mission timeline and reconciled radiation and EOL power design duration |
| SYS-002 | 70% [TBR] over 3.7 years; 3.6-year briefing sensitivity | Operating schedule with combined loss intervals and agreed coverage convention |
| SYS-003 | 880 sites [TBR], two acquisitions/site, one-month requirement; 37–55 days for preliminary sizing | Agreed duration and acquisition count; actual access, acquisition, storage and contact schedule |
| SYS-005 | Six operating modes [TBR] | Review phase applicability, transition criteria and equipment states |
| SYS-006, SYS-008 | At least seven days [TBR] in Safe without ground contact; autonomous electronic fault recovery | Joint Thermal/EPS simulation and OBDH protection/recovery design |
| SYS-004, SYS-009 | Launch interfaces and disposal phase | Confirm launch services, transfer, disposal and passivation |
| SYS-011 | Preliminary communication demand and contact sensitivities | Telecom link budget, architecture, data rate and contact schedule |
| SYS-012 | Degraded equipment operation proposed [TBR] | Verify retained performance and safe reconfiguration |

The preliminary allocations support the 16 December CAD, phase power and link budget work. See [equipment states](equipmentStates.md#open-interfaces-and-budget-reconciliation) for the shared inputs.

## Course and mission references

- [Course report guide](../../00_OrganizationalMatters/LETO_ReportGuidelines/Space%20Mission%20Design%20-%20Report%20Guide%20WS26_27.pdf) and [Mission Design Process II](../../01_ExternalResources/AA_Lectures/Mission%20Design%20Process%20Part%202.pdf) for the phase sequence, operating modes, interfaces and requirement traceability. The supplied Design Report Key System Budgets example uses a preliminary ConOps organised by phase.
- [ESA LUMIO](https://www.esa.int/missions/about-us/directorates/technology-engineering-and-quality/missions/lumio) for the separation of mission phases and science versus navigation and engineering activities.
- [LRO Camera commissioning operations](https://lroc.im-ldi.com/news/133?tag=Updates) for the division between observation commanding, mission operations and science processing.

LUMIO and LRO inform the document structure and the allocation of responsibilities. LETO mode definitions, durations and operational limits derive from LETO requirements and design decisions.
