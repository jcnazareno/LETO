function verification = runLetoHeatProfileBenchmark()
% Verify additive piecewise-constant heat input against a closed-form transient.
[results, checks] = runLetoProfileCase("benchmark_heat_profile");
T_actual = results.temperature_K(results.names == "unit");
T_expected = 250 + 10*(1-exp(-1))*exp(-1);
error_K = abs(T_actual - T_expected);
verification = table(T_actual,T_expected,error_K,checks.endTimeReached);
fprintf('Heat profile benchmark: %.6f K versus %.6f K; error %.6g K\n', ...
    T_actual,T_expected,error_K);
assert(checks.endTimeReached && error_K < 0.01, ...
    'Heat profile did not reach the 300 s analytical target within 0.01 K.');
end
