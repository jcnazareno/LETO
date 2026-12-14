# Thermal component register

Phase B equipment inventory for the Architecture A passive thermal model and report §5.3. The [mission baseline](../12_ConOps/missionBaseline.md) and [equipment states](../12_ConOps/equipmentStates.md) define the working spacecraft and mode allocations.

## Inputs and traceability

| Source | Role |
|---|---|
| [12 December 1xA team brief][brief] | Current mission and equipment sizing inputs; ranges span the 9 and 12 December runs. |
| [Structures product breakdown structure (PBS)][pbs] | Preliminary component list, mass and envelope references. Values marked [TBR] or TBD remain open. |
| [Structures open interface questions][questions] | Equipment, CAD and thermal interface inputs required for 16 December. |
| [Spacecraft layout sketch](../12_ConOps/references/spacecraftLayoutReference.png) | Illustrative earlier 1xA geometry and sizing estimates. Retain as provisional where the latest brief does not supply a value. |
| [Thermal requirements](thermalSubsystemRequirements.xlsx) and [input register](thermalInputRegister.xlsx) | Requirement traceability and earlier candidate limits and case inputs. Reconcile hardware and case assumptions for the current design. |

The register identifies equipment to represent in the model and hardware whose selection remains open. Electrical loads are working allocations; physical node dissipation, thermal capacitance, surface properties and mounting conductance remain to be established. Quantity ranges and conditional states follow the briefing and equipment-state matrix.

## Payload and optical assembly

| Component | PBS item | Quantity | Working equipment / envelope | Preliminary electrical input | Thermal interface / open input |
|---|---|---:|---|---|---|
| Event-camera heads | LETO-01-02 | 6–8 | IMX636; PBS gives 92 × 92 × 68 mm/head [TBR], 0.79 kg/head | 1 W/head observing (6–8 W); standby TBD | Payload / Structures: head assembly limits, baffle geometry, heat split, mount footprint and science temperature band. |
| Crater-imager detector and assembly | LETO-01-01 | 1 | GSENSE6060BSI in newer run. Ø150 × 360 mm and 2.7 kg are earlier imager estimates [TBR]. | Approx. 8 W while imaging, assumed | Payload / Structures: updated telescope envelope and mass for 1.77 m optics, detector/assembly limits, dissipation and optical mount. |
| Event-camera baffles | LETO-01-03 | 6–8, matching heads [TBR] | Geometry and mass TBD | Passive | Surface properties, shading, thermal connection and field of view. |
| Crater-imager baffle / optics | LETO-01-01 | As part of imager; detail TBD | Optical prescription and envelope TBD | Passive optics; electronics included in assembly input | Optical surfaces, detector-to-housing path and imager mount. |
| Calibration hardware, if separate | LETO-01-04 | TBD | Separate source not yet established; event processor allocated to OBDH | TBD | Payload: calibration procedure and installed hardware. Avoid duplicate processor mass/load. |
| Optical bench / mounting deck | LETO-05-05 | 1 assembly | Material, geometry and isolation TBD | Passive | Structures: mount positions, spreading and through-thickness paths, thermal expansion and STR-006 allocation. |

The 8-head layout is the bounding camera-power and packaging sensitivity; evaluate 6 heads for lower-load cases. Camera survival during the inactive science phase remains a governing case.

## Attitude determination and control

| Component | PBS item | Quantity | Working equipment / envelope | Preliminary electrical input | Thermal interface / open input |
|---|---|---:|---|---|---|
| Reaction wheels | LETO-06-01 | 4 | RWP500 class, 110 × 110 × 40 mm, 0.75 kg each (brief) | 2 W each observing; 4 W each imaging; 25 W peak each | ADCS: selected variant, simultaneous loads, operating/survival limits, mount geometry and wheel heat. |
| Star trackers | LETO-06-01 | 3 | ST-16RT2, 0.24 kg/head; envelope and baffle TBD | 0.5 W each while powered | ADCS / Structures: individual head placement, envelope, limits and mount temperatures for STR-006. |
| Star-tracker baffles | LETO-06-01 | 3 if separate [TBR] | Geometry and material TBD | Passive | Surface exposure, shade and contact path. |
| Sun sensors | LETO-06-01 | TBD | Selection and placement TBD | TBD | ADCS: selected units, mode duty, thermal limits and external orientation. |
| IMU / gyroscopes | LETO-06-01 | TBD | Selection and envelope TBD | TBD | ADCS: operating and survival limits, safe-mode role and mount. |
| Attitude thruster hardware | LETO-06-01 / LETO-04-01 | 8 per brief | Configuration and physical interfaces per Propulsion/ADCS; allocate once | Conditioning and actuator electrical loads supplied by owners | ADCS / Propulsion: temperature limits, actual dissipation and mounting; reconcile mass and thermal allocation across subsystems. |

## Electrical power and communications

| Component | PBS item | Quantity | Working equipment / envelope | Preliminary electrical input | Thermal interface / open input |
|---|---|---:|---|---|---|
| Battery pack | LETO-03-01 | 1 assembly [TBR] | Sketch: 400 Wh Li-ion; selected cells, package and mass TBD | Charge/discharge-dependent losses TBD | EPS: selected pack, reference temperature, charge/discharge/survival limits, heat loss and enclosure. |
| PCDU / power electronics | LETO-03-01 | TBD | Selection, enclosure and mount TBD | Sketch: approx. 15 W combined with radio; individual load TBD | EPS / Telecom: split power and dissipation; avoid double counting transmitter. |
| Solar wings / panels | LETO-03-01 | 2 illustrative wings [TBR] | Sketch: 0.70 × 0.80 m each, 1.12 m² total; configuration open | Sketch: approx. 260 W EOL generation | EPS / Structures: cell efficiency, geometry, coatings, orientation, degradation and interfaces. |
| Solar-array drive and deployment hardware | LETO-05-08 / LETO-03-01 | TBD | Sketch: one-axis drive per wing; actual configuration TBD | Drive and hold-down loads TBD | EPS / Structures: location, interface and dissipation. |
| Communications transceiver / PA | LETO-07-01 | TBD | X-band candidate; hardware and enclosure TBD | Sketch: approx. 45 W transmitting; scope TBD | Telecom: electrical input, RF output, receiver/standby load and temperature limits. |
| High-gain antenna / gimbal | LETO-07-01 | 1 sketch candidate | Ø300 mm X-band dish, two-axis gimbal [TBR] | Drive loads TBD | Telecom / ADCS / Structures: selected geometry, pointing/exposure and mount. |
| Low-gain antennas | LETO-07-01 | 2 sketch candidates | X-band patches on ±Z [TBR] | Passive antenna; radio load separate | Telecom / Structures: locations and thermal contacts. |

## On-board data handling

| Component | PBS item | Quantity | Working equipment / envelope | Preliminary electrical input | Thermal interface / open input |
|---|---|---:|---|---|---|
| Flight computer enclosure | LETO-08-01 | 1 box | Proposed RT PolarFire FPGA + GR740 and spare cards, 200 × 160 × 120 mm; PBS 3.25 kg unmargined | 23 W combined while observing with eight heads, incl. 20% margin; other modes TBD | OBDH: final hardware, enclosure material, internal dissipation distribution and external mount. |
| Event-processing card | Within LETO-08-01 | 1 active + proposed spare | RT PolarFire candidate | Included in 23 W; card-specific draw TBD. Off during imaging. | OBDH / Payload: package or board reference limits, dissipation, interface and power switching. |
| Main processor card | Within LETO-08-01 | 1 active + proposed spare | GR740 candidate | Included in observation allocation; imaging/safe TBD | OBDH: board limits and heat split. |
| Memory and storage | Within LETO-08-01 | TBD | At least 8 GiB preliminary working memory; storage architecture TBD | Included scope to confirm | OBDH: selected memory devices, data loads and physical thermal interfaces. |

The box and internal cards are alternative modelling levels. Do not add the 23 W box allocation to separate card loads. The physical heat input also requires agreement on electrical margin and heat fractions.

## Propulsion and conditioning

| Component | PBS item | Quantity | Working equipment / envelope | Preliminary electrical input | Thermal interface / open input |
|---|---|---:|---|---|---|
| Propellant tanks and contents | LETO-04-01 / LETO-05-06 | 4 spheres illustrated; final count TBD | Sketch: Ø312 mm, 15.9 L each; MMH/MON-3 illustrated. Brief estimates approx. 67 kg propellant. | Survival conditioning TBD | Propulsion / Structures: selected tank and propellant, geometry, mount, thermal properties and allowable ranges. |
| Pressurant tank | LETO-04-01 | 1 sketch candidate | Helium, Ø160 mm illustrated | TBD | Selection, thermal limits and mount TBD. |
| Main propulsion assembly | LETO-04-01 | 1 assembly | Selected equipment and enclosure TBD | Conditioning and equipment loads TBD | Propulsion: thermally relevant interface data and operating/survival limits. |
| Feed lines, valves and brackets | LETO-04-01 / LETO-06-01 | TBD | Selected hardware TBD | Conditioning and electrical dissipation TBD | Propulsion / ADCS / Structures: installed components and thermal links. |
| Propulsion survival heaters | Allocation TBD | TBD | Equipment selection and locations TBD | Heater rating and duty TBD | Propulsion / Thermal / EPS: separate survival-conditioning and other equipment loads; avoid duplicate allocation. |

The sketch is illustrative; propulsion configuration and thermal boundaries are open. Candidate propellant properties in the existing requirements register remain conditional on the selected hardware.

## Structure and thermal hardware

| Component | PBS item | Quantity | Working value | Thermal input / open interface |
|---|---|---|---|---|
| Primary frame, launch adapter and external walls | LETO-05-01/02/03 | Assembly | Sketch bus envelope 0.80 × 0.80 × 0.90 m [TBR] | Confirm CAD geometry, panel thickness and materials, launch boundary, surface coatings and face normals. |
| Internal equipment decks | LETO-05-04 | Assembly | Geometry TBD | Confirm individual equipment mounting faces and conductive paths. |
| Tank supports and brackets | LETO-05-06/07 | Assembly | Geometry/material TBD | Confirm thermal paths between equipment, tanks and bus. |
| Harness and standoffs | LETO-00-01 / LETO-05-07 | Assembly | Preliminary PBS harness estimate | Confirm relevant conductive bypasses and electrical losses; lump where justified. |
| Radiator surfaces | LETO-02-01 | TBD | Structures Concept 2 suggests approx. 0.53 m² on one side wall [TBR] | Thermal selects candidate area and faces after exposure and heat-load analysis. Confirm CAD conflicts and available area. |
| Insulation / coatings | LETO-02-01 | TBD | MLI and candidate surface finishes | Select coverage and optical properties for BOL/EOL; determine dimensions and mass. |
| Straps, heat pipes, isolators and interface materials | LETO-02-01 | TBD | Candidate conductive links | Size if needed following thermal-path sensitivity; provide geometry and mass to Structures. |
| Electrical survival/operational heaters | LETO-02-01 | TBD | Trial heater values in historical safe-mode screen | Size from applicable passive cold cases and readiness criteria; agree power allocation with EPS. |
| Temperature sensors, thermostats and control hardware | LETO-02-01 | TBD | Candidate passive/thermostatic control | Select measurement points, applicable service limits, electrical load and fault protection. |

PBS thermal estimate: 5 kg nominal [TBR]. The existing mass-estimator sheet gives alternative unmargined Thermal values (2.77/5.30/1.81 kg), based on an older parametric estimator. Reconcile the system allocation before closing TH-009; itemise actual selected hardware rather than treating these estimates as design mass.

## Thermal model representation

The passive model should resolve the critical camera assemblies, optical bench and local star-tracker mounts for STR-006, the battery, selected propulsion equipment/contents and main electronics. The bus walls, internal decks, solar arrays and radiating surfaces provide heat paths and environmental boundaries. Resolve individual units where their limits, dissipation or exposure differ; lump equivalent hardware only after confirming the applicable thermal reference point and representation.

The earlier Simscape cases used a lumped IMX636 assembly, TriScape200/GMAX3265-class imaging references and Terma T1 heads. Retain their results as dated model evidence. The current inventory uses the GSENSE6060BSI design and three ST-16RT2 trackers. Replace the legacy equipment assumptions in new cases.

## Open inputs

- Payload / ADCS / EPS / OBDH / Telecom / Propulsion: selected units and operating, non-operating and activation/charge temperature limits with reference points and manufacturer evidence.
- Subsystem owners: actual dissipation and mode duty, enclosure dimensions, thermal capacitance and mass distribution.
- Structures: confirmed bus and component geometry, common coordinate system, mounting interfaces, panel materials and radiator faces.
- Mission Analysis and ADCS: phase attitude, illumination, eclipses and orbital exposure.
- Thermal: passive network, predicted temperatures and sensitivities, radiator placement and area, heater power/energy and hardware mass/dimensions. Provide camera-to-tracker mount temperature differences for the 130–180 km case to Structures (Q-TH-01).

[brief]: https://github.com/jcnazareno/LETO/blob/jc/00_OrganizationalMatters/LETO_Meetings/LETO_MissedMeetings/LETO%201xA%20team%20brief.md
[pbs]: https://github.com/jcnazareno/LETO/blob/jc/02_SubSystems/05_Structure/05B_StructuresAnalysis/DRAFT_pbsStructures.xlsx
[questions]: https://github.com/jcnazareno/LETO/blob/jc/02_SubSystems/05_Structure/05Z_StructuresMiscellaneous/Appending%20Questions.txt
