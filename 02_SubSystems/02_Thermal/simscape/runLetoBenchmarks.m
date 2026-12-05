function checks = runLetoBenchmarks
% Exercise the same Simscape builder and runner used for the mission cases.
caseName = ["benchmark_G0p50";"benchmark_G1p00"];
conductance_W_K = [0.50;1.00];
batchTag = char(datetime('now','Format','yyyyMMdd_HHmmss_SSS'));
modelNames = "leto_" + caseName + "_" + string(batchTag);
expectedPlate_K = (90.32689/(0.90*0.10*5.670374419e-8))^(1/4);
expectedCamera_K = expectedPlate_K + 1./conductance_W_K;
plate_K = zeros(2,1);
camera_K = zeros(2,1);
worstResidual_W = zeros(2,1);
endTimeReached = false(2,1);
for i = 1:numel(caseName)
    [r,runCheck] = runLetoMissionCase(caseName(i),modelNames(i));
    endTimeReached(i) = runCheck.endTimeReached;
    plate_K(i) = r.temperature_K(r.names=="plate");
    camera_K(i) = r.temperature_K(r.names=="camera");
    worstResidual_W(i) = max(abs(r.residual_W));
end
plateError_K = plate_K-expectedPlate_K;
cameraError_K = camera_K-expectedCamera_K;
passed = endTimeReached & abs(plateError_K)<=0.01 & abs(cameraError_K)<=0.01 & worstResidual_W<1e-6;
checks = table(caseName,conductance_W_K,plate_K,camera_K,plateError_K, ...
    cameraError_K,worstResidual_W,endTimeReached,passed,modelNames);
reportBase = "letoBenchmarkVerification_" + string(batchTag);
writetable(checks,reportBase+".csv");
writetable(checks,reportBase+".xlsx",'Sheet','Benchmark checks');
fprintf('Benchmark workbook: %s.xlsx\n',reportBase);
fprintf('Benchmark limits: temperature error <= 0.01 K; balance residual < 1e-6 W.\n');
disp(checks)
assert(all(passed),'LETO benchmark failed. See the workbook printed above.');
end
