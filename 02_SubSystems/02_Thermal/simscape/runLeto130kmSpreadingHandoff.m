function [results, checks, mountDelta_K] = runLeto130kmSpreadingHandoff()
% Run the 130 km low-spreading / 1 W-per-tracker Simscape screening case.
% Requires the existing runLetoMissionCase.m and the matching JSON case.

caseName = "imaging_gsense6060_st16rt2_130km_spreading_low_tracker_1W_screen";
[results, checks] = runLetoMissionCase(caseName);

cameraRow = find(results.names == "panel_mount_cam");
trackerRow = find(results.names == "panel_mount_str");
assert(numel(cameraRow) == 1 && numel(trackerRow) == 1, ...
    'Required mount nodes are missing or duplicated in the result.');

mountDelta_K = results.temperature_C(trackerRow) - ...
    results.temperature_C(cameraRow);

fprintf('\n130 km conditional mount screen (1 W per tracker, trial low spreading)\n');
fprintf('Camera mount:   %.4f degC\n', results.temperature_C(cameraRow));
fprintf('Tracker mount:  %.4f degC\n', results.temperature_C(trackerRow));
fprintf('Tracker minus camera mount: %+.4f K\n', mountDelta_K);
fprintf('This is a placeholder-geometry sensitivity, not an STR-006 limit.\n');
disp(checks);
end
