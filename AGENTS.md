# LETO project guidance

LETO (Lunar Event-camera Transient Observatory) is a TUM Space Mission Design project (AY 2026–2027), moving from ECSS Phase A into Phase B. Documentation reviewed **2 December 2026 (Europe/Berlin)**. Evidence dates remain study-specific.

## Source-of-truth hierarchy and lookup order

When looking up project values, requirements, baselines, or technical parameters, ALWAYS follow this strict 4-step order:

1. **First — Mid-Term Pitch Presentation**: Check [LETO_MidTermPitch.pdf](00_OrganizationalMatters/LETO_MidTermPitch/LETO_MidTermPitch.pdf) first for the most current agreed mission and subsystem baseline.
2. **Second — Cross-check with the Repository**: Verify whether the values in `LETO_MidTermPitch.pdf` match the active working files in the repository (`00_OrganizationalMatters/` tables and `02_SubSystems/*`). Explicitly report any clashes or outdated values found.
3. **Third — Search the Repository for missing details**: For any parameters, equations, or technical details not printed in `LETO_MidTermPitch.pdf`, look in the repository (`02_SubSystems/*`, `00_OrganizationalMatters/`, and `01_ExternalResources/`).
4. **Fourth — Fall back to the latest LaTeX Report**: If information is still missing, read the latest update in [LETO_LaTeXReport](00_OrganizationalMatters/LETO_LaTeXReport/).

**Explicit source exclusions:**
- **Do NOT use [LETO__SRR.pdf](00_OrganizationalMatters/LETO_SystemRequirementsReport/LETO__SRR.pdf)** as current numerical or requirements authority — most values printed in the submitted SRR (such as the old 229.8 kg wet mass, 141.7 kg dry mass, and 30/80 pair counts) are outdated.
- **Do NOT use `lumio_comparison_research.md`** as a source — it is untrusted. For LUMIO and NELIOTA facts, use only the primary sources in [00_OrganizationalMatters](00_OrganizationalMatters/) and the supervisor-selected papers in [01_ExternalResources/AB_SupervisorSelectedResources](01_ExternalResources/AB_SupervisorSelectedResources/).

## Subsystem write-scope boundary

- **ONLY modify files inside [02_SubSystems/05_Structure](02_SubSystems/05_Structure/) and [02_SubSystems/10_LaunchAndDeployment](02_SubSystems/10_LaunchAndDeployment/)** (plus `AGENTS.md` when explicitly asked by the user).
- **NEVER edit, delete, or overwrite files in `02_SubSystems/02_Thermal/` or any other subsystem folder.** Other subsystems are strictly read-only for cross-checking interfaces and clashes.

## Authority and scope

- The [course concept proposal](<00_OrganizationalMatters/LETO_ProjectDescription/Lunar Impact Flash Monitoring with Event Camera Concept Proposal.pdf>) requires event-camera flash coverage of the entire lunar surface, including both poles, and a recording-quality comparison with ground networks and LUMIO. It explicitly states that the mission is not restricted to a CubeSat form factor (p. 16).
- Carry every `[TBR]` and `[TBD]` marker until the team closes it, and apply the printed verification methods (`A`, `T`, `R`, `I`, `S`).
- For current baseline parameters (e.g., Architecture A combined spacecraft at 180.2 kg wet / ~113 kg dry, 2,700 km watch / 180 km imaging, 3.6 + 0.1 = 3.7 yr timeline, 2×4 IMX636 heads + GMAX3265 crater imager, 40 min / 100 full pairs), follow the 4-step lookup hierarchy above and flag any clashes between `LETO_MidTermPitch.pdf`, `02_SubSystems/*`, and `LETO_LaTeXReport`.
- Keep the final report sized for the team and the 50 A4 LaTeX page working budget. The [course guide](<00_OrganizationalMatters/LETO_ReportGuidelines/Space Mission Design - Report Guide WS26_27.pdf>) counts appendices toward its 50-page limit and excludes formal front matter and bibliography. See the [decision queue](outputs/general/documentation_consistency_questions.md) for recorded decisions and open items.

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
