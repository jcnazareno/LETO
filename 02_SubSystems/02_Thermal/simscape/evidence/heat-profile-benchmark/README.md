# Additive heat-profile benchmark

The separate profile builder and runner generated a one-node thermal mass connected to a 250 K boundary by a 1 W/K conductance. The mass has C = 100 J/K and received a prescribed 10 W from 100 to 200 s. The analytic value at 300 s is 252.325441579348 K. The saved Simscape result is 252.325441682461 K, an absolute difference of 1.03113 × 10⁻⁷ K against the script criterion of 0.01 K. The run reached 300 s and the input snapshot matches the [case JSON](../../cases/benchmark_heat_profile.json) byte-for-byte.

`runLetoHeatProfileBenchmark` passed in MATLAB after setting From Workspace to hold the final value. The `.slx`, input snapshot, report, results and checks are stored here. The generic runner reports **Not evaluated for transient** for a network-wide energy-balance residual; this fixture verifies the prescribed input and final temperature against an independent closed-form result. It does not verify a flight thermal case or SYS-006.
