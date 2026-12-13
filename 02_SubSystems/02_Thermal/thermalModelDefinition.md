# Thermal model definition and verification

## Analysis status

The **5 December 2026 MATLAB rerun passed both analytical benchmarks and the steady heat-balance checks for all four spacecraft cases**. The largest spacecraft residual was 5.68 × 10⁻¹⁴ W against a limit of 1 × 10⁻⁶ W. The imaging and observation runs use the screening assumptions listed below. Equipment compliance and architecture selection remain open.

| Case | Result from the rerun | Interpretation |
|---|---|---|
| Two-node benchmark | Plate 364.746 K. Camera 366.746 K at 0.50 W/K and 365.746 K at 1.00 W/K. | Both analytical checks passed. |
| Crater imaging | TriScape200 +40.52 °C. Both Terma heads +43.47 °C. Tracker-side mount 11.35 K warmer than camera-side mount. | Camera is 9.48 K below its candidate upper operating limit in this screen. The Terma temperature is within the cited qualification range and above the datasheet’s +30 °C reduced-performance point. Structures needs the mount temperatures for alignment analysis. |
| Observation A | IMX636 assembly −55.11 °C | Science band open. |
| Observation B | IMX636 assembly −89.78 °C | Science band and cold-survival heater demand open. |
| Observation C | IMX636 assembly −42.21 °C with 0 W cooler draw | The assembly was already below the −40 °C trial setpoint. Cooling capacity was not exercised. |

The [run evidence](simscape/evidence/2026-12-05/README.md) contains the original MATLAB outputs, generated SLX models and exact input snapshots. The requirements and trade workbooks contain dated evidence sheets. Verification remains open where LETO inputs or limits are pending.

| File | What to use it for |
|---|---|
| [Thermal subsystem requirements](thermalSubsystemRequirements.xlsx) | Requirement IDs, equipment limits, and margin policy |
| [Thermal trade-off](thermalTradeOff.xlsx) | The three alternatives, case plan, and verification matrix |
| [Thermal input register](thermalInputRegister.xlsx) | Starting values by case, their basis, and what needs clarification |
| [Simscape instructions](simscape/README.md) | Commands and how to read the terminal and Excel reports |

## Matched imager screening

The [8 December MATLAB batch](simscape/evidence/2026-12-08/README.md) compared TriScape200 and GMAX3265-based imager labels with matched provisional 5 W loads and heat paths. All 12 cases passed. Moving from 260 km to 180 km increased the baseline imager temperature from 40.52 to 46.88 °C. At 180 km, increasing imager contact from 0.5 to 2.0 W/K reduced the imager temperature to 39.38 °C and retained the 12.02 K mount-to-mount difference. The cited GMAX3265 camera ranges vary by module and temperature reference. The 0 to +40 °C commercial-camera band is a screening analogue. See [matched imager comparison](simscape/imagingComparison.md) for the calculation, sources and sweep results.

## Ground operations and thermal interfaces

The themed pitch Ground & Operations slide uses a preliminary downlink sizing assumption of 2 Mbit/s for 4 h/day at 80% efficiency, equivalent to 23.04 Gbit/day. This is a throughput assumption. Communication thermal cases require actual transmit and receive dissipation, attitude, contact timing and overlap with science. These inputs remain open. ConOps defines the mode histories with Telecom, OBDH, ADCS and EPS. Thermal evaluates the governing temperature excursions and heater demand.

The seven-day SYS-006 case is a no-ground-contact endurance case. Use the same equipment states, attitude, illumination, eclipse and recharge timeline in Thermal and EPS. The archived steady runs and the matched-imager batch do not establish safe-mode endurance.

## Screening boundaries and verification status

The imaging case is an optical-panel network. Its combined bus and radiator node excludes imaging-mode bus dissipation. A confirmed spacecraft case requires an imaging-mode heat load and a validated heat path from the bus to the radiator. A separate bus node is appropriate if the installed connection has appreciable resistance. The archived imaging temperatures support a panel screening comparison.

The observation runs share the prescribed dark-side environment and trial bus and camera loads. They compare three trial design packages with different installed radiator areas.

| Option | Modelled radiator area | Included heat paths |
|---|---:|---|
| A | 0.50 m² | Shared bus radiator |
| B | 0.60 m² | 0.50 m² bus radiator and 0.10 m² camera radiator |
| C | 0.65 m² | 0.50 m² bus radiator and 0.15 m² cooler hot-side radiator |

For the trade, size each design against common requirements or set an agreed area constraint. Account for installed radiator area, hardware mass and cooling and heater power in the selection. The archived C case operated with the cooler off. The fixed-COP model requires an operating point that demands cooling and validation against a capacity and power map before selection.

Panel output values are temperature differences in K. Structures requires the mount geometry and the temperature field to determine gradients in K/m and alignment error.

## Model scope and fidelity

The Simscape builder works for the six archived cases. It can reuse the existing node-and-link model with confirmed values wherever the installed spacecraft has the same heat paths, equipment locations and temperature reference points. Run results were obtained using a mix of repo-backed values, derived environment inputs, trial hardware values and numerical starting settings. The 100 J/K default and 60,000 s settling interval support the steady runs. Use physical heat capacities, a defined prior thermal state and mission time histories for transients.

| Design condition | Model treatment |
|---|---|
| A node still represents the same physical hardware or panel region, and heat flows through the same links | Keep the topology. Replace trial heat loads, effective conductances, exposed areas, coating properties and incident fluxes. Update the reporting limits to the approved values. |
| Hardware arrangement or a heat path changes | Update the case topology. Examples include a separate bus panel and radiator with appreciable thermal resistance, a separate tracker electrical unit, asymmetric head mounts, or a relocated radiator. Split lumped nodes where a temperature difference matters to equipment limits or alignment. |
| Cold, safe-mode, eclipse, restart or manoeuvre verification is required | Add the applicable battery, propulsion and heater nodes and links. Add physical capacitances, mode and environment histories, and heater and interlock logic. The runner can report transient extrema, coincident heater peak W and integrated heater Wh when provided with a transient case. Its steady residual check is disabled for transients. Independent transient energy validation and mission mode histories remain open. |
| Active cooling is considered for selection | Verify C over an operating point that actually calls for cooling. Replace the trial setpoint and fixed COP with the approved temperature target and a validated capacity and power model across the expected temperature lift. |

Re-run the analytical benchmarks after changing common builder logic. For each revised spacecraft case, check topology, numerical convergence and a case-specific independent heat balance or plausibility check.

## Analysis sequence

1. **Verify the builder. Complete for the archived run.** Run the two benchmarks. Both temperature errors must be at most 0.01 K and each nodal heat-balance residual below 1 × 10⁻⁶ W. Keep the regenerated workbook for the §5.3 plausibility check.
2. **Run crater imaging. Screening complete.** Generate the seven-node model with the TriScape200, both Terma heads, their mount regions, external panel face and bus radiator. The archived run used steady initialization followed by 60,000 simulated seconds to allow numerical settling. This is a solver setting. The generated workbook records run checks, temperature screens and panel gradients. Evaluate mount temperature differences with Structures for STR-006.
3. **Run flash observation A/B/C. Screening complete.** The archived runs use a common 3,000 km dark-side environment with assumed loads. Governing hot observation conditions remain open. Use the same orbit and external conditions, electronics operation and common bus boundary. A shares the bus radiator, B has a dedicated passive radiator and C adds active cooling. Compare camera temperature, radiator area and cooler electrical power. Record any cooler result against the trial setpoint and keep TH-003 open until Payload gives an operating band. Use an observation or calibration timeline for TH-004 drift.
4. **Confirm design inputs and build the missing transient cases.** Confirm Payload’s science band and mode heat loads, then agree installed geometry, coatings and heat paths. Re-run the common screens with those inputs, including an Option C case where cooling is demanded. Add battery and selected propulsion hardware, heat capacities, heater logic and the applicable activation or charging limits. Check eclipse, restart, the seven-day safe-mode case, and faults such as cooler-off and heater stuck on. Use §7.2 to cover crater imaging, observation, calibration, safe mode, communications and manoeuvres. For each mode, show which run bounds its loads, exposure and duration or add a case if needed. Screen beginning and end of life with sourced or bounded coating properties.
5. **Compare A/B/C with confirmed common inputs and select a configuration.** Compare viable options on temperature margins and faults, heater peak W and energy Wh, radiator area, hardware mass and cost. Make the selection traceable to those comparison runs.
6. **Run the selected configuration and finalize §5.3.** Run the actual governing modes and hot/cold mission cases using the confirmed topology, approved limits and time histories. Record evidence for each applicable requirement in the trade workbook. Agree the design-margin policy and cite its basis before claiming compliance. In §5.3 include the network, inputs, assumptions, interfaces, modes, case-specific plausibility checks and results. Carry budgets into §9.2 and verification into §9.3. Regenerate the submitted outputs and reconcile them with the report. Include the individual AI log.

## Report traceability

Checked against the supplied LETO report revision, §§5.3, 7.2, 9.2 and 9.3, and the Space Mission Design Report Guide WS26/27 sections on code, trade-offs, simulation and Thermal Control.

| Report requirement | Current evidence | Outstanding report content |
|---|---|---|
| §5.3 contributors and design requirements | The requirements workbook has the working thermal IDs and verification methods. | Fill the contributors and trace the design and results to the relevant Chapter 4 requirement IDs. |
| Passive and active trade-off | Steady Simscape screens for A, B and C. | Use common confirmed conditions and compare at least two realistic alternatives. Give a sourced numerical result and unit for each option and criterion where feasible, including temperature margins, electrical W, heater Wh and hardware kg. Explain any qualitative criterion. State the selection and how it enters the baseline. If using weighted scoring, cite the weights and scoring scale and test whether weight changes reverse the choice. |
| Simscape model, inputs and assumptions | Case files, generated SLX models, input register and archived outputs. | Include a labelled network figure, tool/version, delivered node count and fidelity, case purpose and requirement, input sources, and how each material simplification affects the result. Cite the repository location. |
| Mission phases, modes and hot/cold cases | Steady imaging and observation screens. | Trace thermal loads, attitudes and durations to §7.2 across mission phases and applicable modes. Document the governing hot and cold cases and the beginning- and end-of-life optical-property basis. Explain how each case bounds any other mode it covers. |
| Plausibility and hardware temperatures | Two analytical benchmark passes and spacecraft nodal balance checks. | Give an independent plausibility check for each reported mission simulation, such as a reduced hand calculation or a cited reference. For each critical component, plot or tabulate predicted temperature, applicable range, reference point and margin. Include battery and propellant hardware where applicable. |
| Thermal interfaces, survival heaters and mass | Imaging mount gradients and trial geometry. | Document interfaces with Payload, ADCS, Structures, EPS and Propulsion. Report peak coincident heater power, energy in governing intervals, and itemised thermal hardware mass. Transfer the governing budgets and cited margin policy into §9.2 Table 9.1. |
| Verification and reproducibility | Dated workbook evidence and exact case snapshots. | Report critical compliance, performance, margin and open dependencies in §9.3 using the stable requirement IDs. From a clean MATLAB session, rerun the submitted cases and reconcile every reported simulation value and budget against the outputs. Keep the essential method and results in the report itself and include the individual AI log in the submission. |

## Input provenance and open parameters

The register lists the distributed thermal inputs. Each JSON case provides the acceptance tolerances and the cited temperature limits used by its report. The Simscape runner uses the JSON case files. On each run it exports the exact JSON used so a changed input can be traced.

| Input | Value used | Basis and clarification |
|---|---|---|
| Orbit altitude labels | 260 km imaging and 3,000 km observation | From the SRR Appendix C power cases. The defined orbit and attitude for each thermal run still need confirmation. The JSON uses prescribed fluxes. |
| Lunar forcing | Imaging panel 993 W/m² lunar IR and 124 W/m² albedo. Observation surfaces 0.62 W/m² lunar IR. | Derived screen using a uniform lunar disk, representative 390 K daylight and 95 K night temperatures, a 0.12 reflectance assumption and the case altitudes. At 260 km the nadir view factor is approximately 0.7566. At 3,000 km it is about 0.1345. Zero direct Sun and other zero incident loads are case assumptions to check with actual geometry and attitude. |
| Imaging heat loads | TriScape200 5 W trial. Terma 0.8 W per head. | Terma's 0.8 W is repo datasheet electrical consumption. The model assumes all of it is dissipated locally. Confirm Payload's imager dissipation and ADCS's head count, head placement and any separate 2.5 W electrical unit. |
| Observation heat loads | 2 W at the IMX636 assembly and 40 W at the bus | Placeholder lumped loads. Confirm per-mode loads with Payload and EPS. |
| Shape, material and links | Lumped isothermal regions. Imaging contact 0.5 W/K, lateral panel spreading 3.0 W/K, through-thickness 2.5 W/K and panel-to-bus 2.0 W/K. | The JSON prescribes effective conductances. The model has no selected panel alloy, sandwich layup, thickness or contact footprint. Structures supplies them or bounds the equivalent links. |
| Areas and coatings | Imaging face 0.30 m². Common bus radiator 0.50 m². B camera radiator 0.10 m². C hot-side radiator 0.15 m². Trial emissivity and IR absorptivity 0.85, solar absorptivity 0.20. | Placeholders. Confirm installed areas and normals, coating, beginning- and end-of-life properties, and which surfaces are exposed. A zero-kelvin radiation sink is an ideal model boundary. |
| Equipment ranges | TriScape200 candidate operating −10 to +50 °C, survival −20 to +60 °C. Terma T1 head qualification −40 to +65 °C. | Both are in the submitted requirements workbook. The Terma datasheet flags reduced sensor performance above +30 °C. Match each limit to the node reference point and confirm the LETO allocation. |
| IMX636 and cooler | TH-003 band TBD. Option C assumes a 233.15 K setpoint, COP 0.50 and 100 W pumping cap. | Placeholders. The repo Payload trade's proposed dark-current target does not give a temperature conversion. Obtain the science band and vendor performance versus temperature lift. |
| Capacitance | 100 J/K per node where a case has no capacitance input | Numerical placeholder for settling. Derive capacitances from node masses and specific heats before using a transient to assess mission time or energy. |

### Equipment power reconciliation

The imaging screen allocates 0.8 W of local heat to each of two Terma T1 optical heads, for 1.6 W total. The screened topology excludes the separate 2.5 W electrical unit. The Mission Analysis orbit trade uses a 3.3 W T1 equipment entry. Resolve the equipment scope with ADCS and EPS before reconciling the power budget and thermal hot case. For two optical heads plus one shared 2.5 W electrical unit, the datasheet-based total would be 4.1 W. This is a configuration check. The installed architecture and the mounting location of any electrical unit determine its heat allocation.

The radiation blocks use 0 K as an ideal reference. Replacing it with 2.7 K changes the emitted-to-sink term by a fraction of order (2.7 K / surface temperature)^4 for the heated surfaces in the archived cases. The thermal mass default of 100 J/K is a numerical input for steady settling. Mission transients require physical node capacitance and mode histories.

### Outstanding mission evidence

- TH-003 and TH-004 require the confirmed IMX636 temperature band and an observation or calibration timeline. The archived steady runs provide no temperature-drift assessment. Option C also requires a case where cooling is demanded and a validated performance map.
- TH-002, TH-005, TH-007, TH-008 and TH-010 require mission survival, seven-day no-contact safe mode, heater energy and peak power, and fault cases. Add selected battery and propulsion hardware with applicable temperature limits. Earlier short-duration screens are insufficient for seven-day endurance.
- Complete or bound calibration, manoeuvre, communication and safe mode in the SYS-005 coverage record. Confirm beginning- and end-of-life optical properties. Reproduce the selected configuration results in the final report.

## Repo references checked

- [Submitted SRR, Appendix C](https://github.com/jcnazareno/LETO/blob/db7a6a52016cea0be25c8864dad6692bda2d27c7/00_OrganizationalMatters/LETO_SystemRequirementsReport/LETO__SRR.pdf)
- [Terma T1 datasheet](https://github.com/jcnazareno/LETO/blob/db7a6a52016cea0be25c8864dad6692bda2d27c7/02_SubSystems/06_Adcs/Datasheets/data-sheet-terma-t1-star-tracker-a4.pdf)
- [Payload sensor trade](https://github.com/jcnazareno/LETO/blob/db7a6a52016cea0be25c8864dad6692bda2d27c7/02_SubSystems/01_Payload/sensor_trade/sensor_trade.md)
- [Mission Analysis disturbance environment](https://github.com/jcnazareno/LETO/blob/db7a6a52016cea0be25c8864dad6692bda2d27c7/02_SubSystems/09_MissionAnalysis/supporting_studies/outputs/disturbance_environment_research_2026-10-29/disturbance_environment_research.md)

- [Mission Analysis T1 equipment entry](../09_MissionAnalysis/orbit_trade_explorer/leto_orbit/models/hardware.py)

## ConOps case coverage

The [ConOps thermal interface](thermalConOpsInterface.md) maps the screening cases to the proposed operating states and records the shared thermal and EPS inputs needed for safe mode. The single-heater fixture passed its analytical comparison in MATLAB. The provisional seven-day constant-cold screen completed in MATLAB. It reported 25.00 W coincident heater peak and 4,106.44 Wh, with a battery minimum of +3.45 °C and essential electronics minima below −69 °C under the trial inputs. See the [safe-mode screen evidence](simscape/evidence/safe-mode-constant-cold/README.md). The closed-loop Thermal/EPS mission case and hardware-limit verification remain open. Approved mission allocations and the remaining governing runs are required for verification.

The fixed cold-exposure screen places the battery below the candidate +10 °C charge minimum while remaining above the candidate 0 °C discharge floor. For TH-011 and SYS-006, compare battery temperature with the charge window during the EPS recharge opportunities in the shared safe-mode timeline.

The [2,700 km observation screen](simscape/evidence/observation-2700km/README.md) records the three MATLAB heat-balance passes, IMX636 temperatures and cooler status for the pitch orbit.
