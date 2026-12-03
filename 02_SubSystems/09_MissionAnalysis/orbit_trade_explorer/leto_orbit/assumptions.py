"""Fixed assumptions, free design variables and gates, each with its value, unit and source.

Everything the optimizer holds constant is listed in ASSUMPTIONS; everything it may move is in VARIABLES. The
UI shows both tables verbatim, so every entry carries a plain-language note and a source. A variable can be
pinned from the UI (free = False), and then it behaves like a fixed assumption at its 'value'.

Sources (short keys, expanded in README.md):
  SRR    LETO System Requirements Report, 20 Nov 2026
  S14    proposal simulation report, joint flash-crater yield model (joint_model.py)
  S15    proposal simulation report, bottom-up mass allocation
  S9     proposal simulation report, lunar arrival (v_inf = 0.8 km/s)
  AT     architecture trade, 2 Dec 2026 (architecture_trade/architecture_trade.md)
  ER     event-camera response model v3 (event_response.py) and the head tables of heads_detect.py
  OTE    orbit trade explorer v2 (legacy/orbit_trade_explorer_v2.html)
"""
import math

from .architectures import ARCHITECTURES
from .models.hardware import DETECTORS, STAR_TRACKERS

# ---------------------------------------------------------------- fixed assumptions
# kind: 'number' | 'choice' | 'bool'; tbr: value not confirmed by the team
ASSUMPTIONS = [
    # --- programme and reliability
    dict(key='survival_per_year', group='Reliability and programme', label='Spacecraft survival probability per year',
         value=round(0.90 ** (1 / 3.5), 5), unit='-', kind='number', min=0.80, max=1.0, step=0.001, tbr=True,
         note='Constant failure rate. 0.97035 per year equals R = 0.90 over 3.5 yr exactly.',
         source='AT §2.3 (R parameter), SYS-001'),
    dict(key='pair_gates_failures', group='Reliability and programme', label='Spacecraft failure in the pair gates',
         value='separate reliability gate', unit='', kind='choice',
         options=['separate reliability gate', 'inside pair gates (trade)'], tbr=True,
         note='Separate: G1/G2 count pairs for a spacecraft that survives, and gate REL checks the survival probability '
              'over the mission. Inside: as in the trade, failures are drawn in the pair Monte Carlo; with one '
              'spacecraft and R = 0.90 no design can then reach P(>= 40) >= 0.95.', source='AT §2.3; separate gate chosen by the team, 3 Dec 2026'),
    dict(key='rel_two_sc', group='Reliability and programme', label='Reliability gate with two spacecraft (C+I)',
         value='each spacecraft', unit='', kind='choice', options=['each spacecraft', 'both spacecraft together'], tbr=True,
         note='Only for C+I with the separate reliability gate. Each spacecraft: REL checks the survival of one spacecraft '
              'over the mission (the same number as for A). Both together: REL checks that the watcher and the imager '
              'both survive, the product of the two; with R = 0.90 per spacecraft over 3.5 yr no two-spacecraft design '
              'can then pass a 0.90 limit.', source='SYS-001 [TBR]; open question to the team, 3 Dec 2026',
         wip='Work in progress (Gordon, 3 Dec 2026): REL for C+I checks each spacecraft on its own, so C+I is held to the same survival test as A. This favours C+I, whose chance of having both spacecraft working is lower. Open: both together, failures inside the pair gates, or splitting R = 0.90 between the two spacecraft (about 0.95 each).'),
    dict(key='ops_fraction_per_year', group='Reliability and programme', label='Operations cost per year, share of development + production cost (Arney & Wilhite model)',
         value=0.11, unit='1/yr', kind='number', min=0, max=0.5, step=0.01, tbr=True,
         note='Mission operations and ground segment per year of operations. 11 %/yr of DDT&E is the working value of '
              'the NASA life-cycle cost paper. For comparison, the NASA MOCET planetary cruise CER gives about '
              '$25M/yr for a 20 kg payload, roughly twice this.',
         source='OPS1 (Table 5, 0.11 x DDT&E per yr); OPS2 (MOCET)'),
    dict(key='learning_curve', group='Reliability and programme', label='Learning-curve slope',
         value=0.85, unit='-', kind='number', min=0.8, max=1.0, step=0.01, tbr=False,
         note='Only matters once several identical spacecraft are built (follow-up work).',
         source='AT §4.5, Arney & Wilhite'),
    dict(key='launch_factor', group='Reliability and programme', label='Launch price factor on the SSO rideshare floor',
         value=1.0, unit='x', kind='number', min=1, max=5, step=0.5, tbr=True,
         note='$0.35M up to 50 kg + $7k/kg, times this factor. No lunar rideshare price is published.',
         source='AT §4.5'),
    # --- cost model
    dict(key='cost_model', group='Cost model', label='Cost model', value='Arney & Wilhite CERs (trade)', unit='',
         kind='choice', options=['Arney & Wilhite CERs (trade)', 'NASA QuickCost 5.0'], tbr=True,
         note='Arney & Wilhite: the architecture trade mass-only bus and instrument CERs (2023 $), rideshare launch '
              'floor, operations as set below. NASA QuickCost 5.0: one CER per spacecraft from dry mass, power, life, '
              'start year, heritage and instrument complexity (2004 $, escalated), incl. PM/SE/S&MA; ground systems 6 % '
              'and MO&DA 5 %/yr of that; same launch floor. QuickCost 6.0 (2016) is newer, but its coefficients are not '
              'published.', source='C1; QC5'),
    dict(key='qc_destination', group='Cost model', label='QuickCost: destination class', value='planetary (lunar)',
         unit='', kind='choice', options=['planetary (lunar)', 'Earth orbital'], tbr=True,
         note='QuickCost has only Earth orbital / planetary; lunar missions are counted as planetary here.', source='QC5'),
    dict(key='qc_atp_year', group='Cost model', label='QuickCost: start of design (ATP)', value=2027, unit='year',
         kind='number', min=1990, max=2040, step=1, tbr=True,
         note='The CER lowers cost by 1.8 % per year of ATP; years after its database (to about 2011) are extrapolated.',
         source='QC5'),
    dict(key='qc_instr_complexity', group='Cost model', label='QuickCost: instrument complexity percentile', value=0.5,
         unit='-', kind='number', min=0, max=1, step=0.05, tbr=True, note='0.5 = median of the QuickCost missions.',
         source='QC5'),
    dict(key='qc_bus_new', group='Cost model', label='QuickCost: bus new-design factor', value=0.6, unit='-',
         kind='number', min=0.2, max=1.5, step=0.05, tbr=True,
         note='0.2 off the shelf, 0.6 average, 1.0 all new, 1.3+ state of the art.', source='QC5'),
    dict(key='qc_instr_new', group='Cost model', label='QuickCost: instrument new-design factor', value=0.8, unit='-',
         kind='number', min=0.2, max=1.5, step=0.05, tbr=True,
         note='Event cameras and crater camera are mostly new designs around commercial sensors; 0.8 is a placeholder.',
         source='QC5 (value assumed)'),
    dict(key='qc_power_w', group='Cost model', label='QuickCost: total power (0 = from mass)', value=0.0, unit='W',
         kind='number', min=0, max=2000, step=5, tbr=True,
         note='0 uses the QuickCost 5.0 power CER from dry mass and destination.', source='QC5'),
    dict(key='qc_escalation', group='Cost model', label='QuickCost: escalation 2004 $ to 2023 $', value=1.548, unit='x',
         kind='number', min=1, max=2.5, step=0.001, tbr=False, note='GDP price index, FY2004 to FY2023.', source='INFL1'),
    # --- sensor and science
    dict(key='gate_sensor_cases', group='Sensor and science', label='Sensor cases the pair gates must pass',
         value='nominal+pessimistic', unit='', kind='choice',
         options=['nominal+pessimistic', 'nominal', 'measured', 'nominal+measured'], tbr=False,
         note='The trade requires both rev-5 cases, because faint-flash sensitivity is unproven.',
         source='AT §2.3'),
    dict(key='availability_scale', group='Sensor and science', label='Observing availability scale',
         value=1.0, unit='x', kind='number', min=0.3, max=1.3, step=0.05, tbr=True,
         note='Multiplies the S14 availability draw (60-80 %, nominal 70 %). 0.857 reproduces a fixed 60 %.',
         source='S14, AT §5.7'),
    dict(key='event_fnum_min', group='Sensor and science', label='Fastest event-camera f-number', value=0.8, unit='-',
         kind='number', min=0.5, max=2, step=0.05, tbr=True, note='Aperture is limited to focal length / this.',
         source='widened on request (OTE used f/0.95)'),
    dict(key='event_fnum_max', group='Sensor and science', label='Slowest event-camera f-number', value=8.0, unit='-',
         kind='number', min=1, max=16, step=0.1, tbr=False, note='', source='widened on request (OTE used f/4)'),
    dict(key='emission_max_deg', group='Sensor and science', label='Maximum emission angle watched',
         value=65.0, unit='deg', kind='number', fixed_in_model=True, tbr=False,
         note='Built into the coverage model (coverage_n.py). Localisation is evaluated at this edge.',
         source='S1'),
    # --- localisation
    dict(key='alignment_urad', group='Flash localisation', label='Residual tracker-to-camera alignment',
         value=20.0, unit='urad (1 sigma)', kind='number', min=0, max=200, step=1, tbr=True,
         note='Only used when a star tracker is chosen: attitude knowledge = RSS(tracker cross-boresight, this). '
              'CHEOPS reached a few arcsec after in-flight calibration.', source='ADCS1 (CHEOPS in-flight AOCS)'),
    dict(key='tracker_ref', group='Flash localisation', label='Star tracker inside the S15 ADCS allocation',
         value='NST', unit='', kind='choice', options=[k for k in STAR_TRACKERS if k != 'allocation'], tbr=True,
         note='Two of these are assumed in the 10 kg (A) / 8 kg (C) ADCS allocation; a chosen unit changes mass and '
              'power by the difference.', source='assumption'),
    dict(key='centroid_px', group='Flash localisation', label='Centroiding error at the median detected flash',
         value=0.10, unit='px (1 sigma)', kind='number', min=0.02, max=1, step=0.01, tbr=True,
         note='Per flash the error scales as 1/sqrt(signal), signal ~ energy / range^2, so faint flashes near the '
              'detection limit are located worse and bright ones better. The edge localisation (frame fit, crop) '
              'uses this median value.', source='S8, OTE (scaling: photon-limited centroid)'),
    dict(key='centroid_floor_px', group='Flash localisation', label='Best centroiding error (bright flashes)', value=0.02,
         unit='px (1 sigma)', kind='number', min=0.0, max=0.5, step=0.01, tbr=True,
         note='Floor from pixel response non-uniformity and PSF knowledge.', source='assumption'),
    dict(key='centroid_cap_px', group='Flash localisation', label='Worst centroiding error (faintest flashes)', value=1.0,
         unit='px (1 sigma)', kind='number', min=0.1, max=3.0, step=0.1, tbr=True,
         note='Cap for flashes just above the detection threshold.', source='assumption'),
    dict(key='attitude_urad', group='Flash localisation', label='Attitude and boresight knowledge (allocation)',
         value=48.0, unit='urad (1 sigma)', kind='number', min=5, max=500, step=1, tbr=True,
         note='Used when the star-tracker variable is at "allocation".', source='S8, OTE'),
    dict(key='orbit_knowledge_m', group='Flash localisation', label='Orbit knowledge', value=150.0,
         unit='m (1 sigma)', kind='number', min=10, max=1000, step=10, tbr=True, note='', source='S8, OTE'),
    # --- crater imaging (architecture A)
    dict(key='optics_ref_airy_ratio', group='Crater imaging', label='Airy radius / GSD the confirmation factor assumes',
         value=1.39, unit='x', kind='number', min=0.3, max=3, step=0.01, tbr=True,
         note='Diffraction enters the yield instead of a gate: the confirmation pixel scale is the steered GSD x '
              'max(1, sqrt(1 + r^2) / sqrt(1 + r0^2)), r = Airy radius / GSD of this design, r0 = this value. '
              '1.39 is the TriScape200-class camera at 300 km (190 mm, 0.9 m GSD) behind the S14 factor k = 3.5, so '
              'blurrier optics confirm only larger craters and sharper optics gain nothing beyond the pixel scale.',
         source='S14, OTE §4.4'),
    dict(key='imager_wavelength_nm', group='Crater imaging', label='Wavelength for the diffraction check', value=650.0,
         unit='nm', kind='number', min=400, max=900, step=10, tbr=False, note='', source='OTE'),
    dict(key='imager_fnum_min', group='Crater imaging', label='Fastest crater-camera f-number', value=1.0, unit='-',
         kind='number', min=1, max=10, step=0.5, tbr=True,
         note='Practical limit for a compact telescope; designs below it are not considered.', source='assumption'),
    dict(key='archive_gsd_m', group='Crater imaging', label='Archive (before-image) pixel scale', value=0.90, unit='m',
         kind='number', min=0.3, max=2.0, step=0.05, tbr=True,
         note='Craters are confirmed at k x max(new GSD, archive GSD); k = 3.5 (S14).', source='S14, OTE'),
    dict(key='off_nadir_deg', group='Crater imaging', label='Crater-camera steering allowance', value=20.0, unit='deg',
         kind='number', min=0, max=45, step=1, tbr=True, note='Sets the reach of each pass in the access simulation.',
         source='OTE §5.1'),
    dict(key='sun_min_deg', group='Crater imaging', label='Lowest Sun elevation for imaging', value=20.0, unit='deg',
         kind='number', min=0, max=60, step=1, tbr=True, note='', source='OTE §5.3, S4'),
    dict(key='sun_max_deg', group='Crater imaging', label='Highest Sun elevation for imaging', value=70.0, unit='deg',
         kind='number', min=30, max=90, step=1, tbr=True, note='', source='OTE §5.3, S4'),
    dict(key='sched_factor', group='Crater imaging', label='Scheduling factor', value=0.90, unit='-', kind='number',
         min=0.5, max=1.0, step=0.01, tbr=True, note='Share of accessible sites that the plan actually images (S14 draw 0.80-0.95).',
         source='S14'),
    dict(key='downlink_mbps', group='Telemetry', label='Downlink rate (both phases)',
         value=2.0, unit='Mbit/s', kind='number', min=0.05, max=20, step=0.05, tbr=True,
         note='No LETO link budget yet. Iris-class X-band transponders are tested to ~5-11 Mbit/s information rate; '
              '2 Mbit/s from lunar orbit to a 34 m DSN dish is a placeholder until the link budget exists.',
         source='TEL1 (placeholder)'),
    dict(key='contact_h_per_day', group='Telemetry', label='Ground contact per day', value=4.0,
         unit='h/day', kind='number', min=0.5, max=24, step=0.5, tbr=True,
         note='Ground-station allocation during the imaging phase.', source='assumption'),
    dict(key='link_efficiency', group='Telemetry', label='Share of contact time carrying image data',
         value=0.8, unit='-', kind='number', min=0.1, max=1.0, step=0.05, tbr=True,
         note='Leaves room for housekeeping telemetry, acquisition and retransmission.', source='assumption'),
    dict(key='trigger_packet_mbit', group='Telemetry', label='Data per flash trigger (watch phase)', value=1.0,
         unit='Mbit', kind='number', min=0.01, max=100, step=0.01, tbr=True,
         note='Event cut-out around each trigger (real flash or false trigger) sent to ground: e.g. 64 x 64 px over '
              '0.5 s of events plus context. Replaces the MR-005 false-trigger gate by a data-volume check.',
         source='assumption'),
    dict(key='watch_overhead_gbit_day', group='Telemetry', label='Housekeeping and calibration data (watch phase)',
         value=0.5, unit='Gbit/day', kind='number', min=0, max=20, step=0.1, tbr=True,
         note='Telemetry that is sent regardless of triggers.', source='assumption'),
    dict(key='image_bits', group='Crater imaging capacity', label='Bits per pixel', value=12.0, unit='bit',
         kind='number', min=8, max=16, step=1, tbr=True, note='Detector ADC depth.', source='detector data sheets'),
    dict(key='compression_ratio', group='Crater imaging capacity', label='Lossless compression ratio', value=2.0,
         unit='-', kind='number', min=1, max=6, step=0.1, tbr=True,
         note='Typical for CCSDS 121/123 lossless compression of lunar surface images.', source='CCSDS 123'),
    dict(key='imaging_crop', group='Crater imaging capacity', label='Image product per site',
         value='crop to localisation box', unit='', kind='choice', options=['crop to localisation box', 'full frame'],
         tbr=True, note='Crop: only a square of side 2 x edge localisation x margin is stored and sent.',
         source='assumption'),
    dict(key='crop_margin', group='Crater imaging capacity', label='Crop margin on the localisation box', value=1.2,
         unit='-', kind='number', min=1.0, max=3.0, step=0.1, tbr=True, note='', source='assumption'),
    dict(key='images_per_site', group='Crater imaging capacity', label='Images per site', value=1.0, unit='-',
         kind='number', min=1, max=5, step=1, tbr=True, note='Repeat images (e.g. a second Sun angle) multiply the data.',
         source='assumption'),
    dict(key='slew_deg_s', group='Crater imaging capacity', label='Target-to-target slew rate', value=1.0, unit='deg/s',
         kind='number', min=0.1, max=5, step=0.1, tbr=True,
         note='Mean slew between targets is taken as the steering allowance.', source='assumption'),
    dict(key='settle_s', group='Crater imaging capacity', label='Settle time per target', value=10.0, unit='s',
         kind='number', min=0, max=120, step=1, tbr=True, note='', source='assumption'),
    dict(key='imaging_duty', group='Crater imaging capacity', label='Share of sunlit time available for imaging',
         value=0.5, unit='-', kind='number', min=0.05, max=1.0, step=0.05, tbr=True,
         note='Covers power, thermal and downlink pointing conflicts.', source='assumption'),
    dict(key='imager_snr_min', group='Crater imaging', label='Minimum imager SNR at the lowest Sun', value=10.0,
         unit='-', kind='number', min=0, max=50, step=1, tbr=True,
         note='Gate on the radiometric SNR with the exposure limited by 0.5 px smear (OTE radiometry).',
         source='OTE §4.7 (assumed)'),
    # --- external imaging (architecture C+ext)
    dict(key='ext_access', group='External imaging (C+ext)', label='Share of sites an external orbiter images',
         value=0.5, unit='-', kind='number', min=0.05, max=1.0, step=0.05, tbr=True,
         note='The trade ran 0.2, 0.5 and 0.8. No agreement with an external orbiter exists.', source='AT §5.3'),
    dict(key='ext_sites_max', group='External imaging (C+ext)', label='Most sites the external orbiter images',
         value=1000.0, unit='sites per mission', kind='number', min=50, max=20000, step=50, tbr=True,
         note='Placeholder, no agreement exists. Caps the external imaging like the derived capacity caps the own camera: '
              'yield scales down when share x requested sites exceeds it. Without a cap, lowering the imaging cutoff '
              'would cost C+ext nothing.', source='assumption [TBR]'),
    dict(key='ext_frame_km', group='External imaging (C+ext)', label='External camera footprint (short side)',
         value=5.0, unit='km', kind='number', min=0.5, max=50, step=0.5, tbr=True,
         note='LROC NAC-class: two 2.5 km wide strips at 50 km altitude. The flash error region must fit in one image.',
         source='LROC'),
    # --- dedicated imager (architecture C+I)
    dict(key='imager_lag_years', group='Dedicated imager (C+I)', label='Delay from a flash to its imaging',
         value=0.25, unit='yr', kind='number', min=0.05, max=1.0, step=0.05, tbr=True,
         note='The imager images each site this long after its flash. Flashes later than the mission end minus this '
              'delay are not imaged, and the imaging access by latitude is computed over this window. The imager '
              'images for the mission length minus this delay, which sets its imaging time for the derived capacity.',
         source='AT trade.py timeline (0.25 yr reference, 0.5 yr sensitivity)'),
    # --- propulsion and mass
    dict(key='mass_model', group='Propulsion and mass', label='Spacecraft mass model', value='auto, interpolated',
         unit='', kind='choice', options=['auto, interpolated', 'auto by payload mass', 'Ekpo (payload < 15 kg)', 'Trailblazer (15-30 kg)',
                                          'LADEE (> 30 kg)', 'S15 bottom-up (trade)'], tbr=True,
         note='Workbook models: bus = payload x reference bus/payload ratio (Ekpo 7.47, Lunar Trailblazer 3.93, LADEE 2.59), '
              '5 % harness, Ekpo subsystem split, +20 % payload / +10 % bus maturity, +20 % ESA system margin, 2 % propellant '
              'residuals. "auto, interpolated" (default) interpolates the nominal bus mass linearly in payload between the '
              'three missions (9.5 kg -> 71 kg, 20 kg -> 79 kg, 49.6 kg -> 128 kg), so it has no jump. "auto by payload mass" '
              'switches ratio at 15 and 30 kg (the bus mass then drops when the payload grows). S15 bottom-up reproduces the architecture trade (no system margin).',
         source='MASS1 (team workbook, sheet 03), ESA-SREPA2011097; interpolation chosen by Gordon, 3 Dec 2026'),
    dict(key='isp_s', group='Propulsion and mass', label='Specific impulse', value=300.0, unit='s', kind='number',
         min=200, max=330, step=5, tbr=True, note='Biprop reference. Hydrazine is about 220 s.', source='S15, SRR'),
    dict(key='v_inf_kms', group='Propulsion and mass', label='Arrival hyperbolic excess speed', value=0.8,
         unit='km/s', kind='number', min=0.3, max=1.2, step=0.05, tbr=True, note='Capture is one impulsive burn at the watch orbit.',
         source='S9'),
    dict(key='keep_e_max', group='Propulsion and mass', label='Watch-orbit eccentricity threshold for keeping',
         value=0.05, unit='-', kind='number', min=0.02, max=0.1, step=0.01, tbr=True,
         note='Derived keeping: a correction removes the orbit-mean eccentricity when it exceeds this value (and keeps the '
              'mean periapsis above h1/2). Above ~1500 km a smaller threshold is cheaper because eccentricity grows '
              'exponentially (Earth-driven Lidov-Kozai growth on a polar orbit).',
         source='KEEP2 (validation/keeping_study.py)'),
    dict(key='keep_case', group='Propulsion and mass', label='Watch-orbit keeping case',
         value='mean over node orientations', unit='', kind='choice',
         options=['mean over node orientations', 'worst node orientation'], tbr=True,
         note='Mean or worst of four initial node orientations relative to the Earth-Moon orbit plane. Worst is up to '
              '40 % higher above 7000 km.', source='KEEP2'),
    dict(key='keep_margin', group='Propulsion and mass', label='Watch-orbit keeping margin', value=1.0, unit='-',
         kind='number', min=1.0, max=3.0, step=0.1, tbr=True,
         note='Multiplies the derived keeping (navigation and burn errors, unmodelled gravity terms, plane drift above '
              '~7000 km is not controlled).', source='assumption'),
    dict(key='keep_low_ref_ms', group='Propulsion and mass', label='Low-orbit keeping at the reference altitude',
         value=130.0, unit='m/s per yr', kind='number', min=0, max=500, step=5, tbr=True,
         note='LRO needed about 11 m/s per month at 50 km mean altitude. Keeping in the imaging orbit = '
              'max(watch-orbit value, this x (reference altitude / h2)^exponent).', source='KEEP1 (Beckman 2007)'),
    dict(key='keep_low_ref_km', group='Propulsion and mass', label='Low-orbit keeping reference altitude', value=50.0,
         unit='km', kind='number', min=20, max=300, step=5, tbr=False, note='', source='KEEP1'),
    dict(key='keep_low_exp', group='Propulsion and mass', label='Low-orbit keeping altitude exponent', value=0.82,
         unit='-', kind='number', min=0, max=4, step=0.02, tbr=True,
         note='0.82 joins 130 m/s/yr at 50 km to the S15 allocation of 30 m/s/yr at 300 km.',
         source='fit to KEEP1 and S15'),
    dict(key='head_power_w', group='Propulsion and mass', label='Event-camera head power', value=1.0, unit='W',
         kind='number', min=0, max=5, step=0.1, tbr=True, note='Sensor and readout per head; processing is in the fixed allocation.',
         source='assumption [TBR]'),
    dict(key='power_kg_per_w', group='Propulsion and mass', label='Power-subsystem mass per watt of extra load',
         value=0.13, unit='kg/W', kind='number', min=0, max=1, step=0.01, tbr=True,
         note='S15 power subsystem 13 kg for the < 100 W SRR spacecraft. Applied to power above the 6-head baseline '
              'and to star-tracker power differences.', source='S15, SRR'),
    dict(key='head_fixed_kg', group='Propulsion and mass', label='Event-camera head: sensor, electronics and housing',
         value=0.5, unit='kg', kind='number', min=0.1, max=3, step=0.05, tbr=True,
         note='Part of the head mass that does not scale with the lens.', source='assumption; head total 0.9 kg (S15, SRR)'),
    dict(key='head_optics_kg', group='Propulsion and mass', label='Event-camera head: lens at the reference aperture',
         value=0.4, unit='kg', kind='number', min=0.05, max=3, step=0.05, tbr=True,
         note='Scaled with SMAD: m = K R^3 m_ref, R = aperture / reference aperture, K = 2 if R < 0.5.',
         source='SMAD 3rd ed. §9.5, Eqs. 9-15/9-16'),
    dict(key='head_ref_aperture_mm', group='Propulsion and mass', label='Event-camera lens reference aperture',
         value=25.0, unit='mm', kind='number', min=5, max=100, step=1, tbr=True,
         note='The SRR SWaP range gives 0.9 kg for a 25 mm head.', source='SRR §3, S15'),
    dict(key='imager_ref_kg', group='Propulsion and mass', label='Crater camera reference mass', value=12.1, unit='kg',
         kind='number', min=1, max=50, step=0.1, tbr=True, note='TriScape200 (older datasheet).', source='S15, OTE §4.1'),
    dict(key='imager_ref_aperture_mm', group='Propulsion and mass', label='Crater camera reference aperture', value=190.0,
         unit='mm', kind='number', min=50, max=500, step=5, tbr=False,
         note='Camera mass scales with SMAD K R^3 on this aperture.', source='TriScape200 datasheet, SMAD §9.5'),
    # --- search settings (do not change any design's evaluation, only which designs are tried)
    dict(key='sample_seed', group='Search', label='Screening sample seed', value=20261203, unit='-', kind='number',
         min=0, max=99999999, step=1, tbr=False,
         note='Seed of the scrambled Halton screening sample. Same seed and settings give the same sample. Running '
              'two or three seeds and comparing the optima is a cheap check on whether the result is only local.',
         source='this tool'),
    dict(key='warm_starts', group='Search', label='Add optima of earlier stored runs to the sample',
         value='on', unit='', kind='choice', options=['on', 'off'], tbr=False,
         note='On: up to 5 earlier optima join the screening sample, so a run can depend on what was run before. '
              'Off: the run depends only on its seed and settings (use this for seed comparisons).',
         source='this tool'),
]

# ---------------------------------------------------------------- free design variables
# type: 'float' | 'int' | 'choice'; arch: architectures where the variable exists

# ---------------------------------------------------------------------------------------------------------------
# Model constants: every number inside the model chain, editable but grouped below the tuning assumptions because
# they are literature, reference-mission or simulation-calibration values that are unlikely to change.
def _c(key, group, label, value, unit, note, source, step=None):
    return dict(key=key, group=group, label=label, value=value, unit=unit, kind='number', tbr=False, tier='fixed',
                min=None, max=None, step=step or 'any', note=note, source=source)


_SCEN_LABEL = dict(avail='Observation availability', p_loc='Share of craters inside the 95 % error region',
                   p_sched='Scheduling success (own camera)', f_before='Share of sites with a before-image',
                   cmax='Confirmation ceiling', k='Confirmation factor k (crater = k x pixel scale)',
                   s='Crater size-frequency index s')
_SCEN_DEF = dict(avail=(0.70, 0.60, 0.80), p_loc=(0.95, 0.90, 0.98), p_sched=(0.90, 0.80, 0.95),
                 f_before=(0.80, 0.60, 0.90), cmax=(0.85, 0.65, 0.95), k=(3.5, 5.0, 3.0), s=(3.25, 2.8, 3.6))
CONSTANTS = [
    _c('s14_alpha', 'S14 flash-crater model', 'Crater-energy exponent alpha (ln D = a0 + alpha ln E)', 0.30, '-',
       'Also sets the energy cut scaling with the pixel scale.', 'S14 (joint_model.py)'),
    _c('s14_d_ref_m', 'S14 flash-crater model', 'Reference crater diameter', 4.3, 'm', 'At the reference energy.', 'S14'),
    _c('s14_e_ref_j', 'S14 flash-crater model', 'Reference flash energy', 8.49e4, 'J', '', 'S14'),
    _c('s14_sig_phys', 'S14 flash-crater model', 'Scatter of ln D about the relation', 0.252, '-', '', 'S14'),
    _c('s14_n10', 'S14 flash-crater model', 'New craters >= 10 m per year, whole Moon', 184.0, '1/yr', '', 'S14'),
    _c('s14_n10_sig', 'S14 flash-crater model', 'Uncertainty of that rate (1 sigma)', 46.0, '1/yr', '', 'S14'),
    _c('s14_kw', 'S14 flash-crater model', 'Width of the confirmation curve (in ln D)', 0.15, '-', '', 'S14'),
    _c('s14_archive_yr', 'S14 flash-crater model', 'Years between before- and after-images', 20.0, 'yr',
       'Unrelated new craters accumulate over this time (false pairs).', 'S14'),
    _c('s14_e_img_j', 'S14 flash-crater model', 'Imaging cutoff energy at 0.9 m pixel scale (x 1.0)', 2.03e4, 'J',
       'Multiplied by the design variable "Imaging cutoff".', 'S14'),
    _c('s14_population', 'S14 flash-crater model', 'Population sample size', 400000, 'draws', 'Numerical setting.', 'S14', 1000),
] + [_c(f'scen_{k}_{w}', 'S14 Monte Carlo factor ranges', f'{_SCEN_LABEL[k]}: {lab}', _SCEN_DEF[k][i], '-',
        'Triangular distribution (nominal, pessimistic, optimistic).' if w == 'nom' else '', 'S14 SCEN')
     for k in _SCEN_DEF for i, (w, lab) in enumerate((('nom', 'nominal'), ('pes', 'pessimistic'), ('opt', 'optimistic')))] + [
    _c('rad_refl', 'Crater-camera radiometry', 'Surface reflectance', 0.12, '-', '', 'OTE §4.7, S8'),
    _c('rad_tau_qe', 'Crater-camera radiometry', 'Optics transmission x quantum efficiency', 0.4, '-', '', 'OTE §4.7'),
    _c('rad_eband_wm2', 'Crater-camera radiometry', 'Solar irradiance in band', 185.0, 'W/m2', '', 'OTE §4.7'),
    _c('rad_lam_nm', 'Crater-camera radiometry', 'Photon wavelength for the electron count', 550.0, 'nm', '', 'OTE §4.7'),
    _c('rad_smear_px', 'Crater-camera radiometry', 'Allowed smear during exposure', 0.5, 'px', 'Sets the exposure time.', 'OTE §4.7'),
    _c('sunlit_share', 'Crater imaging capacity', 'Sunlit share of each low orbit', 0.5, '-', 'Agility limit.', 'geometry'),
    _c('proc_kg', 'Mass model details', 'Event-camera processing and bias source', 3.0, 'kg', '', 'S15'),
    _c('dv_corrections_ms', 'Mass model details', 'Corrections and disposal delta-v', 40.0, 'm/s', '', 'S15'),
    _c('dv_margin', 'Mass model details', 'Delta-v margin', 0.10, '-', '', 'S15, ESA'),
    _c('heads_baseline', 'Mass model details', 'Head count inside the S15 bus allocations', 6, 'heads',
       'Power and harness are adjusted from this baseline.', 'S15', 1),
    _c('bus_kg_per_head', 'Mass model details', 'Bus mass change per head (S15 model)', 0.5, 'kg', '', 'S15'),
    _c('margin_payload', 'Mass model details', 'Payload maturity margin', 0.20, '-', 'Also used by the cost model.', 'ESA, SRR'),
    _c('margin_bus', 'Mass model details', 'Bus maturity margin', 0.10, '-', '', 'ESA, SRR'),
    _c('margin_system', 'Mass model details', 'System margin (workbook models)', 0.20, '-', '', 'ESA, MASS1'),
    _c('harness_share', 'Mass model details', 'Harness share of payload + bus (workbook models)', 0.05, '-', '', 'MASS1'),
    _c('prop_residuals', 'Mass model details', 'Propellant residuals (workbook models)', 0.02, '-', '', 'MASS1'),
] + [_c(f's15_bus_{arch}_{k}', 'S15 bus allocations', f'Option {arch.upper()} bus: {k}', v, 'kg', '', 'S15')
     for arch, d in (('a', dict(prop=15, adcs=10, power=13, dh=4, tel=6, thermal=5, harness=6, structure=26)),
                     ('c', dict(prop=9, adcs=8, power=10, dh=4, tel=6, thermal=4, harness=4, structure=16)))
     for k, v in d.items()] + [
    _c('cer_bus_nr_a', 'Cost estimating relations', 'Bus development: a in a m^b', 6.145, '$M', '', 'Arney & Wilhite (AT §4.5)'),
    _c('cer_bus_nr_b', 'Cost estimating relations', 'Bus development: b', 0.55, '-', '', 'Arney & Wilhite'),
    _c('cer_bus_t1_a', 'Cost estimating relations', 'Bus flight unit: a', 0.6977, '$M', '', 'Arney & Wilhite'),
    _c('cer_bus_t1_b', 'Cost estimating relations', 'Bus flight unit: b', 0.662, '-', '', 'Arney & Wilhite'),
    _c('cer_ins_nr_a', 'Cost estimating relations', 'Instrument development: a', 3.284, '$M', '', 'Arney & Wilhite'),
    _c('cer_ins_nr_b', 'Cost estimating relations', 'Instrument development: b', 0.5, '-', '', 'Arney & Wilhite'),
    _c('cer_ins_t1_a', 'Cost estimating relations', 'Instrument flight unit: a', 0.4651, '$M', '', 'Arney & Wilhite'),
    _c('cer_ins_t1_b', 'Cost estimating relations', 'Instrument flight unit: b', 0.7, '-', '', 'Arney & Wilhite'),
    _c('launch_base_musd', 'Cost estimating relations', 'Launch: base price', 0.35, '$M', '', 'AT §4.5'),
    _c('launch_base_kg', 'Cost estimating relations', 'Launch: mass included in the base price', 50.0, 'kg', '', 'AT §4.5'),
    _c('launch_per_kg_musd', 'Cost estimating relations', 'Launch: price per extra kg', 0.007, '$M/kg', '', 'AT §4.5'),
]

# existing assumptions that belong with the constants (likely fixed)
FIXED_KEYS = {'emission_max_deg', 'imager_wavelength_nm', 'keep_low_ref_ms', 'keep_low_ref_km', 'keep_low_exp',
              'head_ref_aperture_mm', 'imager_ref_kg', 'imager_ref_aperture_mm', 'power_kg_per_w', 'image_bits',
              'isp_s', 'learning_curve', 'tracker_ref', 'optics_ref_airy_ratio', 'centroid_floor_px',
              'centroid_cap_px', 'keep_case', 'v_inf_kms', 'head_fixed_kg', 'head_optics_kg', 'alignment_urad',
              'sample_seed', 'warm_starts', 'gate_sensor_cases', 'pair_gates_failures'}
for _d in ASSUMPTIONS:
    _d.setdefault('tier', 'fixed' if _d['key'] in FIXED_KEYS else 'tune')
ASSUMPTIONS = [d for d in ASSUMPTIONS if d['tier'] == 'tune'] + [d for d in ASSUMPTIONS if d['tier'] == 'fixed'] + CONSTANTS

VARIABLES = [
    # --- watch phase and event-camera payload
    dict(key='h1_km', group='Watch orbit and event cameras', label='Watch-orbit altitude', unit='km', type='float',
         min=100, max=30000, value=3000, step=50, arch=['A', 'C+ext', 'C+I'],
         note='Circular polar orbit. Sets coverage, range to the flash and localisation.'),
    dict(key='cols', group='Watch orbit and event cameras', label='Heads along track', unit='', type='int', min=1, max=6,
         value=2, step=1, arch=['A', 'C+ext', 'C+I'], note='Rectangular mosaic, 5 % overlap (S1). Head count = along x across.'),
    dict(key='rows', group='Watch orbit and event cameras', label='Heads across track', unit='', type='int', min=1, max=6,
         value=3, step=1, arch=['A', 'C+ext', 'C+I'], note=''),
    dict(key='orient', group='Watch orbit and event cameras', label='Head long side', unit='', type='choice',
         options=['along-track', 'cross-track'], value='along-track', arch=['A', 'C+ext', 'C+I'],
         note='Which way the 1280-pixel side of every head points.'),
    dict(key='focal_mm', group='Watch orbit and event cameras', label='Event-camera focal length', unit='mm', type='float',
         min=8, max=80, value=16, step=0.5, arch=['A', 'C+ext', 'C+I'], note='Field of view per head and pixel IFOV.'),
    dict(key='aperture_mm', group='Watch orbit and event cameras', label='Event-camera aperture diameter', unit='mm',
         type='float', min=5, max=80, value=16, step=0.5, arch=['A', 'C+ext', 'C+I'],
         note='Flash signal scales with aperture squared. Kept within the f-number limits of the assumptions.'),
    dict(key='watch_years', group='Timeline', label='Observation phase', unit='yr', type='float', min=0.5, max=5.0,
         value=2.5, step=0.1, arch=['A', 'C+ext', 'C+I'],
         note='Time spent watching for flashes. For C+I the watcher watches for the whole mission, so this is also the '
              'mission length (the trade\'s 1xC6+I watches 3.0 yr: 2.5 yr observation phase + 0.5 yr).'),
    dict(key='imaging_years', group='Timeline', label='Crater-imaging phase', unit='yr', type='float', min=0.1,
         max=1.5, value=0.5, step=0.05, arch=['A'], note='Time in the low orbit imaging the flash sites.'),
    dict(key='star_tracker', group='Watch orbit and event cameras', label='Star tracker (optional ADCS trade)', unit='',
         type='choice', options=list(STAR_TRACKERS), value='allocation', arch=['A', 'C+ext', 'C+I'], 
         note='Free by default: trades attitude knowledge against mass and power. Pin it to "allocation" to use the S8 allocation.'),
    dict(key='img_cut', group='Timeline', label='Imaging cutoff (flash energy, relative to S14)', unit='x',
         type='float', min=0.05, max=4.0, value=1.0, step=0.05, arch=['A', 'C+ext', 'C+I'],
         note='Only sites whose flash energy is at least this x the S14 cut (2.03e4 J, scaled with the confirmation '
              'pixel scale) are imaged. The same rule selects the sites, the true pairs and the false pairs. Lower: '
              'more sites, more small craters, more false pairs.'),
    # --- imaging phase and crater camera
    dict(key='h2_km', group='Imaging orbit and crater camera', label='Crater-imaging altitude', unit='km', type='float',
         min=100, max=600, value=300, step=10, arch=['A', 'C+I'],
         note='A: reached by a Hohmann lowering from the watch orbit. C+I: the imager is captured directly into it. Sets GSD, SNR, frame size and delta-v.'),
    dict(key='imager_focal_mm', group='Imaging orbit and crater camera', label='Crater-camera focal length', unit='mm',
         type='float', min=200, max=3000, value=1067, step=10, arch=['A', 'C+I'],
         note='With the detector pitch this sets the IFOV.'),
    dict(key='imager_aperture_mm', group='Imaging orbit and crater camera', label='Crater-camera aperture diameter',
         unit='mm', type='float', min=40, max=400, value=190, step=5, arch=['A', 'C+I'],
         note='Sets diffraction, SNR and camera mass (SMAD scaling).'),
    dict(key='imager_detector', group='Imaging orbit and crater camera', label='Crater-camera detector', unit='',
         type='choice', options=list(DETECTORS), value='GMAX3265', arch=['A', 'C+I'],
         note='Pixel pitch and resolution come together with a real detector (see models/hardware.py).'),
]

# ---------------------------------------------------------------- gates (revised objectives, AT §2.3)
GATES = [
    dict(key='G1', label='MSC-001 minimum: P(>= 40 pairs)', sense='>=', limit=0.95, on=True, unit='probability',
         note='Must hold for every sensor case selected above.', source='AT §2.1, MR-001 [TBR]'),
    dict(key='G2', label='MSC-001 full: P(>= 100 pairs)', sense='>=', limit=0.90, on=True, unit='probability',
         note='', source='AT §2.1'),
    dict(key='REL', label='Probability the spacecraft survives the whole mission', sense='>=', limit=0.90, on=True,
         unit='probability', note='Only applied when failures are a separate gate (assumption "Spacecraft failure in the pair gates"). '
              'For C+I see the assumption "Reliability gate with two spacecraft".',
         source='SYS-001 R = 0.90 over 3.5 yr [TBR]'),
    dict(key='G3', label='MSC-002 minimum: both rate contrasts (nominal sensor)', sense='<=', limit=0.17, on=True,
         unit='1 sigma', note='Equivalent to about 500 detected flashes.', source='AT §2.2, MR-003 [TBR]'),
    dict(key='DATA', label='Watch-phase data volume / downlink capacity', sense='<=', limit=1.0, on=True, unit='x',
         note='(false triggers per day + detected flashes per day) x data per trigger + housekeeping, against the daily '
              'downlink. False triggers come from the moving-texture model for this head count and pixel speed. '
              'Replaces MR-005 (< 1 false trigger per hour).', source='ER, Telemetry assumptions'),
    dict(key='FNUM', label='Optics f-numbers within their limits', sense='<=', limit=1.0, on=True, unit='x',
         note='Largest ratio by which an event-camera or crater-camera f-number limit is exceeded. Only fails when the '
              'variables that could fix it are pinned or at their bounds.', source='assumptions (f-number limits)'),
    dict(key='SNR', label='Imager SNR at the lowest Sun (A, C+I)', sense='>=', limit=None, on=True, unit='-',
         note='Limit taken from the assumption "Minimum imager SNR".', source='OTE (assumed)'),
    dict(key='FRAME', label='Flash error region fits one crater-camera frame (A, C+I: own camera; C+ext: external footprint)', sense='>=', limit=1.0, on=True,
         unit='x', note='Frame short side / 95 % error-region diameter at the edge.', source='OTE §4.5'),
]
# Gates of the trade that are NOT applied, with the reason (shown in the UI).
NOT_APPLIED = [
    dict(key='G4', label='SYS-012 single-point failure', reason='With one spacecraft every failure is a single-point '
         'failure, so G4 fails for all single-spacecraft options. It returns with the multi-spacecraft follow-up. The UI '
         'still reports P(>= 40) after a failure at mid-mission.'),
    dict(key='G6', label='No dependence on an external imaging asset', reason='Applying it removes C+ext by '
         'definition. Shown as a flag only.'),
]


def defaults():
    a = {d['key']: d['value'] for d in ASSUMPTIONS}
    v = {d['key']: dict(free=d.get('default_free', True), min=d.get('min'), max=d.get('max'), value=d['value']) for d in VARIABLES}
    g = {d['key']: dict(on=d['on'], limit=d['limit']) for d in GATES}
    return dict(assumptions=a, variables=v, gates=g, architectures=list(ARCHITECTURES))


def merged(cfg):
    """Fill a partial configuration from the UI with defaults (unknown keys are dropped)."""
    base = defaults()
    cfg = cfg or {}
    for k in base['assumptions']:
        if k in cfg.get('assumptions', {}):
            base['assumptions'][k] = cfg['assumptions'][k]
    for k in base['variables']:
        base['variables'][k].update({kk: vv for kk, vv in cfg.get('variables', {}).get(k, {}).items()
                                     if kk in ('free', 'min', 'max', 'value')})
    for k in base['gates']:
        base['gates'][k].update({kk: vv for kk, vv in cfg.get('gates', {}).get(k, {}).items() if kk in ('on', 'limit')})
    if cfg.get('architectures'):
        base['architectures'] = [a for a in cfg['architectures'] if a in ARCHITECTURES]
    return base


def hazard_per_year(survival_per_year):
    return -math.log(survival_per_year) if survival_per_year < 1 else 0.0
