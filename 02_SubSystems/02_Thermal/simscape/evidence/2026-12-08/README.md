# Matched crater-imager screening — 8 December 2026

[MATLAB comparison workbook](letoImagingComparison_20261208_173247_288.xlsx). The batch contains six cases per camera label. Each case has an editable SLX, exact input snapshot, run checks, node temperatures, mount differences and an Excel report.

All 12 runs completed 60,000 s of numerical settling and passed their heat-balance checks. The largest temperature difference from the independent analytical calculation was 4.87 × 10⁻⁶ K against a 0.01 K comparison tolerance. Both imager labels share a 5 W trial assembly load and the same heat paths, so the temperatures match for paired cases. Differences in screening margins come from the reference ranges.

| Case | Imager (°C) | Tracker heads (°C) | Tracker minus camera mount (K) | TriScape200 screen margin (K) | GMAX3265 analogue screen margin (K) |
|---|---:|---:|---:|---:|---:|
| 260 km baseline | 40.52 | 43.47 | 11.35 | +9.48 | −0.52 |
| 180 km baseline | 46.88 | 50.50 | 12.02 | +3.12 | −6.88 |
| 180 km, contact 1.0 W/K | 41.88 | 50.50 | 12.02 | +8.12 | −1.88 |
| 180 km, contact 2.0 W/K | 39.38 | 50.50 | 12.02 | +10.62 | +0.62 |
| 180 km, panel-to-radiator 4.0 W/K | 34.48 | 40.09 | 14.01 | +15.52 | +5.52 |
| 180 km, radiator 0.75 m² | 36.57 | 41.85 | 13.68 | +13.43 | +3.43 |

The TriScape200 screen uses the candidate vendor operating range of −10 to +50 °C. The new imager screen uses 0 to +40 °C from the commercial MV-CH650-90YM V2 camera as an analogue. See [imaging comparison](../../imagingComparison.md) for source distinctions and reproduction commands. LETO allowable ranges and hardware inputs remain open.
