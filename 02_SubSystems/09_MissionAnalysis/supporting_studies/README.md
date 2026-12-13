# Lunar mission supporting studies

- [Supporting-studies explorer](outputs/studies_explorer.html) and [rebuild commands](analysis/studies_explorer/README.md)
- [Radiation environment](outputs/radiation_environment_research_2026-10-29/README.md)
- [Event-sensor trade](outputs/sensor_trade/sensor_trade.md)
- [Orbit and attitude disturbances](outputs/disturbance_environment_research_2026-10-29/README.md)
- [LUMIO comparison](outputs/lumio_comparison_research_2026-10-29/README.md)
- [D01–D04 flash photon budget](outputs/d01_d04_research_2026-10-28/d01_d04_research.md)
- [Crater-injection test](analysis/crater_injection_test/README.md), [first results](outputs/crater_test/crater_test_results.md) and [real-crater follow-up](outputs/lroc_lola_update/lroc_lola_update.md)

The explorer rebuilds from local study results. The real-new-crater workflow uses the original NAC CDR images, catalogue, WAC and LOLA data under `data/external/`.

This LETO checkout lacks the four CraterDANet image and label pairs used in the first injection test, the radiation study's original digitization raster, and the disturbance study's original source cache. Recorded outputs are included for these analyses. Source names and provenance are recorded in their methods and data directories.

## Legacy design drivers and SRR traceability

These are study cross-references for Phase B. The [submitted SRR](../../../00_OrganizationalMatters/LETO_SystemRequirementsReport/LETO__SRR.pdf) defines the requirements and verification methods.

| Study driver | Related SRR items | Evidence needed |
| --- | --- | --- |
| D01 · Detection | MR-004, MSC-003 | Evaluate the printed MR-004 case and the broader MSC-003 envelope under their own conditions. |
| D02 · Timing | MR-007, MSC-004, MO-005 | Budget clock and flash-onset error. Assess duration and profile fidelity as separate measurements. |
| D03 · Photometry | MR-008, MSC-005, MO-005 | Allocate random error, bias and calibration against the 600–900 nm product. |
| D04 · Location | MR-006, MR-009, MSC-004, MSC-006 | Propagate attitude, navigation, alignment and viewing geometry to the 95% surface ellipse and imaging footprint. |
| D05 · Geographic exposure | MR-003, MSC-002, SYS-002 | Compare usable darkness exposure by 10° band, including both poles, after accounting for downtime. |
| D06 · Useful sample | MR-001, MR-010, MSC-001, MSC-006, SYS-003 | Check confirmation, scheduling capacity, useful verified-pair yield and fit precision as distinct metrics. |
| D07 · Contamination and losses | MR-002, MR-005, MR-010, MR-011, MSC-003, MSC-007, SYS-008 | Distinguish array-wide triggers, true-signal losses and false accepted pairs. |
| D08 · Observing envelope | MR-004, MR-008, MR-009, MSC-003 | State the band, decay, flux, background, geometry and temperature of each performance result. |
| D09 · Lifetime and availability | MR-003, SYS-001, SYS-002, SYS-006–008, SYS-012 | Verify duration, availability, fault response and end-of-life performance against the corresponding criteria. |
| D10 · Product delivery | SYS-003, SYS-005, SYS-011 | Size image and calibrated flash product return, buffering, autonomy and contacts with the chosen data retention policy. |
