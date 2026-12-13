"""Own-camera throughput limited by daily downlink and pointing capacity."""


def capacity(img, loc_edge_km, years, a):
    pixels = img['nx'] * img['ny']
    if a['imaging_crop'].startswith('crop'):
        side_m = 2000 * loc_edge_km * a['crop_margin']
        pixels = min(pixels, (side_m / img['gsd_m']) ** 2)
    mbit_per_site = pixels * a['image_bits_per_site_pixel'] / 1e6
    days = years * 365.25
    n_data = days * 1000 * a['downlink_gbit_day'] / mbit_per_site
    n_agility = days * a['imaging_sites_per_day']
    total = min(n_data, n_agility)
    return total, dict(capacity=total, n_data=n_data, n_agility=n_agility, mbit_per_site=mbit_per_site,
                       limit='data volume' if n_data <= n_agility else 'pointing allocation')
