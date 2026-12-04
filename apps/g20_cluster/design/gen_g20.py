"""Makes the G20 Cluster layouts (hud/layouts/g20.json, g20_sport.json, g20_eco.json) from bimmer-lab's M view.

M view (hud/layouts/mview.json, design by Asksket / bimmer-lab, MIT) is kept as it is: the two track-shaped scales
with the straight top part, the needles and BMW's red glow, the fuel and oil dials, the oval map window. On top:

- the lit band in the drive mode's colour (Comfort blue, Sport orange, Eco Pro teal; mview "band"),
- under the speed: the camera's speed limit in a red ring and cruise control (where M view had the other unit),
- under the gear: coolant and the four tyre pressures,
- under the map: the board computer's average consumption and the trip, then a chart of the average once a km (g20x),
- Sport only: turbo and a small G-meter at the top, instead of the model badge.

The map window ends a little higher (y 550) so the consumption row and chart fit under it, above the bottom line.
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
            # the map window: a wide rounded rectangle from just right of km/h (x 693) to just left of the gear
            # column (x 1228), top of BMW's map slot (y 110) to just above the consumption row (y 550)
            w['hole'] = [706, 110, 508, 440]
            w['holeOval'] = 0
            w['holeRadius'] = 32
        ws.append(w)

    # one effect layer: the consumption chart and the speed limit ring (shaders.js g20x)
    ws.append({'id': 'g20x', 'type': 'g20x', 'class': 'content', 'z': 4, 'x': 256, 'y': 400, 'w': 984, 'h': 256, 'conn': 1,
               'bars': [800, 592, 320, 50], 'range': [0, 15], 'ring': [300, 436, 32],
               'barColor': [52, 62, 76], 'highColor': [110, 52, 52], 'lastColor': mode['band']})

    # Box widths below fit the longest value each shows, measured with the fonts (tools/audit.py): s_val digits are 28 px
    # and its point 8 ("12.4" is 92 px), s_unit "cruise pausa" 133, "130 km/h" 102, "l/100 km" 95.

    # under the speed (the left scale's inside, clear of the map window): the speed limit in its ring (g20x draws
    # the ring, r 32 round 300, 436: 8 px under the speed line) and cruise control
    ws.append(text('limit', 270, 422, 60, 29, '{{limit}}', 's_unit', 'fg', 'center'))
    ws.append(text('cruise_l', 345, 422, 70, 29, '{{cruiseLc}}', 's_unit', 'dim'))
    ws.append(text('cruise_v', 421, 422, 210, 29, '{{cruiseTxt}}', 's_unit', 'fg', 'left'))

    # under the map window (it ends at y 550): one row with the board computer's average (left) and the trip
    # (right), then the chart in the flat middle of the bottom line (x 792-1128 at y 652), 6 px above it
    ws.append(text('cons_l', 704, 556, 66, 29, 'media', 's_unit', 'dim'))
    ws.append(text('cons_v', 772, 558, 96, 26, '{{consAvg}}', 's_val', 'fg', 'right'))
    ws.append(text('cons_u', 874, 556, 98, 29, 'l/100 km', 's_unit', 'dim'))
    ws.append(text('trip_l', 984, 556, 78, 29, 'viaggio', 's_unit', 'dim'))
    ws.append(text('trip_v', 1062, 558, 116, 26, '{{trip}}', 's_val', 'fg', 'right'))
    ws.append(text('trip_u', 1182, 556, 34, 29, '{{u:distLc}}', 's_unit', 'dim'))

    # under the gear (below BMW's black box, which ends at y 440): coolant, then the tyres front and rear
    ws.append(text('water_l', 1236, 452, 70, 29, 'acqua', 's_unit', 'dim'))
    ws.append(text('water_v', 1310, 454, 90, 26, '{{coolant}}', 's_val', 'fg', 'right'))
    ws.append(text('water_u', 1406, 452, 34, 29, '{{u:temp}}', 's_unit', 'dim'))
    ws.append(text('tyre_l', 1236, 488, 82, 29, 'gomme', 's_unit', 'dim'))
    ws.append(text('tyre_fl', 1320, 490, 70, 26, '{{tyreP:FL}}', 's_val', 'fg', 'right'))
    ws.append(text('tyre_fr', 1404, 490, 70, 26, '{{tyreP:FR}}', 's_val', 'fg', 'right'))
    ws.append(text('tyre_u', 1236, 520, 82, 29, '{{u:pressure}}', 's_unit', 'dim'))
    ws.append(text('tyre_rl', 1320, 522, 70, 26, '{{tyreP:RL}}', 's_val', 'fg', 'right'))
    ws.append(text('tyre_rr', 1404, 522, 70, 26, '{{tyreP:RR}}', 's_val', 'fg', 'right'))

    if mode['sport']:
        # the top middle, clear of the left scale's "330" and of the hood
        ws.append(text('boost_l', 790, 40, 60, 29, 'turbo', 's_unit', 'dim'))
        ws.append(text('boost_v', 856, 42, 96, 26, '{{boost}}', 's_val', 'fg', 'right'))
        ws.append(text('boost_u', 958, 40, 40, 29, '{{u:boostLc}}', 's_unit', 'dim'))
        ws.append({'id': 'gmeter', 'type': 'gmeter', 'class': 'content', 'z': 4, 'x': 1012, 'y': 24, 'w': 116, 'h': 116, 'conn': 1})
    lay['widgets'] = ws
    out = os.path.join(LAYOUTS, key + '.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(lay, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print('wrote', os.path.relpath(out), len(ws), 'widgets')


if __name__ == '__main__':
    for k, m in MODES.items():
        build(k, m)
