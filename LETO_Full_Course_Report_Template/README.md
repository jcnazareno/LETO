# LETO full course submission report template

Edit the LaTeX source in this project. The starting material is the supplied
LETO SRR LaTeX copy. The report follows the WS 2026/27 Space Mission Design
Report Guide, especially its required contents, trade-off and simulation
criteria. The original course guide is in the LETO repository under
00_OrganizationalMatters/LETO_ReportGuidelines/.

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
2. Start with the SRR objectives, success criteria and requirements. Close
   the source discrepancies below and use the accepted thresholds to set
   the mission-level trade criteria.
3. Populate Chapter 3 (Mission Analysis) with the architecture comparison,
   orbit simulations, coverage and revisit, verified-pair yield and
   manoeuvre budget. The project orbit trade explorer at
   02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/ and the
   neighbouring supporting studies provide candidate inputs for review.
   State the cases, methods, sources and limitations inside the report.
4. Record the preferred feasible option, supporting evidence and affected
   requirement IDs. Use the Phase B change table in Chapter 4 (System
   Requirements) to record the parent, rationale, approved wording,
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

The template retains the supplied LaTeX working copy for editing. The
submitted SRR PDF is the authority for the SRR values. Review the
following differences with the team before closing the Phase B
requirements.

| ID | Supplied LaTeX copy | Submitted SRR |
| --- | --- | --- |
| MR-009 | At most 1 m pixel scale [TBR], consistent with MSC-006 | At least 1 m pixel scale [TBR] |
| SYS-001 | Trace to MR-001 and MR-003 | Trace to MR-001 and MR-002 |
| SYS-002 | At least 70% availability [TBR]. Trace to MR-001 and MR-003 | At least 35% availability [TBR]. Trace to MR-001, MR-002 and MR-003 |
| SYS-005 | Trace to MR-003 and MR-009 | Trace to MR-002 and MR-007 |

The new integrated design section is for the Phase B result. The SRR's
design and old appendix are omitted. The existing LUMIO comparison now
cites its source without an appendix cross-reference.
