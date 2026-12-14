# Current-equipment imaging screen at 180 km

Seven steady Simscape runs using the GSENSE6060BSI imager assembly and three ST-16RT2 tracker-head nodes. The baseline uses 8 W for the imager assembly (team assumption) and 0.5 W per tracker (team brief). The six one-at-a-time variants change tracker contact, panel in-plane spreading or the panel-to-bus radiator conductance. Each low/high pair spans one decade about the trial baseline; other inputs are held fixed. All geometry, surface properties, conductances and radiator exposure remain screening assumptions.

| Case | Imager assembly (°C) | Tracker heads (°C) | Tracker mount − camera mount (K) | Maximum residual (W) | Check |
|---|---:|---:|---:|---:|---|
| screen | 54.14 | 50.93 | 11.79 | 4.54e-10 | PASS |
| panel_spreading_high | 56.35 | 46.10 | 4.76 | 4.54e-10 | PASS |
| panel_spreading_low | 50.89 | 58.00 | 22.12 | 4.54e-10 | PASS |
| radiator_path_high | 35.63 | 35.38 | 14.74 | 4.54e-10 | PASS |
| radiator_path_low | 80.55 | 72.77 | 7.22 | 4.54e-10 | PASS |
| tracker_contact_high | 54.14 | 50.25 | 11.79 | 4.54e-10 | PASS |
| tracker_contact_low | 54.14 | 53.09 | 11.79 | 4.54e-10 | PASS |

All seven runs reached 60,000 s and reported eight mass nodes and eight conductive links. Maximum steady heat-balance residual is below 10⁻⁶ W in each. The model outputs are screening temperatures at lumped nodes. The GSENSE6060BSI published range refers to the sensor and the ST-16RT2 ICD limit refers to detector temperature; neither can be compared directly to an assembly/head node without its internal thermal relation. Structures must assess mount differences against the alignment allocation.

The radiator path has the largest effect on both equipment temperatures; increased in-plane spreading reduces the mount temperature difference. These sweeps do not establish measured conductance bounds. Replace the assumed layout, load distribution and exposures before a flight temperature or compliance claim.

The associated [case files](../../cases/imaging_gsense6060_st16rt2_180km_screen.json) are under `simscape/cases/`. Each run has its saved `.slx`, input snapshot, result/gradient/check CSVs and Excel report in this folder. The input snapshots match their corresponding case JSON files.
