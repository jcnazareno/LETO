function summary = runLetoImagingComparison
% Run matched imaging screens with the shared LETO Simscape builder.
here = fileparts(mfilename('fullpath'));
reference = readtable(fullfile(here,'imagingComparisonAnalytical.csv'), ...
    TextType='string',VariableNamingRule='preserve');
reference = renamevars(reference,'case','CaseName');
summary = reference(:,{'CaseName','camera','altitude_km','contact_W_per_K', ...
    'bus_path_W_per_K','radiator_m2','screen_lower_C','screen_upper_C'});
summary.imager_C = nan(height(reference),1);
summary.tracker_C = nan(height(reference),1);
summary.mount_difference_K = nan(height(reference),1);
summary.screen_margin_K = nan(height(reference),1);
summary.maxTemperatureError_K = nan(height(reference),1);
summary.balancePassed = false(height(reference),1);
for i = 1:height(reference)
    [r,c] = runLetoMissionCase(reference.CaseName(i));
    imager = ismember(r.names,["triscape200","crater_imager_candidate"]);
    tracker = r.names=="terma_t1_head_a";
    panel = r.names=="panel_moon_face";
    a = r.names=="panel_mount_cam";
    b = r.names=="panel_mount_str";
    summary.imager_C(i) = r.temperature_C(imager);
    summary.tracker_C(i) = r.temperature_C(tracker);
    summary.mount_difference_K(i) = r.temperature_K(b)-r.temperature_K(a);
    summary.screen_margin_K(i) = min(summary.imager_C(i)-summary.screen_lower_C(i), ...
        summary.screen_upper_C(i)-summary.imager_C(i));
    summary.maxTemperatureError_K(i) = max(abs([summary.imager_C(i)-reference.imager_C(i), ...
        summary.tracker_C(i)-reference.tracker_C(i), ...
        r.temperature_C(panel)-reference.panel_C(i)]));
    summary.balancePassed(i) = c.balancePassed;
end
summary.matchesAnalytical = summary.maxTemperatureError_K<=0.01;
tag = string(datetime('now','Format','yyyyMMdd_HHmmss_SSS'));
writetable(summary,"letoImagingComparison_"+tag+".xlsx");
disp(summary)
end
