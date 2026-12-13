# LETO project guidance

LETO (Lunar Event-camera Transient Observatory) is a TUM Space Mission Design project (AY 2026–2027), moving from ECSS Phase A into Phase B. Documentation reviewed **2 December 2026 (Europe/Berlin)**. Evidence dates remain study-specific.

## Authority and scope

- The [course concept proposal](<00_OrganizationalMatters/LETO_ProjectDescription/Lunar Impact Flash Monitoring with Event Camera Concept Proposal.pdf>) requires event-camera flash coverage of the entire lunar surface, including both poles, and a recording-quality comparison with ground networks and LUMIO. Cooperative coverage may be credited only with named observers, compatible recording conditions, documented availability and demonstrated whole-surface coverage (A2).
- The [submitted SRR](00_OrganizationalMatters/LETO_SystemRequirementsReport/LETO__SRR.pdf) of **20 November 2026** is the requirements authority. MO-001 is the empirical relation between 600–900 nm emitted flash energy and fresh-crater diameter. MSC-001 adds fit-precision targets to the 30-pair minimum and 80-pair full-success counts. The two rate analyses in §1.3 are secondary. Apply the printed verification methods and carry every `[TBR]` and `[TBD]` marker until the team closes it.
- Track flash surveying under MR-003 (306 h per year in darkness per 10° latitude band over 2.5 years) and crater follow-up under its printed MR-009 band (66° S to 66° N [TBR]). Association requires a before–flash–after sequence, a single new confirmable crater in the 95% flash region and at most 1% false accepted pairs (MR-002/010/011). Keep the printed MR-004 detection case and the broader MSC-003 cases traceable. Calibrated 600–900 nm flash products are required under MR-008 and the science return. Calibration implementation and event-snippet retention remain separate trades.
- Use the SRR's 229.8 kg forward sizing case (141.7 kg dry with margins, 88.1 kg propellant for 1,400 m/s at 300 s with 2% residuals). The earlier ~80 kg wet-propulsion ceiling was a study screen. Keep the near-300 km crater-optics analogy and 260 km power fixture separate pending a matched trade. The SRR's single-spacecraft, two-phase concept is the Phase A reference. Monitoring altitude, head count/optics, crater-imaging architecture and propulsion remain Phase B trades.
- Keep the work sized for four contributors and a 50 A4 LaTeX page working budget. The [course guide](<00_OrganizationalMatters/LETO_ReportGuidelines/Space Mission Design - Report Guide WS26_27.pdf>) counts appendices toward its 50-page limit and excludes formal front matter and bibliography. See the [decision queue](outputs/general/documentation_consistency_questions.md) for recorded decisions and open items.

## File map and research handoff

| Location | Start here |
| --- | --- |
| [Organisational matters](00_OrganizationalMatters/) and [external resources](01_ExternalResources/) | Course concept and guide, submitted SRR, lectures and supplied papers |
| [Payload](02_SubSystems/01_Payload/) | [Event-stream simulator](02_SubSystems/01_Payload/event_stream_simulator/README.md), [sensor trade](02_SubSystems/01_Payload/sensor_trade/sensor_trade.md) and [revision-5 simulation record](02_SubSystems/01_Payload/simulation_explorer/simulation.md) |
| [Structure](02_SubSystems/05_Structure/) | Draft PBS and subsystem requirement workbooks |
| [Mission analysis](02_SubSystems/09_MissionAnalysis/) | [GMAT methods and short-run record](02_SubSystems/09_MissionAnalysis/gmat_lunar_setup/README.md), [orbit trade explorer](02_SubSystems/09_MissionAnalysis/orbit_trade_explorer/orbit_trade_explorer.html) and [supporting studies](02_SubSystems/09_MissionAnalysis/supporting_studies/README.md), including D01–D04, crater tests, environments and LUMIO |
| [Full course report template](LETO_Full_Course_Report_Template/README.md) | LaTeX structure, build instructions and source discrepancies to reconcile |
| [Other subsystem folders](02_SubSystems/) | Folder map and ownership in the [repository README](README.md#repository-at-a-glance) |

D01–D10 are [legacy study-driver IDs](02_SubSystems/09_MissionAnalysis/supporting_studies/README.md#legacy-design-drivers-and-srr-traceability). Use the original reference conditions when citing their values and use the SRR IDs to trace Phase B requirements. The revision-5 yield estimates and geometric exposure are conditional screens. Check usable coverage after downtime, low-tail verified-pair yield and fit precision. The 5 November GMAT case has 15 passed short cases and a partial ideal-maintenance history for the 3,000/300 km fixture. See the [recorded inputs and reproduction limits](02_SubSystems/09_MissionAnalysis/gmat_lunar_setup/analysis/gmat_lunar_setup/README.md#recorded-and-new-runs) for the delivered layout. The [12 November event-stream results and 18 November sensitivity](02_SubSystems/01_Payload/event_stream_simulator/outputs/event_stream_sim.md) are simulations with measured inputs and surrogates. Flash calibration, array-wide false alarms, pointing and timing remain open. The [crater follow-up](02_SubSystems/09_MissionAnalysis/supporting_studies/outputs/lroc_lola_update/lroc_lola_update.md) is conditional evidence from degraded NAC pairs under controlled registration and illumination.

Phase B still needs closure on orbit/coverage and optical-head sizing, calibration and the ADCS error allocation, crater imaging and availability, propulsion and Δv, OBC/thermal/structure sizing, the X/Ka-band link comparison, and the SYS-005 mode diagram and ConOps.

## Repository conventions

- Keep numbered prefixes and PascalCase subsystem folder names. Tool folders within subsystems use `snake_case`. Place new subsystem work in its matching `02_SubSystems/NN_*` folder and remove its placeholder when adding real content.
- Preserve the SRR ID families `STK-`, `MO-`, `MSC-`, `MR-` and `SYS-`. Trace new subsystem IDs to a parent SYS or MR. Verification codes are A (analysis), T (test), R (review of design), I (inspection) and the SRR's S (simulation).
- Use SI and IEEE-style references with DOIs. Record source and margins per budget line. The SRR uses 20% equipment maturity margin on new payload items, 10% on bus items and 20% system margins on dry mass and power.
- Use `pdftotext -layout` for PDF source checks and keep extracts out of Git. Preserve supplied papers, lectures and dated research artifacts. Commit editable sources alongside final exports where available. Analysis code belongs in its subsystem with a README covering inputs, outputs, commands and pinned dependencies.
- Work on a branch and open a pull request for team review against `main`. See [LICENSE](LICENSE) for GPL-3.0. Supplied resources remain under their own copyright.
