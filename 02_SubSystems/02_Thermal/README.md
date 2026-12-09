# Thermal control

Thermal requirements, architecture trade and Simscape analysis for LETO. Report sections 5.3, 7.2, 9.2 and 9.3.

## Files

| File | Purpose |
|---|---|
| [thermalSubsystemRequirements.xlsx](thermalSubsystemRequirements.xlsx) | Requirement IDs, verification methods, candidate equipment limits and evidence status |
| [thermalTradeOff.xlsx](thermalTradeOff.xlsx) | Passive and active alternatives, comparison criteria and dated simulation evidence |
| [thermalInputRegister.xlsx](thermalInputRegister.xlsx) | Case parameters, source references, assumptions and pending inputs |
| [thermalModelDefinition.md](thermalModelDefinition.md) | Network definition, results, remaining analyses and report traceability |
| [simscape/](simscape/) | MATLAB model builder, JSON case definitions and archived MATLAB results |

## Analysis status

The 5 December 2026 MATLAB run passed two analytical benchmarks and the steady heat-balance checks for crater imaging and observation options A–C. The spacecraft cases use screening inputs. Design verification requires confirmed heat loads, thermal interfaces and applicable temperature limits. The architecture selection also depends on the cold cases, survival heater budgets and itemised thermal hardware mass.

The [Simscape README](simscape/README.md) records the MATLAB requirements, commands and output files. The [archived run](simscape/evidence/2026-12-05/README.md) includes the generated models, exact inputs and numerical results.

The [equipment power reconciliation](thermalModelDefinition.md#equipment-power-reconciliation) records the difference between the Terma optical-head heat used in the imaging screen and the Mission Analysis T1 power entry.

The [matched imager study](simscape/imagingComparison.md) records the 260/180 km and thermal-path comparison. The [8 December evidence](simscape/evidence/2026-12-08/README.md) contains the original MATLAB workbook and model files.

The [ground operations interface](thermalModelDefinition.md#ground-operations-and-thermal-interfaces) records the preliminary pitch downlink assumption and the inputs needed for communication and safe-mode cases.

[ConOps thermal interface](thermalConOpsInterface.md) maps the six operating modes and the proposed inter-window state to existing results, open case inputs and SYS-006 verification.

The [single-heater benchmark](simscape/evidence/heater-benchmark/README.md) passed in MATLAB. The [ConOps interface](thermalConOpsInterface.md#seven-day-constant-cold-screen) records the seven-day screening command and limits of the case.

The [seven-day fixed-cold run](simscape/evidence/safe-mode-constant-cold/README.md) records the first safe-mode screening evidence. The dated workbook evidence sheets describe the earlier analysis state. SYS-006 requires the joint Thermal/EPS case.

The [2,700 km observation screen](simscape/evidence/observation-2700km/README.md) records the three MATLAB heat-balance passes, IMX636 temperatures and cooler status for the pitch orbit.
