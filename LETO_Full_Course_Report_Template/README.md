# LETO full course submission report template

Edit the LaTeX source in this project. The starting material is the supplied
LETO SRR LaTeX copy. The report follows the WS 2026/27 Space Mission Design
Report Guide, especially its required contents, trade-off and simulation
criteria. See the [course report guide](<../00_OrganizationalMatters/LETO_ReportGuidelines/Space Mission Design - Report Guide WS26_27.pdf>).

## Build

Upload the ZIP as a new Overleaf project, select main.tex and pdfLaTeX, and
allow Overleaf to run Biber. For a local build with a current TeX Live or
MiKTeX, latexmk and Biber installed, use:

    latexmk -pdf main.tex

The included latexmkrc adds tum/ to the LaTeX search path. The build log
reports the physical content-page count. The template counts the abstract,
main chapters and any future appendix toward the 50-page cap and excludes
the formal front matter and references.

## Fill in the report

1. Set the date in main.tex, add the approved logo under Figures/, and
   fill in matriculation numbers and responsibilities in settings/team.tex.
   Replace author placeholders at each chapter and at each separately owned
   section. The guide permits at most two students per subsystem design.
2. Use the submitted SRR objectives, success criteria and requirements as the trade reference. Record any trial thresholds and pending wording decisions explicitly.
3. Populate [Mission Analysis](chapters/04_mission_analysis.tex) with the architecture comparison, orbit simulations, usable coverage after downtime, revisit, verified-pair yield, fit precision and manoeuvre budget. Candidate inputs are in the [orbit trade explorer](../02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html) and [supporting studies](../02_SubSystems/09_MissionAnalysis/supporting_studies/README.md). State the cases, methods, sources and limitations inside the report.
4. Record the preferred feasible option, supporting evidence and affected
   requirement IDs. Use the Phase B change table in [System Requirements](chapters/05_system_requirements.tex) to record the parent, rationale, approved wording,
   allocation and verification method. Update the requirements table
   after approval and carry the same values through the subsystem
   analyses, interfaces and system budgets.
5. In each subsystem, show the allocated requirements, quantified
   alternatives where applicable, the selection and evidence of compliance.
   Justify a subsystem's omission if the selected design has no need for it.
   State the source and application of all budget margins. Cite sourced
   methods and equations in IEEE style, including book page numbers.
   Reference figures, tables and equations in the nearby text and define
   variables and acronyms when first used.
6. Replace the abstract and conclusion when the design is complete. Submit
   each student's AI log with the report. The course permits separate logs.
   If a new appendix is needed, insert it before the end-of-content
   counter in main.tex.

## Requirements to reconcile

The template retains the supplied LaTeX working copy for editing. Use the [submitted SRR PDF](../00_OrganizationalMatters/LETO_SystemRequirementsReport/LETO__SRR.pdf) for compliance and traceability. The differences below identify text to reconcile in the next controlled issue. [SRR-06, SRR-07 and SRR-08](../outputs/general/documentation_consistency_questions.md#srr-06) record decisions needed on pixel scale, the 10 ms marker and geographic scope.

| ID | Supplied LaTeX copy | Submitted SRR |
| --- | --- | --- |
| MR-009 | At most 1 m pixel scale [TBR], consistent with MSC-006 | At least 1 m pixel scale [TBR] |
| SYS-001 | Trace to MR-001 and MR-003 | Trace to MR-001 and MR-002 |
| SYS-002 | At least 70% availability [TBR]. Trace to MR-001 and MR-003 | At least 35% availability [TBR]. Trace to MR-001, MR-002 and MR-003 |
| SYS-005 | Trace to MR-003 and MR-009 | Trace to MR-002 and MR-007 |

The revision-5 yield model’s nominal 70% retained availability is a study assumption. Use the SRR’s ≥35% [TBR] for SYS-002 and compare MR-003 against usable observing hours in each latitude band.

The new integrated design section is for the Phase B result. The SRR's
design and old appendix are omitted. The existing LUMIO comparison now
cites its source without an appendix cross-reference.
