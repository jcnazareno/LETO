# Thermal mode heat loads

Preliminary heat-load inputs for Architecture A. Read with the [component register](thermalComponentRegister.md), [temperature limits](thermalTemperatureLimits.md), and [ConOps equipment states](../12_ConOps/equipmentStates.md). Values are electrical allocations in W, not yet verified heat dissipated at each thermal node. Confirm the electrical margin, RF power, external work, and heat split before entering them as thermal sources.

## Working loads by mode

| Equipment / proposed node | Flash observation | Calibration | Crater imaging | Orbit manoeuvre | Communication | Safe | Basis and action |
|---|---:|---|---:|---|---|---|---|
| IMX636 heads | 6–8 total, 1/head | Conditional, TBD | OFF; residual TBD | Standby TBD | Standby TBD | OFF; residual TBD | 12 December team brief; Payload to confirm count, duty and physical dissipation. |
| GSENSE6060BSI imager assembly | OFF; residual TBD | Conditional, TBD | Approx. 8 | Checkout conditional, TBD | Standby TBD | OFF; residual TBD | Brief assumption for whole assembly; Payload to confirm mode heat split. Sensor-only flyer value 4.6 W is not an additional load. |
| Flight computer enclosure | 23 combined with eight heads, including 20% sizing margin | TBD | TBD, event FPGA OFF | TBD | TBD | Essential load TBD | Brief; OBDH to remove electrical margin before assigning physical heat and separate board/card loads. |
| Four reaction wheels | 8 total at 2/wheel | Duty TBD | 16 total at 4/wheel | Duty TBD | Duty TBD | Essential subset TBD | Brief; 25 W/wheel peak requires a separate timed case, not continuous dissipation. |
| Three ST-16RT2 trackers | 1.5 total at 0.5/head | 1.5 if all ON | 1.5 if all ON | Conditional, TBD | Conditional, TBD | Conditional, TBD | Brief; ADCS to confirm powered head count. Vendor ICD upper normal heat 1/head is a sensitivity. |
| Sun sensors / IMU | TBD | TBD | TBD | TBD | TBD | TBD | ADCS selection and duty. |
| Propulsion hardware and conditioning | TBD | TBD | TBD | TBD, transient | TBD | TBD | Propulsion to distinguish valve electrical power, thermal preheat and survival conditioning. |
| Battery / PCDU / array drive | TBD | TBD | TBD | TBD | TBD | TBD | EPS to provide electrical losses and charge/discharge heat. |
| Transceiver / PA / antenna drive | Receiver conditional, TBD | Conditional, TBD | Conditional, TBD | Conditional, TBD | Approx. 45 transmitting electrical estimate; actual heat TBD | Receiver conditional, TBD | Earlier sketch only; Telecom to split RF output, electronics heat, antenna drive and receive power. |
| Thermal heaters | Controlled, TBD | Controlled, TBD | Controlled, TBD | Controlled, TBD | Controlled, TBD | Controlled, TBD | Size after passive cold cases and selected thermostat bands; report coincident peak and integrated energy. |

**Known partial electrical subtotals:** observation 40.5 W with eight heads (8 + 23 + 8 + 1.5); imaging 25.5 W (8 + 16 + 1.5), excluding the still unknown imaging computer load. These are not spacecraft totals or directly usable node heat inputs. With six event heads, the corresponding observation subtotal is 38.5 W only if the 23 W computer allocation remains valid; OBDH must confirm whether it scales with head count.

## Case input rules

1. Assign source heat to the component where it is physically lost. Keep the 23 W computer allocation whole until OBDH provides a board split. Do not double-count camera sensor and assembly power, or the combined PCDU/radio sketch estimate and individual radio loads.
2. For each of the six modes, record ON/OFF/standby state, number powered, electrical W, dissipated W, duty, duration, and source. TBD remains an open model input. A zero value is permitted only for a confirmed unpowered device with negligible residual loss.
3. Run flash observation with six and eight active heads as applicable. Run imaging at the confirmed camera load; 8 W is an assumption. Represent calibration, manoeuvre, communication and safe mode with confirmed loads or show that another case bounds their exposure, load and duration.
4. Model separate and concurrent communication cases if concurrency is approved. Use simultaneous transmitter and observing loads only when their physical heat and duty are supplied.
5. Keep seven-day safe-mode heater results from the earlier constant-cold screen as historical trial evidence. They are not a current Architecture A mode load or an orbital power budget.

## Inputs for thermal model cases

Payload: per-head and imager active/idle/standby heat, duty and location. OBDH: computer heat by mode and internal split. ADCS: wheel/tracker count and timed slew/peak profile. EPS: battery/PCDU losses and heater allocation. Telecom: receiver/transmitter heat and duty. Propulsion: selected equipment conditioning and transient profile. ConOps/Mission Analysis: mode durations, overlap, attitude and eclipse sequence. Thermal then maps these values to physical nodes and evaluates hot, cold and safe cases.
