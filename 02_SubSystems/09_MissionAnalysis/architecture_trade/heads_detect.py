"""Detection tables for more, longer-focal-length heads (2 Dec 2026, head-count question).

At 3000 km the visible dark cap (38.8 deg) is already filled by 15 x 25 mm heads (3 x 5 mosaic), so more heads
only help with longer lenses at f/1: each head sees less, but its larger aperture collects more flash light
while the background per pixel stays the same. Cases (IMX636 6.22 x 3.50 mm sensor):
  35 mm: 10.2 x 5.7 deg per head -> 4 x 7 = 28 heads;   50 mm: 7.1 x 4.0 deg -> 6 x 10 = 60 heads.
The rev-5 nominal/pessimistic and measured (m636) sensor parameters are reused with the new aperture and head
count (false-alarm budget over all heads). Output: data/event_response_heads.json (this folder).
Run: python heads_detect.py <case> [<case> ...]   (cases below; a few minutes to hours per case)
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'supporting_studies' / 'analysis' / 'flash_crater_models'))
import event_response as E  # noqa: E402

NEW = {}
for f, n in ((35, 28), (50, 60)):
    for base in ('nominal', 'pessimistic', 'm636'):
        NEW[f'{base}_{f}mm'] = dict(E.SENSORS[base], ap_m=f / 1000, n_heads=n)
E.SENSORS.update(NEW)


def save_json(name, obj):
    (HERE / 'data' / name.replace('event_response', 'event_response_heads')).write_text(json.dumps(obj, indent=1, default=float))


E.save_json = save_json

if __name__ == '__main__':
    names = sys.argv[1:] or list(NEW)
    for nm in names:
        E.main([nm], tag='_' + nm)
