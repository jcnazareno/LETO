# Simscape thermal network

The [5 December 2026 run evidence](evidence/2026-12-05/README.md) contains the completed MATLAB rerun. The commands below regenerate models and results in the current folder.

## Requirements and execution

MATLAB R2025a or later with Simulink and Simscape. Commands run from this directory. The numerical benchmarks precede the spacecraft cases.

```matlab
checks = runLetoBenchmarks;
imaging = runLetoMissionCase;
```

Each benchmark batch uses fresh model names and writes a timestamped `letoBenchmarkVerification_*.xlsx`. If they pass, the 260 km imaging run generates `leto_imaging_optical_panel_260km.slx` and an Excel report. Run the trade cases when ready:

```matlab
a = runLetoMissionCase("observation_optionA_shared_radiator");
b = runLetoMissionCase("observation_optionB_dedicated_radiator");
c = runLetoMissionCase("observation_optionC_active_cooling");
```

| Sheet | Contents |
|---|---|
| Run checks | Completed solver time, maximum absolute heat-balance residual, its limit and pass status. Option C gives cooler status and electrical draw. |
| Temperature screen | Predicted °C, the basis for any cited limits, and nearest-bound distance in K. Negative distance means outside the cited range. Blank bounds mean no limit assigned. |
| Node results | Full-precision temperature in K and °C and signed heat-balance residual per node. |
| Panel gradients | Imaging temperature differences with the subtraction order written out. |

The terminal shows the run status and node temperatures in °C. Full precision is retained in files. Each run also writes CSVs and an input snapshot. Reruns with the default name automatically get a timestamp if the model already exists. The terminal prints the model filename. An explicit output name can be supplied, for example `runLetoMissionCase("imaging_optical_panel_260km","leto_imaging_rerun")`.

The input register describes the values shipped with the package. Update the JSON cases to change a simulation and keep the exported input snapshot with the results. See [the roadmap](../thermalModelDefinition.md) for scope and requirement coverage.

The current cases use trial hardware inputs and numerical settling settings. For a steady rerun with the same physical nodes and heat paths, replace the relevant JSON values. If the selected hardware changes those interfaces, revise the nodes and links. Extend the mission runner before using transient extrema or heater energy for verification. See [model scope and fidelity](../thermalModelDefinition.md#model-scope-and-fidelity).
