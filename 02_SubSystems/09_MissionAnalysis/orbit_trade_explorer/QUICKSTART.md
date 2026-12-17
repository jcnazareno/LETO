# LETO orbit trade explorer quickstart

The explorer compares A (combined spacecraft), C+ext (external crater imaging), C+I (dedicated crater imager), and the [two- and three-watcher variants](README.md) of A and C+I. It searches for the lowest-cost design that passes the active gates for each architecture.

## Open the app

From the repository root, enter the explorer directory and create a virtual environment with Python 3.12 or newer.

```sh
cd 02_SubSystems/09_MissionAnalysis/orbit_trade_explorer
python -m venv .venv
```

On Windows PowerShell, run:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m leto_orbit serve
```

On Linux or macOS, run:

```sh
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m leto_orbit serve
```

Open [localhost:8765](http://localhost:8765), choose the architectures and free design variables, then select **Run optimizer**. Each result shows the chosen design, gate margins, mass and cost, and the evaluated one-step neighbours. **Download assumptions** exports the current inputs.

## Command-line checks

Run these with the virtual environment’s Python.

```sh
python -m leto_orbit evaluate --arch A --set h1_km=3500 cols=3
python -m leto_orbit optimize
python -m leto_orbit optimize --full
python -m pytest tests
```

Full mode checks a shortlist with the finer coverage time step. The app writes results to `cache/`, which includes Git-tracked files.

See [CALCULATIONS.md](CALCULATIONS.md) for the equations and [README.md](README.md) for the project layout.
