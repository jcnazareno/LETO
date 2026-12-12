Attribute VB_Name = "LegoAssemblyTest"
'==============================================================================
' Version : v1.4 (2026-11-29)
' History : v1.0 - Initial 3-brick LEGO part + assembly macro
'           v1.1 - Desktop output path, full error handlers & diagnostics
'           v1.2 - SW 2026 template auto-discovery & COM boolean (= False) fix
'           v1.3 - Fixed swAddMateError_NoError (= 1) success check
'           v1.4 - Upgraded mating to modern SW 2018-2026 CreateMateData/CreateMate API
'==============================================================================
' SolidWorks VBA Smoke Test: 3 Parametric LEGO-Style Bricks + Mated Assembly
' Purpose : Verify TUM SolidWorks VBA automation, multi-part generation,
'           language-independent reference-plane selection (EN/DE),
'           and plane-to-plane assembly mating before LETO Step 5 CAD.
' Units   : SolidWorks API uses meters internally; display units set to MMGS.
' Output  : Saves automatically to Desktop\SW_LegoTest\ (writable without admin)
'==============================================================================
Option Explicit

' Standard LEGO geometry constants [meters]
Private Const STUD_PITCH As Double = 0.008      ' 8.0 mm stud-to-stud spacing
Private Const STUD_DIAM  As Double = 0.0048     ' 4.8 mm stud diameter
Private Const STUD_H     As Double = 0.0018     ' 1.8 mm stud height
Private Const WALL_T     As Double = 0.0015     ' 1.5 mm outer wall (0.1 mm stud clearance)
Private Const ROOF_T     As Double = 0.0016     ' 1.6 mm top wall thickness

Sub Main()
    On Error GoTo ErrHandler

    Dim swApp As SldWorks.SldWorks
    Set swApp = Application.SldWorks

    If swApp Is Nothing Then
        MsgBox "SolidWorks application instance not found.", vbCritical, "LEGO Test"
        Exit Sub
    End If

    ' Use Desktop\SW_LegoTest\ so no C:\Temp admin permission issues can occur
    Dim outputFolder As String
    outputFolder = Environ$("USERPROFILE") & "\Desktop\SW_LegoTest\"
    EnsureFolderExists outputFolder

    ' Close any previous run's test files if still open so re-running works cleanly
    swApp.CloseDoc "Lego_Test_Assembly.SLDASM"
    swApp.CloseDoc "Lego_01_Base_4x2.SLDPRT"
    swApp.CloseDoc "Lego_02_Mid_2x2.SLDPRT"
    swApp.CloseDoc "Lego_03_Top_2x1_Tall.SLDPRT"

    ' Retrieve SolidWorks default Part and Assembly templates (with auto-discovery fallback)
    Dim partTpl As String
    Dim assyTpl As String
    partTpl = FindSwTemplate(swApp, swApp.GetUserPreferenceStringValue(swUserPreferenceStringValue_e.swDefaultTemplatePart), "prtdot")
    assyTpl = FindSwTemplate(swApp, swApp.GetUserPreferenceStringValue(swUserPreferenceStringValue_e.swDefaultTemplateAssembly), "asmdot")

    ' Save user preference for dimension-input dialog and temporarily silence it
    Dim prevDimPopup As Boolean
    prevDimPopup = swApp.GetUserPreferenceToggle(swUserPreferenceToggle_e.swInputDimValOnCreate)
    swApp.SetUserPreferenceToggle swUserPreferenceToggle_e.swInputDimValOnCreate, False

    ' -------------------------------------------------------------------------
    ' 1. CREATE 3 SEPARATE LEGO-STYLE PART FILES (.SLDPRT)
    '      Part 1: 4x2 Base Brick       -> 32.0 x 16.0 x  9.6 mm (Red)
    '      Part 2: 2x2 Mid Brick        -> 16.0 x 16.0 x  9.6 mm (Blue)
    '      Part 3: 2x1 Tall Top Brick   -> 16.0 x  8.0 x 19.2 mm (Yellow)
    ' -------------------------------------------------------------------------
    Dim p1Path As String, p2Path As String, p3Path As String
    p1Path = outputFolder & "Lego_01_Base_4x2.SLDPRT"
    p2Path = outputFolder & "Lego_02_Mid_2x2.SLDPRT"
    p3Path = outputFolder & "Lego_03_Top_2x1_Tall.SLDPRT"

    Dim p1Front As String, p1Top As String, p1Right As String
    Dim p2Front As String, p2Top As String, p2Right As String
    Dim p3Front As String, p3Top As String, p3Right As String

    If Not CreateLegoBrick(swApp, partTpl, p1Path, 4, 2, 0.0096, 0.85, 0.12, 0.12, p1Front, p1Top, p1Right) Then GoTo Cleanup
    If Not CreateLegoBrick(swApp, partTpl, p2Path, 2, 2, 0.0096, 0.10, 0.35, 0.80, p2Front, p2Top, p2Right) Then GoTo Cleanup
    If Not CreateLegoBrick(swApp, partTpl, p3Path, 2, 1, 0.0192, 0.95, 0.78, 0.08, p3Front, p3Top, p3Right) Then GoTo Cleanup

    ' -------------------------------------------------------------------------
    ' 2. CREATE ASSEMBLY (.SLDASM) AND INSERT ALL 3 PARTS
    ' -------------------------------------------------------------------------
    Dim swAssyModel As SldWorks.ModelDoc2
    Dim swAssy As SldWorks.AssemblyDoc
    If assyTpl <> "" Then
        Set swAssyModel = swApp.NewDocument(assyTpl, 0, 0, 0)
    Else
        Set swAssyModel = swApp.NewAssembly()
    End If
    If swAssyModel Is Nothing Then
        MsgBox "Failed to create new Assembly document (template: '" & assyTpl & "')." & vbCrLf & _
               "Tip: Click File -> New -> Assembly once in SolidWorks to initialize templates.", vbCritical, "LEGO Test"
        GoTo Cleanup
    End If
    Set swAssy = swAssyModel

    ' Set display units to MMGS
    swAssyModel.Extension.SetUserPreferenceInteger _
        swUserPreferenceIntegerValue_e.swUnitSystem, 0, swUnitSystem_e.swUnitSystem_MMGS

    ' Strip extension from title for SelectByID2 "@" syntax
    Dim assyTitle As String
    Dim assyRoot As String
    assyTitle = swAssyModel.GetTitle()
    If InStrRev(assyTitle, ".") > 0 Then
        assyRoot = Left$(assyTitle, InStrRev(assyTitle, ".") - 1)
    Else
        assyRoot = assyTitle
    End If

    ' Ensure assembly is active
    Dim actErr As Long
    swApp.ActivateDoc3 assyTitle, True, swRebuildOnActivation_e.swUserDecision, actErr

    ' Insert components (parts are already loaded in memory from step 1)
    Dim c1 As SldWorks.Component2
    Dim c2 As SldWorks.Component2
    Dim c3 As SldWorks.Component2

    Set c1 = swAssy.AddComponent5(p1Path, swAddComponentConfigOptions_e.swAddComponentConfigOptions_CurrentSelectedConfig, "", False, "", 0#, 0#, 0#)
    Set c2 = swAssy.AddComponent5(p2Path, swAddComponentConfigOptions_e.swAddComponentConfigOptions_CurrentSelectedConfig, "", False, "", 0.008, 0.015, 0#)
    Set c3 = swAssy.AddComponent5(p3Path, swAddComponentConfigOptions_e.swAddComponentConfigOptions_CurrentSelectedConfig, "", False, "", 0.008, 0.032, 0.004)

    If (c1 Is Nothing) Or (c2 Is Nothing) Or (c3 Is Nothing) Then
        MsgBox "One or more components failed to insert into the assembly." & vbCrLf & _
               "c1 ok=" & (Not c1 Is Nothing) & ", c2 ok=" & (Not c2 Is Nothing) & ", c3 ok=" & (Not c3 Is Nothing), _
               vbCritical, "LEGO Test"
        GoTo Cleanup
    End If

    ' -------------------------------------------------------------------------
    ' 3. MATE PARTS USING REFERENCE PLANES (LANGUAGE-INDEPENDENT & ROBUST)
    ' -------------------------------------------------------------------------
    Dim ok As Boolean
    Dim mateLog As String
    ok = True
    mateLog = ""

    ' Mate Brick 2 -> Brick 1
    ok = ok And AddPlaneMate(swAssyModel, swAssy, assyRoot, c2.Name2, p2Top,   c1.Name2, "TopFacePlane", swMateType_e.swMateCOINCIDENT, 0#, mateLog)
    ok = ok And AddPlaneMate(swAssyModel, swAssy, assyRoot, c2.Name2, p2Front, c1.Name2, p1Front,        swMateType_e.swMateCOINCIDENT, 0#, mateLog)
    ok = ok And AddPlaneMate(swAssyModel, swAssy, assyRoot, c2.Name2, p2Right, c1.Name2, p1Right,        swMateType_e.swMateDISTANCE,   STUD_PITCH, mateLog)

    ' Mate Brick 3 -> Brick 2
    ok = ok And AddPlaneMate(swAssyModel, swAssy, assyRoot, c3.Name2, p3Top,   c2.Name2, "TopFacePlane", swMateType_e.swMateCOINCIDENT, 0#, mateLog)
    ok = ok And AddPlaneMate(swAssyModel, swAssy, assyRoot, c3.Name2, p3Right, c2.Name2, p2Right,        swMateType_e.swMateCOINCIDENT, 0#, mateLog)
    ok = ok And AddPlaneMate(swAssyModel, swAssy, assyRoot, c3.Name2, p3Front, c2.Name2, p2Front,        swMateType_e.swMateDISTANCE,   STUD_PITCH / 2#, mateLog)

    swAssyModel.ClearSelection2 True
    swAssyModel.ForceRebuild3 False

    ' Show isometric view and zoom to fit
    swAssyModel.ShowNamedView2 "*Isometric", 7
    swAssyModel.ViewZoomtofit2

    ' Save Assembly
    Dim assyPath As String
    Dim errCode As Long, warnCode As Long
    Dim saved As Boolean
    assyPath = outputFolder & "Lego_Test_Assembly.SLDASM"
    saved = swAssyModel.Extension.SaveAs3(assyPath, _
        swSaveAsVersion_e.swSaveAsCurrentVersion, _
        swSaveAsOptions_e.swSaveAsOptions_Silent, _
        Nothing, Nothing, errCode, warnCode)

    ' Close background part windows so only the finished Assembly remains visible
    swApp.CloseDoc "Lego_01_Base_4x2.SLDPRT"
    swApp.CloseDoc "Lego_02_Mid_2x2.SLDPRT"
    swApp.CloseDoc "Lego_03_Top_2x1_Tall.SLDPRT"

    If ok And (saved <> False) And (errCode = 0) Then
        MsgBox "SUCCESS! Created 3 LEGO parts and assembled them cleanly." & vbCrLf & vbCrLf & _
               "Saved in: " & outputFolder & vbCrLf & _
               "- Lego_01_Base_4x2.SLDPRT (32 x 16 x 9.6 mm)" & vbCrLf & _
               "- Lego_02_Mid_2x2.SLDPRT (16 x 16 x 9.6 mm)" & vbCrLf & _
               "- Lego_03_Top_2x1_Tall.SLDPRT (16 x 8 x 19.2 mm)" & vbCrLf & _
               "- Lego_Test_Assembly.SLDASM", vbInformation, "LEGO Assembly Test"
    Else
        MsgBox "Assembly finished with warnings (saved=" & saved & ", errCode=" & errCode & ", warnCode=" & warnCode & ")." & vbCrLf & _
               mateLog, vbExclamation, "LEGO Assembly Test"
    End If

Cleanup:
    swApp.SetUserPreferenceToggle swUserPreferenceToggle_e.swInputDimValOnCreate, prevDimPopup
    Exit Sub

ErrHandler:
    MsgBox "Runtime error in Main():" & vbCrLf & _
           "Error #" & Err.Number & ": " & Err.Description, vbCritical, "LEGO Test Error"
    Resume Cleanup
End Sub

'==============================================================================
' Creates one LEGO-style brick (.SLDPRT)
'==============================================================================
Private Function CreateLegoBrick( _
    ByVal swApp As SldWorks.SldWorks, _
    ByVal partTpl As String, _
    ByVal savePath As String, _
    ByVal nX As Long, _
    ByVal nZ As Long, _
    ByVal heightM As Double, _
    ByVal colR As Double, _
    ByVal colG As Double, _
    ByVal colB As Double, _
    ByRef outFrontName As String, _
    ByRef outTopName As String, _
    ByRef outRightName As String) As Boolean

    On Error GoTo PartErr
    CreateLegoBrick = False

    Dim swModel As SldWorks.ModelDoc2
    If partTpl <> "" Then
        Set swModel = swApp.NewDocument(partTpl, 0, 0, 0)
    Else
        Set swModel = swApp.NewPart()
    End If
    If swModel Is Nothing Then
        MsgBox "Failed to create new Part document (template: '" & partTpl & "')." & vbCrLf & _
               "Tip: Click File -> New -> Part once in SolidWorks to initialize templates.", vbCritical, "LEGO Test"
        Exit Function
    End If

    ' Display units in MMGS
    swModel.Extension.SetUserPreferenceInteger _
        swUserPreferenceIntegerValue_e.swUnitSystem, 0, swUnitSystem_e.swUnitSystem_MMGS

    ' Discover default plane names dynamically (works in English, German, etc.)
    Dim fFront As SldWorks.Feature
    Dim fTop   As SldWorks.Feature
    Dim fRight As SldWorks.Feature
    Set fFront = GetDefaultRefPlane(swModel, 1)
    Set fTop   = GetDefaultRefPlane(swModel, 2)
    Set fRight = GetDefaultRefPlane(swModel, 3)

    If (fFront Is Nothing) Or (fTop Is Nothing) Or (fRight Is Nothing) Then
        MsgBox "Could not locate default reference planes in part template.", vbCritical, "LEGO Test"
        Exit Function
    End If

    outFrontName = fFront.Name
    outTopName   = fTop.Name
    outRightName = fRight.Name

    Dim L As Double, W As Double
    L = nX * STUD_PITCH
    W = nZ * STUD_PITCH

    Dim swSkMgr As SldWorks.SketchManager
    Dim swFeatMgr As SldWorks.FeatureManager
    Set swSkMgr = swModel.SketchManager
    Set swFeatMgr = swModel.FeatureManager

    ' --- Step A: Main brick body extruded UP (+Y) from Top Plane ---
    swModel.ClearSelection2 True
    fTop.Select2 False, 0
    swSkMgr.InsertSketch True
    swSkMgr.AddToDB = True
    swSkMgr.CreateCenterRectangle 0#, 0#, 0#, L / 2#, W / 2#, 0#
    swSkMgr.AddToDB = False

    Dim fBody As SldWorks.Feature
    Set fBody = swFeatMgr.FeatureExtrusion2( _
        True, False, False, _
        swEndConditions_e.swEndCondBlind, 0, _
        heightM, 0#, _
        False, False, False, False, 0#, 0#, _
        False, False, False, False, _
        True, True, True, _
        swStartConditions_e.swStartSketchPlane, 0#, False)
    If fBody Is Nothing Then
        MsgBox "Main brick extrusion failed for " & savePath, vbCritical, "LEGO Test"
        Exit Function
    End If

    ' --- Step B: Hollow underside recess (zero interference with studs below) ---
    Dim innerL As Double, innerW As Double, pocketDepth As Double
    innerL = L - 2# * WALL_T
    innerW = W - 2# * WALL_T
    pocketDepth = heightM - ROOF_T

    If innerL > 0.001 And innerW > 0.001 And pocketDepth > 0.001 Then
        swModel.ClearSelection2 True
        fTop.Select2 False, 0
        swSkMgr.InsertSketch True
        swSkMgr.AddToDB = True
        swSkMgr.CreateCenterRectangle 0#, 0#, 0#, innerL / 2#, innerW / 2#, 0#
        swSkMgr.AddToDB = False

        Dim fCut As SldWorks.Feature
        Set fCut = swFeatMgr.FeatureCut3( _
            True, False, True, _
            swEndConditions_e.swEndCondBlind, swEndConditions_e.swEndCondBlind, _
            pocketDepth, 0#, _
            False, False, False, False, 0#, 0#, _
            False, False, False, False, _
            False, True, True, False, False, False, _
            swStartConditions_e.swStartSketchPlane, 0#, False)
        If fCut Is Nothing Then
            Set fCut = swFeatMgr.FeatureCut3( _
                True, False, False, _
                swEndConditions_e.swEndCondBlind, swEndConditions_e.swEndCondBlind, _
                pocketDepth, 0#, _
                False, False, False, False, 0#, 0#, _
                False, False, False, False, _
                False, True, True, False, False, False, _
                swStartConditions_e.swStartSketchPlane, 0#, False)
        End If
        If fCut Is Nothing Then swSkMgr.InsertSketch True
    End If

    ' --- Step C: Create named offset plane "TopFacePlane" at +heightM ---
    swModel.ClearSelection2 True
    fTop.Select2 False, 0
    Dim swRefPlnObj As Object
    Set swRefPlnObj = swFeatMgr.InsertRefPlane(8, heightM, 0, 0, 0, 0) ' 8 = Distance
    If swRefPlnObj Is Nothing Then
        MsgBox "Failed to create TopFacePlane for " & savePath, vbCritical, "LEGO Test"
        Exit Function
    End If

    Dim fTopFacePlane As SldWorks.Feature
    Set fTopFacePlane = swModel.FeatureByPositionReverse(0)
    fTopFacePlane.Name = "TopFacePlane"

    ' --- Step D: Sketch cylindrical LEGO studs on TopFacePlane & extrude UP ---
    swModel.ClearSelection2 True
    fTopFacePlane.Select2 False, 0
    swSkMgr.InsertSketch True
    swSkMgr.AddToDB = True

    Dim ix As Long, iz As Long
    Dim cx As Double, cy As Double
    For ix = 0 To nX - 1
        cx = -((nX - 1) * STUD_PITCH) / 2# + ix * STUD_PITCH
        For iz = 0 To nZ - 1
            cy = -((nZ - 1) * STUD_PITCH) / 2# + iz * STUD_PITCH
            swSkMgr.CreateCircleByRadius cx, cy, 0#, STUD_DIAM / 2#
        Next iz
    Next ix
    swSkMgr.AddToDB = False

    Dim fStuds As SldWorks.Feature
    Set fStuds = swFeatMgr.FeatureExtrusion2( _
        True, False, False, _
        swEndConditions_e.swEndCondBlind, 0, _
        STUD_H, 0#, _
        False, False, False, False, 0#, 0#, _
        False, False, False, False, _
        True, True, True, _
        swStartConditions_e.swStartSketchPlane, 0#, False)
    If fStuds Is Nothing Then
        MsgBox "Stud extrusion failed for " & savePath, vbCritical, "LEGO Test"
        Exit Function
    End If

    ' Apply brick color
    swModel.MaterialPropertyValues = Array(colR, colG, colB, 1#, 1#, 0.5, 0.3, 0#, 0#)

    swModel.ClearSelection2 True
    swModel.ForceRebuild3 False
    swModel.ShowNamedView2 "*Isometric", 7
    swModel.ViewZoomtofit2

    ' Save part to disk
    Dim errCode As Long, warnCode As Long
    Dim saved As Boolean
    saved = swModel.Extension.SaveAs3(savePath, _
        swSaveAsVersion_e.swSaveAsCurrentVersion, _
        swSaveAsOptions_e.swSaveAsOptions_Silent, _
        Nothing, Nothing, errCode, warnCode)

    If (saved = False) Or (errCode <> 0) Then
        MsgBox "Failed to save part: " & savePath & vbCrLf & _
               "saved=" & saved & ", errCode=" & errCode & ", warnCode=" & warnCode, vbCritical, "LEGO Test"
        Exit Function
    End If

    CreateLegoBrick = True
    Exit Function

PartErr:
    MsgBox "Runtime error in CreateLegoBrick(" & savePath & "):" & vbCrLf & _
           "Error #" & Err.Number & ": " & Err.Description, vbCritical, "LEGO Test Error"
End Function

'==============================================================================
' Finds the 1st (Front), 2nd (Top), or 3rd (Right) default RefPlane feature
' regardless of SolidWorks UI language (English, German, etc.).
'==============================================================================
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

'==============================================================================
' Adds a Coincident or Distance mate between two component reference planes
' using the modern SolidWorks 2018-2026 CreateMateData / CreateMate API.
'==============================================================================
Private Function AddPlaneMate( _
    ByVal swAssyModel As SldWorks.ModelDoc2, _
    ByVal swAssy As SldWorks.AssemblyDoc, _
    ByVal assyRoot As String, _
    ByVal comp1Name As String, ByVal plane1Name As String, _
    ByVal comp2Name As String, ByVal plane2Name As String, _
    ByVal mateType As Long, _
    ByVal distM As Double, _
    ByRef mateLog As String) As Boolean

    Dim sel1 As String, sel2 As String
    sel1 = plane1Name & "@" & comp1Name & "@" & assyRoot
    sel2 = plane2Name & "@" & comp2Name & "@" & assyRoot

    swAssyModel.ClearSelection2 True
    Dim ok1 As Boolean, ok2 As Boolean
    ok1 = swAssyModel.Extension.SelectByID2(sel1, "PLANE", 0#, 0#, 0#, False, 1, Nothing, 0)
    ok2 = swAssyModel.Extension.SelectByID2(sel2, "PLANE", 0#, 0#, 0#, True,  1, Nothing, 0)

    If (ok1 = False) Or (ok2 = False) Then
        mateLog = mateLog & vbCrLf & "Select failed: " & sel1 & " (" & ok1 & ") | " & sel2 & " (" & ok2 & ")"
        AddPlaneMate = False
        Exit Function
    End If

    Dim swSelMgr As SldWorks.SelectionMgr
    Set swSelMgr = swAssyModel.SelectionManager

    Dim entities(1) As Object
    Set entities(0) = swSelMgr.GetSelectedObject6(1, -1)
    Set entities(1) = swSelMgr.GetSelectedObject6(2, -1)
    swAssyModel.ClearSelection2 True

    If (entities(0) Is Nothing) Or (entities(1) Is Nothing) Then
        mateLog = mateLog & vbCrLf & "GetSelectedObject6 returned Nothing for: " & sel1 & " <-> " & sel2
        AddPlaneMate = False
        Exit Function
    End If

    Dim entitiesVar As Variant
    entitiesVar = entities

    Dim swMateData As SldWorks.MateFeatureData
    Set swMateData = swAssy.CreateMateData(mateType)
    If swMateData Is Nothing Then
        mateLog = mateLog & vbCrLf & "CreateMateData failed for type " & mateType
        AddPlaneMate = False
        Exit Function
    End If

    If mateType = swMateType_e.swMateCOINCIDENT Then
        Dim swCoinc As SldWorks.CoincidentMateFeatureData
        Set swCoinc = swMateData
        swCoinc.EntitiesToMate = entitiesVar
        swCoinc.MateAlignment = swMateAlign_e.swMateAlignALIGNED
    ElseIf mateType = swMateType_e.swMateDISTANCE Then
        Dim swDist As SldWorks.DistanceMateFeatureData
        Set swDist = swMateData
        swDist.EntitiesToMate = entitiesVar
        swDist.MateAlignment = swMateAlign_e.swMateAlignALIGNED
        swDist.Distance = distM
        swDist.FlipDimension = False
    End If

    Dim swMateFeat As SldWorks.Feature
    Set swMateFeat = swAssy.CreateMate(swMateData)

    If swMateFeat Is Nothing Then
        mateLog = mateLog & vbCrLf & "CreateMate failed: " & sel1 & " <-> " & sel2
        AddPlaneMate = False
    Else
        AddPlaneMate = True
    End If
End Function

'==============================================================================
' Locates a valid .prtdot or .asmdot template even on fresh/localized SW installs
'==============================================================================
Private Function FindSwTemplate(ByVal swApp As SldWorks.SldWorks, ByVal prefPath As String, ByVal targetExt As String) As String
    Dim fso As Object
    Set fso = CreateObject("Scripting.FileSystemObject")

    ' 1. Check SolidWorks configured default path first
    If prefPath <> "" Then
        If fso.FileExists(prefPath) Then
            FindSwTemplate = prefPath
            Exit Function
        End If
    End If

    ' 2. Scan all configured template directories (+ their immediate subfolders)
    Dim dirsStr As String
    dirsStr = swApp.GetUserPreferenceStringValue(swUserPreferenceStringValue_e.swFileLocationsDocumentTemplates)
    Dim exeDir As String
    exeDir = swApp.GetExecutablePath()
    If exeDir <> "" Then
        dirsStr = dirsStr & ";" & exeDir & "\lang\english\Tutorial;" & exeDir & "\lang\german\Tutorial"
    End If

    Dim dirList() As String
    dirList = Split(dirsStr, ";")
    Dim i As Long
    Dim found As String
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

'==============================================================================
' Recursively creates output directory if it does not exist
'==============================================================================
Private Sub EnsureFolderExists(ByVal folderPath As String)
    Dim cleanPath As String
    cleanPath = folderPath
    If Right$(cleanPath, 1) = "\" Then cleanPath = Left$(cleanPath, Len(cleanPath) - 1)
    Dim parts() As String
    parts = Split(cleanPath, "\")
    Dim cur As String
    Dim i As Long
    cur = parts(0)
    For i = 1 To UBound(parts)
        cur = cur & "\" & parts(i)
        If Dir(cur, vbDirectory) = "" Then
            MkDir cur
        End If
    Next i
End Sub
