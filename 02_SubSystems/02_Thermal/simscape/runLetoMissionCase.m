function [results, checks] = runLetoMissionCase(caseName, modelName)
% Build and run one LETO spacecraft case in Simscape.
arguments
    caseName (1,1) string = "imaging_optical_panel_260km"
    modelName (1,1) string = "leto_" + caseName
end
here = fileparts(mfilename('fullpath'));
caseFile = fullfile(here,"cases",caseName+".json");
assert(isfile(caseFile),'Unknown case. Use a case name from the cases directory.');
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
mdl = leto_build_model(char(caseFile),char(modelName));
leto_topology_report(mdl,char(caseFile));
c = jsondecode(fileread(caseFile));
coolers = leto_as_cell(leto_field(c,'coolers',[]));
pump_W = zeros(numel(coolers),1);
targetReached = true;
for i = 1:numel(coolers)
    cooler = coolers{i};
    if isfield(cooler,'Q_pump_W') && ~isempty(cooler.Q_pump_W)
        pump_W(i) = cooler.Q_pump_W;
    else
        [pump_W(i),reached] = leto_size_cooler(mdl,i,cooler.T_setpoint_K, ...
            leto_field(cooler,'Q_pump_max_W',100));
        targetReached = targetReached && reached;
    end
end
save_system(mdl);
out = sim(mdl);
[worst,residuals] = leto_energy_check(char(caseFile),out,pump_W);
nodes = leto_as_cell(c.nodes);
names = string(cellfun(@(n) n.id,nodes,'UniformOutput',false));
names = names(:);
temperature_K = zeros(size(names));
residual_W = zeros(size(names));
endTime_s = inf;
for i = 1:numel(names)
    id = char(names(i));
    ts = leto_signal(out,['T_' matlab.lang.makeValidName(id)]);
    temperature_K(i) = ts.Data(end);
    endTime_s = min(endTime_s,ts.Time(end));
    residual_W(i) = residuals(id);
end
temperature_C = temperature_K-273.15;
results = table(names,temperature_K,temperature_C,residual_W);
writetable(results,modelName+"_results.csv");
reportFile = modelName+"_report.xlsx";
minimum_C = nan(size(names));
maximum_C = nan(size(names));
limitBasis = repmat("No limit assigned",size(names));
camera = names=="triscape200";
tracker = startsWith(names,"terma_t1_head");
minimum_C(camera) = -10;
maximum_C(camera) = 50;
limitBasis(camera) = "Candidate operating range [TBC]";
minimum_C(tracker) = -40;
maximum_C(tracker) = 65;
limitBasis(tracker) = "Vendor qualification range [TBC]";
limitBasis(names=="imx636_assembly") = "TH-003 science band TBD";
marginToCitedRange_K = min(temperature_C-minimum_C,maximum_C-temperature_C);
screen = table(names,temperature_C,minimum_C,maximum_C,marginToCitedRange_K,limitBasis);
writetable(screen,reportFile,'Sheet','Temperature screen');
writetable(results,reportFile,'Sheet','Node results');
if startsWith(caseName,"imaging")
    cameraMount = temperature_K(names=="panel_mount_cam");
    trackerMount = temperature_K(names=="panel_mount_str");
    outerFace = temperature_K(names=="panel_moon_face");
    gradient = ["Camera mount minus tracker mount"; ...
        "Outer face minus camera mount"; "Outer face minus tracker mount"];
    delta_K = [cameraMount-trackerMount;outerFace-cameraMount;outerFace-trackerMount];
    writetable(table(gradient,delta_K),modelName+"_gradients.csv");
    writetable(table(gradient,delta_K),reportFile,'Sheet','Panel gradients');
end
coolerElectrical_W = 0;
for i = 1:numel(coolers)
    coolerElectrical_W = coolerElectrical_W+pump_W(i)/coolers{i}.COP;
end
balanceLimit_W = 1e-6;
expectedEnd_s = str2double(get_param(mdl,'StopTime'));
endTimeReached = isfinite(endTime_s) && abs(endTime_s-expectedEnd_s)<=1e-6;
balancePassed = endTimeReached && isfinite(worst) && worst < balanceLimit_W;
coolerStatus = "Not applicable";
if ~isempty(coolers)
    if ~targetReached
        coolerStatus = "Setpoint capacity check failed";
    elseif all(pump_W==0)
        coolerStatus = "At or below trial setpoint with cooler off";
    else
        coolerStatus = "Trial cooler operating point";
    end
end
checks = table(caseName,endTime_s,expectedEnd_s,endTimeReached,worst, ...
    balanceLimit_W,balancePassed,coolerStatus,coolerElectrical_W);
writetable(checks,modelName+"_checks.csv");
writetable(checks,reportFile,'Sheet','Run checks');
copyfile(caseFile,modelName+"_inputs.json");
caseStatus = 'screening inputs';
if startsWith(caseName,'benchmark'), caseStatus = 'analytical fixture'; end
fprintf('\n%s | %s\n',caseName,caseStatus);
fprintf('  Run duration: %.0f of %.0f s\n',endTime_s,expectedEnd_s);
if balancePassed
    balanceStatus = 'PASS';
else
    balanceStatus = 'FAIL';
end
fprintf('  Heat balance: %s | max %.3g W | limit < %.3g W\n', ...
    balanceStatus,worst,balanceLimit_W);
if ~isempty(coolers)
    fprintf('  Cooler: %s | electrical draw %.3f W\n',coolerStatus,coolerElectrical_W);
end
fprintf('  %-28s %10s %14s\n','Node','Temp [C]','Residual [W]');
for i = 1:height(results)
    fprintf('  %-28s %10.2f %14.3g\n',names(i),temperature_C(i),residual_W(i));
end
fprintf('  Excel report: %s\n',reportFile);
end
