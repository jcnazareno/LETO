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
