# Observation trade at 2,700 km

Altitude sensitivity for the watcher orbit shown in the midterm pitch. The three cases duplicate the 3,000 km options and preserve their trial topology, dissipation, conductances, radiator areas, coatings and cooler control. The original cases and archived results remain available.

Incident lunar IR per trial radiator surface changes from 0.62 to 0.706667 W/m². The same uniform dark lunar disk and nadir-facing assumption are used. With lunar radius 1,737.4 km, scale the reference flux by ((1737.4 + 3000) / (1737.4 + 2700))². Direct solar and albedo inputs stay at zero. Repeat with actual attitude, radiator normals and mode loads for mission analysis. The IMX636 science temperature band remains open.

From the extracted Thermal folder's simscape directory in MATLAB:

```matlab
[A, checksA] = runLetoMissionCase("observation_optionA_shared_radiator_2700km");
[B, checksB] = runLetoMissionCase("observation_optionB_dedicated_radiator_2700km");
[C, checksC] = runLetoMissionCase("observation_optionC_active_cooling_2700km");
```

Compare the IMX636 node temperatures and cooler status in the generated reports. See the [archived MATLAB run evidence](evidence/observation-2700km/README.md) for all three options.
