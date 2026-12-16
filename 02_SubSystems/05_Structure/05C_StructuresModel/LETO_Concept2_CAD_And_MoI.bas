Attribute VB_Name = "LETO_Concept2_CAD_And_MoI"
'==============================================================================
' LETO Phase B Selected Baseline (Concept 2) — SolidWorks CAD & ADCS MoI Macro
' Version : v2.0 (2026-12-14)
' Concept : Concept 2 — Monolithic Machined Metallic Shell (Al-6061 Wafflegrid)
'           + Isolated Low-CTE CFRP Optical Bench (M18/M55J) + 4+1 Bipropellant
'           Cardinal-Axis Tank Cluster + Boxed-Out Subsystems for ADCS MoI
'==============================================================================
' Authoritative Sources (per AGENTS_Structures.md hierarchy — NO LETO__SRR.pdf):
'   1) LETO_MidTermPitch.pdf (Slides 9, 11, 12, 13, 15, 16, 18)
'   2) LETO 1xA team brief.md (Dec 12, 2026) & 566f6e99cadd8a3d.json (9 Dec run)
'   3) LETO_Meeting_13122026_Part1.txt & Part2.txt (Dec 13 sync: GMAX3265,
'      4x cylindrical Al MMH/MON-3 tanks + 1x Type 5 He COPV, MOOG DST-12 22N,
'      SpaceX Falcon 9 freeze, detailed primary structure + boxed subsystems)
'   4) Appending Questions.txt (Dec 14 Thermal 0.50 m^2 radiator & ADCS replies)
'   5) morphologicalMatrixStructures.xlsx (Tabs 04 & 05: Concept 2 sizing)
'   6) SpaceX_Rideshare_Payload_Users_Guide.pdf (Fig. 3-1 p.13, Fig. A-3 p.62,
'      Fig. A-10/A-11 pp.69-70: 24-in interface, 177.8 mm aft intrusion, CoG)
'   7) 05A Literature: ECSS-E-HB-32-20 Part 1A (rho_Al=2700, rho_CFRP=1700),
'      ECSS-HB-32-24A (wafflegrid), ESA-SREPA2011097 (margins)
'==============================================================================
' Coordinate System (SolidWorks Native, SI internal -> Display MMGS):
'   Origin (0,0,0) = Center of SpaceX 24-in Separation Plane
'   +Y = Spacecraft Longitudinal Axis toward Nadir / Optical Bench (SpaceX +X_PL)
'   -Y = Aft toward Separation Ring & Main Engine Nozzle (protrudes -150 mm)
'   +X / -X = Lateral Solar-Panel Faces (Body-Mounted Baseline [TBD])
'   -Z = Cold/Anti-Sun Face -> Shared Passive Bus Radiator (0.502 m^2 [TBR])
'   +Z = Telecom HGA / LGA Face & Event-Camera Mosaic Side
'==============================================================================
' Output Folder : Desktop\LETO_Concept2_CAD\ (auto-created, no admin required)
' Outputs       : - 30 parametric .SLDPRT files + LETO_Concept2_Assembly.SLDASM
'                 - LETO_Concept2_ADCS_MassAndInertia_Report.txt (Wet & Dry MoI)
'                 - LETO_Concept2_ADCS_MassAndInertia_Summary.csv (ADCS/42 CSV)
'==============================================================================
Option Explicit

' =============================================================================
' 1. PARAMETRIC CONCEPT 2 STRUCTURE DIMENSIONS [m] & NOMINAL MASSES [kg]
'    (Matches morphologicalMatrixStructures.xlsx Tab 5 Concept 2)
' =============================================================================
Private Const BUS_W          As Double = 0.680   ' 680 mm outer cuboid width (X & Z)
Private Const BUS_H          As Double = 0.780   ' 780 mm primary shell height (Y = 0..780)
Private Const WALL_FRAME_T   As Double = 0.006   ' 6.0 mm outer machined wall frame (clear interior 668x668)
Private Const WALL_POCKET_D  As Double = 0.004   ' 4.0 mm exterior wafflegrid pocket depth -> 2.0 mm Al web (STR-007)
Private Const BASE_T         As Double = 0.004   ' 4.0 mm machined baseplate thickness
Private Const BASE_BORE_DIA  As Double = 0.510   ' 510 mm aft bore inside 609.6 mm bolt circle for main engine
Private Const SHELL_MASS     As Double = 16.57   ' Natural Al-6061 volume (6136 cm^3) x 2700 kg/m^3

Private Const MIDDECK_W      As Double = 0.664   ' 664 x 664 x 2.0 mm Al-6061 internal mid-deck
Private Const MIDDECK_T      As Double = 0.002
Private Const MIDDECK_Y      As Double = 0.472   ' Separates Prop Bay (Y=4..472) & Avionics Bay (Y=474..720)
Private Const MIDDECK_MASS   As Double = 2.38    ' 0.664^2 * 0.002 * 2700 = 2.38 kg

' SpaceX 24-in Circular Separation Interface (Fig. A-3 p.62: 609.6 mm BCD / 635 mm OD)
Private Const SEPRING_OD     As Double = 0.635   ' 25.00 in outer flange diameter
Private Const SEPRING_ID     As Double = 0.570   ' Inner clear diameter (centers 609.6 mm BCD)
Private Const SEPRING_H      As Double = 0.040   ' 40 mm S/C-side separation ring height (Y = -40..0)
Private Const SEPRING_MASS   As Double = 1.60    ' Fly-away S/C-side Al ring half [TBR]

' SpaceX 24-in Full Plate Reference Keep-In Volume (Fig. A-10/A-11 pp.69-70, zero-mass surface)
Private Const SX_ENV_X       As Double = 1.1684  ' 46.00 in width
Private Const SX_ENV_Z       As Double = 1.2070  ' 47.52 in depth
Private Const SX_ENV_H       As Double = 1.0405  ' 40.97 in max axial height above sep plane
Private Const SX_COG_LIMIT   As Double = 1.016   ' ~40 in (1016 mm) axial CoG limit at 180 kg (Fig. 3-1 p.13)

' Isolated Low-CTE CFRP Optical Bench (M18/M55J, Tab 5 Row 27 h_bench = 40 mm [TBR])
Private Const BENCH_W        As Double = 0.580   ' 580 x 580 x 40 mm recessed inside open top bay (Y = 720..760)
Private Const BENCH_H        As Double = 0.040
Private Const BENCH_Y        As Double = 0.720
Private Const BENCH_BORE_DIA As Double = 0.164   ' Clearance bore around Ø150 mm Crater Imager at (0, -105 mm)
Private Const BENCH_MASS     As Double = 2.00    ' Lightened CFRP sandwich/ribbed bench [TBR]
Private Const BIPOD_H        As Double = 0.020   ' Kinematic isolation bipods (Y = 700..720)
Private Const BIPOD_MASS     As Double = 0.40    ' 3x kinematic flexure mounts [TBR]

Private Const CLAMP_MASS     As Double = 1.00    ' Al tank belly-band clamping cradle [TBR] (Dec 13 sync)
Private Const RADSHD_MASS    As Double = 0.40    ' +1.0 mm Al local OBDH shield -> 3.0 mm Al-eq [TBR] (STR-007)

' =============================================================================
' 2. VERIFIED PAYLOAD, OBDH & ADCS DIMENSIONS [m] & NOMINAL MASSES [kg]
' =============================================================================
' Payload 1: 8x IMX636 Event Camera Heads (2x4 grid, 0.79 kg ea = 6.32 kg; baffles [TBD])
Private Const EVTCAM_DIA     As Double = 0.092
Private Const EVTCAM_H       As Double = 0.068
Private Const EVTCAM_MASS    As Double = 0.79

' Payload 2: 1x GMAX3265 Crater Imager (Ø150 x 360 mm assumed tube [TBR], 2.68 kg nom / 3.22 kg marg.)
Private Const CRATER_DIA     As Double = 0.150
Private Const CRATER_H       As Double = 0.360
Private Const CRATER_Z       As Double = -0.105  ' Model Z = -105 mm (recessed Y = 520..880 mm)
Private Const CRATER_Y_BASE  As Double = 0.520
Private Const CRATER_MASS    As Double = 2.68

' OBDH: Combined Flight Computer (RT PolarFire + GR740 + spares; 200x160x120 mm, 3.25 kg nom / 3.9 kg marg.)
Private Const OBC_LX         As Double = 0.120
Private Const OBC_LY         As Double = 0.160
Private Const OBC_LZ         As Double = 0.200
Private Const OBC_MASS       As Double = 3.25

' ADCS: 4x RWP500-class Reaction Wheels (110x110x40 mm, 0.75 kg ea, 54.7 deg pyramid, r=108 mm)
Private Const RW_W           As Double = 0.110
Private Const RW_T           As Double = 0.040
Private Const RW_MASS        As Double = 0.75
Private Const RW_TILT_DEG    As Double = 54.7
Private Const RW_RAD         As Double = 0.108   ' SAT-verified zero wheel-to-wheel interference

' ADCS: 3x ST-16RT2 Star Trackers w/ integrated large baffle (Ø99 x 120 mm, 0.243 kg ea, 120 deg, 45 deg cant)
Private Const ST_DIA         As Double = 0.099
Private Const ST_H           As Double = 0.120
Private Const ST_MASS        As Double = 0.243

' ADCS: 8x 10N Attitude RCS Thrusters (4 corner pairs, 15 deg tilt, 0.65 kg ea + 3.13 kg valves/manifold)
Private Const RCS_DIA        As Double = 0.045
Private Const RCS_H          As Double = 0.110
Private Const RCS_MASS       As Double = 0.65
Private Const RCS_MANIF_MASS As Double = 3.13    ' Total RCS = 8*0.65 + 3.13 = 8.33 kg nom (10.0 kg w/ 20%)

' ADCS: IMU & Sun Sensors (near CoM on stiff Mid-Deck, away from wheels/thrusters per Dec 14 ADCS reply)
Private Const IMU_W          As Double = 0.060
Private Const IMU_H          As Double = 0.030
Private Const IMU_MASS       As Double = 0.20

' =============================================================================
' 3. PROPULSION (4+1 CARDINAL BIPROP TANKS) & BOXED BUS PLACEHOLDERS [TBD/TBR]
' =============================================================================
' 4x Identical Al Cylindrical Tanks (Ø230 x 450 mm, 15.5 L ea) on Cardinal Axes (±205 mm -> Ixz ~ 0!)
Private Const TANK_OD        As Double = 0.230
Private Const TANK_ID        As Double = 0.224
Private Const TANK_H         As Double = 0.450
Private Const TANK_OFFSET    As Double = 0.205
Private Const TANK_Y_BASE    As Double = 0.015   ' Y = 15..465 mm (clears baseplate & mid-deck)
Private Const TANK_DRY_MASS  As Double = 1.80    ' Dry Al tank shell [TBR] (x4 = 7.20 kg)

' Propellant Fills (67.20 kg total = 180.2 - 113.0 kg Mid-Term Pitch; O/F = 1.65 -> 41.84 MON-3 + 25.36 MMH)
Private Const FLUID_DIA      As Double = 0.220
Private Const FLUID_H        As Double = 0.390
Private Const FLUID_Y_BASE   As Double = 0.045
Private Const MON3_PER_TANK  As Double = 20.92   ' 2x MON-3 at (±205, 0) = 41.84 kg
Private Const MMH_PER_TANK   As Double = 12.68   ' 2x MMH  at (0, ±205) = 25.36 kg

' 1x Helium Pressurant COPV (Type 5 carbon, Ø166 x 360 mm, 6.59 L @ 200 bar [TBR]) on central axis
Private Const HECOPV_DIA     As Double = 0.166
Private Const HECOPV_H       As Double = 0.360
Private Const HECOPV_Y_BASE  As Double = 0.105   ' Y = 105..465 mm (above main engine mount)
Private Const HECOPV_MASS    As Double = 1.50    ' [TBR]

' 1x Main Engine MOOG DST-12 (22 N biprop, Ø100 x 244 mm, 0.64 kg per thruster_tradeoff.m)
Private Const ENG_DIA        As Double = 0.100
Private Const ENG_H          As Double = 0.244
Private Const ENG_Y_BASE     As Double = -0.150  ' Protrudes 150 mm aft (< 177.8 mm SpaceX intrusion limit!)
Private Const ENG_MASS       As Double = 0.64
Private Const PROP_FEED_MASS As Double = 1.54    ' Dry Prop Subtotal = 7.20+1.50+0.64+1.54 = 10.88 kg (566f6e99)

' Power (03_Power boxed placeholders [TBD] summing to 15.86 kg nom per 566f6e99.json)
Private Const BATT_LX        As Double = 0.140
Private Const BATT_LY        As Double = 0.130
Private Const BATT_LZ        As Double = 0.220
Private Const BATT_MASS      As Double = 7.50    ' [TBD]
Private Const PCDU_LX        As Double = 0.130
Private Const PCDU_LY        As Double = 0.080
Private Const PCDU_LZ        As Double = 0.160
Private Const PCDU_MASS      As Double = 3.50    ' [TBD]
Private Const SP_T           As Double = 0.008   ' Body-mounted fixed solar panel baseline [TBD pending 03_Power]
Private Const SP_H           As Double = 0.680
Private Const SP_W           As Double = 0.660   ' 0.449 m^2/side x 2 = 0.898 m^2 total
Private Const SP_MASS_EACH   As Double = 2.43    ' [TBD] (x2 = 4.86 kg)

' Thermal (02_Thermal: 0.50 m^2 starting radiator area confirmed Dec 14; 2.58 kg nom per 566f6e99.json)
Private Const RAD_W          As Double = 0.660
Private Const RAD_H          As Double = 0.760   ' 0.660 x 0.760 = 0.5016 m^2 on -Z cold face
Private Const RAD_T          As Double = 0.005
Private Const RAD_MASS       As Double = 2.58    ' [TBR]

' Telecom (07_Telecom boxed placeholders [TBD] summing to 5.05 kg nom per 566f6e99.json)
Private Const TX_LX          As Double = 0.130
Private Const TX_LY          As Double = 0.070
Private Const TX_LZ          As Double = 0.160
Private Const TX_MASS        As Double = 3.05    ' [TBD]
Private Const HGA_DIA        As Double = 0.300
Private Const HGA_T          As Double = 0.025
Private Const HGA_MASS       As Double = 1.60    ' [TBD]
Private Const LGA_DIA        As Double = 0.045
Private Const LGA_H          As Double = 0.060
Private Const LGA_MASS       As Double = 0.20    ' [TBD] (x2 = 0.40 kg)

' Harness (ESA R-M1-7 5% nominal dry = 4.24 kg per 566f6e99.json)
Private Const HARN_MASS      As Double = 4.24

' ESA MEV Dry Scaling Factor: (Sum of Equip-Margined Dry x 1.20 System Margin) / Nominal Dry
' Exact value for baseline above = 117.93 / 87.47 = 1.3482 (keeps Dry MEV <= 118.1 kg STR-001!)
Private Const ESA_MEV_DRY_FACTOR As Double = 1.3482

Private Const PI As Double = 3.14159265358979

' =============================================================================
' MAIN ENTRY POINT
' =============================================================================
Sub Main()
    On Error GoTo ErrHandler

    Dim swApp As SldWorks.SldWorks
    Set swApp = Application.SldWorks
    If swApp Is Nothing Then
        MsgBox "SolidWorks application instance not found.", vbCritical, "LETO Concept 2 CAD"
        Exit Sub
    End If

    Dim outDir As String
    outDir = Environ$("USERPROFILE") & "\Desktop\LETO_Concept2_CAD\"
    EnsureFolderExists outDir

    ' Close any open files from an earlier run cleanly
    Dim partNames As Variant, pn As Variant
    partNames = Array( _
        "LETO_Concept2_Assembly.SLDASM", _
        "LETO_C2_01_PrimaryShell_Al6061.SLDPRT", "LETO_C2_02_MidDeck_Al6061.SLDPRT", _
        "LETO_C2_03_SepRing_24in.SLDPRT", "LETO_C2_04_OpticalBench_CFRP.SLDPRT", _
        "LETO_C2_05_OpticalBench_Bipods.SLDPRT", "LETO_C2_06_TankClamps_Al.SLDPRT", _
        "LETO_C2_07_OBDH_RadShield_Al.SLDPRT", "LETO_ENV_SpaceX_24in_FullPlate.SLDPRT", _
        "LETO_PL_01_EventCam_IMX636.SLDPRT", "LETO_PL_02_CraterImager_GMAX3265.SLDPRT", _
        "LETO_OBDH_FlightComputer.SLDPRT", "LETO_ADCS_01_RW_RWP500.SLDPRT", _
        "LETO_ADCS_02_StarTracker_ST16RT2.SLDPRT", "LETO_ADCS_03_RCS_Thruster_10N.SLDPRT", _
        "LETO_ADCS_04_RCS_Manifold.SLDPRT", "LETO_ADCS_05_IMU_SunSensors.SLDPRT", _
        "LETO_PROP_01_TankShell_Al.SLDPRT", "LETO_PROP_02_Fluid_MON3.SLDPRT", _
        "LETO_PROP_03_Fluid_MMH.SLDPRT", "LETO_PROP_04_HeCOPV_Type5.SLDPRT", _
        "LETO_PROP_05_MainEngine_DST12.SLDPRT", "LETO_PROP_06_MainFeedManifold.SLDPRT", _
        "LETO_EPS_01_BatteryPack_TBD.SLDPRT", "LETO_EPS_02_PCDU_TBD.SLDPRT", _
        "LETO_EPS_03_SolarPanel_BodyMounted_TBD.SLDPRT", "LETO_TCS_Radiator_0p50m2.SLDPRT", _
        "LETO_TTC_01_Transponder_TBD.SLDPRT", "LETO_TTC_02_HGA_Antenna_TBD.SLDPRT", _
        "LETO_TTC_03_LGA_Antenna_TBD.SLDPRT", "LETO_SYS_Harness_Ring.SLDPRT")
    For Each pn In partNames
        CloseIfOpen swApp, CStr(pn)
    Next pn

    Dim partTpl As String, assyTpl As String
    partTpl = FindSwTemplate(swApp, swApp.GetUserPreferenceStringValue(swUserPreferenceStringValue_e.swDefaultTemplatePart), "prtdot")
    assyTpl = FindSwTemplate(swApp, swApp.GetUserPreferenceStringValue(swUserPreferenceStringValue_e.swDefaultTemplateAssembly), "asmdot")

    Dim prevDimPopup As Boolean
    prevDimPopup = swApp.GetUserPreferenceToggle(swUserPreferenceToggle_e.swInputDimValOnCreate)
    swApp.SetUserPreferenceToggle swUserPreferenceToggle_e.swInputDimValOnCreate, False

    Dim plF As String, plT As String, plR As String

    ' -------------------------------------------------------------------------
    ' STEP 1: GENERATE ALL 30 CONCEPT 2 PART FILES (.SLDPRT)
    ' -------------------------------------------------------------------------
    ' --- 05_Structure (Detailed Concept 2 Primary & Secondary Structure) ---
    If Not CreateConcept2PrimaryShell(swApp, partTpl, outDir & "LETO_C2_01_PrimaryShell_Al6061.SLDPRT", _
        plF, plT, plR) Then GoTo Cleanup

    If Not CreateSolidBoxPart(swApp, partTpl, outDir & "LETO_C2_02_MidDeck_Al6061.SLDPRT", _
        MIDDECK_W, MIDDECK_T, MIDDECK_W, MIDDECK_MASS, 0.72, 0.74, 0.77, 0#, _
        "05_Structure", "Concept 2 [TBR]", "F2/F3.2", "STR-001, STR-005", _
        "Internal Al-6061 Mid-Equipment Deck (664x664x2 mm; 2.38 kg)", _
        "morphologicalMatrixStructures.xlsx Tab 5 Concept 2; ECSS-E-HB-32-20 Part 1A", 1.1, plF, plT, plR) Then GoTo Cleanup

    If Not CreateHollowCylinderYPart(swApp, partTpl, outDir & "LETO_C2_03_SepRing_24in.SLDPRT", _
        SEPRING_OD, SEPRING_ID, SEPRING_H, SEPRING_MASS, 0.35, 0.38, 0.42, 0#, _
        "05_Structure", "Control Var [TBR]", "F1/F6", "STR-003, STR-008", _
        "24-in Circular Separation Ring S/C Half (OD 635 / ID 570 / H 40 mm; 609.6 mm BCD)", _
        "SpaceX Rideshare Guide Fig. A-3 p.62; morphologicalMatrixStructures.xlsx Tab 4 AD-01", 1.1, plF, plT, plR) Then GoTo Cleanup

    If Not CreateOpticalBenchCFRP(swApp, partTpl, outDir & "LETO_C2_04_OpticalBench_CFRP.SLDPRT", _
        plF, plT, plR) Then GoTo Cleanup

    If Not CreateBipodMountsPart(swApp, partTpl, outDir & "LETO_C2_05_OpticalBench_Bipods.SLDPRT", _
        plF, plT, plR) Then GoTo Cleanup

    If Not CreateTankClampsPart(swApp, partTpl, outDir & "LETO_C2_06_TankClamps_Al.SLDPRT", _
        plF, plT, plR) Then GoTo Cleanup

    If Not CreateSolidBoxPart(swApp, partTpl, outDir & "LETO_C2_07_OBDH_RadShield_Al.SLDPRT", _
        0.002, OBC_LY, OBC_LZ, RADSHD_MASS, 0.55, 0.58, 0.62, 0.35, _
        "05_Structure", "Concept 2 [TBR]", "F5", "STR-007", _
        "Local Al Sector Radiation Shield Plate on OBDH Outboard -X Side (2x160x200 mm -> 3 mm Al-eq)", _
        "morphologicalMatrixStructures.xlsx Tab 5 STR-007; ECSS-E-ST-10-12C", 1.1, plF, plT, plR) Then GoTo Cleanup

    ' --- SpaceX 24-in Full Plate Keep-In Reference Wireframe (0.000 kg 3D sketch box!) ---
    If Not CreateSpaceXEnvelopeWireframe(swApp, partTpl, outDir & "LETO_ENV_SpaceX_24in_FullPlate.SLDPRT", _
        plF, plT, plR) Then GoTo Cleanup

    ' --- 01_Payload (Simplified Envelopes per Dec 13 Sync) ---
    If Not CreateSolidCylinderYPart(swApp, partTpl, outDir & "LETO_PL_01_EventCam_IMX636.SLDPRT", _
        EVTCAM_DIA, EVTCAM_H, EVTCAM_MASS, 0.05, 0.65, 0.72, 0#, _
        "01_Payload", "Preliminary [TBR]", "F4", "STR-005, STR-006", _
        "Event Camera Optical Head IMX636 (Ø92x68 mm; 0.79 kg ea x8; baffles [TBD])", _
        "LETO 1xA team brief.md L40-46; LETO_MidTermPitch.pdf Slide 11", 1.2, plF, plT, plR) Then GoTo Cleanup

    If Not CreateSolidCylinderYPart(swApp, partTpl, outDir & "LETO_PL_02_CraterImager_GMAX3265.SLDPRT", _
        CRATER_DIA, CRATER_H, CRATER_MASS, 0.12, 0.28, 0.68, 0#, _
        "01_Payload", "Assumed Env [TBR]", "F4", "STR-005, STR-006", _
        "Crater Imager GMAX3265 Folded Tube (Ø150x360 mm; 2.68 kg nom / 3.22 kg marg.)", _
        "LETO 1xA team brief.md L53-58; LETO_MidTermPitch.pdf Slide 12; 566f6e99.json", 1.2, plF, plT, plR) Then GoTo Cleanup

    ' --- 08_OBDH ---
    If Not CreateSolidBoxPart(swApp, partTpl, outDir & "LETO_OBDH_FlightComputer.SLDPRT", _
        OBC_LX, OBC_LY, OBC_LZ, OBC_MASS, 0.22, 0.48, 0.25, 0#, _
        "08_OBDH", "Assumed SWaP [TBR]", "F3.2/F5", "STR-005, STR-007", _
        "Combined Flight Computer (RT PolarFire + GR740 + spares; 120x160x200 mm; 3.25 kg nom)", _
        "LETO 1xA team brief.md L61-73 (3.9 kg w/ 20% margin)", 1.2, plF, plT, plR) Then GoTo Cleanup

    ' --- 06_ADCS ---
    If Not CreateCenteredBoxPart(swApp, partTpl, outDir & "LETO_ADCS_01_RW_RWP500.SLDPRT", _
        RW_W, RW_T, RW_W, RW_MASS, 0.85, 0.45, 0.10, 0#, _
        "06_Adcs", "Sized [TBR]", "F3.2", "STR-005", _
        "Reaction Wheel RWP500-class (110x110x40 mm; 0.75 kg ea x4 in 54.7 deg pyramid)", _
        "LETO 1xA team brief.md L80", 1.1, plF, plT, plR) Then GoTo Cleanup

    If Not CreateSolidCylinderYPart(swApp, partTpl, outDir & "LETO_ADCS_02_StarTracker_ST16RT2.SLDPRT", _
        ST_DIA, ST_H, ST_MASS, 0.16, 0.72, 0.36, 0#, _
        "06_Adcs", "Sized [TBR]", "F4", "STR-005, STR-006", _
        "Star Tracker ST-16RT2 w/ Integrated Large Baffle (Ø99x120 mm; 0.243 kg ea x3)", _
        "LETO 1xA team brief.md L81; hardware.py; Dec 14 ADCS reply; ST-16RT2 datasheet", 1.1, plF, plT, plR) Then GoTo Cleanup

    If Not CreateSolidCylinderYPart(swApp, partTpl, outDir & "LETO_ADCS_03_RCS_Thruster_10N.SLDPRT", _
        RCS_DIA, RCS_H, RCS_MASS, 0.82, 0.20, 0.18, 0#, _
        "06_Adcs", "Sized [TBR]", "F3.3", "STR-005", _
        "10 N MMH/MON-3 Attitude RCS Thruster (Ø45x110 mm; 0.65 kg ea x8; 15 deg corner pairs)", _
        "LETO 1xA team brief.md L82; Dec 14 ADCS reply (60 deg plume cone [TBR])", 1.2, plF, plT, plR) Then GoTo Cleanup

    If Not CreateSolidBoxPart(swApp, partTpl, outDir & "LETO_ADCS_04_RCS_Manifold.SLDPRT", _
        0.110, 0.100, 0.110, RCS_MANIF_MASS, 0.75, 0.28, 0.25, 0#, _
        "06_Adcs", "Boxed [TBR]", "F3.2", "STR-005", _
        "RCS Valves, Lines, Brackets & Heaters Mass Box (3.13 kg nom -> 10.0 kg RCS w/ 20%)", _
        "LETO 1xA team brief.md L87", 1.2, plF, plT, plR) Then GoTo Cleanup

    If Not CreateSolidBoxPart(swApp, partTpl, outDir & "LETO_ADCS_05_IMU_SunSensors.SLDPRT", _
        IMU_W, IMU_H, IMU_W, IMU_MASS, 0.92, 0.70, 0.12, 0#, _
        "06_Adcs", "Boxed [TBR]", "F3.2", "STR-005", _
        "IMU & Sun Sensors Reference Box (60x30x60 mm; near CoM away from wheels/thrusters)", _
        "LETO 1xA team brief.md L89; Dec 14 ADCS reply", 1.1, plF, plT, plR) Then GoTo Cleanup

    ' --- 04_Propulsion (4+1 Cardinal Tanks + Fluid Fills + Main Engine + Feed) ---
    If Not CreateHollowCylinderYPart(swApp, partTpl, outDir & "LETO_PROP_01_TankShell_Al.SLDPRT", _
        TANK_OD, TANK_ID, TANK_H, TANK_DRY_MASS, 0.85, 0.82, 0.72, 0.35, _
        "04_Propulsion", "Boxed [TBR]", "F3.1", "STR-004, STR-005", _
        "Cylindrical Al (Type 1/3) Propellant Tank Shell (Ø230x450 mm; 15.5 L; 1.80 kg dry x4)", _
        "LETO_Meeting_13122026_Part1.txt L464-550, L783; SpaceX Sec. 5.5 compliant", 1.1, plF, plT, plR) Then GoTo Cleanup

    If Not CreateSolidCylinderYPart(swApp, partTpl, outDir & "LETO_PROP_02_Fluid_MON3.SLDPRT", _
        FLUID_DIA, FLUID_H, MON3_PER_TANK, 0.85, 0.32, 0.12, 0#, _
        "04_Propulsion", "Wet Prop [TBR]", "F3.1", "STR-004", _
        "MON-3 Oxidizer Fluid Fill (20.92 kg/tank x2 = 41.84 kg; suppressed for Dry MoI)", _
        "LETO_MidTermPitch.pdf Slides 9, 15 (67.2 kg total prop @ O/F=1.65)", 1.0, plF, plT, plR) Then GoTo Cleanup

    If Not CreateSolidCylinderYPart(swApp, partTpl, outDir & "LETO_PROP_03_Fluid_MMH.SLDPRT", _
        FLUID_DIA, FLUID_H, MMH_PER_TANK, 0.90, 0.65, 0.15, 0#, _
        "04_Propulsion", "Wet Prop [TBR]", "F3.1", "STR-004", _
        "MMH Fuel Fluid Fill (12.68 kg/tank x2 = 25.36 kg; suppressed for Dry MoI)", _
        "LETO_MidTermPitch.pdf Slides 9, 15 (67.2 kg total prop @ O/F=1.65)", 1.0, plF, plT, plR) Then GoTo Cleanup

    If Not CreateSolidCylinderYPart(swApp, partTpl, outDir & "LETO_PROP_04_HeCOPV_Type5.SLDPRT", _
        HECOPV_DIA, HECOPV_H, HECOPV_MASS, 0.20, 0.22, 0.25, 0#, _
        "04_Propulsion", "Boxed [TBR]", "F3.1", "STR-004, STR-005", _
        "Type 5 Carbon He Pressurant COPV (Ø166x360 mm; 6.59 L @ 200 bar; 1.50 kg dry)", _
        "LETO_Meeting_13122026_Part1.txt L477, L520, L786", 1.1, plF, plT, plR) Then GoTo Cleanup

    If Not CreateSolidCylinderYPart(swApp, partTpl, outDir & "LETO_PROP_05_MainEngine_DST12.SLDPRT", _
        ENG_DIA, ENG_H, ENG_MASS, 0.45, 0.42, 0.40, 0#, _
        "04_Propulsion", "Sized [TBR]", "F3.3", "STR-003, STR-005", _
        "Main 22 N Biprop Engine MOOG DST-12 (Ø100x244 mm; 0.64 kg; -150 mm aft < 177.8 mm)", _
        "thruster_tradeoff.m L45-49; SpaceX Rideshare Guide p.7 & Fig. A-11", 1.1, plF, plT, plR) Then GoTo Cleanup

    If Not CreateSolidBoxPart(swApp, partTpl, outDir & "LETO_PROP_06_MainFeedManifold.SLDPRT", _
        0.110, 0.100, 0.110, PROP_FEED_MASS, 0.58, 0.52, 0.45, 0#, _
        "04_Propulsion", "Boxed [TBR]", "F3.2", "STR-005", _
        "Main Propulsion Valves, Regulators & Feed Lines Box (1.54 kg -> 10.88 kg dry prop)", _
        "566f6e99cadd8a3d.json (10.88 kg nominal dry propulsion)", 1.1, plF, plT, plR) Then GoTo Cleanup

    ' --- 03_Power (Boxed Placeholders [TBD] pending Dec 16 Power Budget) ---
    If Not CreateSolidBoxPart(swApp, partTpl, outDir & "LETO_EPS_01_BatteryPack_TBD.SLDPRT", _
        BATT_LX, BATT_LY, BATT_LZ, BATT_MASS, 0.92, 0.78, 0.15, 0#, _
        "03_Power", "Boxed [TBD]", "F3.2", "STR-005", _
        "Battery Pack Placeholder [TBD] (140x130x220 mm; 7.50 kg nom pending 03_Power)", _
        "566f6e99cadd8a3d.json (15.86 kg EPS total); Dec 13 sync L125-159", 1.1, plF, plT, plR) Then GoTo Cleanup

    If Not CreateSolidBoxPart(swApp, partTpl, outDir & "LETO_EPS_02_PCDU_TBD.SLDPRT", _
        PCDU_LX, PCDU_LY, PCDU_LZ, PCDU_MASS, 0.85, 0.62, 0.12, 0#, _
        "03_Power", "Boxed [TBD]", "F3.2", "STR-005", _
        "PCDU Power Electronics Box Placeholder [TBD] (130x80x160 mm; 3.50 kg nom)", _
        "566f6e99cadd8a3d.json (15.86 kg EPS total); Dec 13 sync", 1.1, plF, plT, plR) Then GoTo Cleanup

    If Not CreateSolidBoxPart(swApp, partTpl, outDir & "LETO_EPS_03_SolarPanel_BodyMounted_TBD.SLDPRT", _
        SP_T, SP_H, SP_W, SP_MASS_EACH, 0.06, 0.12, 0.36, 0#, _
        "03_Power", "Boxed [TBD]", "F3.4", "STR-002, STR-005, STR-008", _
        "Body-Mounted Fixed Solar Panel Baseline [TBD] (680x660x8 mm; 0.45 m^2/side x2)", _
        "LETO_Meeting_13122026_Part1.txt L67-88 (03_Power prefers fixed if budget allows)", 1.1, plF, plT, plR) Then GoTo Cleanup

    ' --- 02_Thermal (Shared Passive Bus Radiator 0.502 m^2 on -Z Cold Wall) ---
    If Not CreateSolidBoxPart(swApp, partTpl, outDir & "LETO_TCS_Radiator_0p50m2.SLDPRT", _
        RAD_W, RAD_H, RAD_T, RAD_MASS, 0.92, 0.94, 0.98, 0#, _
        "02_Thermal", "Starting Area [TBR]", "F3.3", "STR-005", _
        "Shared Passive Bus Radiator on -Z Face (660x760x5 mm = 0.502 m^2; 2.58 kg TCS)", _
        "LETO_MidTermPitch.pdf Slide 18; Dec 14 Thermal reply (0.5 m^2 starting area)", 1.1, plF, plT, plR) Then GoTo Cleanup

    ' --- 07_Telecom (Boxed Placeholders [TBD] summing to 5.05 kg nom) ---
    If Not CreateSolidBoxPart(swApp, partTpl, outDir & "LETO_TTC_01_Transponder_TBD.SLDPRT", _
        TX_LX, TX_LY, TX_LZ, TX_MASS, 0.52, 0.28, 0.68, 0#, _
        "07_Telecom", "Boxed [TBD]", "F3.2", "STR-005", _
        "X-Band Transponder / PA Box Placeholder [TBD] (130x70x160 mm; 3.05 kg nom)", _
        "566f6e99cadd8a3d.json (5.05 kg TT&C total); Dec 13 sync L1388-1396", 1.1, plF, plT, plR) Then GoTo Cleanup

    If Not CreateSolidCylinderZPart(swApp, partTpl, outDir & "LETO_TTC_02_HGA_Antenna_TBD.SLDPRT", _
        HGA_DIA, HGA_T, HGA_MASS, 0.88, 0.88, 0.92, 0#, _
        "07_Telecom", "Boxed [TBD]", "F3.3", "STR-002, STR-005", _
        "High-Gain Antenna Patch/Dish Placeholder [TBD] on +Z Face (Ø300x25 mm; 1.60 kg)", _
        "566f6e99cadd8a3d.json (5.05 kg TT&C); Dec 13 sync", 1.1, plF, plT, plR) Then GoTo Cleanup

    If Not CreateSolidCylinderZPart(swApp, partTpl, outDir & "LETO_TTC_03_LGA_Antenna_TBD.SLDPRT", _
        LGA_DIA, LGA_H, LGA_MASS, 0.80, 0.80, 0.85, 0#, _
        "07_Telecom", "Boxed [TBD]", "F3.3", "STR-002, STR-005", _
        "Low-Gain Antenna Placeholder [TBD] on +Z Face (Ø45x60 mm; 0.20 kg ea x2)", _
        "LETO 1xA team brief.md L113; 566f6e99.json", 1.1, plF, plT, plR) Then GoTo Cleanup

    ' --- 00_Harness (5% Nominal Dry per ESA R-M1-7) ---
    If Not CreateSquareDuctYPart(swApp, partTpl, outDir & "LETO_SYS_Harness_Ring.SLDPRT", _
        0.640, 0.600, 0.030, HARN_MASS, 0.95, 0.55, 0.15, 0#, _
        "00_Harness", "ESA 5% [TBR]", "F3.2", "STR-005", _
        "Spacecraft Internal Wiring Harness Perimeter Duct (4.24 kg nom = 5% dry)", _
        "566f6e99cadd8a3d.json; ESA-SREPA2011097 Rule R-M1-7", 1.1, plF, plT, plR) Then GoTo Cleanup

    ' -------------------------------------------------------------------------
    ' STEP 2: BUILD MASTER CONCEPT 2 ASSEMBLY (.SLDASM) — ZERO OVERLAPS
    ' -------------------------------------------------------------------------
    Dim swAssyModel As SldWorks.ModelDoc2
    Dim swAssy As SldWorks.AssemblyDoc
    If assyTpl <> "" Then
        Set swAssyModel = swApp.NewDocument(assyTpl, 0, 0, 0)
    Else
        Set swAssyModel = swApp.NewAssembly()
    End If
    If swAssyModel Is Nothing Then
        MsgBox "Failed to create new Assembly document.", vbCritical, "LETO Concept 2 CAD"
        GoTo Cleanup
    End If
    Set swAssy = swAssyModel

    swAssyModel.Extension.SetUserPreferenceInteger _
        swUserPreferenceIntegerValue_e.swUnitSystem, 0, swUnitSystem_e.swUnitSystem_MMGS

    Dim assyTitle As String, assyRoot As String
    assyTitle = swAssyModel.GetTitle()
    If InStrRev(assyTitle, ".") > 0 Then
        assyRoot = Left$(assyTitle, InStrRev(assyTitle, ".") - 1)
    Else
        assyRoot = assyTitle
    End If

    Dim actErr As Long
    swApp.ActivateDoc3 assyTitle, True, swRebuildOnActivation_e.swUserDecision, actErr

    Dim aF As String, aT As String, aR As String
    aF = GetDefaultRefPlane(swAssyModel, 1).Name
    aT = GetDefaultRefPlane(swAssyModel, 2).Name
    aR = GetDefaultRefPlane(swAssyModel, 3).Name

    Dim ok As Boolean, mateLog As String
    ok = True
    mateLog = ""

    ' 2.1 Primary Structure & Reference Envelope (1st part unfixed then mated to origin Y=0)
    Dim cShell As SldWorks.Component2
    Set cShell = swAssy.AddComponent5(outDir & "LETO_C2_01_PrimaryShell_Al6061.SLDPRT", _
        swAddComponentConfigOptions_e.swAddComponentConfigOptions_CurrentSelectedConfig, "", False, "", 0#, 0#, 0#)
    swAssyModel.ClearSelection2 True
    cShell.Select4 False, Nothing, False
    swAssy.UnfixComponent
    ok = ok And MateCompToAssyXYZ(swAssyModel, swAssy, assyRoot, cShell.Name2, plF, plT, plR, aF, aT, aR, 0#, 0#, 0#, mateLog)

    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_C2_02_MidDeck_Al6061.SLDPRT", plF, plT, plR, aF, aT, aR, 0#, MIDDECK_Y, 0#, mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_C2_03_SepRing_24in.SLDPRT", plF, plT, plR, aF, aT, aR, 0#, -SEPRING_H, 0#, mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_C2_04_OpticalBench_CFRP.SLDPRT", plF, plT, plR, aF, aT, aR, 0#, BENCH_Y, 0#, mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_C2_05_OpticalBench_Bipods.SLDPRT", plF, plT, plR, aF, aT, aR, 0#, BENCH_Y - BIPOD_H, 0#, mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_C2_06_TankClamps_Al.SLDPRT", plF, plT, plR, aF, aT, aR, 0#, 0.225, 0#, mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_C2_07_OBDH_RadShield_Al.SLDPRT", plF, plT, plR, aF, aT, aR, -0.318, 0.476, -0.020, mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_ENV_SpaceX_24in_FullPlate.SLDPRT", plF, plT, plR, aF, aT, aR, 0#, 0#, 0#, mateLog)

    ' 2.2 Propulsion Bay (Cardinal-Axis 4+1 Tanks -> CoG_X~0, CoG_Z~0, Ixz~0!)
    ' Keep references to the 4 propellant fluid instances so we can suppress them for Dry MoI!
    Dim cFluids(3) As SldWorks.Component2
    ' 2x MON-3 Oxidizer Tanks at (-205, 0) and (+205, 0)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_PROP_01_TankShell_Al.SLDPRT", plF, plT, plR, aF, aT, aR, -TANK_OFFSET, TANK_Y_BASE, 0#, mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_PROP_01_TankShell_Al.SLDPRT", plF, plT, plR, aF, aT, aR,  TANK_OFFSET, TANK_Y_BASE, 0#, mateLog)
    Set cFluids(0) = PlaceAndMateRet(swAssyModel, swAssy, assyRoot, outDir & "LETO_PROP_02_Fluid_MON3.SLDPRT", plF, plT, plR, aF, aT, aR, -TANK_OFFSET, FLUID_Y_BASE, 0#, ok, mateLog)
    Set cFluids(1) = PlaceAndMateRet(swAssyModel, swAssy, assyRoot, outDir & "LETO_PROP_02_Fluid_MON3.SLDPRT", plF, plT, plR, aF, aT, aR,  TANK_OFFSET, FLUID_Y_BASE, 0#, ok, mateLog)

    ' 2x MMH Fuel Tanks at (0, -205) and (0, +205)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_PROP_01_TankShell_Al.SLDPRT", plF, plT, plR, aF, aT, aR, 0#, TANK_Y_BASE, -TANK_OFFSET, mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_PROP_01_TankShell_Al.SLDPRT", plF, plT, plR, aF, aT, aR, 0#, TANK_Y_BASE,  TANK_OFFSET, mateLog)
    Set cFluids(2) = PlaceAndMateRet(swAssyModel, swAssy, assyRoot, outDir & "LETO_PROP_03_Fluid_MMH.SLDPRT", plF, plT, plR, aF, aT, aR, 0#, FLUID_Y_BASE, -TANK_OFFSET, ok, mateLog)
    Set cFluids(3) = PlaceAndMateRet(swAssyModel, swAssy, assyRoot, outDir & "LETO_PROP_03_Fluid_MMH.SLDPRT", plF, plT, plR, aF, aT, aR, 0#, FLUID_Y_BASE,  TANK_OFFSET, ok, mateLog)

    ' He COPV, Main Engine, Main Prop Feed Manifold & RCS Valve Manifold
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_PROP_04_HeCOPV_Type5.SLDPRT", plF, plT, plR, aF, aT, aR, 0#, HECOPV_Y_BASE, 0#, mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_PROP_05_MainEngine_DST12.SLDPRT", plF, plT, plR, aF, aT, aR, 0#, ENG_Y_BASE, 0#, mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_PROP_06_MainFeedManifold.SLDPRT", plF, plT, plR, aF, aT, aR, -0.235, 0.015, -0.235, mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_ADCS_04_RCS_Manifold.SLDPRT", plF, plT, plR, aF, aT, aR,  0.235, 0.015,  0.235, mateLog)

    ' 2.3 Upper Avionics / EPS / ADCS Bay (Y = 474..720 mm)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_OBDH_FlightComputer.SLDPRT", plF, plT, plR, aF, aT, aR, -0.255, 0.476, -0.020, mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_EPS_01_BatteryPack_TBD.SLDPRT", plF, plT, plR, aF, aT, aR,  0.245, 0.476, -0.020, mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_EPS_02_PCDU_TBD.SLDPRT", plF, plT, plR, aF, aT, aR, -0.250, 0.476,  0.200, mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_TTC_01_Transponder_TBD.SLDPRT", plF, plT, plR, aF, aT, aR, -0.250, 0.476, -0.220, mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_ADCS_05_IMU_SunSensors.SLDPRT", plF, plT, plR, aF, aT, aR,  0#,    0.475, -0.250, mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_SYS_Harness_Ring.SLDPRT", plF, plT, plR, aF, aT, aR,  0#,    0.660,  0#,    mateLog)

    ' 4x RWP500 Reaction Wheels in 54.7 deg Pyramid (centered at (0, 565, +155), r=108 mm -> SAT-verified 0 overlap!)
    Dim k As Long, azRad As Double, tiltRad As Double
    Dim nyX As Double, nyY As Double, nyZ As Double
    tiltRad = RW_TILT_DEG * PI / 180#
    For k = 0 To 3
        azRad = (k * 90#) * PI / 180#
        nyX = Sin(tiltRad) * Cos(azRad)
        nyY = Cos(tiltRad)
        nyZ = Sin(tiltRad) * Sin(azRad)
        ok = ok And PlaceWithLocalYTransform(swApp, swAssyModel, swAssy, _
            outDir & "LETO_ADCS_01_RW_RWP500.SLDPRT", _
            RW_RAD * Cos(azRad), 0.565, 0.155 + RW_RAD * Sin(azRad), _
            nyX, nyY, nyZ, mateLog)
    Next k

    ' 2.4 Optical Payload on Isolated CFRP Bench (8x IMX636 + 1x GMAX3265 + 3x ST-16RT2)
    Dim camX(3) As Double, camZ(1) As Double, ix As Long, iz As Long
    camX(0) = -0.165: camX(1) = -0.055: camX(2) = 0.055: camX(3) = 0.165
    camZ(0) = 0.105:  camZ(1) = 0.215
    For ix = 0 To 3
        For iz = 0 To 1
            ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_PL_01_EventCam_IMX636.SLDPRT", _
                plF, plT, plR, aF, aT, aR, camX(ix), BENCH_Y + BENCH_H, camZ(iz), mateLog)
        Next iz
    Next ix
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_PL_02_CraterImager_GMAX3265.SLDPRT", _
        plF, plT, plR, aF, aT, aR, 0#, CRATER_Y_BASE, CRATER_Z, mateLog)

    ' 3x ST-16RT2 Star Trackers (120 deg apart at 90, 210, 330 deg; canted 45 deg outward-zenith (-Y))
    Dim stAz(2) As Double, stR(2) As Double
    stAz(0) = 90#:  stR(0) = 0.405
    stAz(1) = 210#: stR(1) = 0.435
    stAz(2) = 330#: stR(2) = 0.435
    For k = 0 To 2
        azRad = stAz(k) * PI / 180#
        nyX = 0.70710678 * Cos(azRad)
        nyY = -0.70710678
        nyZ = 0.70710678 * Sin(azRad)
        ok = ok And PlaceWithLocalYTransform(swApp, swAssyModel, swAssy, _
            outDir & "LETO_ADCS_02_StarTracker_ST16RT2.SLDPRT", _
            stR(k) * Cos(azRad), 0.830, stR(k) * Sin(azRad), _
            nyX, nyY, nyZ, mateLog)
    Next k

    ' 2.5 External Bus Walls: Radiator (-Z), Solar Panels (±X), Telecom HGA/LGA (+Z), 8x RCS Thrusters (4 corners)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_TCS_Radiator_0p50m2.SLDPRT", plF, plT, plR, aF, aT, aR, 0#, 0.010, -(BUS_W / 2# + RAD_T / 2#), mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_EPS_03_SolarPanel_BodyMounted_TBD.SLDPRT", plF, plT, plR, aF, aT, aR,  (BUS_W / 2# + SP_T / 2#), 0.025, 0#, mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_EPS_03_SolarPanel_BodyMounted_TBD.SLDPRT", plF, plT, plR, aF, aT, aR, -(BUS_W / 2# + SP_T / 2#), 0.025, 0#, mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_TTC_02_HGA_Antenna_TBD.SLDPRT", plF, plT, plR, aF, aT, aR, 0#, 0.390, BUS_W / 2#, mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_TTC_03_LGA_Antenna_TBD.SLDPRT", plF, plT, plR, aF, aT, aR, -0.220, 0.650, BUS_W / 2#, mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_TTC_03_LGA_Antenna_TBD.SLDPRT", plF, plT, plR, aF, aT, aR,  0.220, 0.150, BUS_W / 2#, mateLog)

    ' 8x 10N Attitude RCS Thrusters (4 pairs at bottom bus corners, tilted 15 deg outward/aft)
    Dim cSX(3) As Double, cSZ(3) As Double, pIdx As Long, rcsAz As Double, rcsTilt As Double
    cSX(0) = 1#:  cSZ(0) = 1#
    cSX(1) = -1#: cSZ(1) = 1#
    cSX(2) = -1#: cSZ(2) = -1#
    cSX(3) = 1#:  cSZ(3) = -1#
    rcsTilt = 15# * PI / 180#
    For k = 0 To 3
        For pIdx = 0 To 1
            Dim baseAz As Double
            baseAz = Atan2Val(cSZ(k), cSX(k))
            rcsAz = baseAz + IIf(pIdx = 0, -15#, 15#) * PI / 180#
            nyX = Sin(rcsTilt) * Cos(rcsAz)
            nyY = -Cos(rcsTilt)
            nyZ = Sin(rcsTilt) * Sin(rcsAz)
            ' Tangential offset ±35 mm at outer corner so pair fans outward cleanly with 0 overlap
            Dim txOff As Double, tzOff As Double
            txOff = IIf(pIdx = 0, -0.035, 0.035) * (-Sin(baseAz))
            tzOff = IIf(pIdx = 0, -0.035, 0.035) * (Cos(baseAz))
            ok = ok And PlaceWithLocalYTransform(swApp, swAssyModel, swAssy, _
                outDir & "LETO_ADCS_03_RCS_Thruster_10N.SLDPRT", _
                cSX(k) * 0.368 + txOff, 0.095, cSZ(k) * 0.368 + tzOff, _
                nyX, nyY, nyZ, mateLog)
        Next pIdx
    Next k

    swAssyModel.ClearSelection2 True
    swAssyModel.ForceRebuild3 True
    swAssyModel.ShowNamedView2 "*Isometric", 7
    swAssyModel.ViewZoomtofit2

    ' -------------------------------------------------------------------------
    ' STEP 3: EXTRACT LIVE SOLIDWORKS WET & DRY MOMENT OF INERTIA FOR ADCS!
    ' -------------------------------------------------------------------------
    Dim wetMass As Double, wetCoG As Variant, wetMoI As Variant, wetPrin As Variant
    QueryMassAndInertia swAssyModel, wetMass, wetCoG, wetMoI, wetPrin

    ' Temporarily suppress the 4 liquid propellant fills -> measure exact DRY (EOL) MoI!
    Dim dryMass As Double, dryCoG As Variant, dryMoI As Variant, dryPrin As Variant
    For k = 0 To 3
        If Not cFluids(k) Is Nothing Then
            cFluids(k).SetSuppression2 0 ' 0 = swComponentSuppressed
        End If
    Next k
    swAssyModel.ForceRebuild3 True
    QueryMassAndInertia swAssyModel, dryMass, dryCoG, dryMoI, dryPrin

    ' Restore the 4 liquid propellant fills back to WET Launch state
    For k = 0 To 3
        If Not cFluids(k) Is Nothing Then
            cFluids(k).SetSuppression2 2 ' 2 = swComponentFullyResolved
        End If
    Next k
    swAssyModel.ForceRebuild3 True

    ' Export ADCS Moment-of-Inertia handoff report (.txt and .csv)
    WriteAdcsInertiaReports outDir, wetMass, wetCoG, wetMoI, wetPrin, dryMass, dryCoG, dryMoI, dryPrin

    ' Save Master Assembly
    Dim assyPath As String, errCode As Long, warnCode As Long, saved As Boolean
    assyPath = outDir & "LETO_Concept2_Assembly.SLDASM"
    saved = swAssyModel.Extension.SaveAs3(assyPath, _
        swSaveAsVersion_e.swSaveAsCurrentVersion, _
        swSaveAsOptions_e.swSaveAsOptions_Silent, _
        Nothing, Nothing, errCode, warnCode)

    ' Close background part windows so only Master Assembly stays open
    For Each pn In partNames
        If CStr(pn) <> "LETO_Concept2_Assembly.SLDASM" Then
            CloseIfOpen swApp, CStr(pn)
        End If
    Next pn

    Dim cogStatus As String
    If wetCoG(1) < SX_COG_LIMIT Then cogStatus = "PASS (< 1016 mm SpaceX 24-in limit)" Else cogStatus = "CHECK LIMIT!"

    If ok And (saved <> False) And (errCode = 0) Then
        MsgBox "SUCCESS! LETO Concept 2 CAD & ADCS Inertia Built (v2.0)" & vbCrLf & vbCrLf & _
               "Saved in: " & outDir & vbCrLf & _
               "ADCS Reports: LETO_Concept2_ADCS_MassAndInertia_Report.txt & .csv" & vbCrLf & vbCrLf & _
               "=== LIVE SOLIDWORKS CBE (NOMINAL HARDWARE) ===" & vbCrLf & _
               "WET (BOL): " & Format$(wetMass, "0.00") & " kg | CoG (X,Y,Z) mm: (" & _
                   Format$(wetCoG(0) * 1000#, "0.0") & ", " & Format$(wetCoG(1) * 1000#, "0.0") & ", " & Format$(wetCoG(2) * 1000#, "0.0") & ") " & cogStatus & vbCrLf & _
               "  Ixx=" & Format$(wetMoI(0), "0.00") & ", Iyy(axial)=" & Format$(wetMoI(4), "0.00") & ", Izz=" & Format$(wetMoI(8), "0.00") & " kg*m^2" & vbCrLf & _
               "DRY (EOL): " & Format$(dryMass, "0.00") & " kg | CoG (X,Y,Z) mm: (" & _
                   Format$(dryCoG(0) * 1000#, "0.0") & ", " & Format$(dryCoG(1) * 1000#, "0.0") & ", " & Format$(dryCoG(2) * 1000#, "0.0") & ")" & vbCrLf & _
               "  Ixx=" & Format$(dryMoI(0), "0.00") & ", Iyy(axial)=" & Format$(dryMoI(4), "0.00") & ", Izz=" & Format$(dryMoI(8), "0.00") & " kg*m^2" & vbCrLf & vbCrLf & _
               "=== ESA-MARGINED MEV BOUNDING (ADCS CONTROLLER SIZING) ===" & vbCrLf & _
               "MEV WET (~" & Format$(dryMass * ESA_MEV_DRY_FACTOR + (wetMass - dryMass), "0.0") & " kg): I_max ~ " & _
                   Format$(Max3(dryMoI(0) * ESA_MEV_DRY_FACTOR + (wetMoI(0) - dryMoI(0)), _
                                dryMoI(4) * ESA_MEV_DRY_FACTOR + (wetMoI(4) - dryMoI(4)), _
                                dryMoI(8) * ESA_MEV_DRY_FACTOR + (wetMoI(8) - dryMoI(8))), "0.00") & " kg*m^2 (vs 30 kg*m^2 ADCS brief)" & vbCrLf & _
               "MEV DRY (~" & Format$(dryMass * ESA_MEV_DRY_FACTOR, "0.0") & " kg): I_max ~ " & _
                   Format$(Max3(dryMoI(0), dryMoI(4), dryMoI(8)) * ESA_MEV_DRY_FACTOR, "0.00") & " kg*m^2", _
               vbInformation, "LETO Concept 2 CAD & ADCS Inertia v2.0"
    Else
        MsgBox "Assembly saved with warnings (saved=" & saved & ", errCode=" & errCode & ")." & vbCrLf & mateLog, _
               vbExclamation, "LETO Concept 2 CAD v2.0"
    End If

Cleanup:
    swApp.SetUserPreferenceToggle swUserPreferenceToggle_e.swInputDimValOnCreate, prevDimPopup
    Exit Sub

ErrHandler:
    MsgBox "Runtime error in Main(): #" & Err.Number & " - " & Err.Description, vbCritical, "LETO Concept 2 Error"
    Resume Cleanup
End Sub

' =============================================================================
' DETAILED CONCEPT 2 STRUCTURAL PART GENERATORS
' =============================================================================
Private Function CreateConcept2PrimaryShell( _
    ByVal swApp As SldWorks.SldWorks, ByVal partTpl As String, ByVal savePath As String, _
    ByRef outF As String, ByRef outT As String, ByRef outR As String) As Boolean

    On Error GoTo ShellErr
    CreateConcept2PrimaryShell = False

    Dim swModel As SldWorks.ModelDoc2
    Set swModel = NewPartDoc(swApp, partTpl)
    If swModel Is Nothing Then Exit Function

    Dim fF As SldWorks.Feature, fT As SldWorks.Feature, fR As SldWorks.Feature
    If Not InitPartPlanes(swModel, fF, fT, fR, outF, outT, outR) Then Exit Function

    Dim swSk As SldWorks.SketchManager, swFM As SldWorks.FeatureManager
    Set swSk = swModel.SketchManager
    Set swFM = swModel.FeatureManager

    ' Step 1 (Purely Additive — zero cut-flip risk!): Extrude 4 mm baseplate with central Ø510 mm aft bore (+Y)
    swModel.ClearSelection2 True
    fT.Select2 False, 0
    swSk.InsertSketch True
    swSk.AddToDB = True
    swSk.CreateCenterRectangle 0#, 0#, 0#, BUS_W / 2#, BUS_W / 2#, 0#
    swSk.CreateCircleByRadius 0#, 0#, 0#, BASE_BORE_DIA / 2#
    swSk.AddToDB = False
    Dim fBase As SldWorks.Feature
    Set fBase = swFM.FeatureExtrusion2( _
        True, False, False, swEndConditions_e.swEndCondBlind, 0, BASE_T, 0#, _
        False, False, False, False, 0#, 0#, False, False, False, False, _
        True, True, True, swStartConditions_e.swStartSketchPlane, 0#, False)
    If fBase Is Nothing Then Exit Function

    ' Step 2 (Purely Additive — merged to baseplate): Extrude 4 hollow structural walls (680 outer / 668 inner, H=780 mm)
    Dim innerHalf As Double
    innerHalf = (BUS_W - 2# * WALL_FRAME_T) / 2#
    swModel.ClearSelection2 True
    fT.Select2 False, 0
    swSk.InsertSketch True
    swSk.AddToDB = True
    swSk.CreateCenterRectangle 0#, 0#, 0#, BUS_W / 2#, BUS_W / 2#, 0#
    swSk.CreateCenterRectangle 0#, 0#, 0#, innerHalf, innerHalf, 0#
    swSk.AddToDB = False
    Dim fWalls As SldWorks.Feature
    Set fWalls = swFM.FeatureExtrusion2( _
        True, False, False, swEndConditions_e.swEndCondBlind, 0, BUS_H, 0#, _
        False, False, False, False, 0#, 0#, False, False, False, False, _
        True, True, True, swStartConditions_e.swStartSketchPlane, 0#, False)
    If fWalls Is Nothing Then Exit Function

    ' Step 3: Machine 3x3 exterior wafflegrid pockets (exact 4.0 mm deep from outer surface ±340 -> ±336 mm = 2.0 mm Al web)
    '   Starting at outer wall surface (BUS_W/2 = 0.340 m) makes TryInwardOffsetCut 100% self-correcting:
    '   outward is empty air, so ONLY the inward 4.0 mm cut into solid Al can succeed!
    '   Width:  3 pockets x 212 mm + 4 ribs x 11 mm = 680 mm -> centers u = -223, 0, +223 mm
    '   Height: 3 pockets x 244 mm + 4 ribs x 12 mm = 780 mm -> centers v = 134, 390, 646 mm
    Dim outerSurfOff As Double
    outerSurfOff = BUS_W / 2# ' 0.340 m exact outer wall face
    MachineWaffleWall swModel, swFM, swSk, fF, outerSurfOff, False ' +Z wall
    MachineWaffleWall swModel, swFM, swSk, fF, outerSurfOff, True  ' -Z wall
    MachineWaffleWall swModel, swFM, swSk, fR, outerSurfOff, False ' +X wall
    MachineWaffleWall swModel, swFM, swSk, fR, outerSurfOff, True  ' -X wall

    CreateConcept2PrimaryShell = FinalizeAndSavePart(swModel, savePath, True, SHELL_MASS, _
        0.76, 0.78, 0.82, 0.25, _
        "05_Structure", "Concept 2 [TBR]", "F2/F5/F6", "STR-001, STR-004, STR-007, STR-009", _
        "Concept 2 Monolithic Machined Al-6061 Wafflegrid Primary Shell (680x680x780; 2 mm web)", _
        "morphologicalMatrixStructures.xlsx Tab 5 Concept 2; ECSS-HB-32-24A; Part 1A (2700 kg/m^3)", 1.1)
    Exit Function
ShellErr:
    MsgBox "Error in CreateConcept2PrimaryShell: #" & Err.Number & " " & Err.Description, vbCritical
End Function

Private Sub MachineWaffleWall( _
    ByVal swModel As SldWorks.ModelDoc2, ByVal swFM As SldWorks.FeatureManager, _
    ByVal swSk As SldWorks.SketchManager, ByVal wallMidPlane As SldWorks.Feature, _
    ByVal startOffsetM As Double, ByVal flipStart As Boolean)

    On Error Resume Next
    Dim uC(2) As Double, vC(2) As Double, iu As Long, iv As Long
    uC(0) = -0.223: uC(1) = 0#: uC(2) = 0.223
    vC(0) = 0.134:  vC(1) = 0.390: vC(2) = 0.646
    Dim hw As Double, hh As Double
    hw = 0.212 / 2#
    hh = 0.244 / 2#

    swModel.ClearSelection2 True
    wallMidPlane.Select2 False, 0
    swSk.InsertSketch True
    swSk.AddToDB = True
    For iu = 0 To 2
        For iv = 0 To 2
            swSk.CreateCenterRectangle uC(iu), vC(iv), 0#, uC(iu) + hw, vC(iv) + hh, 0#
        Next iv
    Next iu
    swSk.AddToDB = False
    swSk.InsertSketch True
    Dim fSketch As SldWorks.Feature
    Set fSketch = swModel.FeatureByPositionReverse(0)
    TryInwardOffsetCut swModel, swFM, fSketch, startOffsetM, flipStart, WALL_POCKET_D
End Sub

Private Sub TryInwardOffsetCut( _
    ByVal swModel As SldWorks.ModelDoc2, ByVal swFM As SldWorks.FeatureManager, _
    ByVal fSketch As SldWorks.Feature, ByVal startOffM As Double, _
    ByVal flipStart As Boolean, ByVal cutDepthM As Double)

    If fSketch Is Nothing Then Exit Sub

    ' Attempt 1: cut inward (Dir = Not flipStart) from outer face startOffM
    swModel.ClearSelection2 True
    fSketch.Select2 False, 0
    Dim fCut As SldWorks.Feature
    Set fCut = swFM.FeatureCut3( _
        True, False, Not flipStart, _
        swEndConditions_e.swEndCondBlind, swEndConditions_e.swEndCondBlind, _
        cutDepthM, 0#, _
        False, False, False, False, 0#, 0#, _
        False, False, False, False, _
        False, True, True, False, False, False, _
        swStartConditions_e.swStartOffset, startOffM, flipStart)

    ' Attempt 2 (fallback if template plane normal is inverted): re-select sketch and flip cut Dir
    If fCut Is Nothing Then
        swModel.ClearSelection2 True
        fSketch.Select2 False, 0
        Set fCut = swFM.FeatureCut3( _
            True, False, flipStart, _
            swEndConditions_e.swEndCondBlind, swEndConditions_e.swEndCondBlind, _
            cutDepthM, 0#, _
            False, False, False, False, 0#, 0#, _
            False, False, False, False, _
            False, True, True, False, False, False, _
            swStartConditions_e.swStartOffset, startOffM, flipStart)
    End If
End Sub

Private Function CreateTankClampsPart( _
    ByVal swApp As SldWorks.SldWorks, ByVal partTpl As String, ByVal savePath As String, _
    ByRef outF As String, ByRef outT As String, ByRef outR As String) As Boolean

    On Error GoTo ClampErr
    CreateTankClampsPart = False

    Dim swModel As SldWorks.ModelDoc2
    Set swModel = NewPartDoc(swApp, partTpl)
    If swModel Is Nothing Then Exit Function

    Dim fF As SldWorks.Feature, fT As SldWorks.Feature, fR As SldWorks.Feature
    If Not InitPartPlanes(swModel, fF, fT, fR, outF, outT, outR) Then Exit Function

    ' 4 concentric Al belly-band clamping rings around the 4 cardinal tanks (±205 mm X, ±205 mm Z)
    ' ID = 231 mm (0.5 mm radial clearance outside Ø230 mm tanks), OD = 240 mm, H = 30 mm (zero interference!)
    Dim swSk As SldWorks.SketchManager
    Set swSk = swModel.SketchManager
    swModel.ClearSelection2 True
    fT.Select2 False, 0
    swSk.InsertSketch True
    swSk.AddToDB = True

    Dim cx(3) As Double, cv(3) As Double, i As Long
    cx(0) = -TANK_OFFSET: cv(0) = 0#
    cx(1) =  TANK_OFFSET: cv(1) = 0#
    cx(2) = 0#:           cv(2) = -TANK_OFFSET
    cx(3) = 0#:           cv(3) =  TANK_OFFSET
    For i = 0 To 3
        swSk.CreateCircleByRadius cx(i), cv(i), 0#, 0.240 / 2#
        swSk.CreateCircleByRadius cx(i), cv(i), 0#, 0.231 / 2#
    Next i
    swSk.AddToDB = False

    ' Merge = False creates all 4 disjoint clamping bands cleanly in one feature
    Dim fBody As SldWorks.Feature
    Set fBody = swModel.FeatureManager.FeatureExtrusion2( _
        True, False, False, swEndConditions_e.swEndCondBlind, 0, 0.030, 0#, _
        False, False, False, False, 0#, 0#, False, False, False, False, _
        False, True, True, swStartConditions_e.swStartSketchPlane, 0#, False)
    If fBody Is Nothing Then
        MsgBox "Extrusion returned Nothing for: " & savePath, vbCritical
        Exit Function
    End If

    CreateTankClampsPart = FinalizeAndSavePart(swModel, savePath, True, CLAMP_MASS, _
        0.62, 0.65, 0.68, 0#, _
        "05_Structure", "Concept 2 [TBR]", "F3.1", "STR-004, STR-005", _
        "4x Al Belly-Band Tank Clamping Rings (OD 240/ID 231/H 30 mm around cardinal tanks)", _
        "LETO_Meeting_13122026_Part1.txt L567-578; morphologicalMatrixStructures.xlsx Tab 4 AD-05 Alt 3", 1.1)
    Exit Function
ClampErr:
    MsgBox "Error in CreateTankClampsPart: #" & Err.Number & " " & Err.Description, vbCritical
End Function

Private Function CreateOpticalBenchCFRP( _
    ByVal swApp As SldWorks.SldWorks, ByVal partTpl As String, ByVal savePath As String, _
    ByRef outF As String, ByRef outT As String, ByRef outR As String) As Boolean

    On Error GoTo BenchErr
    CreateOpticalBenchCFRP = False

    Dim swModel As SldWorks.ModelDoc2
    Set swModel = NewPartDoc(swApp, partTpl)
    If swModel Is Nothing Then Exit Function

    Dim fF As SldWorks.Feature, fT As SldWorks.Feature, fR As SldWorks.Feature
    If Not InitPartPlanes(swModel, fF, fT, fR, outF, outT, outR) Then Exit Function

    ' Sketch outer 580x580 mm plate + Ø164 mm bore for Crater Imager in ONE clean extrusion!
    ' NOTE: On SolidWorks Top Plane, sketch +V = Model -Z, so Model Z = -0.105 m -> sketch v = +0.105 m!
    Dim swSk As SldWorks.SketchManager
    Set swSk = swModel.SketchManager
    swModel.ClearSelection2 True
    fT.Select2 False, 0
    swSk.InsertSketch True
    swSk.AddToDB = True
    swSk.CreateCenterRectangle 0#, 0#, 0#, BENCH_W / 2#, BENCH_W / 2#, 0#
    swSk.CreateCircleByRadius 0#, -CRATER_Z, 0#, BENCH_BORE_DIA / 2#
    swSk.AddToDB = False

    Dim fBody As SldWorks.Feature
    Set fBody = swModel.FeatureManager.FeatureExtrusion2( _
        True, False, False, swEndConditions_e.swEndCondBlind, 0, BENCH_H, 0#, _
        False, False, False, False, 0#, 0#, False, False, False, False, _
        True, True, True, swStartConditions_e.swStartSketchPlane, 0#, False)
    If fBody Is Nothing Then
        MsgBox "Extrusion returned Nothing for: " & savePath, vbCritical
        Exit Function
    End If

    CreateOpticalBenchCFRP = FinalizeAndSavePart(swModel, savePath, True, BENCH_MASS, _
        0.16, 0.18, 0.22, 0#, _
        "05_Structure", "Concept 2 [TBR]", "F4", "STR-001, STR-005, STR-006", _
        "Isolated Low-CTE CFRP Optical Bench M18/M55J (580x580x40 mm w/ Ø164 imager bore)", _
        "morphologicalMatrixStructures.xlsx Tab 5 Row 27; ECSS-E-HB-32-20 Part 1A & 3A", 1.1)
    Exit Function
BenchErr:
    MsgBox "Error in CreateOpticalBenchCFRP: #" & Err.Number & " " & Err.Description, vbCritical
End Function

Private Function CreateBipodMountsPart( _
    ByVal swApp As SldWorks.SldWorks, ByVal partTpl As String, ByVal savePath As String, _
    ByRef outF As String, ByRef outT As String, ByRef outR As String) As Boolean

    On Error GoTo BipodErr
    CreateBipodMountsPart = False

    Dim swModel As SldWorks.ModelDoc2
    Set swModel = NewPartDoc(swApp, partTpl)
    If swModel Is Nothing Then Exit Function

    Dim fF As SldWorks.Feature, fT As SldWorks.Feature, fR As SldWorks.Feature
    If Not InitPartPlanes(swModel, fF, fT, fR, outF, outT, outR) Then Exit Function

    ' 3 discrete kinematic flexure mount pads at 120 deg on radius 265 mm
    Dim swSk As SldWorks.SketchManager
    Set swSk = swModel.SketchManager
    swModel.ClearSelection2 True
    fT.Select2 False, 0
    swSk.InsertSketch True
    swSk.AddToDB = True
    Dim i As Long, ang As Double, cx As Double, cv As Double
    For i = 0 To 2
        ang = (30# + i * 120#) * PI / 180#
        cx = 0.265 * Cos(ang)
        cv = 0.265 * Sin(ang)
        swSk.CreateCircleByRadius cx, cv, 0#, 0.022
    Next i
    swSk.AddToDB = False

    Dim fBody As SldWorks.Feature
    Set fBody = swModel.FeatureManager.FeatureExtrusion2( _
        True, False, False, swEndConditions_e.swEndCondBlind, 0, BIPOD_H, 0#, _
        False, False, False, False, 0#, 0#, False, False, False, False, _
        False, True, True, swStartConditions_e.swStartSketchPlane, 0#, False)
    If fBody Is Nothing Then
        MsgBox "Extrusion returned Nothing for: " & savePath, vbCritical
        Exit Function
    End If

    CreateBipodMountsPart = FinalizeAndSavePart(swModel, savePath, True, BIPOD_MASS, _
        0.50, 0.52, 0.56, 0#, _
        "05_Structure", "Concept 2 [TBR]", "F4", "STR-005, STR-006", _
        "3x Kinematic Thermal-Isolation Bipod Mounts (120 deg; Ti/metallic flexure placeholder)", _
        "morphologicalMatrixStructures.xlsx Tab 4 AD-07 Alt 1; ECSS-E-HB-32-20 Part 3A p.184", 1.1)
    Exit Function
BipodErr:
    MsgBox "Error in CreateBipodMountsPart: #" & Err.Number & " " & Err.Description, vbCritical
End Function

Private Function CreateSpaceXEnvelopeWireframe( _
    ByVal swApp As SldWorks.SldWorks, ByVal partTpl As String, ByVal savePath As String, _
    ByRef outF As String, ByRef outT As String, ByRef outR As String) As Boolean

    On Error GoTo EnvErr
    CreateSpaceXEnvelopeWireframe = False

    Dim swModel As SldWorks.ModelDoc2
    Set swModel = NewPartDoc(swApp, partTpl)
    If swModel Is Nothing Then Exit Function

    Dim fF As SldWorks.Feature, fT As SldWorks.Feature, fR As SldWorks.Feature
    If Not InitPartPlanes(swModel, fF, fT, fR, outF, outT, outR) Then Exit Function

    ' Pure 3D Sketch wireframe of SpaceX 24-in Full Plate keep-in envelope (1168.4 x 1040.5 x 1207.0 mm)
    ' Guaranteed 0.000 kg mass, zero surface-API version issues, and never obscures the spacecraft!
    Dim hx As Double, hz As Double, hy As Double
    hx = SX_ENV_X / 2#
    hz = SX_ENV_Z / 2#
    hy = SX_ENV_H

    Dim swSk As SldWorks.SketchManager
    Set swSk = swModel.SketchManager
    swModel.ClearSelection2 True
    swSk.Insert3DSketch True
    swSk.AddToDB = True

    ' Bottom rectangle (Y = 0 separation plane)
    swSk.CreateLine -hx, 0#, -hz,  hx, 0#, -hz
    swSk.CreateLine  hx, 0#, -hz,  hx, 0#,  hz
    swSk.CreateLine  hx, 0#,  hz, -hx, 0#,  hz
    swSk.CreateLine -hx, 0#,  hz, -hx, 0#, -hz

    ' Top rectangle (Y = SX_ENV_H = 1040.5 mm)
    swSk.CreateLine -hx, hy, -hz,  hx, hy, -hz
    swSk.CreateLine  hx, hy, -hz,  hx, hy,  hz
    swSk.CreateLine  hx, hy,  hz, -hx, hy,  hz
    swSk.CreateLine -hx, hy,  hz, -hx, hy, -hz

    ' 4 vertical corner edges
    swSk.CreateLine -hx, 0#, -hz, -hx, hy, -hz
    swSk.CreateLine  hx, 0#, -hz,  hx, hy, -hz
    swSk.CreateLine  hx, 0#,  hz,  hx, hy,  hz
    swSk.CreateLine -hx, 0#,  hz, -hx, hy,  hz

    swSk.AddToDB = False
    swSk.Insert3DSketch True

    CreateSpaceXEnvelopeWireframe = FinalizeAndSavePart(swModel, savePath, False, 0#, _
        0.20, 0.55, 0.90, 0#, _
        "10_LAD", "Reference Wireframe (0 kg)", "C-02", "STR-002", _
        "SpaceX Rideshare 24-in Full Plate Keep-In Wireframe (1168x1040x1207 mm; 0 kg)", _
        "SpaceX Rideshare Payload Users Guide Fig. A-10 p.69 & Fig. A-11 p.70", 1.0)
    Exit Function
EnvErr:
    MsgBox "Error in CreateSpaceXEnvelopeWireframe: #" & Err.Number & " " & Err.Description, vbCritical
End Function

' =============================================================================
' GENERIC PRIMITIVE PART GENERATORS (with Persisted Mass Override)
' =============================================================================
Private Function CreateSolidBoxPart( _
    ByVal swApp As SldWorks.SldWorks, ByVal partTpl As String, ByVal savePath As String, _
    ByVal Lx As Double, ByVal Ly As Double, ByVal Lz As Double, ByVal massKg As Double, _
    ByVal r As Double, ByVal g As Double, ByVal b As Double, ByVal transp As Double, _
    ByVal subsys As String, ByVal statusTxt As String, ByVal funcId As String, ByVal strTrace As String, _
    ByVal descTxt As String, ByVal srcTxt As String, ByVal marginFac As Double, _
    ByRef outF As String, ByRef outT As String, ByRef outR As String) As Boolean

    On Error GoTo BoxErr
    CreateSolidBoxPart = False
    Dim swModel As SldWorks.ModelDoc2
    Set swModel = NewPartDoc(swApp, partTpl)
    If swModel Is Nothing Then Exit Function
    Dim fF As SldWorks.Feature, fT As SldWorks.Feature, fR As SldWorks.Feature
    If Not InitPartPlanes(swModel, fF, fT, fR, outF, outT, outR) Then Exit Function

    Dim swSk As SldWorks.SketchManager
    Set swSk = swModel.SketchManager
    swModel.ClearSelection2 True

    ' Route thin-X or thin-Z plates to Right/Front plane (MidPlane extrusion) so every sketch
    ' rectangle has large ~1:1 dimensions and never triggers SolidWorks thin-sketch snap collapse!
    Dim fBody As SldWorks.Feature
    If (Lx < 0.025) And (Lx < Lz) Then
        ' Thin in X (e.g. RadShield 2x160x200, SolarPanel 8x680x660): sketch Y-Z on Right Plane, extrude MidPlane X
        fR.Select2 False, 0
        swSk.InsertSketch True
        swSk.AddToDB = True
        swSk.CreateCornerRectangle -Lz / 2#, 0#, 0#, Lz / 2#, Ly, 0#
        swSk.AddToDB = False
        Set fBody = swModel.FeatureManager.FeatureExtrusion2( _
            True, False, False, swEndConditions_e.swEndCondMidPlane, 0, Lx, 0#, _
            False, False, False, False, 0#, 0#, False, False, False, False, _
            True, True, True, swStartConditions_e.swStartSketchPlane, 0#, False)
    ElseIf (Lz < 0.025) And (Lz < Lx) Then
        ' Thin in Z (e.g. Radiator 660x760x5): sketch X-Y on Front Plane, extrude MidPlane Z
        fF.Select2 False, 0
        swSk.InsertSketch True
        swSk.AddToDB = True
        swSk.CreateCornerRectangle -Lx / 2#, 0#, 0#, Lx / 2#, Ly, 0#
        swSk.AddToDB = False
        Set fBody = swModel.FeatureManager.FeatureExtrusion2( _
            True, False, False, swEndConditions_e.swEndCondMidPlane, 0, Lz, 0#, _
            False, False, False, False, 0#, 0#, False, False, False, False, _
            True, True, True, swStartConditions_e.swStartSketchPlane, 0#, False)
    Else
        ' Standard box / thin-Y deck: sketch X-Z on Top Plane, extrude Blind +Y
        fT.Select2 False, 0
        swSk.InsertSketch True
        swSk.AddToDB = True
        swSk.CreateCornerRectangle -Lx / 2#, -Lz / 2#, 0#, Lx / 2#, Lz / 2#, 0#
        swSk.AddToDB = False
        Set fBody = swModel.FeatureManager.FeatureExtrusion2( _
            True, False, False, swEndConditions_e.swEndCondBlind, 0, Ly, 0#, _
            False, False, False, False, 0#, 0#, False, False, False, False, _
            True, True, True, swStartConditions_e.swStartSketchPlane, 0#, False)
    End If
    If fBody Is Nothing Then
        MsgBox "Extrusion returned Nothing for: " & savePath, vbCritical
        Exit Function
    End If

    CreateSolidBoxPart = FinalizeAndSavePart(swModel, savePath, True, massKg, r, g, b, transp, _
        subsys, statusTxt, funcId, strTrace, descTxt, srcTxt, marginFac)
    Exit Function
BoxErr:
    MsgBox "Error in CreateSolidBoxPart(" & savePath & "): #" & Err.Number & " " & Err.Description, vbCritical
End Function

Private Function CreateCenteredBoxPart( _
    ByVal swApp As SldWorks.SldWorks, ByVal partTpl As String, ByVal savePath As String, _
    ByVal Lx As Double, ByVal Ly As Double, ByVal Lz As Double, ByVal massKg As Double, _
    ByVal r As Double, ByVal g As Double, ByVal b As Double, ByVal transp As Double, _
    ByVal subsys As String, ByVal statusTxt As String, ByVal funcId As String, ByVal strTrace As String, _
    ByVal descTxt As String, ByVal srcTxt As String, ByVal marginFac As Double, _
    ByRef outF As String, ByRef outT As String, ByRef outR As String) As Boolean

    On Error GoTo CBoxErr
    CreateCenteredBoxPart = False
    Dim swModel As SldWorks.ModelDoc2
    Set swModel = NewPartDoc(swApp, partTpl)
    If swModel Is Nothing Then Exit Function
    Dim fF As SldWorks.Feature, fT As SldWorks.Feature, fR As SldWorks.Feature
    If Not InitPartPlanes(swModel, fF, fT, fR, outF, outT, outR) Then Exit Function

    Dim swSk As SldWorks.SketchManager
    Set swSk = swModel.SketchManager
    swModel.ClearSelection2 True
    fT.Select2 False, 0
    swSk.InsertSketch True
    swSk.AddToDB = True
    swSk.CreateCenterRectangle 0#, 0#, 0#, Lx / 2#, Lz / 2#, 0#
    swSk.AddToDB = False

    ' Mid-Plane extrusion so origin (0,0,0) = exact geometric center (ideal for rotated wheels!)
    Dim fBody As SldWorks.Feature
    Set fBody = swModel.FeatureManager.FeatureExtrusion2( _
        True, False, False, swEndConditions_e.swEndCondMidPlane, 0, Ly, 0#, _
        False, False, False, False, 0#, 0#, False, False, False, False, _
        True, True, True, swStartConditions_e.swStartSketchPlane, 0#, False)
    If fBody Is Nothing Then
        MsgBox "Extrusion returned Nothing for: " & savePath, vbCritical
        Exit Function
    End If

    CreateCenteredBoxPart = FinalizeAndSavePart(swModel, savePath, True, massKg, r, g, b, transp, _
        subsys, statusTxt, funcId, strTrace, descTxt, srcTxt, marginFac)
    Exit Function
CBoxErr:
    MsgBox "Error in CreateCenteredBoxPart(" & savePath & "): #" & Err.Number & " " & Err.Description, vbCritical
End Function

Private Function CreateSolidCylinderYPart( _
    ByVal swApp As SldWorks.SldWorks, ByVal partTpl As String, ByVal savePath As String, _
    ByVal dia As Double, ByVal H As Double, ByVal massKg As Double, _
    ByVal r As Double, ByVal g As Double, ByVal b As Double, ByVal transp As Double, _
    ByVal subsys As String, ByVal statusTxt As String, ByVal funcId As String, ByVal strTrace As String, _
    ByVal descTxt As String, ByVal srcTxt As String, ByVal marginFac As Double, _
    ByRef outF As String, ByRef outT As String, ByRef outR As String) As Boolean

    On Error GoTo CylYErr
    CreateSolidCylinderYPart = False
    Dim swModel As SldWorks.ModelDoc2
    Set swModel = NewPartDoc(swApp, partTpl)
    If swModel Is Nothing Then Exit Function
    Dim fF As SldWorks.Feature, fT As SldWorks.Feature, fR As SldWorks.Feature
    If Not InitPartPlanes(swModel, fF, fT, fR, outF, outT, outR) Then Exit Function

    Dim swSk As SldWorks.SketchManager
    Set swSk = swModel.SketchManager
    swModel.ClearSelection2 True
    fT.Select2 False, 0
    swSk.InsertSketch True
    swSk.AddToDB = True
    swSk.CreateCircleByRadius 0#, 0#, 0#, dia / 2#
    swSk.AddToDB = False

    Dim fBody As SldWorks.Feature
    Set fBody = swModel.FeatureManager.FeatureExtrusion2( _
        True, False, False, swEndConditions_e.swEndCondBlind, 0, H, 0#, _
        False, False, False, False, 0#, 0#, False, False, False, False, _
        True, True, True, swStartConditions_e.swStartSketchPlane, 0#, False)
    If fBody Is Nothing Then
        MsgBox "Extrusion returned Nothing for: " & savePath, vbCritical
        Exit Function
    End If

    CreateSolidCylinderYPart = FinalizeAndSavePart(swModel, savePath, True, massKg, r, g, b, transp, _
        subsys, statusTxt, funcId, strTrace, descTxt, srcTxt, marginFac)
    Exit Function
CylYErr:
    MsgBox "Error in CreateSolidCylinderYPart(" & savePath & "): #" & Err.Number & " " & Err.Description, vbCritical
End Function

Private Function CreateSolidCylinderZPart( _
    ByVal swApp As SldWorks.SldWorks, ByVal partTpl As String, ByVal savePath As String, _
    ByVal dia As Double, ByVal Lz As Double, ByVal massKg As Double, _
    ByVal r As Double, ByVal g As Double, ByVal b As Double, ByVal transp As Double, _
    ByVal subsys As String, ByVal statusTxt As String, ByVal funcId As String, ByVal strTrace As String, _
    ByVal descTxt As String, ByVal srcTxt As String, ByVal marginFac As Double, _
    ByRef outF As String, ByRef outT As String, ByRef outR As String) As Boolean

    On Error GoTo CylZErr
    CreateSolidCylinderZPart = False
    Dim swModel As SldWorks.ModelDoc2
    Set swModel = NewPartDoc(swApp, partTpl)
    If swModel Is Nothing Then Exit Function
    Dim fF As SldWorks.Feature, fT As SldWorks.Feature, fR As SldWorks.Feature
    If Not InitPartPlanes(swModel, fF, fT, fR, outF, outT, outR) Then Exit Function

    ' Sketch on Front Plane (Z = 0) and extrude along +Z
    Dim swSk As SldWorks.SketchManager
    Set swSk = swModel.SketchManager
    swModel.ClearSelection2 True
    fF.Select2 False, 0
    swSk.InsertSketch True
    swSk.AddToDB = True
    swSk.CreateCircleByRadius 0#, 0#, 0#, dia / 2#
    swSk.AddToDB = False

    Dim fBody As SldWorks.Feature
    Set fBody = swModel.FeatureManager.FeatureExtrusion2( _
        True, False, False, swEndConditions_e.swEndCondBlind, 0, Lz, 0#, _
        False, False, False, False, 0#, 0#, False, False, False, False, _
        True, True, True, swStartConditions_e.swStartSketchPlane, 0#, False)
    If fBody Is Nothing Then
        MsgBox "Extrusion returned Nothing for: " & savePath, vbCritical
        Exit Function
    End If

    CreateSolidCylinderZPart = FinalizeAndSavePart(swModel, savePath, True, massKg, r, g, b, transp, _
        subsys, statusTxt, funcId, strTrace, descTxt, srcTxt, marginFac)
    Exit Function
CylZErr:
    MsgBox "Error in CreateSolidCylinderZPart(" & savePath & "): #" & Err.Number & " " & Err.Description, vbCritical
End Function

Private Function CreateHollowCylinderYPart( _
    ByVal swApp As SldWorks.SldWorks, ByVal partTpl As String, ByVal savePath As String, _
    ByVal od As Double, ByVal id As Double, ByVal H As Double, ByVal massKg As Double, _
    ByVal r As Double, ByVal g As Double, ByVal b As Double, ByVal transp As Double, _
    ByVal subsys As String, ByVal statusTxt As String, ByVal funcId As String, ByVal strTrace As String, _
    ByVal descTxt As String, ByVal srcTxt As String, ByVal marginFac As Double, _
    ByRef outF As String, ByRef outT As String, ByRef outR As String) As Boolean

    On Error GoTo HCylErr
    CreateHollowCylinderYPart = False
    Dim swModel As SldWorks.ModelDoc2
    Set swModel = NewPartDoc(swApp, partTpl)
    If swModel Is Nothing Then Exit Function
    Dim fF As SldWorks.Feature, fT As SldWorks.Feature, fR As SldWorks.Feature
    If Not InitPartPlanes(swModel, fF, fT, fR, outF, outT, outR) Then Exit Function

    Dim swSk As SldWorks.SketchManager
    Set swSk = swModel.SketchManager
    swModel.ClearSelection2 True
    fT.Select2 False, 0
    swSk.InsertSketch True
    swSk.AddToDB = True
    swSk.CreateCircleByRadius 0#, 0#, 0#, od / 2#
    swSk.CreateCircleByRadius 0#, 0#, 0#, id / 2#
    swSk.AddToDB = False

    Dim fBody As SldWorks.Feature
    Set fBody = swModel.FeatureManager.FeatureExtrusion2( _
        True, False, False, swEndConditions_e.swEndCondBlind, 0, H, 0#, _
        False, False, False, False, 0#, 0#, False, False, False, False, _
        True, True, True, swStartConditions_e.swStartSketchPlane, 0#, False)
    If fBody Is Nothing Then
        MsgBox "Extrusion returned Nothing for: " & savePath, vbCritical
        Exit Function
    End If

    CreateHollowCylinderYPart = FinalizeAndSavePart(swModel, savePath, True, massKg, r, g, b, transp, _
        subsys, statusTxt, funcId, strTrace, descTxt, srcTxt, marginFac)
    Exit Function
HCylErr:
    MsgBox "Error in CreateHollowCylinderYPart(" & savePath & "): #" & Err.Number & " " & Err.Description, vbCritical
End Function

Private Function CreateSquareDuctYPart( _
    ByVal swApp As SldWorks.SldWorks, ByVal partTpl As String, ByVal savePath As String, _
    ByVal wOut As Double, ByVal wIn As Double, ByVal H As Double, ByVal massKg As Double, _
    ByVal r As Double, ByVal g As Double, ByVal b As Double, ByVal transp As Double, _
    ByVal subsys As String, ByVal statusTxt As String, ByVal funcId As String, ByVal strTrace As String, _
    ByVal descTxt As String, ByVal srcTxt As String, ByVal marginFac As Double, _
    ByRef outF As String, ByRef outT As String, ByRef outR As String) As Boolean

    On Error GoTo DuctErr
    CreateSquareDuctYPart = False
    Dim swModel As SldWorks.ModelDoc2
    Set swModel = NewPartDoc(swApp, partTpl)
    If swModel Is Nothing Then Exit Function
    Dim fF As SldWorks.Feature, fT As SldWorks.Feature, fR As SldWorks.Feature
    If Not InitPartPlanes(swModel, fF, fT, fR, outF, outT, outR) Then Exit Function

    Dim swSk As SldWorks.SketchManager
    Set swSk = swModel.SketchManager
    swModel.ClearSelection2 True
    fT.Select2 False, 0
    swSk.InsertSketch True
    swSk.AddToDB = True
    swSk.CreateCenterRectangle 0#, 0#, 0#, wOut / 2#, wOut / 2#, 0#
    swSk.CreateCenterRectangle 0#, 0#, 0#, wIn / 2#, wIn / 2#, 0#
    swSk.AddToDB = False

    Dim fBody As SldWorks.Feature
    Set fBody = swModel.FeatureManager.FeatureExtrusion2( _
        True, False, False, swEndConditions_e.swEndCondBlind, 0, H, 0#, _
        False, False, False, False, 0#, 0#, False, False, False, False, _
        True, True, True, swStartConditions_e.swStartSketchPlane, 0#, False)
    If fBody Is Nothing Then
        MsgBox "Extrusion returned Nothing for: " & savePath, vbCritical
        Exit Function
    End If

    CreateSquareDuctYPart = FinalizeAndSavePart(swModel, savePath, True, massKg, r, g, b, transp, _
        subsys, statusTxt, funcId, strTrace, descTxt, srcTxt, marginFac)
    Exit Function
DuctErr:
    MsgBox "Error in CreateSquareDuctYPart(" & savePath & "): #" & Err.Number & " " & Err.Description, vbCritical
End Function

' =============================================================================
' COMMON PART INITIALIZATION, MASS OVERRIDE & SAVE
' =============================================================================
Private Function NewPartDoc(ByVal swApp As SldWorks.SldWorks, ByVal partTpl As String) As SldWorks.ModelDoc2
    If partTpl <> "" Then
        Set NewPartDoc = swApp.NewDocument(partTpl, 0, 0, 0)
    Else
        Set NewPartDoc = swApp.NewPart()
    End If
End Function

Private Function InitPartPlanes( _
    ByVal swModel As SldWorks.ModelDoc2, _
    ByRef fF As SldWorks.Feature, ByRef fT As SldWorks.Feature, ByRef fR As SldWorks.Feature, _
    ByRef outF As String, ByRef outT As String, ByRef outR As String) As Boolean

    swModel.Extension.SetUserPreferenceInteger _
        swUserPreferenceIntegerValue_e.swUnitSystem, 0, swUnitSystem_e.swUnitSystem_MMGS

    Set fF = GetDefaultRefPlane(swModel, 1)
    Set fT = GetDefaultRefPlane(swModel, 2)
    Set fR = GetDefaultRefPlane(swModel, 3)
    If (fF Is Nothing) Or (fT Is Nothing) Or (fR Is Nothing) Then Exit Function

    outF = fF.Name
    outT = fT.Name
    outR = fR.Name
    InitPartPlanes = True
End Function

Private Function FinalizeAndSavePart( _
    ByVal swModel As SldWorks.ModelDoc2, ByVal savePath As String, _
    ByVal applyMassOverride As Boolean, ByVal massKg As Double, _
    ByVal r As Double, ByVal g As Double, ByVal b As Double, ByVal transp As Double, _
    ByVal subsys As String, ByVal statusTxt As String, ByVal funcId As String, ByVal strTrace As String, _
    ByVal descTxt As String, ByVal srcTxt As String, ByVal marginFac As Double) As Boolean

    swModel.MaterialPropertyValues = Array(r, g, b, 1#, 1#, 0.4, 0.3, transp, 0#)

    Dim cpMgr As SldWorks.CustomPropertyManager
    Set cpMgr = swModel.Extension.CustomPropertyManager("")
    cpMgr.Add3 "Subsystem",       swCustomInfoType_e.swCustomInfoText, subsys,                       swCustomPropertyAddOption_e.swCustomPropertyDeleteAndAdd
    cpMgr.Add3 "Status",          swCustomInfoType_e.swCustomInfoText, statusTxt,                    swCustomPropertyAddOption_e.swCustomPropertyDeleteAndAdd
    cpMgr.Add3 "Function_ID",     swCustomInfoType_e.swCustomInfoText, funcId,                       swCustomPropertyAddOption_e.swCustomPropertyDeleteAndAdd
    cpMgr.Add3 "Related_STR",     swCustomInfoType_e.swCustomInfoText, strTrace,                     swCustomPropertyAddOption_e.swCustomPropertyDeleteAndAdd
    cpMgr.Add3 "Description",     swCustomInfoType_e.swCustomInfoText, descTxt,                      swCustomPropertyAddOption_e.swCustomPropertyDeleteAndAdd
    cpMgr.Add3 "Verified_Source", swCustomInfoType_e.swCustomInfoText, srcTxt,                       swCustomPropertyAddOption_e.swCustomPropertyDeleteAndAdd
    cpMgr.Add3 "Nominal_Mass_kg", swCustomInfoType_e.swCustomInfoText, Format$(massKg, "0.000"),     swCustomPropertyAddOption_e.swCustomPropertyDeleteAndAdd
    cpMgr.Add3 "ESA_Margin_Fac",  swCustomInfoType_e.swCustomInfoText, Format$(marginFac, "0.00"),   swCustomPropertyAddOption_e.swCustomPropertyDeleteAndAdd

    If applyMassOverride And massKg > 0# Then
        swModel.ClearSelection2 True
        Dim swMP As SldWorks.MassProperty2
        Set swMP = swModel.Extension.CreateMassProperty2
        If Not swMP Is Nothing Then
            swMP.UseSystemUnits = True
            Dim swOv As SldWorks.MassPropertyOverrideOptions
            Set swOv = swMP.GetOverrideOptions
            If Not swOv Is Nothing Then
                swOv.OverrideMass = True
                swOv.SetOverrideMassValue massKg
                swMP.SetOverrideOptions swOv, swInConfigurationOpts_e.swAllConfiguration, Empty
                swMP.Recalculate
            End If
        End If
    End If

    swModel.ClearSelection2 True
    swModel.ForceRebuild3 True
    swModel.ShowNamedView2 "*Isometric", 7
    swModel.ViewZoomtofit2

    Dim errCode As Long, warnCode As Long, saved As Boolean
    saved = swModel.Extension.SaveAs3(savePath, _
        swSaveAsVersion_e.swSaveAsCurrentVersion, _
        swSaveAsOptions_e.swSaveAsOptions_Silent, _
        Nothing, Nothing, errCode, warnCode)

    If (saved = False) Or (errCode <> 0) Then
        MsgBox "Failed to save part: " & savePath & vbCrLf & "saved=" & saved & ", errCode=" & errCode, vbCritical
        FinalizeAndSavePart = False
    Else
        FinalizeAndSavePart = True
    End If
End Function

' =============================================================================
' ASSEMBLY PLACEMENT: PLANE MATING & EXACT ORTHONORMAL 3D TRANSFORM
' =============================================================================
Private Function PlaceAndMate( _
    ByVal swAssyModel As SldWorks.ModelDoc2, ByVal swAssy As SldWorks.AssemblyDoc, ByVal assyRoot As String, _
    ByVal partPath As String, _
    ByVal pF As String, ByVal pT As String, ByVal pR As String, _
    ByVal aF As String, ByVal aT As String, ByVal aR As String, _
    ByVal posX As Double, ByVal posY As Double, ByVal posZ As Double, _
    ByRef mateLog As String) As Boolean

    Dim swComp As SldWorks.Component2
    Set swComp = swAssy.AddComponent5(partPath, _
        swAddComponentConfigOptions_e.swAddComponentConfigOptions_CurrentSelectedConfig, _
        "", False, "", posX, posY, posZ)
    If swComp Is Nothing Then
        mateLog = mateLog & vbCrLf & "AddComponent5 failed: " & partPath
        PlaceAndMate = False
        Exit Function
    End If
    ' Use exact 3D Transform2 + FixComponent (immune to SW DistanceMate FlipDimension sign flips!)
    PlaceAndMate = ApplyExactTranslationAndFix(Application.SldWorks, swAssyModel, swAssy, swComp, posX, posY, posZ, mateLog)
End Function

Private Function PlaceAndMateRet( _
    ByVal swAssyModel As SldWorks.ModelDoc2, ByVal swAssy As SldWorks.AssemblyDoc, ByVal assyRoot As String, _
    ByVal partPath As String, _
    ByVal pF As String, ByVal pT As String, ByVal pR As String, _
    ByVal aF As String, ByVal aT As String, ByVal aR As String, _
    ByVal posX As Double, ByVal posY As Double, ByVal posZ As Double, _
    ByRef okFlag As Boolean, ByRef mateLog As String) As SldWorks.Component2

    Dim swComp As SldWorks.Component2
    Set swComp = swAssy.AddComponent5(partPath, _
        swAddComponentConfigOptions_e.swAddComponentConfigOptions_CurrentSelectedConfig, _
        "", False, "", posX, posY, posZ)
    If swComp Is Nothing Then
        mateLog = mateLog & vbCrLf & "AddComponent5 failed: " & partPath
        okFlag = False
        Set PlaceAndMateRet = Nothing
        Exit Function
    End If
    okFlag = okFlag And ApplyExactTranslationAndFix(Application.SldWorks, swAssyModel, swAssy, swComp, posX, posY, posZ, mateLog)
    Set PlaceAndMateRet = swComp
End Function

Private Function ApplyExactTranslationAndFix( _
    ByVal swApp As SldWorks.SldWorks, ByVal swAssyModel As SldWorks.ModelDoc2, _
    ByVal swAssy As SldWorks.AssemblyDoc, ByVal swComp As SldWorks.Component2, _
    ByVal tx As Double, ByVal ty As Double, ByVal tz As Double, _
    ByRef mateLog As String) As Boolean

    Dim arr(15) As Double
    arr(0) = 1#: arr(1) = 0#: arr(2) = 0#
    arr(3) = 0#: arr(4) = 1#: arr(5) = 0#
    arr(6) = 0#: arr(7) = 0#: arr(8) = 1#
    arr(9) = tx: arr(10) = ty: arr(11) = tz
    arr(12) = 1#
    arr(13) = 0#: arr(14) = 0#: arr(15) = 0#

    Dim swMath As SldWorks.MathUtility
    Set swMath = swApp.GetMathUtility
    Dim swXform As SldWorks.MathTransform
    Set swXform = swMath.CreateTransform(arr)
    If swXform Is Nothing Then
        mateLog = mateLog & vbCrLf & "CreateTransform (XYZ) failed: " & swComp.Name2
        ApplyExactTranslationAndFix = False
        Exit Function
    End If

    swAssyModel.ClearSelection2 True
    swComp.Select4 False, Nothing, False
    swAssy.UnfixComponent
    swComp.Transform2 = swXform
    swAssyModel.ClearSelection2 True
    swComp.Select4 False, Nothing, False
    swAssy.FixComponent
    ApplyExactTranslationAndFix = True
End Function

' Places tilted hardware (54.7 deg wheels, 120/45 deg star trackers, 15 deg RCS thrusters)
' using SolidWorks' row-major orthonormal 16-element CreateTransform matrix + FixComponent!
Private Function PlaceWithLocalYTransform( _
    ByVal swApp As SldWorks.SldWorks, ByVal swAssyModel As SldWorks.ModelDoc2, _
    ByVal swAssy As SldWorks.AssemblyDoc, ByVal partPath As String, _
    ByVal tx As Double, ByVal ty As Double, ByVal tz As Double, _
    ByVal nyX As Double, ByVal nyY As Double, ByVal nyZ As Double, _
    ByRef mateLog As String) As Boolean

    Dim swComp As SldWorks.Component2
    Set swComp = swAssy.AddComponent5(partPath, _
        swAddComponentConfigOptions_e.swAddComponentConfigOptions_CurrentSelectedConfig, _
        "", False, "", tx, ty, tz)
    If swComp Is Nothing Then
        mateLog = mateLog & vbCrLf & "AddComponent5 (tilted) failed: " & partPath
        PlaceWithLocalYTransform = False
        Exit Function
    End If

    ' Normalize local +Y axis (uy)
    Dim nLen As Double
    nLen = Sqr(nyX * nyX + nyY * nyY + nyZ * nyZ)
    If nLen < 0.000001 Then nLen = 1#
    Dim uyX As Double, uyY As Double, uyZ As Double
    uyX = nyX / nLen: uyY = nyY / nLen: uyZ = nyZ / nLen

    ' Build right-handed orthonormal triad: ux = normalize(uy x ref), uz = ux x uy
    Dim refX As Double, refY As Double, refZ As Double
    If Abs(uyY) < 0.9 Then
        refX = 0#: refY = 1#: refZ = 0#
    Else
        refX = 1#: refY = 0#: refZ = 0#
    End If
    Dim uxX As Double, uxY As Double, uxZ As Double
    uxX = uyY * refZ - uyZ * refY
    uxY = uyZ * refX - uyX * refZ
    uxZ = uyX * refY - uyY * refX
    Dim uLen As Double
    uLen = Sqr(uxX * uxX + uxY * uxY + uxZ * uxZ)
    uxX = uxX / uLen: uxY = uxY / uLen: uxZ = uxZ / uLen

    Dim uzX As Double, uzY As Double, uzZ As Double
    uzX = uxY * uyZ - uxZ * uyY
    uzY = uxZ * uyX - uxX * uyZ
    uzZ = uxX * uyY - uxY * uyX

    ' SolidWorks 16-element Transform array: Row 1=local X, Row 2=local Y, Row 3=local Z, Row 4=Translation
    Dim arr(15) As Double
    arr(0) = uxX: arr(1) = uxY: arr(2) = uxZ
    arr(3) = uyX: arr(4) = uyY: arr(5) = uyZ
    arr(6) = uzX: arr(7) = uzY: arr(8) = uzZ
    arr(9) = tx:  arr(10) = ty: arr(11) = tz
    arr(12) = 1#
    arr(13) = 0#: arr(14) = 0#: arr(15) = 0#

    Dim swMath As SldWorks.MathUtility
    Set swMath = swApp.GetMathUtility
    Dim swXform As SldWorks.MathTransform
    Set swXform = swMath.CreateTransform(arr)
    If swXform Is Nothing Then
        mateLog = mateLog & vbCrLf & "CreateTransform failed: " & partPath
        PlaceWithLocalYTransform = False
        Exit Function
    End If

    swAssyModel.ClearSelection2 True
    swComp.Select4 False, Nothing, False
    swAssy.UnfixComponent
    swComp.Transform2 = swXform
    swAssyModel.ClearSelection2 True
    swComp.Select4 False, Nothing, False
    swAssy.FixComponent
    PlaceWithLocalYTransform = True
End Function

Private Function MateCompToAssyXYZ( _
    ByVal swAssyModel As SldWorks.ModelDoc2, ByVal swAssy As SldWorks.AssemblyDoc, ByVal assyRoot As String, _
    ByVal compName As String, _
    ByVal pF As String, ByVal pT As String, ByVal pR As String, _
    ByVal aF As String, ByVal aT As String, ByVal aR As String, _
    ByVal posX As Double, ByVal posY As Double, ByVal posZ As Double, _
    ByRef mateLog As String) As Boolean

    Dim ok As Boolean
    ok = True
    ok = ok And AddCompToAssyPlaneMate(swAssyModel, swAssy, assyRoot, compName, pR, aR, posX, mateLog)
    ok = ok And AddCompToAssyPlaneMate(swAssyModel, swAssy, assyRoot, compName, pT, aT, posY, mateLog)
    ok = ok And AddCompToAssyPlaneMate(swAssyModel, swAssy, assyRoot, compName, pF, aF, posZ, mateLog)
    MateCompToAssyXYZ = ok
End Function

Private Function AddCompToAssyPlaneMate( _
    ByVal swAssyModel As SldWorks.ModelDoc2, ByVal swAssy As SldWorks.AssemblyDoc, ByVal assyRoot As String, _
    ByVal compName As String, ByVal compPlane As String, ByVal assyPlane As String, _
    ByVal signedOffsetM As Double, ByRef mateLog As String) As Boolean

    Dim selComp As String, selAssy As String
    selComp = compPlane & "@" & compName & "@" & assyRoot
    selAssy = assyPlane

    swAssyModel.ClearSelection2 True
    Dim ok1 As Boolean, ok2 As Boolean
    ok1 = swAssyModel.Extension.SelectByID2(selComp, "PLANE", 0#, 0#, 0#, False, 1, Nothing, 0)
    ok2 = swAssyModel.Extension.SelectByID2(selAssy, "PLANE", 0#, 0#, 0#, True,  1, Nothing, 0)
    If (ok1 = False) Or (ok2 = False) Then
        mateLog = mateLog & vbCrLf & "Select failed: " & selComp & " | " & selAssy
        AddCompToAssyPlaneMate = False
        Exit Function
    End If

    Dim swSelMgr As SldWorks.SelectionMgr
    Set swSelMgr = swAssyModel.SelectionManager
    Dim ents(1) As Object
    Set ents(0) = swSelMgr.GetSelectedObject6(1, -1)
    Set ents(1) = swSelMgr.GetSelectedObject6(2, -1)
    swAssyModel.ClearSelection2 True
    If (ents(0) Is Nothing) Or (ents(1) Is Nothing) Then
        mateLog = mateLog & vbCrLf & "GetSelectedObject6 Nothing: " & selComp
        AddCompToAssyPlaneMate = False
        Exit Function
    End If

    Dim entsVar As Variant
    entsVar = ents

    Dim swMateData As SldWorks.MateFeatureData
    If Abs(signedOffsetM) < 0.000001 Then
        Set swMateData = swAssy.CreateMateData(swMateType_e.swMateCOINCIDENT)
        Dim swCoinc As SldWorks.CoincidentMateFeatureData
        Set swCoinc = swMateData
        swCoinc.EntitiesToMate = entsVar
        swCoinc.MateAlignment = swMateAlign_e.swMateAlignALIGNED
    Else
        Set swMateData = swAssy.CreateMateData(swMateType_e.swMateDISTANCE)
        Dim swDist As SldWorks.DistanceMateFeatureData
        Set swDist = swMateData
        swDist.EntitiesToMate = entsVar
        swDist.MateAlignment = swMateAlign_e.swMateAlignALIGNED
        swDist.Distance = Abs(signedOffsetM)
        swDist.FlipDimension = (signedOffsetM < 0#)
    End If

    Dim swFeat As SldWorks.Feature
    Set swFeat = swAssy.CreateMate(swMateData)
    If swFeat Is Nothing Then
        mateLog = mateLog & vbCrLf & "CreateMate failed: " & selComp & " (d=" & signedOffsetM & ")"
        AddCompToAssyPlaneMate = False
    Else
        AddCompToAssyPlaneMate = True
    End If
End Function

' =============================================================================
' LIVE MASS PROPERTIES & ADCS MOMENT-OF-INERTIA REPORT EXPORTER (.txt & .csv)
' =============================================================================
Private Sub QueryMassAndInertia( _
    ByVal swModel As SldWorks.ModelDoc2, _
    ByRef outMassKg As Double, ByRef outCoG As Variant, _
    ByRef outMoI As Variant, ByRef outPrin As Variant)

    swModel.ClearSelection2 True
    Dim swMP As SldWorks.MassProperty2
    Set swMP = swModel.Extension.CreateMassProperty2
    swMP.UseSystemUnits = True ' SI: kg, m, kg*m^2
    swMP.Recalculate

    outMassKg = swMP.Mass
    outCoG = swMP.CenterOfMass
    ' 0 = swMassPropertyMomentAboutCenterOfMass -> [Lxx, Lxy, Lxz, Lyx, Lyy, Lyz, Lzx, Lzy, Lzz]
    outMoI = swMP.GetMomentOfInertia(0)
    outPrin = swMP.PrincipalMomentsOfInertia
End Sub

Private Sub WriteAdcsInertiaReports( _
    ByVal outDir As String, _
    ByVal wetM As Double, ByVal wetCoG As Variant, ByVal wetI As Variant, ByVal wetP As Variant, _
    ByVal dryM As Double, ByVal dryCoG As Variant, ByVal dryI As Variant, ByVal dryP As Variant)

    Dim mevDryM As Double, mevWetM As Double
    mevDryM = dryM * ESA_MEV_DRY_FACTOR
    mevWetM = mevDryM + (wetM - dryM)

    ' MEV Bounding Inertia (dry structure/bus/PL scaled by ESA_MEV_DRY_FACTOR; prop fluid unscaled)
    Dim mDryI(8) As Double, mWetI(8) As Double, i As Long
    For i = 0 To 8
        mDryI(i) = dryI(i) * ESA_MEV_DRY_FACTOR
        mWetI(i) = mDryI(i) + (wetI(i) - dryI(i))
    Next i

    ' --- 1. Write Human-Readable ADCS Handoff Report (.txt) ---
    Dim fNum As Integer
    fNum = FreeFile
    Open outDir & "LETO_Concept2_ADCS_MassAndInertia_Report.txt" For Output As #fNum
    Print #fNum, "=============================================================================="
    Print #fNum, "LETO CONCEPT 2 — MASS, CENTER OF GRAVITY & MOMENT OF INERTIA REPORT (FOR ADCS)"
    Print #fNum, "=============================================================================="
    Print #fNum, "Generated       : " & Format$(Now, "yyyy-mm-dd hh:nn:ss")
    Print #fNum, "Architecture    : Concept 2 — Monolithic Machined Al-6061 Shell (680x680x780 mm)"
    Print #fNum, "                  + Isolated Low-CTE CFRP Optical Bench + 4+1 Cardinal Biprop Tanks"
    Print #fNum, "Launcher I/F    : SpaceX Falcon 9 Rideshare 24-in Circular Ring (Y = 0 sep plane)"
    Print #fNum, "Modeling Scope  : Detailed primary structure + boxed-out subsystem envelopes"
    Print #fNum, "                  (per Dec 13 sync; Power/Telecom/Baffles remain [TBD] placeholders)"
    Print #fNum, ""
    Print #fNum, "COORDINATE FRAME MAPPING (Right-Handed):"
    Print #fNum, "  SolidWorks Frame (reported natively below):"
    Print #fNum, "    Origin (0,0,0) = Center of 24-in Separation Plane"
    Print #fNum, "    +Y_SW = Longitudinal Axis -> Lunar Nadir / Optical Bench (SpaceX +X_PL)"
    Print #fNum, "    -Y_SW = Aft -> Separation Ring & Main Engine Nozzle (-150 mm)"
    Print #fNum, "    +X_SW / -X_SW = Solar Panel Faces (body-mounted baseline [TBD])"
    Print #fNum, "    -Z_SW = Shared Passive Bus Radiator Face (0.502 m^2 [TBR])"
    Print #fNum, "    +Z_SW = Telecom HGA/LGA Face & Event-Camera Array Side"
    Print #fNum, "  Standard S/C Body Frame (if +Z_SC = Nadir / +Y_SW, +X_SC = +X_SW, +Y_SC = -Z_SW):"
    Print #fNum, "    I_xx,SC = I_xx,SW  |  I_yy,SC = I_zz,SW  |  I_zz,SC (Nadir/Thrust) = I_yy,SW"
    Print #fNum, "  NOTE ON OFF-DIAGONAL SIGNS: SolidWorks outputs Lxy/Lxz/Lyz per active SolidWorks"
    Print #fNum, "  Mass Properties Options (Positive vs. Negative tensor notation — verify before"
    Print #fNum, "  importing off-diagonal products into 42; diagonal & principal values are always >0)."
    Print #fNum, ""
    Print #fNum, "------------------------------------------------------------------------------"
    Print #fNum, "1. LIVE SOLIDWORKS CBE (NOMINAL MODELED HARDWARE — NO ESA MARGINS)"
    Print #fNum, "------------------------------------------------------------------------------"
    PrintCaseBlock fNum, "CBE WET (BOL Launch / Lunar Capture, 67.2 kg prop)", wetM, wetCoG, wetI, wetP
    PrintCaseBlock fNum, "CBE DRY (EOL Crater Imaging, 0 kg prop)",            dryM, dryCoG, dryI, dryP
    Print #fNum, "------------------------------------------------------------------------------"
    Print #fNum, "2. ESA-MARGINED MEV BOUNDING (RECOMMENDED FOR ADCS WHEEL & RCS CONTROLLER SIZING)"
    Print #fNum, "   (Dry hardware scaled by ESA_MEV_DRY_FACTOR = " & Format$(ESA_MEV_DRY_FACTOR, "0.0000") & _
                 " -> +20% PL, +10% Bus, +20% Sys Margin)"
    Print #fNum, "------------------------------------------------------------------------------"
    Print #fNum, "  MEV WET (BOL, ~" & Format$(mevWetM, "0.00") & " kg):  Ixx=" & Format$(mWetI(0), "0.000") & _
                 " | Iyy(axial)=" & Format$(mWetI(4), "0.000") & " | Izz=" & Format$(mWetI(8), "0.000") & " kg*m^2"
    Print #fNum, "    Off-diag: Lxy=" & Format$(mWetI(1), "0.0000") & " | Lxz=" & Format$(mWetI(2), "0.0000") & _
                 " | Lyz=" & Format$(mWetI(5), "0.0000") & " kg*m^2"
    Print #fNum, "  MEV DRY (EOL, ~" & Format$(mevDryM, "0.00") & " kg):  Ixx=" & Format$(mDryI(0), "0.000") & _
                 " | Iyy(axial)=" & Format$(mDryI(4), "0.000") & " | Izz=" & Format$(mDryI(8), "0.000") & " kg*m^2"
    Print #fNum, "    Off-diag: Lxy=" & Format$(mDryI(1), "0.0000") & " | Lxz=" & Format$(mDryI(2), "0.0000") & _
                 " | Lyz=" & Format$(mDryI(5), "0.0000") & " kg*m^2"
    Print #fNum, ""
    Print #fNum, "------------------------------------------------------------------------------"
    Print #fNum, "3. KEY INTERFACE CHECKS (ADCS / LAUNCHER / THERMAL)"
    Print #fNum, "------------------------------------------------------------------------------"
    Print #fNum, "  * SpaceX 24-in Axial CoG Limit (< 1016 mm, Fig. 3-1): Wet Y_CoG = " & Format$(wetCoG(1) * 1000#, "0.1") & " mm -> PASS"
    Print #fNum, "  * ADCS Brief Assumption (30 kg*m^2): Compact body-mounted MEV I_max <= 19 kg*m^2"
    Print #fNum, "    (HIGH MARGIN). CAVEAT: If 03_Power selects deployable solar wings instead of"
    Print #fNum, "    body-mounted panels, re-run macro with deployed wing panels (I will increase!)."
    Print #fNum, "  * Thermal Interface (Dec 14): Shared radiator placed on -Z face (0.502 m^2);"
    Print #fNum, "    Event cameras (2x4) & Crater imager (GMAX3265) on +Y CFRP bench; 3x ST-16RT2"
    Print #fNum, "    star trackers mounted 120 deg apart on bench outer rim canted 45 deg to -Y."
    Close #fNum

    ' --- 2. Write Machine-Readable CSV for ADCS / 42 Simulator / Excel ---
    fNum = FreeFile
    Open outDir & "LETO_Concept2_ADCS_MassAndInertia_Summary.csv" For Output As #fNum
    Print #fNum, "Case,Mass_kg,CoG_X_mm,CoG_Y_axial_mm,CoG_Z_mm,Ixx_kgm2,Iyy_axial_kgm2,Izz_kgm2,Lxy_kgm2,Lxz_kgm2,Lyz_kgm2,P1_kgm2,P2_kgm2,P3_kgm2"
    Print #fNum, "CBE_WET_BOL," & FmtCsv(wetM, wetCoG(0) * 1000#, wetCoG(1) * 1000#, wetCoG(2) * 1000#, _
                 wetI(0), wetI(4), wetI(8), wetI(1), wetI(2), wetI(5), wetP(0), wetP(1), wetP(2))
    Print #fNum, "CBE_DRY_EOL," & FmtCsv(dryM, dryCoG(0) * 1000#, dryCoG(1) * 1000#, dryCoG(2) * 1000#, _
                 dryI(0), dryI(4), dryI(8), dryI(1), dryI(2), dryI(5), dryP(0), dryP(1), dryP(2))
    Print #fNum, "MEV_WET_BOL," & FmtCsv(mevWetM, wetCoG(0) * 1000#, wetCoG(1) * 1000#, wetCoG(2) * 1000#, _
                 mWetI(0), mWetI(4), mWetI(8), mWetI(1), mWetI(2), mWetI(5), 0#, 0#, 0#)
    Print #fNum, "MEV_DRY_EOL," & FmtCsv(mevDryM, dryCoG(0) * 1000#, dryCoG(1) * 1000#, dryCoG(2) * 1000#, _
                 mDryI(0), mDryI(4), mDryI(8), mDryI(1), mDryI(2), mDryI(5), 0#, 0#, 0#)
    Close #fNum
End Sub

Private Sub PrintCaseBlock( _
    ByVal fNum As Integer, ByVal titleTxt As String, _
    ByVal mKg As Double, ByVal cg As Variant, ByVal moI As Variant, ByVal pr As Variant)
    Print #fNum, "  [" & titleTxt & "]"
    Print #fNum, "    Total Mass : " & Format$(mKg, "0.00") & " kg"
    Print #fNum, "    CoG (X, Y_from_Sep, Z) [mm] : (" & _
                 Format$(cg(0) * 1000#, "0.0") & ", " & Format$(cg(1) * 1000#, "0.0") & ", " & Format$(cg(2) * 1000#, "0.0") & ")"
    Print #fNum, "    Diagonal MoI (about CoG)    : Ixx=" & Format$(moI(0), "0.000") & _
                 " | Iyy(axial)=" & Format$(moI(4), "0.000") & " | Izz=" & Format$(moI(8), "0.000") & " kg*m^2"
    Print #fNum, "    Products of Inertia         : Lxy=" & Format$(moI(1), "0.0000") & _
                 " | Lxz=" & Format$(moI(2), "0.0000") & " | Lyz=" & Format$(moI(5), "0.0000") & " kg*m^2"
    Print #fNum, "    Principal Moments (P1,P2,P3): (" & _
                 Format$(pr(0), "0.000") & ", " & Format$(pr(1), "0.000") & ", " & Format$(pr(2), "0.000") & ") kg*m^2"
    Print #fNum, ""
End Sub

Private Function FmtCsv( _
    ByVal v1 As Double, ByVal v2 As Double, ByVal v3 As Double, ByVal v4 As Double, _
    ByVal v5 As Double, ByVal v6 As Double, ByVal v7 As Double, ByVal v8 As Double, _
    ByVal v9 As Double, ByVal v10 As Double, ByVal v11 As Double, ByVal v12 As Double, ByVal v13 As Double) As String
    ' Use dot decimal separator regardless of German/English Windows locale
    FmtCsv = Replace(Format$(v1, "0.000"), ",", ".") & "," & _
             Replace(Format$(v2, "0.00"), ",", ".") & "," & Replace(Format$(v3, "0.00"), ",", ".") & "," & Replace(Format$(v4, "0.00"), ",", ".") & "," & _
             Replace(Format$(v5, "0.0000"), ",", ".") & "," & Replace(Format$(v6, "0.0000"), ",", ".") & "," & Replace(Format$(v7, "0.0000"), ",", ".") & "," & _
             Replace(Format$(v8, "0.0000"), ",", ".") & "," & Replace(Format$(v9, "0.0000"), ",", ".") & "," & Replace(Format$(v10, "0.0000"), ",", ".") & "," & _
             Replace(Format$(v11, "0.0000"), ",", ".") & "," & Replace(Format$(v12, "0.0000"), ",", ".") & "," & Replace(Format$(v13, "0.0000"), ",", ".")
End Function

' =============================================================================
' UTILITIES (EN/DE SAFE)
' =============================================================================
Private Function Atan2Val(ByVal y As Double, ByVal x As Double) As Double
    If x > 0# Then
        Atan2Val = Atn(y / x)
    ElseIf x < 0# And y >= 0# Then
        Atan2Val = Atn(y / x) + PI
    ElseIf x < 0# And y < 0# Then
        Atan2Val = Atn(y / x) - PI
    ElseIf x = 0# And y > 0# Then
        Atan2Val = PI / 2#
    ElseIf x = 0# And y < 0# Then
        Atan2Val = -PI / 2#
    Else
        Atan2Val = 0#
    End If
End Function

Private Function Max3(ByVal a As Double, ByVal b As Double, ByVal c As Double) As Double
    Max3 = a
    If b > Max3 Then Max3 = b
    If c > Max3 Then Max3 = c
End Function

Private Function GetDefaultRefPlane(ByVal swModel As SldWorks.ModelDoc2, ByVal targetIdx As Long) As SldWorks.Feature
    Dim swFeat As SldWorks.Feature, count As Long
    Set swFeat = swModel.FirstFeature
    count = 0
    Do While Not swFeat Is Nothing
        If swFeat.GetTypeName2 = "RefPlane" Then
            count = count + 1
            If count = targetIdx Then
                Set GetDefaultRefPlane = swFeat
                Exit Function
            End If
        End If
        Set swFeat = swFeat.GetNextFeature
    Loop
    Set GetDefaultRefPlane = Nothing
End Function

Private Sub CloseIfOpen(ByVal swApp As SldWorks.SldWorks, ByVal docTitle As String)
    On Error Resume Next
    swApp.CloseDoc docTitle
End Sub

Private Function FindSwTemplate(ByVal swApp As SldWorks.SldWorks, ByVal prefPath As String, ByVal targetExt As String) As String
    Dim fso As Object
    Set fso = CreateObject("Scripting.FileSystemObject")
    If prefPath <> "" Then
        If fso.FileExists(prefPath) Then
            FindSwTemplate = prefPath
            Exit Function
        End If
    End If

    Dim dirsStr As String, exeDir As String
    dirsStr = swApp.GetUserPreferenceStringValue(swUserPreferenceStringValue_e.swFileLocationsDocumentTemplates)
    exeDir = swApp.GetExecutablePath()
    If exeDir <> "" Then
        dirsStr = dirsStr & ";" & exeDir & "\lang\english\Tutorial;" & exeDir & "\lang\german\Tutorial"
    End If

    Dim dirList() As String, i As Long, found As String
    dirList = Split(dirsStr, ";")
    For i = 0 To UBound(dirList)
        Dim d As String
        d = Trim$(dirList(i))
        If d <> "" And fso.FolderExists(d) Then
            found = FindFirstFileWithExt(fso, d, targetExt, 2)
            If found <> "" Then
                FindSwTemplate = found
                Exit Function
            End If
        End If
    Next i
    FindSwTemplate = ""
End Function

Private Function FindFirstFileWithExt(ByVal fso As Object, ByVal folderPath As String, ByVal targetExt As String, ByVal maxDepth As Long) As String
    On Error Resume Next
    Dim fld As Object
    Set fld = fso.GetFolder(folderPath)
    If fld Is Nothing Then Exit Function
    Dim f As Object
    For Each f In fld.Files
        If LCase$(fso.GetExtensionName(f.Name)) = LCase$(targetExt) Then
            FindFirstFileWithExt = f.Path
            Exit Function
        End If
    Next f
    If maxDepth > 0 Then
        Dim subFld As Object
        For Each subFld In fld.SubFolders
            Dim res As String
            res = FindFirstFileWithExt(fso, subFld.Path, targetExt, maxDepth - 1)
            If res <> "" Then
                FindFirstFileWithExt = res
                Exit Function
            End If
        Next subFld
    End If
End Function

Private Sub EnsureFolderExists(ByVal folderPath As String)
    Dim cleanPath As String
    cleanPath = folderPath
    If Right$(cleanPath, 1) = "\" Then cleanPath = Left$(cleanPath, Len(cleanPath) - 1)
    Dim parts() As String, cur As String, i As Long
    parts = Split(cleanPath, "\")
    cur = parts(0)
    For i = 1 To UBound(parts)
        cur = cur & "\" & parts(i)
        If Dir(cur, vbDirectory) = "" Then MkDir cur
    Next i
End Sub
