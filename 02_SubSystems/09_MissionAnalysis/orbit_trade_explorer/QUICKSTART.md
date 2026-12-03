LETO orbit trade optimizer: quick start
The optimizer finds the cheapest design that passes every gate for each architecture (A, C+ext, C+I).

1. Get the code
git fetch origin
git switch gordon
git pull
cd 02_SubSystems/09_MissionAnalysis/orbit_trade_explorer
2. Install (Python 3.11 or newer)
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
3. Run it
python -m leto_orbit serve        # open http://localhost:8765
In the app:

Pick the architectures.
Set which design variables are free.
Optionally pick a cost model next to Run optimizer: Arney & Wilhite (default) or NASA QuickCost 5.0.
Press Run optimizer.
For each optimum the app shows:

the design,
the gate margins,
the cost and mass for each spacecraft,
a table of one-step moves, which shows that the result is a local optimum.
Command-line alternatives
python -m leto_orbit optimize                                   # same search, no UI
python -m leto_orbit evaluate --arch A --set h1_km=3500 cols=3  # one design, step by step
python -m pytest tests                                          # checks against the architecture trade
Good to know
Results are cached. Simulation results go to cache/, so repeated runs are fast. The cache files are tracked in git, so they will show up as modified after a run. Commit them or run git restore cache before you switch branches.
Assumptions are editable. All assumptions can be edited in the UI. Download assumptions saves the values actually used. ASSUMPTIONS.md lists the defaults and their sources.
Marked as work in progress (WIP):
C+I's reliability rule (each spacecraft is checked separately).
The QuickCost inputs, which are all TBR.
More detail: README.md in the same folder.
