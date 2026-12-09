"""Full references behind the short source keys used in assumptions.py (shown in the UI on hover)."""

SOURCES = {
    'C1': 'Univ. of Maryland SSL, ENAE 483/788D Lecture 07 "Cost estimation", 17 Sep 2024, slides 13, 16, 18-20 (Arney & '
          'Wilhite CERs, 2023 $; learning curve). '
          'https://spacecraft.ssl.umd.edu/academics/483F24/483F24L07.costing/483F24L07.costing.pdf',
    'QC5': 'J. Hamaker, "QuickCost 5.0, A Space Project Cost Model", ICEAA (paper MM09A and presentation MM09): satellite '
           'CER and coefficient table (2004 $, 131 missions). https://www.iceaaonline.com/wp-content/uploads/2017/09/'
           'MM09_Presentation_QuickCost5.0_Hamaker.pdf ; QuickCost 6.0, no published coefficients: '
           'https://www.iceaaonline.com/wp-content/uploads/2016/10/SS02-ppt-Hunt-Quick-Cost-6.0.pdf',
    'INFL1': 'NIH Office of Budget, GDP Price Index annual and cumulative values 1950-2030 (FY26 table): FY2023 = 154.8 '
             'on FY2004 = 100. https://officeofbudget.od.nih.gov/pdfs/FY26/gbiPrice/',
    'KEEP2': 'Watch-orbit keeping study at 614f003. The screening law approximates its steep high-altitude '
             'Earth-perturbation trend using 30 m/s/yr at 10000 km and an altitude exponent of 2.3.',
    'LROC': 'M. S. Robinson et al., "Lunar Reconnaissance Orbiter Camera (LROC) Instrument Overview", Space Sci. Rev. 150, '
            '81-124, 2010, doi:10.1007/s11214-010-9634-2: NAC pair images a 5 km swath at 0.5 m from 50 km.',
    'TEL1': 'JPL Iris V2.2 deep-space transponder brochure (Sep 2022): tested information rates up to ~10.9 Mbit/s '
            '(QPSK, conv+RS). https://scienceandtechnology.jpl.nasa.gov/sites/default/files/documents/'
            'Brochure_Iris_Transponder_V2.2_SEP_2022.pdf',
    'CCSDS 123': 'CCSDS 123.0-B-2, Low-Complexity Lossless and Near-Lossless Multispectral and Hyperspectral Image '
                 'Compression (2019).',
    'SRR': 'LETO System Requirements Report (LETO__SRR.pdf), submitted 20 Nov 2026. Authoritative for MR/SYS values.',
    'S1': 'Proposal simulation report, S1 dark-surface coverage (01_Payload/simulation_explorer/simulation.md §2).',
    'S2': 'Proposal simulation report, S2/S3 watch-orbit stability (0-9 m/s/yr at 3000 km).',
    'S4': 'Proposal simulation report, S4 crater-imaging access at 300 km.',
    'S8': 'Proposal simulation report, S8 localisation and radiometry allocations.',
    'S9': 'Proposal simulation report, S9 lunar arrival, v_inf = 0.8 km/s design case.',
    'S14': 'Proposal simulation report, S14 joint flash-crater model '
           '(supporting_studies/analysis/flash_crater_models/joint_model.py).',
    'S15': 'Proposal simulation report, S15 bottom-up mass allocation (Options A and C).',
    'AT': 'Mission architecture trade, 2 Dec 2026 (architecture_trade study at 614f003).',
    'ER': 'Event-camera response model v3 (flash_crater_models/event_response.py) and head tables '
          '(detection studies at 614f003).',
    'OTE': 'Orbit trade explorer v2 and its walkthrough (at 614f003).',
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
    'MIN1': 'Smallest lunar-orbit spacecraft flown: CAPSTONE, 25 kg, 12U, NRHO (NASA/Advanced Space, 2022); '
            'Longjiang-2, about 47 kg, 357 x 13,704 km lunar orbit (2018). The 14 kg 6U attempts LunaH-Map, Lunar '
            'IceCube (Artemis I, 2022) and Lunar Flashlight (2022-23) did not reach lunar orbit (propulsion and power '
            'failures). Design reference: 12U, 25 kg lunar small satellite with 1,200 m/s chemical delta-v, J. Rovey, '
            'NASA STP Tech Expo 2022, https://ntrs.nasa.gov/citations/20220006559; B. Cline et al., J. Spacecraft '
            'and Rockets, doi:10.2514/1.A35820.',
    'Arney & Wilhite': 'D. Arney and A. Wilhite, cost estimating relationships for spacecraft bus and scientific '
                       'instruments, as used in the architecture trade [C1].',
}
