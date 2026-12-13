# Concept of operations

Phase B working definition for report §§7.1–7.2. The combined spacecraft and orbit-lowering sequence are the submitted SRR reference. The Phase B architecture trade also considers a watcher with a dedicated imager and a watcher with external imaging. Architecture selection remains open in report §3.6.

| File | Scope |
|---|---|
| [missionSequence.md](missionSequence.md) | Mission phases, spacecraft and ground activities, and the flash-to-crater imaging workflow |
| [operatingModes.md](operatingModes.md) | SYS-005 modes, proposed transitions, safe-mode recovery and operations verification |
| [operationalInterfaces.md](operationalInterfaces.md) | Proposed ground roles, functional flow, maintenance and budget reconciliation |
| [availabilityBudget.md](availabilityBudget.md) | SYS-002 allowance, loss categories and conditional downlink sensitivity |
| [operationalScenarios.md](operationalScenarios.md) | Appendix B nominal flash-to-crater scenario with symbolic event times |
| [glossary.md](glossary.md) | Appendix A operational terms and abbreviations |

## Inputs and traceability

| Source | Role in ConOps |
|---|---|
| [Submitted SRR](../../00_OrganizationalMatters/LETO_SystemRequirementsReport/LETO__SRR.pdf) | Starting point. Establishes the combined-spacecraft reference sequence and the originally submitted system requirements. |
| LETO Phase B report §§3.6, 4.1–4.2 and 7.1–7.2 | Intermediate report snapshot. Carries the working requirements and specifies how the ConOps and its traceability are to be presented. |
| [Repository system requirements](../../00_OrganizationalMatters/LETO_SystemRequirements/systemRequirements.xlsx) and [orbit trade](../09_MissionAnalysis/orbit_trade_explorer/README.md) | Working references for Phase B requirements, architecture alternatives and operating assumptions. Reconcile this draft with the applicable versions when those inputs change. |
| LETO Mid-Term Pitch, themed draft (Mission Analysis trade, Crater Imager and Payload/ADCS requirements appendices) | Presentation cross-check for the architecture comparison, acquisition wording and candidate subsystem operations. |

Where sources differ, retain the SRR value for traceability and identify the applicable Phase B working value and its approval status. Keep TBR tags and candidate architecture labels until a decision is documented. Record approved changes in report §4.2.

## Course and mission references

- [Course report guide](../../00_OrganizationalMatters/LETO_ReportGuidelines/Space%20Mission%20Design%20-%20Report%20Guide%20WS26_27.pdf) and [Mission Design Process II](../../01_ExternalResources/AA_Lectures/Mission%20Design%20Process%20Part%202.pdf) for the phase sequence, operating modes, interfaces and requirement traceability. The supplied Design Report Key System Budgets example uses a preliminary ConOps organised by phase.
- [ESA LUMIO](https://www.esa.int/missions/about-us/directorates/technology-engineering-and-quality/missions/lumio) for the separation of mission phases and science versus navigation and engineering activities.
- [LRO Camera commissioning operations](https://lroc.im-ldi.com/news/133?tag=Updates) for the division between observation commanding, mission operations and science processing.

LUMIO and LRO inform the document structure and the allocation of responsibilities. LETO mode definitions, durations and operational limits derive from LETO requirements and design decisions.
