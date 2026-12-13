# Observation trade at 2,700 km

The three 2,700 km dark-side observation cases completed 60,000 s and passed the steady heat-balance check. All use the same trial loads as the 3,000 km reference cases, with incident lunar IR scaled from 0.62 to 0.706667 W/m². The IMX636 science band remains open.

| Option | IMX636 (°C) | Maximum residual (W) | MATLAB report |
|---|---:|---:|---|
| A | -55.07 | 1.71e-13 | [Report](leto_observation_optionA_shared_radiator_2700km_report.xlsx) |
| B | -89.72 | 1.07e-13 | [Report](leto_observation_optionB_dedicated_radiator_2700km_report.xlsx) |
| C | -42.16 | 8.53e-14 | [Report](leto_observation_optionC_active_cooling_2700km_report.xlsx) |

Option C drew 0 W because the detector was below its trial setpoint. The temperature spread was 47.56 K. These results are screening evidence and do not close TH-003 or select an architecture. See the [case inputs and run commands](../../observation2700km.md).
