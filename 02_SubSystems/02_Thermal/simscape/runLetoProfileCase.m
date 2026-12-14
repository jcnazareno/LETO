function [results, checks] = runLetoProfileCase(caseName, modelName)
% Build and run one LETO spacecraft case in Simscape.
arguments
    caseName (1,1) string = "imaging_optical_panel_260km"
    modelName (1,1) string = "leto_profile_" + caseName
end
here = fileparts(mfilename('fullpath'));
caseFile = fullfile(here,"cases",caseName+".json");
assert(isfile(caseFile),'Unknown case. Use a case name from the cases directory.');
c = jsondecode(fileread(caseFile));
if isfield(c,'expected_transient_K') || isfield(c,'expected_heater') || ...
        (isfield(c,'transient') && isfield(c.transient,'check_times_s'))
    error('LETO:UnsupportedTransientVerification', ...
        'The runner reports transient extrema and heater metrics. Expected results and check times need a separate verification routine.');
end
if nargin < 2 && (bdIsLoaded(char(modelName)) || isfile(modelName+".slx"))
    baseName = modelName + "_" + string(datetime('now','Format','yyyyMMdd_HHmmss_SSS'));
    modelName = baseName;
    suffix = 2;
    while bdIsLoaded(char(modelName)) || isfile(modelName+".slx")
        modelName = baseName + "_" + string(suffix);
        suffix = suffix+1;
    end
end
fprintf('Simscape model: %s.slx\n',modelName);
mdl = leto_build_model_profile(char(caseFile),char(modelName));
leto_topology_report(mdl,char(caseFile));
coolers = leto_as_cell(leto_field(c,'coolers',[]));
pump_W = zeros(numel(coolers),1);
setpointMode = false(numel(coolers),1);
targetReached = true;
for i = 1:numel(coolers)
    cooler = coolers{i};
    if isfield(cooler,'Q_pump_W') && ~isempty(cooler.Q_pump_W)
        pump_W(i) = cooler.Q_pump_W;
    else
        setpointMode(i) = true;
        [pump_W(i),reached] = leto_size_cooler(mdl,i,cooler.T_setpoint_K, ...
            leto_field(cooler,'Q_pump_max_W',100));
        targetReached = targetReached && reached;
    end
end
save_system(mdl);
out = sim(mdl);
isTransient = isfield(c,'transient');
worst = NaN;
if ~isTransient
    [worst,residuals] = leto_energy_check(char(caseFile),out,pump_W);
end
nodes = leto_as_cell(c.nodes);
names = string(cellfun(@(n) n.id,nodes,'UniformOutput',false));
names = names(:);
temperature_K = zeros(size(names));
residual_W = nan(size(names));
minTemperature_C = nan(size(names));
maxTemperature_C = nan(size(names));
endTime_s = inf;
for i = 1:numel(names)
    id = char(names(i));
    if isfield(nodes{i},'T_fixed_K')
        values = nodes{i}.T_fixed_K;
    else
        ts = leto_signal(out,['T_' matlab.lang.makeValidName(id)]);
        values = ts.Data;
        endTime_s = min(endTime_s,ts.Time(end));
        if ~isTransient, residual_W(i) = residuals(id); end
    end
    temperature_K(i) = values(end);
    minTemperature_C(i) = min(values)-273.15;
    maxTemperature_C(i) = max(values)-273.15;
end
temperature_C = temperature_K-273.15;
results = table(names,temperature_K,temperature_C,residual_W,minTemperature_C,maxTemperature_C);
writetable(results,modelName+"_results.csv");
reportFile = modelName+"_report.xlsx";
minimum_C = nan(size(names));
maximum_C = nan(size(names));
limitBasis = repmat("No limit assigned",size(names));
limits = leto_as_cell(leto_field(c,'temperature_limits',[]));
for i = 1:numel(limits)
    limit = limits{i};
    node = names==string(limit.node);
    assert(nnz(node)==1,'Unknown temperature-limit node: %s',limit.node);
    minimum_C(node) = leto_field(limit,'minimum_C',NaN);
    maximum_C(node) = leto_field(limit,'maximum_C',NaN);
    limitBasis(node) = string(limit.basis);
end
lowerMargin_K = minTemperature_C-minimum_C;
upperMargin_K = maximum_C-maxTemperature_C;
marginToCitedRange_K = min(lowerMargin_K,upperMargin_K,'omitnan');
screen = table(names,temperature_C,minTemperature_C,maxTemperature_C,minimum_C,maximum_C,marginToCitedRange_K,limitBasis);
writetable(screen,reportFile,'Sheet','Temperature screen');
writetable(results,reportFile,'Sheet','Node results');
if all(ismember(["panel_mount_cam","panel_mount_str","panel_moon_face"],names))
    cameraMount = temperature_K(names=="panel_mount_cam");
    trackerMount = temperature_K(names=="panel_mount_str");
    outerFace = temperature_K(names=="panel_moon_face");
    gradient = ["Camera mount minus tracker mount"; ...
        "Outer face minus camera mount"; "Outer face minus tracker mount"];
    delta_K = [cameraMount-trackerMount;outerFace-cameraMount;outerFace-trackerMount];
    writetable(table(gradient,delta_K),modelName+"_gradients.csv");
    writetable(table(gradient,delta_K),reportFile,'Sheet','Panel differences');
end
coolerElectrical_W = 0;
for i = 1:numel(coolers)
    coolerElectrical_W = coolerElectrical_W+pump_W(i)/coolers{i}.COP;
end
balanceLimit_W = leto_field(c,'tolerance_residual_W',1e-6);
assert(isfinite(balanceLimit_W) && balanceLimit_W>0,'Invalid residual tolerance.');
expectedEnd_s = str2double(get_param(mdl,'StopTime'));
endTimeReached = isfinite(endTime_s) && abs(endTime_s-expectedEnd_s)<=1e-6;
balancePassed = NaN;
balanceStatus = "Not evaluated for transient";
peakHeater_W = NaN;
heaterEnergy_Wh = NaN;
if ~isTransient
    balancePassed = endTimeReached && isfinite(worst) && worst < balanceLimit_W;
    balanceStatus = "FAIL";
    if balancePassed, balanceStatus = "PASS"; end
elseif endTimeReached
    heaters = leto_as_cell(leto_field(c,'heaters',[]));
    [peakHeater_W,heaterEnergy_Wh] = leto_heater_metrics(out,heaters,endTime_s);
end
coolerStatus = "Not applicable";
if ~isempty(coolers)
    if ~targetReached
        coolerStatus = "Setpoint capacity check failed";
    elseif all(~setpointMode)
        coolerStatus = "Prescribed pumping";
        if all(pump_W==0), coolerStatus = "Cooler off by case command"; end
    elseif all(setpointMode) && all(pump_W==0)
        coolerStatus = "At or below trial setpoint with cooler off";
    elseif all(setpointMode)
        coolerStatus = "Trial cooler operating point";
    else
        coolerStatus = "Mixed prescribed and setpoint pumping";
    end
end
checks = table(caseName,endTime_s,expectedEnd_s,endTimeReached,worst, ...
    balanceLimit_W,balancePassed,balanceStatus,coolerStatus,coolerElectrical_W,peakHeater_W,heaterEnergy_Wh);
writetable(checks,modelName+"_checks.csv");
writetable(checks,reportFile,'Sheet','Run checks');
copyfile(caseFile,modelName+"_inputs.json");
caseStatus = 'screening inputs';
if startsWith(caseName,'benchmark'), caseStatus = 'analytical fixture'; end
fprintf('\n%s | %s\n',caseName,caseStatus);
fprintf('  Run duration: %.0f of %.0f s\n',endTime_s,expectedEnd_s);
if isTransient
    fprintf('  %s | peak heater %.3g W | heater energy %.3g Wh\n', ...
        balanceStatus,peakHeater_W,heaterEnergy_Wh);
else
    fprintf('  Heat balance: %s | max %.3g W | limit < %.3g W\n', ...
        balanceStatus,worst,balanceLimit_W);
end
if ~isempty(coolers)
    fprintf('  Cooler: %s | electrical draw %.3f W\n',coolerStatus,coolerElectrical_W);
end
fprintf('  %-28s %10s %14s\n','Node','Temp [C]','Residual [W]');
for i = 1:height(results)
    fprintf('  %-28s %10.2f %14.3g\n',names(i),temperature_C(i),residual_W(i));
end
fprintf('  Excel report: %s\n',reportFile);
end
