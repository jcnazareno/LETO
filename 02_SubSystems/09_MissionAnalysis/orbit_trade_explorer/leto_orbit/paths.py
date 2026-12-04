"""Locations of the simulations this package reuses, and import set-up.

The optimizer does not re-implement the science models. It imports them from the folders where the trade
studies keep them:
  * supporting_studies/analysis/flash_crater_models  (S14 joint model, event-camera response model)
  * architecture_trade                                (N-spacecraft coverage model, S15 mass, cost CERs)
"""
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parent
ROOT = PKG.parent                                   # orbit_trade_explorer/
MA = ROOT.parent                                    # 09_MissionAnalysis/
FCM = MA / 'supporting_studies' / 'analysis' / 'flash_crater_models'
FCM_DATA = MA / 'supporting_studies' / 'data' / 'flash_crater_models'
TRADE = MA / 'architecture_trade'
TRADE_DATA = TRADE / 'data'
CACHE = ROOT / 'cache'
UI = ROOT / 'orbit_trade_explorer.html'

for p in (FCM, TRADE):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))
