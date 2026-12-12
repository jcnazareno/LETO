Attribute VB_Name = "LETO_FunctionalBaseline_CAD"
'==============================================================================
' Version : v1.3 (2026-11-29)
' History : v1.0 - Initial functional packaging draft (contained TBR bus boxes
'                  and neutral datum plates; had mass-override persistence bug)
'           v1.1 - STRICT SOURCE-ONLY BASELINE (zero invented structure/bus
'                  boxes; NO Structures PBS used; Ariane 6 MLS Option 1
'                  ASAP-A6 + PAS 610 S envelope/interface + verified SRR
'                  optical hardware only; fixed SetOverrideOptions mass commit
'                  and zero-mass Surface bodies for reference envelopes).
'           v1.2 - Fixed VBA compile error: FeatureExtruRefSurface2 is a Sub
'                  (void), called without 'Set ... =' or outer parentheses.
'           v1.3 - Fixed SolidWorks enum name: swAllConfiguration (singular).
'==============================================================================
' Sources : 1) LETO__SRR.pdf (Sec. 3 p. 7; Sec. 4.1 A & Sec. 4.2 B p. 8)
'           2) subSystemRequirementsStructures.xlsx (STR-001..003, 005, 006)
'           3) morphologicalMatrixStructures.xlsx (Tabs 01 & 02 ONLY)
'           4) Ariane 6 Users Manual for Multi-Launch Service.pdf (Option 1:
'              ASAP-A6 cavity Fig. 3.1.1.g p. 26; PAS 610 S Annex 1 p. 44 &
'              Annex 2 p. 51) & launcherStructuralTradeOff.xlsx (KPI-02..04)
' Units   : SolidWorks API uses SI (meters, kg); display units set to MMGS.
' Output  : Desktop\LETO_VerifiedBaseline_CAD\ (auto-created)
'==============================================================================
Option Explicit

' =============================================================================
' VERIFIED SOURCE DIMENSIONS [meters] & MASSES [kg] — ZERO INVENTED VALUES
' =============================================================================
' Ariane 6 MLS Option 1: PAS 610 S Separation Adapter (Annex 1 p. 44; Annex 2 p. 51)
Private Const PAS610_DIA     As Double = 0.610   ' 610 mm interface diameter
Private Const PAS610_H       As Double = 0.103   ' 103 mm total adapter height (Y = -103 to 0)

' Ariane 6 MLS Option 1: ASAP-A6 Cavity Usable Volume (Fig. 3.1.1.g p. 26; KPI-02)
' Conservative lower cavity diameter (1440 mm of 1440-1700 mm range) x 1800 mm height
Private Const ASAPA6_DIA     As Double = 1.440   ' 1440 mm usable cavity diameter
Private Const ASAPA6_H       As Double = 1.800   ' 1800 mm usable cavity height (Y = 0 to +1800)

' SRR Verified Payload 1: Crater Camera TriScape200 (SRR Sec. 3 p. 7; Sec. 4.2 B p. 8)
Private Const TRISCAPE_L     As Double = 0.339   ' 339 mm
Private Const TRISCAPE_W     As Double = 0.216   ' 216 mm
Private Const TRISCAPE_H     As Double = 0.216   ' 216 mm
Private Const TRISCAPE_MASS  As Double = 12.1    ' 12.1 kg nominal (SRR Sec. 4.2 B Mass Budget)

' SRR Verified Payload 2: Event Camera Optical Head IMX636 (6x)
' Cylindrical envelope scaled from Terma T1 reference (SRR Sec. 4.1 A p. 8; Sec. 4.2 B p. 8)
Private Const EVTCAM_DIA     As Double = 0.092   ' 92 mm diameter
Private Const EVTCAM_H       As Double = 0.068   ' 68 mm height
Private Const EVTCAM_MASS    As Double = 0.9     ' 0.9 kg each x 6 = 5.4 kg nominal

' SRR Verified ADCS Optical Reference: Terma T1 Star Tracker Head (2x)
' Cylindrical envelope from SRR Sec. 4.1 A p. 8; qty=2 from Sec. 4.2 B p. 8
' (Individual mass NOT broken out from 10.0 kg ADCS lump sum -> modeled as zero-mass surface!)
Private Const ST_DIA         As Double = 0.092   ' 92 mm diameter
Private Const ST_H           As Double = 0.068   ' 68 mm height

' =============================================================================
' MAIN ENTRY POINT
' =============================================================================
Sub Main()
    On Error GoTo ErrHandler

    Dim swApp As SldWorks.SldWorks
    Set swApp = Application.SldWorks
    If swApp Is Nothing Then
        MsgBox "SolidWorks application instance not found.", vbCritical, "LETO Verified CAD v1.1"
        Exit Sub
    End If

    Dim outDir As String
    outDir = Environ$("USERPROFILE") & "\Desktop\LETO_VerifiedBaseline_CAD\"
    EnsureFolderExists outDir

    ' Close any prior run's documents cleanly
    CloseIfOpen swApp, "LETO_VerifiedBaseline_Assembly.SLDASM"
    CloseIfOpen swApp, "LETO_Ariane6_PAS610S_Adapter.SLDPRT"
    CloseIfOpen swApp, "LETO_Ariane6_ASAPA6_UsableVolume.SLDPRT"
    CloseIfOpen swApp, "LETO_SRR_CraterCamera_TriScape200.SLDPRT"
    CloseIfOpen swApp, "LETO_SRR_EventCameraHead_IMX636.SLDPRT"
    CloseIfOpen swApp, "LETO_SRR_StarTrackerHead_TermaT1.SLDPRT"

    ' Locate valid Part & Assembly templates (SW 2026 EN/DE safe)
    Dim partTpl As String, assyTpl As String
    partTpl = FindSwTemplate(swApp, swApp.GetUserPreferenceStringValue(swUserPreferenceStringValue_e.swDefaultTemplatePart), "prtdot")
    assyTpl = FindSwTemplate(swApp, swApp.GetUserPreferenceStringValue(swUserPreferenceStringValue_e.swDefaultTemplateAssembly), "asmdot")

    Dim prevDimPopup As Boolean
    prevDimPopup = swApp.GetUserPreferenceToggle(swUserPreferenceToggle_e.swInputDimValOnCreate)
    swApp.SetUserPreferenceToggle swUserPreferenceToggle_e.swInputDimValOnCreate, False

    Dim plFront As String, plTop As String, plRight As String

    ' -------------------------------------------------------------------------
    ' 1. CREATE THE 5 STRICTLY SOURCE-VERIFIED PART FILES (.SLDPRT)
    '    (Zero-mass surface bodies for reference envelopes & un-broken-out mass;
    '     solid bodies with persisted mass overrides for verified SRR payloads)
    ' -------------------------------------------------------------------------
    ' Part 1: Ariane 6 PAS 610 S Adapter (zero S/C stay-on mass per Annex 2 p. 51 -> surface body)
    If Not CreateSurfaceCylinderPart(swApp, partTpl, outDir & "LETO_Ariane6_PAS610S_Adapter.SLDPRT", _
        PAS610_DIA, PAS610_H, True, 0.32, 0.36, 0.40, 0.15, _
        "F1", "STR-003", "Ariane 6 MLS PAS 610 S (dia 610 x 103 mm; 0 kg stay-on p.51)", _
        "Ariane 6 MLS Annex 1 p.44 & Annex 2 p.51", plFront, plTop, plRight) Then GoTo Cleanup

    ' Part 2: Ariane 6 ASAP-A6 Cavity Usable Volume (open translucent zero-mass surface body)
    If Not CreateSurfaceCylinderPart(swApp, partTpl, outDir & "LETO_Ariane6_ASAPA6_UsableVolume.SLDPRT", _
        ASAPA6_DIA, ASAPA6_H, False, 0.70, 0.76, 0.82, 0.88, _
        "C-02", "STR-002", "Ariane 6 MLS ASAP-A6 Cavity Usable Volume (dia 1440 x 1800 mm)", _
        "Ariane 6 MLS Fig. 3.1.1.g p.26; launcherStructuralTradeOff KPI-02", plFront, plTop, plRight) Then GoTo Cleanup

    ' Part 3: Crater Camera TriScape200 (solid box, persisted mass override = 12.1 kg)
    If Not CreateSolidBoxPart(swApp, partTpl, outDir & "LETO_SRR_CraterCamera_TriScape200.SLDPRT", _
        TRISCAPE_L, TRISCAPE_W, TRISCAPE_H, TRISCAPE_MASS, 0.10, 0.24, 0.58, 0#, _
        "F4", "STR-005, STR-006", "Crater Camera TriScape200 (339 x 216 x 216 mm; 12.1 kg nominal)", _
        "LETO__SRR.pdf Sec. 3 p.7 & Sec. 4.2 B p.8", plFront, plTop, plRight) Then GoTo Cleanup

    ' Part 4: Event Camera Optical Head IMX636 (solid cylinder, persisted mass override = 0.9 kg)
    If Not CreateSolidCylinderPart(swApp, partTpl, outDir & "LETO_SRR_EventCameraHead_IMX636.SLDPRT", _
        EVTCAM_DIA, EVTCAM_H, EVTCAM_MASS, 0.08, 0.68, 0.68, 0#, _
        "F4", "STR-005, STR-006", "Event Camera Optical Head IMX636 (cyl dia 92 x 68 mm; 0.9 kg each)", _
        "LETO__SRR.pdf Sec. 4.1 A p.8 & Sec. 4.2 B p.8", plFront, plTop, plRight) Then GoTo Cleanup

    ' Part 5: Terma T1 Star Tracker Optical Head (capped zero-mass surface: dims verified, unit mass not separated from 10 kg ADCS in SRR)
    If Not CreateSurfaceCylinderPart(swApp, partTpl, outDir & "LETO_SRR_StarTrackerHead_TermaT1.SLDPRT", _
        ST_DIA, ST_H, True, 0.18, 0.62, 0.32, 0#, _
        "F4", "STR-005, STR-006", "Star Tracker Head Terma T1 Ref (cyl dia 92 x 68 mm; mass in 10 kg ADCS)", _
        "LETO__SRR.pdf Sec. 4.1 A p.8 & Sec. 4.2 B p.8", plFront, plTop, plRight) Then GoTo Cleanup

    ' -------------------------------------------------------------------------
    ' 2. CREATE MASTER ASSEMBLY (.SLDASM)
    '    Coordinate System: Y = 0 is the Ariane 6 PAS 610 S Separation Plane!
    '    - PAS 610 S sits below Y = 0 (from Y = -103 mm to Y = 0 mm)
    '    - ASAP-A6 Usable Volume extends upward from Y = 0 to Y = +1800 mm
    '    - Verified SRR optical units sit at Y = 0 in a non-overlapping reference
    '      layout (no invented deck height before Step 2D/3 architecture freeze)
    ' -------------------------------------------------------------------------
    Dim swAssyModel As SldWorks.ModelDoc2
    Dim swAssy As SldWorks.AssemblyDoc
    If assyTpl <> "" Then
        Set swAssyModel = swApp.NewDocument(assyTpl, 0, 0, 0)
    Else
        Set swAssyModel = swApp.NewAssembly()
    End If
    If swAssyModel Is Nothing Then
        MsgBox "Failed to create new Assembly document.", vbCritical, "LETO Verified CAD v1.1"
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

    Dim aFront As String, aTop As String, aRight As String
    aFront = GetDefaultRefPlane(swAssyModel, 1).Name
    aTop   = GetDefaultRefPlane(swAssyModel, 2).Name
    aRight = GetDefaultRefPlane(swAssyModel, 3).Name

    Dim ok As Boolean
    Dim mateLog As String
    ok = True
    mateLog = ""

    ' Insert PAS 610 S Adapter (first component -> float then mate cleanly so top face = Y = 0!)
    Dim cPas As SldWorks.Component2
    Set cPas = swAssy.AddComponent5(outDir & "LETO_Ariane6_PAS610S_Adapter.SLDPRT", _
        swAddComponentConfigOptions_e.swAddComponentConfigOptions_CurrentSelectedConfig, "", False, "", 0#, -0.05, 0#)
    swAssyModel.ClearSelection2 True
    cPas.Select4 False, Nothing, False
    swAssy.UnfixComponent
    ok = ok And MateCompToAssyXYZ(swAssyModel, swAssy, assyRoot, cPas.Name2, plFront, plTop, plRight, aFront, aTop, aRight, 0#, -PAS610_H, 0#, mateLog)

    ' Insert ASAP-A6 Cavity Usable Volume (base on separation plane Y = 0)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_Ariane6_ASAPA6_UsableVolume.SLDPRT", _
        plFront, plTop, plRight, aFront, aTop, aRight, 0#, 0#, 0#, mateLog)

    ' Insert 1x Crater Camera TriScape200 centered at (0, 0, 0) on separation plane
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_SRR_CraterCamera_TriScape200.SLDPRT", _
        plFront, plTop, plRight, aFront, aTop, aRight, 0#, 0#, 0#, mateLog)

    ' Insert 6x Event Camera Heads (IMX636) in clean non-overlapping 3x2 grid on +Z side (Y = 0)
    ' Clearance check: TriScape half-width=108 mm, Cam radius=46 mm -> Z=160 mm gives 6 mm clear gap; 100 mm pitch gives 8 mm gap
    Dim camX(2) As Double, camZ(1) As Double
    camX(0) = -0.100: camX(1) = 0#: camX(2) = 0.100
    camZ(0) = 0.160:  camZ(1) = 0.260
    Dim ix As Long, iz As Long
    For ix = 0 To 2
        For iz = 0 To 1
            ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_SRR_EventCameraHead_IMX636.SLDPRT", _
                plFront, plTop, plRight, aFront, aTop, aRight, camX(ix), 0#, camZ(iz), mateLog)
        Next iz
    Next ix

    ' Insert 2x Terma T1 Star Tracker Heads symmetrically on -Z side (Y = 0)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_SRR_StarTrackerHead_TermaT1.SLDPRT", _
        plFront, plTop, plRight, aFront, aTop, aRight, -0.060, 0#, -0.160, mateLog)
    ok = ok And PlaceAndMate(swAssyModel, swAssy, assyRoot, outDir & "LETO_SRR_StarTrackerHead_TermaT1.SLDPRT", _
        plFront, plTop, plRight, aFront, aTop, aRight,  0.060, 0#, -0.160, mateLog)

    swAssyModel.ClearSelection2 True
    swAssyModel.ForceRebuild3 True
    swAssyModel.ShowNamedView2 "*Isometric", 7
    swAssyModel.ViewZoomtofit2

    ' Query live Assembly Mass (should be EXACTLY 12.1 + 6*0.9 = 17.5 kg!)
    Dim swMP As SldWorks.MassProperty2
    Set swMP = swAssyModel.Extension.CreateMassProperty2
    swMP.UseSystemUnits = True
    swMP.Recalculate
    Dim totalMassKg As Double
    Dim comPt As Variant
    totalMassKg = swMP.Mass
    comPt = swMP.CenterOfMass

    ' Save Assembly
    Dim assyPath As String, errCode As Long, warnCode As Long, saved As Boolean
    assyPath = outDir & "LETO_VerifiedBaseline_Assembly.SLDASM"
    saved = swAssyModel.Extension.SaveAs3(assyPath, _
        swSaveAsVersion_e.swSaveAsCurrentVersion, _
        swSaveAsOptions_e.swSaveAsOptions_Silent, _
        Nothing, Nothing, errCode, warnCode)

    ' Close background part windows
    CloseIfOpen swApp, "LETO_Ariane6_PAS610S_Adapter.SLDPRT"
    CloseIfOpen swApp, "LETO_Ariane6_ASAPA6_UsableVolume.SLDPRT"
    CloseIfOpen swApp, "LETO_SRR_CraterCamera_TriScape200.SLDPRT"
    CloseIfOpen swApp, "LETO_SRR_EventCameraHead_IMX636.SLDPRT"
    CloseIfOpen swApp, "LETO_SRR_StarTrackerHead_TermaT1.SLDPRT"

    If ok And (saved <> False) And (errCode = 0) Then
        MsgBox "SUCCESS! LETO Strict Source-Only CAD Baseline Built (v1.3)" & vbCrLf & vbCrLf & _
               "Saved in: " & outDir & vbCrLf & _
               "Parts: 5 verified .SLDPRT files (11 assembly instances)" & vbCrLf & _
               "- Ariane 6 PAS 610 S Adapter (dia 610 x 103 mm, 0 kg surface)" & vbCrLf & _
               "- Ariane 6 ASAP-A6 Usable Volume (dia 1440 x 1800 mm, 0 kg surface)" & vbCrLf & _
               "- 1x TriScape200 Crater Camera (339 x 216 x 216 mm, 12.1 kg)" & vbCrLf & _
               "- 6x IMX636 Event Camera Heads (cyl dia 92 x 68 mm, 6 x 0.9 = 5.4 kg)" & vbCrLf & _
               "- 2x Terma T1 Star Trackers (cyl dia 92 x 68 mm, 0 kg volume ref)" & vbCrLf & vbCrLf & _
               "Verified Modeled Mass: " & Format$(totalMassKg, "0.00") & " kg  (Expected: 17.50 kg)" & vbCrLf & _
               "Modeled CoG (X, Y_from_SepPlane, Z) [mm]: (" & _
               Format$(comPt(0) * 1000#, "0.0") & ", " & _
               Format$(comPt(1) * 1000#, "0.0") & ", " & _
               Format$(comPt(2) * 1000#, "0.0") & ")" & vbCrLf & _
               "Ariane 6 PAS 610 S CoG Limit: < 1000 mm from Sep Plane", _
               vbInformation, "LETO Verified Baseline CAD v1.1"
    Else
        MsgBox "Assembly saved with warnings (saved=" & saved & ", errCode=" & errCode & ")." & vbCrLf & mateLog, _
               vbExclamation, "LETO Verified Baseline CAD v1.1"
    End If

Cleanup:
    swApp.SetUserPreferenceToggle swUserPreferenceToggle_e.swInputDimValOnCreate, prevDimPopup
    Exit Sub

ErrHandler:
    MsgBox "Runtime error in Main(): #" & Err.Number & " - " & Err.Description, vbCritical, "LETO CAD v1.1 Error"
    Resume Cleanup
End Sub

' =============================================================================
' SOLID PART GENERATORS (with Persisted SetOverrideOptions Mass Override!)
' =============================================================================
Private Function CreateSolidBoxPart( _
    ByVal swApp As SldWorks.SldWorks, ByVal partTpl As String, ByVal savePath As String, _
    ByVal L As Double, ByVal W As Double, ByVal H As Double, ByVal massKg As Double, _
    ByVal r As Double, ByVal g As Double, ByVal b As Double, ByVal transp As Double, _
    ByVal funcId As String, ByVal strTrace As String, ByVal descTxt As String, ByVal srcTxt As String, _
    ByRef outFront As String, ByRef outTop As String, ByRef outRight As String) As Boolean

    On Error GoTo PartErr
    CreateSolidBoxPart = False

    Dim swModel As SldWorks.ModelDoc2
    Set swModel = NewPartDoc(swApp, partTpl)
    If swModel Is Nothing Then Exit Function

    Dim fTop As SldWorks.Feature
    If Not InitPartCommon(swModel, fTop, outFront, outTop, outRight) Then Exit Function

    Dim swSkMgr As SldWorks.SketchManager
    Set swSkMgr = swModel.SketchManager
    swModel.ClearSelection2 True
    fTop.Select2 False, 0
    swSkMgr.InsertSketch True
    swSkMgr.AddToDB = True
    swSkMgr.CreateCenterRectangle 0#, 0#, 0#, L / 2#, W / 2#, 0#
    swSkMgr.AddToDB = False

    Dim fBody As SldWorks.Feature
    Set fBody = swModel.FeatureManager.FeatureExtrusion2( _
        True, False, False, swEndConditions_e.swEndCondBlind, 0, H, 0#, _
        False, False, False, False, 0#, 0#, False, False, False, False, _
        True, True, True, swStartConditions_e.swStartSketchPlane, 0#, False)
    If fBody Is Nothing Then Exit Function

    CreateSolidBoxPart = FinalizeAndSavePart(swModel, savePath, True, massKg, r, g, b, transp, funcId, strTrace, descTxt, srcTxt)
    Exit Function
PartErr:
    MsgBox "Error in CreateSolidBoxPart(" & savePath & "): #" & Err.Number & " " & Err.Description, vbCritical
End Function

Private Function CreateSolidCylinderPart( _
    ByVal swApp As SldWorks.SldWorks, ByVal partTpl As String, ByVal savePath As String, _
    ByVal dia As Double, ByVal H As Double, ByVal massKg As Double, _
    ByVal r As Double, ByVal g As Double, ByVal b As Double, ByVal transp As Double, _
    ByVal funcId As String, ByVal strTrace As String, ByVal descTxt As String, ByVal srcTxt As String, _
    ByRef outFront As String, ByRef outTop As String, ByRef outRight As String) As Boolean

    On Error GoTo PartErr
    CreateSolidCylinderPart = False

    Dim swModel As SldWorks.ModelDoc2
    Set swModel = NewPartDoc(swApp, partTpl)
    If swModel Is Nothing Then Exit Function

    Dim fTop As SldWorks.Feature
    If Not InitPartCommon(swModel, fTop, outFront, outTop, outRight) Then Exit Function

    Dim swSkMgr As SldWorks.SketchManager
    Set swSkMgr = swModel.SketchManager
    swModel.ClearSelection2 True
    fTop.Select2 False, 0
    swSkMgr.InsertSketch True
    swSkMgr.AddToDB = True
    swSkMgr.CreateCircleByRadius 0#, 0#, 0#, dia / 2#
    swSkMgr.AddToDB = False

    Dim fBody As SldWorks.Feature
    Set fBody = swModel.FeatureManager.FeatureExtrusion2( _
        True, False, False, swEndConditions_e.swEndCondBlind, 0, H, 0#, _
        False, False, False, False, 0#, 0#, False, False, False, False, _
        True, True, True, swStartConditions_e.swStartSketchPlane, 0#, False)
    If fBody Is Nothing Then Exit Function

    CreateSolidCylinderPart = FinalizeAndSavePart(swModel, savePath, True, massKg, r, g, b, transp, funcId, strTrace, descTxt, srcTxt)
    Exit Function
PartErr:
    MsgBox "Error in CreateSolidCylinderPart(" & savePath & "): #" & Err.Number & " " & Err.Description, vbCritical
End Function

' =============================================================================
' ZERO-MASS SURFACE CYLINDER GENERATOR (for Envelopes & Non-S/C Reference Parts)
' =============================================================================
Private Function CreateSurfaceCylinderPart( _
    ByVal swApp As SldWorks.SldWorks, ByVal partTpl As String, ByVal savePath As String, _
    ByVal dia As Double, ByVal H As Double, ByVal capEnds As Boolean, _
    ByVal r As Double, ByVal g As Double, ByVal b As Double, ByVal transp As Double, _
    ByVal funcId As String, ByVal strTrace As String, ByVal descTxt As String, ByVal srcTxt As String, _
    ByRef outFront As String, ByRef outTop As String, ByRef outRight As String) As Boolean

    On Error GoTo SurfErr
    CreateSurfaceCylinderPart = False

    Dim swModel As SldWorks.ModelDoc2
    Set swModel = NewPartDoc(swApp, partTpl)
    If swModel Is Nothing Then Exit Function

    Dim fTop As SldWorks.Feature
    If Not InitPartCommon(swModel, fTop, outFront, outTop, outRight) Then Exit Function

    Dim swSkMgr As SldWorks.SketchManager
    Set swSkMgr = swModel.SketchManager
    swModel.ClearSelection2 True
    fTop.Select2 False, 0
    swSkMgr.InsertSketch True
    swSkMgr.AddToDB = True
    swSkMgr.CreateCircleByRadius 0#, 0#, 0#, dia / 2#
    swSkMgr.AddToDB = False
    swSkMgr.InsertSketch True ' Close sketch before FeatureExtruRefSurface2

    ' Select newest sketch language-independently (EN "Sketch1" / DE "Skizze1")
    Dim fSketch As SldWorks.Feature
    Set fSketch = swModel.FeatureByPositionReverse(0)
    swModel.ClearSelection2 True
    fSketch.Select2 False, 0

    ' FeatureExtruRefSurface2 is a Sub (void) in SolidWorks API -> call without Set/parentheses
    Dim swFeatMgr As SldWorks.FeatureManager
    Set swFeatMgr = swModel.FeatureManager
    swFeatMgr.FeatureExtruRefSurface2 _
        True, False, False, _
        swEndConditions_e.swEndCondBlind, 0, _
        H, 0#, _
        False, False, False, False, 0#, 0#, _
        False, False, False, False, _
        capEnds, capEnds, False, False

    ' Verify a new surface feature was created (distinct from the sketch)
    Dim fSurf As SldWorks.Feature
    Set fSurf = swModel.FeatureByPositionReverse(0)
    If (fSurf Is Nothing) Or (fSurf.Name = fSketch.Name) Then
        ' Fallback to open surface without capped ends
        fSketch.Select2 False, 0
        swFeatMgr.FeatureExtruRefSurface2 _
            True, False, False, _
            swEndConditions_e.swEndCondBlind, 0, _
            H, 0#, _
            False, False, False, False, 0#, 0#, _
            False, False, False, False, _
            False, False, False, False
    End If

    CreateSurfaceCylinderPart = FinalizeAndSavePart(swModel, savePath, False, 0#, r, g, b, transp, funcId, strTrace, descTxt, srcTxt)
    Exit Function
SurfErr:
    MsgBox "Error in CreateSurfaceCylinderPart(" & savePath & "): #" & Err.Number & " " & Err.Description, vbCritical
End Function

Private Function NewPartDoc(ByVal swApp As SldWorks.SldWorks, ByVal partTpl As String) As SldWorks.ModelDoc2
    If partTpl <> "" Then
        Set NewPartDoc = swApp.NewDocument(partTpl, 0, 0, 0)
    Else
        Set NewPartDoc = swApp.NewPart()
    End If
End Function

Private Function InitPartCommon( _
    ByVal swModel As SldWorks.ModelDoc2, _
    ByRef fTopOut As SldWorks.Feature, _
    ByRef outFront As String, ByRef outTop As String, ByRef outRight As String) As Boolean

    swModel.Extension.SetUserPreferenceInteger _
        swUserPreferenceIntegerValue_e.swUnitSystem, 0, swUnitSystem_e.swUnitSystem_MMGS

    Dim f1 As SldWorks.Feature, f2 As SldWorks.Feature, f3 As SldWorks.Feature
    Set f1 = GetDefaultRefPlane(swModel, 1)
    Set f2 = GetDefaultRefPlane(swModel, 2)
    Set f3 = GetDefaultRefPlane(swModel, 3)
    If (f1 Is Nothing) Or (f2 Is Nothing) Or (f3 Is Nothing) Then Exit Function

    outFront = f1.Name
    outTop   = f2.Name
    outRight = f3.Name
    Set fTopOut = f2
    InitPartCommon = True
End Function

Private Function FinalizeAndSavePart( _
    ByVal swModel As SldWorks.ModelDoc2, ByVal savePath As String, _
    ByVal applyMassOverride As Boolean, ByVal massKg As Double, _
    ByVal r As Double, ByVal g As Double, ByVal b As Double, ByVal transp As Double, _
    ByVal funcId As String, ByVal strTrace As String, ByVal descTxt As String, ByVal srcTxt As String) As Boolean

    swModel.MaterialPropertyValues = Array(r, g, b, 1#, 1#, 0.4, 0.3, transp, 0#)

    Dim cpMgr As SldWorks.CustomPropertyManager
    Set cpMgr = swModel.Extension.CustomPropertyManager("")
    cpMgr.Add3 "Function_ID",     swCustomInfoType_e.swCustomInfoText, funcId,                   swCustomPropertyAddOption_e.swCustomPropertyDeleteAndAdd
    cpMgr.Add3 "Related_STR",     swCustomInfoType_e.swCustomInfoText, strTrace,                 swCustomPropertyAddOption_e.swCustomPropertyDeleteAndAdd
    cpMgr.Add3 "Description",     swCustomInfoType_e.swCustomInfoText, descTxt,                  swCustomPropertyAddOption_e.swCustomPropertyDeleteAndAdd
    cpMgr.Add3 "Verified_Source", swCustomInfoType_e.swCustomInfoText, srcTxt,                   swCustomPropertyAddOption_e.swCustomPropertyDeleteAndAdd
    cpMgr.Add3 "Nominal_Mass_kg", swCustomInfoType_e.swCustomInfoText, Format$(massKg, "0.000"), swCustomPropertyAddOption_e.swCustomPropertyDeleteAndAdd

    ' Persist mass override via SetOverrideOptions (CRITICAL fix vs. v1.0!)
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
                Dim bOv As Boolean
                bOv = swMP.SetOverrideOptions(swOv, swInConfigurationOpts_e.swAllConfiguration, Empty)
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
' ASSEMBLY INSERTION & MODERN SOLIDWORKS 2026 PLANE-TO-PLANE MATING
' =============================================================================
Private Function PlaceAndMate( _
    ByVal swAssyModel As SldWorks.ModelDoc2, ByVal swAssy As SldWorks.AssemblyDoc, ByVal assyRoot As String, _
    ByVal partPath As String, _
    ByVal pFront As String, ByVal pTop As String, ByVal pRight As String, _
    ByVal aFront As String, ByVal aTop As String, ByVal aRight As String, _
    ByVal posX As Double, ByVal posY As Double, ByVal posZ As Double, _
    ByRef mateLog As String) As Boolean

    Dim swComp As SldWorks.Component2
    Set swComp = swAssy.AddComponent5(partPath, _
        swAddComponentConfigOptions_e.swAddComponentConfigOptions_CurrentSelectedConfig, _
        "", False, "", posX, posY + 0.05, posZ)
    If swComp Is Nothing Then
        mateLog = mateLog & vbCrLf & "AddComponent5 failed: " & partPath
        PlaceAndMate = False
        Exit Function
    End If

    PlaceAndMate = MateCompToAssyXYZ(swAssyModel, swAssy, assyRoot, swComp.Name2, _
        pFront, pTop, pRight, aFront, aTop, aRight, posX, posY, posZ, mateLog)
End Function

Private Function MateCompToAssyXYZ( _
    ByVal swAssyModel As SldWorks.ModelDoc2, ByVal swAssy As SldWorks.AssemblyDoc, ByVal assyRoot As String, _
    ByVal compName As String, _
    ByVal pFront As String, ByVal pTop As String, ByVal pRight As String, _
    ByVal aFront As String, ByVal aTop As String, ByVal aRight As String, _
    ByVal posX As Double, ByVal posY As Double, ByVal posZ As Double, _
    ByRef mateLog As String) As Boolean

    Dim ok As Boolean
    ok = True
    ok = ok And AddCompToAssyPlaneMate(swAssyModel, swAssy, assyRoot, compName, pRight, aRight, posX, mateLog)
    ok = ok And AddCompToAssyPlaneMate(swAssyModel, swAssy, assyRoot, compName, pTop,   aTop,   posY, mateLog)
    ok = ok And AddCompToAssyPlaneMate(swAssyModel, swAssy, assyRoot, compName, pFront, aFront, posZ, mateLog)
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
        mateLog = mateLog & vbCrLf & "Select failed: " & selComp & " (" & ok1 & ") | " & selAssy & " (" & ok2 & ")"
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
        mateLog = mateLog & vbCrLf & "GetSelectedObject6 Nothing: " & selComp & " <-> " & selAssy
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
        mateLog = mateLog & vbCrLf & "CreateMate failed: " & selComp & " <-> " & selAssy & " (d=" & signedOffsetM & ")"
        AddCompToAssyPlaneMate = False
    Else
        AddCompToAssyPlaneMate = True
    End If
End Function

' =============================================================================
' UTILITIES
' =============================================================================
Private Function GetDefaultRefPlane(ByVal swModel As SldWorks.ModelDoc2, ByVal targetIdx As Long) As SldWorks.Feature
    Dim swFeat As SldWorks.Feature
    Dim count As Long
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
