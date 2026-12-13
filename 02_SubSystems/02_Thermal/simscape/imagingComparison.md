# Matched crater-imager screening

The comparison uses the same seven-node network for the TriScape200 reference and GMAX3265-based imager concept. Both use a provisional 5 W assembly load. Tracker loads, panel properties, solar assumptions and links are shared. Imaging-mode bus heat and direct Sun are excluded. The common baseline has 0.5 W/K imager contact, a 2 W/K panel-to-radiator link, and 0.50 m² radiator area. Each 180 km sweep changes one parameter.

These matched assumptions produce identical temperatures for both camera labels. The cases compare altitude and heat-path sensitivities against two different reference ranges. A physical comparison of the cameras requires their own dissipation, mounting paths, equipment limits and temperature reference points.

## Temperature references

- **TriScape200 operating screen:** −10 to +50 °C [TBC], Simera Sense document 038583 Rev 3, Tables 1-1 and 7-1. The published survival range is −20 to +60 °C [TBC].
- **GMAX3265-based imager analogue screen:** 0 to +40 °C, the working range of the commercial MV-CH650-90YM V2 camera, which uses the GMAX3265. Its upper limit is a conservative screening threshold relative to the higher upper limits in other camera examples. The vendor temperature reference and LETO assembly node are not established as equivalent. LETO operating and survival limits remain TBD. No storage limit is used as a survival limit.

Sources: [TriScape200 datasheet](https://satcatalog.s3.amazonaws.com/components/771/SatCatalog_-_Simera_Sense_-_TriScape200_-_Datasheet.pdf) · [MV-CH650-90YM V2 datasheet](https://www.viscontechnology.com/filesdirectserver/itp1/4f1o1r2c5e63/MV-CH650-90YMV2CoaXPressAreaScanCameradatasheet20251015z-z1320325938140.pdf#page=2)

### Published GMAX3265 camera references

The same GMAX3265 detector appears in several commercial cameras. Published operating ranges vary by camera and temperature reference point.

| Source | Published operating temperature | Scope |
|---|---|---|
| Gpixel GMAX3265 product page | No operating range listed | Bare detector public specification |
| MV-CH650-90YM V2 | 0 to +40 °C | Commercial camera working range used as the screening analogue |
| MV-CH650-90YM/YC | 0 to +50 °C | Working range of a different camera configuration |
| iRAYPLE AX5F57MX250E | −30 to +50 °C | Commercial camera operating range |
| Adimec D-65A30, Rev 1.5 | +5 to +70 °C | Sensor temperature in the specified camera, with a different measurement point from the LETO assembly node |

The 0 to +40 °C interval is a named analogue screen. The ranges above do not define a common sensor specification or a LETO operating allocation. Storage ratings are handling references. Flight survival limits remain open.

Sources: [Gpixel](https://gpixel.com/en/pro_details_1187.html) · [MV-CH650-90YM/YC](https://visiontechnik.de/wp-content/uploads/MV-CH650-90YM-CoaXPress-Area-Scan-Camera_datasheet_20230506_6261_GK.pdf#page=2) · [iRAYPLE](https://file.irayple.com/dataSheet/en/AX5F57MX250E_Datasheet_2025-08-18.pdf#page=2) · [Adimec Rev 1.5](https://flir.netx.net/file/asset/74623/original/attachment/)

## Independent steady calculation

The nadir disk ratio scales the 260 km incident lunar loads by 1.08519 at 180 km. Panel absorbed heat rises from 260.655 W to 282.859 W. The fixed equipment loads determine the imager and tracker temperature drops through their contacts. The remaining conductive equations express panel and mount temperatures in terms of the radiator temperature. Solve the scalar balance by equating combined plate and radiator emission to absorbed heat plus 6.6 W internal dissipation. The 260 km result reproduces the archived Simscape run to the precision shown.

| Case | Imager (°C) | Tracker (°C) | Tracker mount minus camera mount (K) |
|---|---:|---:|---:|
| 260 km baseline | 40.52 | 43.47 | 11.35 |
| 180 km baseline | 46.88 | 50.50 | 12.02 |
| 180 km contact 1.0 W/K | 41.88 | 50.50 | 12.02 |
| 180 km contact 2.0 W/K | 39.38 | 50.50 | 12.02 |
| 180 km panel-to-radiator path 4.0 W/K | 34.48 | 40.09 | 14.01 |
| 180 km radiator area 0.75 m² | 36.57 | 41.85 | 13.68 |

The analytical CSV records both camera labels and their margins to their respective screens. These margins do not verify compliance. No cold case is included. Check the effect of increased heat rejection on survival heater demand before selecting a configuration.

## Run

Extract the ZIP at the LETO root. It adds JSON cases and a runner for the existing Simscape builder. Open `02_SubSystems/02_Thermal/simscape` in MATLAB with Simulink and Simscape.

```matlab
[results, checks] = runLetoMissionCase("imaging_compare_gmax_180_base");
summary = runLetoImagingComparison;
```

The first command generates an editable SLX and report for one case. The second runs all 12 cases and exports a timestamped comparison workbook. Check the heat-balance status and agreement with the analytical temperatures. The [8 December MATLAB evidence](evidence/2026-12-08/README.md) records all 12 passes and identifies the original workbook and per-case artifacts.
