"""Full references behind the short source keys used in assumptions.py (shown in the UI on hover)."""

SOURCES = {
    'SRR': 'LETO System Requirements Report (LETO__SRR.pdf), submitted 20 Nov 2026. Authoritative for MR/SYS values.',
    'S1': 'Proposal simulation report, S1 dark-surface coverage (01_Payload/simulation_explorer/simulation.md §2).',
    'S2': 'Proposal simulation report, S2/S3 watch-orbit stability (0-9 m/s/yr at 3000 km).',
    'S4': 'Proposal simulation report, S4 crater-imaging access at 300 km.',
    'S8': 'Proposal simulation report, S8 localisation and radiometry allocations.',
    'S9': 'Proposal simulation report, S9 lunar arrival, v_inf = 0.8 km/s design case.',
    'S14': 'Proposal simulation report, S14 joint flash-crater model '
           '(supporting_studies/analysis/flash_crater_models/joint_model.py).',
    'S15': 'Proposal simulation report, S15 bottom-up mass allocation (Options A and C).',
    'AT': 'Mission architecture trade, 2 Dec 2026 (09_MissionAnalysis/architecture_trade/architecture_trade.md).',
    'ER': 'Event-camera response model v3 (flash_crater_models/event_response.py) and head tables '
          '(architecture_trade/heads_detect.py, orbit_trade_explorer/validation/).',
    'OTE': 'Orbit trade explorer v2 and its walkthrough (orbit_trade_explorer/legacy/).',
    'SMAD 3rd ed. §9.5': 'J. R. Wertz and W. J. Larson (eds.), Space Mission Analysis and Design, 3rd ed., Microcosm/'
                         'Kluwer, 1999, §9.5 "Payload sizing by scaling", Eqs. 9-15 to 9-17: R = A_i/A_o, '
                         'W_i = K R^3 W_o, P_i = K R^3 P_o, K = 2 when R < 0.5 (else 1).',
    'OPS1': 'NASA, "Estimating the Life Cycle Cost of Space Systems", NTRS 20160001190, Table 5: operations at '
            '0.11 x DDT&E per year (1999 $). https://ntrs.nasa.gov/api/citations/20160001190/downloads/20160001190.pdf',
    'OPS2': 'NASA Mission Operations Cost Estimation Tool (MOCET), NCSS 2024: planetary checkout/cruise prime-phase CER '
            'Y = 1.9436 + 3.1695 EN + 0.0093 PM [FY23 $M per month]. '
            'https://www.nasa.gov/wp-content/uploads/2024/05/12-mocet-ncss-2024-04-12.pdf',
    'KEEP1': 'M. Beckman, "Mission Design for the Lunar Reconnaissance Orbiter", AAS 07-057, 2007: station keeping '
             'about 11 m/s per month at 50 km mean altitude. https://ntrs.nasa.gov/citations/20070021535',
    'ADCS1': 'CHEOPS in-flight AOCS performance, ESA GNC-ICATT 2023: star-tracker-to-instrument offset corrected to '
             '< 5 arcsec; thermo-elastic compensation up to 20 urad.',
    'MASS1': 'Team workbook initialMassBudgetEstimation.xlsx (3 Dec 2026): sheet 02 source numbers (Ekpo 2019 '
             'Table VII bus split; Lunar Trailblazer, Ehlmann et al. 2022; LADEE, Elphic et al. 2014; ESA margin rules '
             'ESA-SREPA2011097) and sheet 03 five-step mass calculator. Implemented in leto_orbit/models/parametric_mass.py.',
    'Arney & Wilhite': 'D. Arney and A. Wilhite, cost estimating relationships for spacecraft bus and scientific '
                       'instruments, as used in architecture_trade/duration_cost.py [C1].',
}
