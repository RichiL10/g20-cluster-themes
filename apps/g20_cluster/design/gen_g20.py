"""Makes the G20 Cluster layouts (hud/layouts/g20.json, g20_sport.json, g20_eco.json) from bimmer-lab's M view.

M view (hud/layouts/mview.json, design by Asksket / bimmer-lab, MIT) is kept as it is: the two track-shaped scales
with the straight top part, the needles and BMW's red glow, the fuel and oil dials, the oval map window. On top:

- the lit band in the drive mode's colour (Comfort blue, Sport orange, Eco Pro teal; mview "band"),
- under the speed: the camera's speed limit in a red ring and cruise control (where M view had the other unit),
- under the gear: coolant and the four tyre pressures,
- under the map: the board computer's average consumption, the trip, and a chart of the average once a km (g20x),
- Sport only: turbo and a small G-meter at the top, instead of the model badge.

The map window ends a little higher (y 580) so the consumption row fits under it, above BMW's bottom strip.
Run from the repository root: python apps/g20_cluster/design/gen_g20.py
"""
import copy
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
LAYOUTS = os.path.join(HERE, '..', 'hud', 'layouts')

MODES = {
    'g20': {'name': 'G20', 'band': [90, 200, 255], 'sport': False},
    'g20_sport': {'name': 'G20 Sport', 'band': [255, 106, 61], 'sport': True},
    'g20_eco': {'name': 'G20 Eco Pro', 'band': [61, 220, 192], 'sport': False},
}

DROP = {'speed2', 'speed2_unit', 'mstripe'}         # the other unit's speed and the M stripes


def text(id_, x, y, w, h, t, font, color='fg', align='left', **kw):
    d = {'id': id_, 'type': 'text', 'z': 6, 'x': x, 'y': y, 'w': w, 'h': h, 'text': t, 'font': font, 'color': color, 'align': align}
    d.update(kw)
    return d


def build(key, mode):
    base = json.load(open(os.path.join(LAYOUTS, 'mview.json'), encoding='utf-8'))
    lay = copy.deepcopy(base)
    lay['name'] = mode['name']
    lay['_about'] = ('G20 Cluster, made by design/gen_g20.py from M view (mview.json): ' + __doc__.split('\n\n')[1].replace('\n', ' ')).strip()
    ws = []
    for w in lay['widgets']:
        if w['id'] in DROP:
            continue
        if w['id'] == 'badge' and mode['sport']:
            continue                                   # Sport: turbo and the G-meter take the top middle
        if w['type'] == 'mview':
            w['band'] = mode['band']
            w['hole'] = [660, 110, 600, 470]           # the map window, bottom at y 580
        ws.append(w)

    # one effect layer: the consumption chart and the speed limit ring (shaders.js g20x)
    ws.append({'id': 'g20x', 'type': 'g20x', 'class': 'content', 'z': 4, 'x': 280, 'y': 400, 'w': 960, 'h': 256, 'conn': 1,
               'bars': [880, 596, 240, 48], 'range': [0, 15], 'ring': [330, 433, 31],
               'barColor': [52, 62, 76], 'highColor': [110, 52, 52], 'lastColor': mode['band']})

    # under the speed: the speed limit (its ring is g20x's) and cruise control
    ws.append(text('limit', 300, 420, 60, 27, '{{limit}}', 's_scale', 'fg', 'center'))
    ws.append(text('cruise_l', 372, 420, 96, 29, '{{cruiseLc}}', 's_unit', 'dim'))
    ws.append(text('cruise_v', 470, 420, 160, 29, '{{cruiseTxt}}', 's_unit', 'fg', 'right'))

    # under the gear: coolant and the tyres
    ws.append(text('water_l', 1228, 466, 80, 29, 'acqua', 's_unit', 'dim'))
    ws.append(text('water_v', 1316, 468, 56, 26, '{{coolant}}', 's_val', 'fg', 'right'))
    ws.append(text('water_u', 1376, 466, 40, 29, '{{u:temp}}', 's_unit', 'dim'))
    ws.append(text('tyre_l', 1228, 504, 80, 29, 'gomme', 's_unit', 'dim'))
    ws.append(text('tyre_fl', 1316, 506, 52, 26, '{{tyreP:FL}}', 's_val', 'fg', 'right'))
    ws.append(text('tyre_fr', 1384, 506, 52, 26, '{{tyreP:FR}}', 's_val', 'fg', 'right'))
    ws.append(text('tyre_u', 1228, 534, 80, 29, '{{u:pressure}}', 's_unit', 'dim'))
    ws.append(text('tyre_rl', 1316, 536, 52, 26, '{{tyreP:RL}}', 's_val', 'fg', 'right'))
    ws.append(text('tyre_rr', 1384, 536, 52, 26, '{{tyreP:RR}}', 's_val', 'fg', 'right'))

    # under the map: the average, the trip and the chart's caption
    ws.append(text('cons_l', 690, 590, 90, 29, 'media', 's_unit', 'dim'))
    ws.append(text('cons_v', 780, 592, 56, 26, '{{consAvg}}', 's_val', 'fg', 'right'))
    ws.append(text('cons_u', 842, 590, 56, 29, 'l/100', 's_unit', 'dim'))
    ws.append(text('trip_l', 690, 620, 90, 29, 'viaggio', 's_unit', 'dim'))
    ws.append(text('trip_v', 780, 622, 56, 26, '{{trip}}', 's_val', 'fg', 'right'))
    ws.append(text('trip_u', 842, 620, 56, 29, '{{u:distLc}}', 's_unit', 'dim'))

    if mode['sport']:
        ws.append(text('boost_l', 800, 40, 70, 29, 'turbo', 's_unit', 'dim'))
        ws.append(text('boost_v', 872, 42, 64, 26, '{{boost}}', 's_val', 'fg', 'right'))
        ws.append(text('boost_u', 940, 40, 44, 29, '{{u:boostLc}}', 's_unit', 'dim'))
        ws.append({'id': 'gmeter', 'type': 'gmeter', 'class': 'content', 'z': 4, 'x': 1000, 'y': 14, 'w': 120, 'h': 120, 'conn': 1})
    lay['widgets'] = ws
    out = os.path.join(LAYOUTS, key + '.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(lay, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print('wrote', os.path.relpath(out), len(ws), 'widgets')


if __name__ == '__main__':
    for k, m in MODES.items():
        build(k, m)
