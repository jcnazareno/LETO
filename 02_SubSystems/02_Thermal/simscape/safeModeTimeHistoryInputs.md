# Safe-mode thermal time-history inputs

Define a seven-day orbital safe-mode case using the proposed equipment states in [ConOps](../../12_ConOps/equipmentStates.md) and the [mission baseline](../../12_ConOps/missionBaseline.md). This is an input specification, not a prescribed seven-day schedule. The current model can accept piecewise-constant heat histories at selected nodes using `Q_profile_W`; thermal loads must be derived from geometry, attitude and operating states before populating those arrays.

| Input | Available working basis | Required for orbital case |
|---|---|---|
| Duration | 168 h without ground contact, SYS-006 [TBR] | Start epoch, phase and safe-mode entry/recovery conditions. |
| Observation orbit | 2,700–2,800 km, 7.4–7.6 h period | Mission Analysis: dated seven-day position, eclipse start/end and lunar terrain view. The 57 min longest eclipse is a bound, not a cadence. |
| Attitude and surface exposure | Safe attitude proposed but not selected | ADCS/Structures: Sun/Moon angles, face normals, shadows; Thermal computes absorbed flux by face. |
| Equipment dissipation | Proposed equipment states and incomplete preliminary loads | EPS/OBDH/ADCS/Telecom/Payload: essential units, timed W and duty, off/standby losses, heat locations. |
| Charging and generation | Battery pack and array selection open | EPS: array generation, discharge/charge limits, state of charge, charger inhibit and heater allocations by interval. Electrical power and battery energy require a separate EPS model. |
| Hardware limits | Temperature register has candidate limits | Selected pack, assembled payload and essential electronics operating/survival limits at named temperature points. |
| Thermal network | Existing trial constant-cold network | Structures/Thermal: contact paths, node capacitances, installed heater ratings and thermostat bands. |

Use the actual interval boundaries as `time_s` samples. For each node, `heat_W` is the net prescribed absorbed or internally dissipated heat **in addition to** its constant `Q_W`; do not double count. Save the original timed source data and the resulting JSON, and independently check a transient energy balance. The fixed-cold bound and this input specification do not establish safe-mode compliance.
