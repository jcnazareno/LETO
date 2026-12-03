"""Architectures the optimizer compares.

An architecture says which spacecraft fly, how the craters get imaged and which design variables exist. Only the
single-spacecraft options are active. To add the trade's other options later (several identical watchers,
a dedicated imager, camera-less extra watchers), add an entry here with n_watch / cameras / route and extend
evaluate.timeline() and models.mass_cost.spacecraft() for the new spacecraft kind; the optimizer, cache and UI
need no change.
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
}
