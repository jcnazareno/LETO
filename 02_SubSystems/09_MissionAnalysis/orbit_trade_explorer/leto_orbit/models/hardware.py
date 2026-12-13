"""Discrete hardware catalogues used as design choices.

Crater-camera detectors: pixel pitch and format come together in real parts, so the detector is one discrete
choice and the focal length (free) sets the IFOV = pitch / focal length. Values are the manufacturers' nominal
format and pitch [TBR: re-check against the current datasheets before a design freeze].
"""

DETECTORS = {
    'GMAX3265':     dict(label='Gpixel GMAX3265 (65 MP, TriScape200 detector)', pitch_um=3.2, nx=9344, ny=7000,
                         source='Gpixel GMAX3265 product page; TriScape200 older datasheet'),
    'IMX455':       dict(label='Sony IMX455 (61 MP)', pitch_um=3.76, nx=9576, ny=6388, source='Sony IMX455 datasheet'),
    'CMV12000':     dict(label='ams CMV12000 (12 MP)', pitch_um=5.5, nx=4096, ny=3072, source='ams CMV12000 datasheet'),
    'CMV4000':      dict(label='ams CMV4000 (4 MP)', pitch_um=5.5, nx=2048, ny=2048, source='ams CMV4000 datasheet'),
    'GMAX0505':     dict(label='Gpixel GMAX0505 (5 MP, small pixel)', pitch_um=2.5, nx=2448, ny=2048,
                         source='Gpixel GMAX0505 datasheet'),
    'GSENSE400BSI': dict(label='Gpixel GSENSE400BSI (4 MP, large pixel)', pitch_um=11.0, nx=2048, ny=2048,
                         source='Gpixel GSENSE400BSI datasheet'),
    'GMAX32152':    dict(label='Gpixel GMAX32152 (151 MP)', pitch_um=3.2, nx=14192, ny=10640,
                         source='Gpixel GMAX32152 product page'),
    'IMX411':       dict(label='Sony IMX411 (151 MP)', pitch_um=3.76, nx=14304, ny=10748, source='Sony IMX411 product brief'),
    'IMX461':       dict(label='Sony IMX461 (102 MP)', pitch_um=3.76, nx=11664, ny=8750, source='Sony IMX461 product brief'),
    'CMV50000':     dict(label='ams CMV50000 (48 MP)', pitch_um=4.6, nx=7920, ny=6004, source='ams CMV50000 datasheet'),
    'IMX571':       dict(label='Sony IMX571 (26 MP)', pitch_um=3.76, nx=6244, ny=4168, source='Sony IMX571 product brief'),
    'GSENSE2020BSI': dict(label='Gpixel GSENSE2020BSI (4 MP, 6.5 um)', pitch_um=6.5, nx=2048, ny=2048,
                          source='Gpixel GSENSE2020BSI datasheet'),
    'GSENSE6060BSI': dict(label='Gpixel GSENSE6060BSI (38 MP, 10 um)', pitch_um=10.0, nx=6144, ny=6144,
                          source='Gpixel GSENSE6060BSI datasheet'),
}


def smad_scale(aperture, ref_aperture, ref_mass):
    """SMAD 3rd ed. §9.5 (Eqs. 9-15/9-16): W = K R^3 W_ref, R = A / A_ref, K = 2 when R < 0.5, else 1."""
    R = aperture / ref_aperture
    K = 2.0 if R < 0.5 else 1.0
    return K * R**3 * ref_mass


# Star trackers for the optional attitude-knowledge trade. 1-sigma cross-boresight accuracy (low rate, noise; bias is
# treated as calibrated), mass incl. electronics and baffle, average power. Sources: manufacturer datasheets
# (README, "Star trackers"); 'derived' = RSS of the datasheet's 3-sigma terms / 3.
ARCSEC = 4.8481368          # urad
STAR_TRACKERS = {
    'allocation': dict(label='No unit chosen: use the attitude-knowledge allocation', cross_arcsec=None, mass_kg=None,
                       power_w=None, heritage='S8 allocation (48 urad incl. boresight)', source='S8'),
    'ST-16RT2':   dict(label='Rocket Lab ST-16RT2', cross_arcsec=5.0, mass_kg=0.243, power_w=0.5,
                       heritage='164 units on orbit since 2013', source='rocketlabcorp.com ST-16RT2 datasheet v4.1'),
    'Auriga':     dict(label='Sodern Auriga', cross_arcsec=5.2, mass_kg=0.57, power_w=2.9,
                       heritage='>1500 units since 2019 (LEO/GEO)', source='Sodern AURIGA datasheet (derived 1-sigma)'),
    'NST':        dict(label='Blue Canyon NST (Gen 3)', cross_arcsec=1.0, mass_kg=0.35, power_w=1.5,
                       heritage='flown in XACT units on Lunar Flashlight, Lunar IceCube', source='BCT NST datasheet 2025'),
    'T1':         dict(label='Terma T1', cross_arcsec=1.1, mass_kg=1.09, power_w=3.3, heritage='TRL 9 parts',
                       source='Terma T1 datasheet (derived 1-sigma)'),
    'ASTRO APS':  dict(label='Jena-Optronik ASTRO APS', cross_arcsec=1.0, mass_kg=2.0, power_w=6.0,
                       heritage='Alphasat, Orion Artemis I (lunar)', source='Jena-Optronik ASTRO APS datasheet'),
}
