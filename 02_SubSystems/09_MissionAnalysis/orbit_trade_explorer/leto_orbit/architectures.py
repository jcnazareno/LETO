"""Architectures the optimizer compares.

An architecture says which spacecraft fly, how the craters get imaged and which design variables exist.
kinds lists the spacecraft that fly, one entry per spacecraft; each kind is sized and costed on its own
(models.mass_cost.spacecraft) and the system mass and cost are their sums (models.mass_cost.system), as the
team workbook prescribes for split buses (sheet 03, Note 2).

Routes: 'own' = the watcher lowers and images with its own crater camera; 'dedicated' = a second spacecraft
carries the crater camera in the low orbit from arrival (trade timeline, trade.py); 'ext' = an orbiter outside
the project images the sites. To add the trade's remaining options (several identical watchers, camera-less
extra watchers), add an entry here and extend evaluate.py and models.science.failure_mc for the new timeline;
the optimizer, cache and UI need no change.
"""

ARCHITECTURES = {
    'A': dict(
        id='A', label='A: combined spacecraft',
        description='One spacecraft watches from the high orbit, then lowers its orbit and images the flash sites '
                    'with its own crater camera (S15 Option A; the SRR baseline concept).',
        kinds=['A'], n_watch=1, cameras=1, route='own',
        variables=['h1_km', 'cols', 'rows', 'orient', 'focal_mm', 'aperture_mm', 'watch_years', 'imaging_years', 'img_cut', 'h2_km',
                   'imager_focal_mm', 'imager_aperture_mm', 'imager_detector', 'star_tracker'],
        flags=[]),
    'C+ext': dict(
        id='C+ext', label='C+ext: watcher, external imaging',
        description='One spacecraft without a crater camera only watches. The craters are imaged by an orbiter '
                    'outside the project (S15 Option C; trade option 1xC6+ext).',
        kinds=['C'], n_watch=1, cameras=0, route='ext',
        variables=['h1_km', 'cols', 'rows', 'orient', 'focal_mm', 'aperture_mm', 'watch_years', 'img_cut', 'star_tracker'],
        flags=['Depends on an imaging asset outside the project (trade gate G6, not applied).']),
    'C+I': dict(
        id='C+I', label='C+I: watcher + dedicated imager',
        description='Two spacecraft. A watcher with the event cameras stays in the high orbit for the whole mission '
                    '(no lowering); a dedicated imager with the crater camera is captured directly into the low '
                    'orbit on arrival and images each flash site a fixed lag after its flash (trade option 1xC6+I).',
        kinds=['C', 'I'], n_watch=1, cameras=1, route='dedicated',
        variables=['h1_km', 'cols', 'rows', 'orient', 'focal_mm', 'aperture_mm', 'watch_years', 'img_cut', 'h2_km',
                   'imager_focal_mm', 'imager_aperture_mm', 'imager_detector', 'star_tracker'],
        flags=['Two spacecraft: G4 (single-point failure) is still not applied.',
               'WIP: ' + 'Work in progress (Gordon, 3 Dec 2026): REL for C+I checks each spacecraft on its own, so C+I is held to the same survival test as A. This favours C+I, whose chance of having both spacecraft working is lower. Open: both together, failures inside the pair gates, or splitting R = 0.90 between the two spacecraft (about 0.95 each).']),
}
