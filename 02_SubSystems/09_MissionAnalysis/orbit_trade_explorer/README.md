# LETO orbit trade explorer

The explorer searches for the lowest-cost design that passes the active screening gates for each selected architecture. Fix assumptions, choose the free variables and their bounds, then run the optimizer. The result includes the design, gates, mass and cost breakdown, and the evaluated one-step neighbours.

- **A** watches for flashes, then lowers its orbit to image the craters.
- **C+ext** watches for flashes and uses an external orbiter for crater images.
- **C+I** flies a watcher and a dedicated crater imager. Each spacecraft has its own mass, delta-v, cost and launch. The imager follows flash detections after a configurable delay.
- **2xA** and **3xA** use two or three identical combined spacecraft that later image a shared target list.
- **2xC+I** and **3xC+I** use two or three identical watchers and one dedicated crater imager.

The [midterm pitch](https://github.com/jcnazareno/LETO/blob/4f018832c6bce1788dd8b38c562f89709b3f19d8/00_OrganizationalMatters/LETO_MidTermPitch/LETO_MidTermPitch.pdf) compares A and C+I and includes a constellation sensitivity from the development branch. That sweep uses coverage scaled by watcher count and disables REL, DATA and operations gates. The implementation on main provides configurable gates for constellation cases. For the coverage scaling, survival rule and per-watcher telemetry assumptions, see the [calculation notes](CALCULATIONS.md#constellation-screening-in-the-17-december-checkout). Use the matching code revision and assumptions to interpret a saved run.

## Run

From this directory, with Python 3.12 or newer and a virtual environment activated. See the [quickstart](QUICKSTART.md) for platform-specific commands and [CALCULATIONS.md](CALCULATIONS.md) for the complete calculation chain.

```sh
python -m pip install -r requirements.txt
python -m leto_orbit serve
python -m leto_orbit evaluate --arch A --set h1_km=3500 cols=3
python -m leto_orbit optimize
python -m leto_orbit optimize --full
python -m pytest tests
```

Open http://localhost:8765 for the app. **Download assumptions** exports the current inputs. The CLI evaluation prints each gate and its result. The full optimizer confirms a shortlist using the finer coverage time step.

## Evaluation and inputs

1. Derive observing geometry, localisation, crater-camera resolution, SNR and frame fit.
2. Compute dark-surface coverage, flash ranges and precision for the two secondary spatial-rate contrasts. The geometry and Fisher information helpers are in [architecture_trade/coverage_n.py](../architecture_trade/coverage_n.py).
3. Compute imaging access and capacity. The S14 yield model combines these with detection probability and crater confirmation, accounts for false associations and applies the selected spacecraft survival rule.
4. Calculate delta-v, power, mass and cost. The mass model is selectable between the workbook options and the S15 allocation. The default 16 kg dry mass floor per spacecraft is a trade assumption. The cost model is selectable between the Arney & Wilhite CERs and NASA QuickCost 5.0.
5. Apply the science, engineering, reliability and watch-phase data gates. The data gate adds the array-wide false-trigger allowance and flash packets to daily housekeeping and compares the total with the usable downlink.

The pair gates screen the Phase B working counts of 40 and 100; fit precision remains a separate science check. The rate-contrast gate and band-hour diagnostic leave whole-surface coverage verification open. The DATA gate screens watch-phase downlink per watcher under an assumed false-trigger allowance. MR-005 requires separate array-wide evidence. The system link budget must also cover the imaging phase and other SYS-011 traffic. See [submitted SRR §§2.2–2.3](../../../00_OrganizationalMatters/LETO_SystemRequirementsReport/LETO__SRR.pdf).

The live model reads the event-camera tables in [architecture_trade/data](../architecture_trade/data) and [validation/data](validation/data), including the low-head-count cases. Own-camera imaging capacity uses the same daily downlink and a daily pointing allocation. Watch-orbit keeping uses the larger of the low-altitude power law and the high-altitude Earth-perturbation allowance. Input defaults and source references are in [assumptions.py](leto_orbit/assumptions.py) and [sources.py](leto_orbit/sources.py).

Stage caches are keyed by inputs and model version. Stored runs in cache/runs/ can be reopened in the app and provide warm starts when enabled. The search uses a Halton screening sample followed by a compass search on the variable grid, so its result is a local optimum.

The original architecture trade report, table generators, validation studies, including the former keeping table, and v2 explorer are available at [commit 614f003](https://github.com/jcnazareno/LETO/tree/614f0037fb5c8866d41fbd6bea2b0f390d122f8c/02_SubSystems/09_MissionAnalysis).
