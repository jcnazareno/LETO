# Thermal temperature limits

Phase B reference limits for the equipment in [thermalComponentRegister.md](thermalComponentRegister.md). This register supplements the [thermal requirements](thermalSubsystemRequirements.xlsx) (TH-001–004, TH-005 and TH-011) and supersedes legacy equipment assumptions for new cases, not the historical simulation evidence.

## Equipment limits

All temperatures in °C. TBC denotes a published reference requiring confirmation of applicability to the LETO equipment and its temperature measurement point. TBD denotes a missing applicable limit. No numerical design margin has been deducted.

| Equipment | Operating reference | Non-operating / survival | Readiness / performance constraint | Reference point and status |
|---|---|---|---|---|
| IMX636 event detector, 6–8 heads | −40 to +85 [TBC] | TBD | Detection and false-event performance band TBD | Sensor operational range, not assembled head or science performance qualification [1]. |
| GSENSE6060BSI crater detector | −55 to +60 [TBC] | TBD | Imaging performance range TBD | Sensor operating specification [2]; assembly housing, electronics and optical stability limits TBD. |
| Event/crater baffles, optics and optical bench | TBD | TBD | Alignment and optical performance TBD | Payload / Structures; mount temperatures are separate from detector limits. |
| ST-16RT2, three trackers | −40 to +50 [TBC] | −40 to +95 [TBC] | Power-on conditions TBD | ICD detector-temperature field, not mounting surface [3]. |
| RWP500-class wheels, four | TBD | TBD | Duty and peak-load constraints TBD | Exact variant and ICD required [4]. |
| Sun sensors, IMU / gyroscopes | TBD | TBD | TBD | ADCS selection and reference points. |
| Battery pack | TBD | TBD | Charge, discharge and recharge inhibit limits TBD | EPS pack selection. Earlier VES16 candidate: discharge 0 to +40 [TBC]; charge +10 to +35 [TBC]; storage −40 to +65 is a handling reference, not flight survival [5]. |
| PCDU and power electronics | TBD | TBD | TBD | EPS equipment selection and case/board limits. |
| Solar wings, cells and drive | TBD | TBD | Power-generation and drive limits TBD | EPS / Structures; selected cell and assembly limits. |
| Transceiver, PA, antenna and gimbal | TBD | TBD | Transmit/receive and drive readiness TBD | Telecom equipment selection and measurement reference. |
| Flight computer enclosure and cards | TBD | TBD | TBD | OBDH; board/enclosure limits cannot be substituted by component junction limits. |
| GR740 processor | −40 to +125 junction (CCGA625/CLGA625); −40 to +105 case (PBGA625 CP/AS) or −40 to +85 case (PBGA625 IS) [TBC] | TBD | Package and grade selection TBD | Datasheet Table 584 [6]. Storage specifications are not assembled-board survival limits. |
| RT PolarFire FPGA | TBD | TBD | Part/package and grade TBD | Military-temperature screening documentation [7] is not an approved operating limit for the installed card. |
| Memory, storage and calibration hardware | TBD | TBD | TBD | OBDH / Payload selection. |
| Propulsion equipment, tanks and contents | TBD | TBD | Conditioning and readiness criteria TBD | Propulsion selection; applicable fluid and equipment limits to be reconciled with the existing requirements workbook. |
| Structure, harness, supports and brackets | TBD | TBD | STR-006 temperature-gradient / alignment allocation TBD | Materials, geometry and interface temperature references. |
| Radiator coatings, MLI, straps, heaters and sensors | TBD | TBD | Component service and control limits TBD | Thermal hardware selection; verify service limits after sizing. |

## Modelling notes

- The GSENSE6060BSI reference replaces TriScape200 and GMAX3265-class analogue limits in current imaging cases. Published sensor dissipation is 4.6 W [2]; the preliminary 8 W assembly input remains separate and subject to Payload confirmation. Do not add the two loads. The quoted dark current at −40 °C is a characterisation condition, not a required operating temperature.
- The ST-16RT2 replaces the Terma T1 reference in current cases. The ICD specifies up to 1 W internally generated heat in normal operation [3]. Retain the team's preliminary 0.5 W/head allocation and evaluate 1 W/head as an upper-load sensitivity, not an additional load.
- The IMX636 vendor range is an equipment screening reference. A narrower acceptable temperature interval may follow from flash detection, false triggers and calibration.
- Compare temperatures at the specified measurement location. A housing or panel temperature does not directly establish detector or junction compliance without the corresponding thermal path.
- Where an installed equipment limit is TBD, report predicted temperatures without a compliance verdict. The more restrictive applicable limit governs; do not substitute unrelated component or handling specifications.
- Retain the margin method in the requirements workbook. Apply a numerical allocation only after agreement on the source limit type, qualification basis and system margin policy.

## Inputs to be agreed

| Subsystem | Required inputs |
|---|---|
| Payload | IMX636 detection-performance range; GSENSE6060BSI detector-to-assembly thermal path, electronics limits, non-operating limits and mode dissipation. |
| ADCS | Wheel and auxiliary sensor ICDs; ST-16RT2 detector-to-mount thermal relation, duty and installed geometry. |
| EPS | Selected battery/PCDU/array limits, charging conditions, dissipations and heater power/energy allocation. |
| OBDH | Processor/FPGA package and grade, board limits, internal losses and temperature reference points. |
| Telecom | Equipment operating/survival limits and mode-dependent dissipation. |
| Propulsion | Selected installed equipment, conditioning limits and relevant temperature references. |
| Structures | Materials, interface geometry, mounting paths and allowable alignment allocation. |
| Systems / Thermal | Allocated design margins; reconcile the limits and verification criteria before claiming compliance. |

## References

1. [Prophesee IMX636 sensor documentation](https://docs.prophesee.ai/stable/hw/sensors/imx636.html).
2. [Gpixel GSENSE6060BSI product flyer](https://gpixel.com/public/uploads/admin/file/pdf-2f5b66f1bc4451a91e4177312b1253b7.pdf), sensor specifications.
3. [Rocket Lab / Sinclair ST-16RT2 ICD](https://www.rocketlabusa.com/assets/Uploads/ST-16RT2-ICD.pdf), rev. 1.32, §3.13.1–2.
4. [Blue Canyon Technologies reaction wheel product line](https://www.bluecanyontech.com/wp-content/uploads/Reaction-Wheels-Full-Line.pdf).
5. [Saft VES16 cell datasheet](https://saft4u.saft.com/en/download_file/0161cebe-24b5-4e32-9a12-ca5c2a130d19/English), earlier candidate reference.
6. [Frontgrade Gaisler GR740 user manual and datasheet](https://download.gaisler.com/products/gr740/doc/GR740-UM-DS-2-8.pdf#page=491), Table 584.
7. [Microchip RT PolarFire military-temperature engineering silicon](https://ww1.microchip.com/downloads/aemDocuments/documents/FPGA/ProductDocuments/SupportingCollateral/RT_PolarFire_MS_Military_Temperature_Engineering_Silicon.pdf).
