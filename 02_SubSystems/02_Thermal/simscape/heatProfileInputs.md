# Additive transient heat profile prototype

These files have unique MATLAB function names and leave the existing model builder and runner unchanged. Call `runLetoProfileCase` for transient cases with the optional node field `Q_profile_W`, containing `time_s` and `heat_W`. The profile adds a piecewise constant heat rate at that thermal node. Existing fixed-input case files can continue to use `runLetoMissionCase`.

Run `runLetoHeatProfileBenchmark` from MATLAB in the `simscape` folder. Its analytic 300 s target is `250 + 10*(1-exp(-1))*exp(-1) = 252.325441579 K` and it checks an error below 0.01 K. Test the prototype before use; MATLAB execution was unavailable when these files were prepared. A saved profile model relies on the time-series variable created in the MATLAB base workspace by the profile builder, so re-run the builder before simulating a saved model in a new MATLAB session.

This only prescribes thermal heat. Orbital safe mode additionally requires time-tagged attitude/illumination/eclipse exposure and EPS generation, battery and charging inputs. A transient heat-balance verification and integrated power model remain open.
