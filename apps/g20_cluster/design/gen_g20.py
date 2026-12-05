"""Makes the G20 Cluster layouts (hud/layouts/g20.json, g20_sport.json, g20_eco.json) from bimmer-lab's M view.

M view (hud/layouts/mview.json, design by Asksket / bimmer-lab, MIT) is kept as it is: the two track-shaped scales
with the straight top part, the needles and BMW's red glow, the fuel and oil dials, the oval map window. On top:

- the lit band in the drive mode's colour (Comfort blue, Sport orange, Eco Pro teal; mview "band"),
- under the speed: the camera's speed limit in a red ring and cruise control (where M view had the other unit),
- right of the gear: the trip and the board computer's average consumption; under the gear: coolant,
- under the speed: a chart of the average once a km (g20x),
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

DROP = {'speed2', 'speed2_unit', 'mstripe', 'badge'}         # the other unit's speed and the M stripes


def text(id_, x, y, w, h, t, font, color='fg', align='left', **kw):
    d = {'id': id_, 'type': 'text', 'z': 6, 'x': x, 'y': y, 'w': w, 'h': h, 'text': t, 'font': font, 'color': color, 'align': align}
    d.update(kw)
    return d


SPEED_MAX, SPEED_STEP = 260, 20       # the speed scale: 0-260 km/h, a number every 20 (a mark every 10)
PACK_WASTE = 1.6
RPM_MAX = 7000                         # the rev scale: 0-7, a mark every 500 rpm


def path_points(mv):
    """M view's left scale line as (point, inward normal, arc length) samples, the way shaders.js walks it."""
    import math
    pts, arcs, out, acc = mv['path'], mv.get('arcs') or [], [], 0.0
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        g = arcs[i] if i < len(arcs) else None
        if g and g[2]:
            cx, cy, r, sw = g
            a0 = math.atan2(a[1] - cy, a[0] - cx)
            n = 60
            for k in range(n):
                ang = a0 + sw * k / n
                p = (cx + r * math.cos(ang), cy + r * math.sin(ang))
                tx, ty = -math.sin(ang) * (1 if sw > 0 else -1), math.cos(ang) * (1 if sw > 0 else -1)
                out.append((p, (tx, ty), acc + abs(sw) * r * k / n))
            acc += abs(sw) * r
        else:
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            n = max(1, int(L / 4))
            for k in range(n):
                f = k / n
                out.append(((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f), ((b[0] - a[0]) / L, (b[1] - a[1]) / L), acc + L * f))
            acc += L
    return out


def point_at(samples, s, inward):
    """The point `inward` px inside the line at arc length s (the shader's sd > 0 side: t.x*d.y - t.y*d.x > 0)."""
    best = min(samples, key=lambda q: abs(q[2] - s))
    (x, y), (tx, ty), _ = best
    return x - ty * inward, y + tx * inward


def scale_labels(mv, base_widgets):
    """New km/h and rpm numbers placed where M view's own were, measured off its 0 and top labels."""
    import math
    samples = path_points(mv)
    s0, s1 = mv['scale']
    byid = {w['id']: w for w in base_widgets}
    ref0, ref1 = byid['spd_km0'], byid['spd_km11']
    c0 = (ref0['x'] + ref0['w'] / 2, ref0['y'] + ref0['h'] / 2)
    c1 = (ref1['x'] + ref1['w'] / 2, ref1['y'] + ref1['h'] / 2)
    # the inward distance that puts the computed centres on M view's own two labels
    d = min(range(20, 90), key=lambda k: math.dist(point_at(samples, s0, k), c0) + math.dist(point_at(samples, s1, k), c1))
    tmpl = dict(ref0)
    out = []
    n = SPEED_MAX // SPEED_STEP
    for i in range(n + 1):
        x, y = point_at(samples, s0 + (s1 - s0) * i / n, d)
        out.append(dict(tmpl, id='spd_km%d' % i, text=str(i * SPEED_STEP), x=round(x - tmpl['w'] / 2), y=round(y - tmpl['h'] / 2)))
    rt = dict(byid['rpm0'])
    for i in range(RPM_MAX // 1000 + 1):
        x, y = point_at(samples, s0 + (s1 - s0) * i * 1000 / RPM_MAX, d)
        out.append(dict(rt, id='rpm%d' % i, text=str(i), x=round(1920 - x - rt['w'] / 2), y=round(y - rt['h'] / 2)))
    return out


def build(key, mode):
    base = json.load(open(os.path.join(LAYOUTS, 'mview.json'), encoding='utf-8'))
    lay = copy.deepcopy(base)
    lay['name'] = mode['name']
    lay['_about'] = ('G20 Cluster, made by design/gen_g20.py from M view (mview.json): ' + __doc__.split('\n\n')[1].replace('\n', ' ')).strip()
    ws = []
    mv0 = next(w for w in lay['widgets'] if w['type'] == 'mview')
    new_scale = scale_labels(mv0, lay['widgets'])
    for w in lay['widgets']:
        if w['id'] in DROP:
            continue
        if w['type'] == 'text' and (w['id'].startswith('spd_km') or w['id'].startswith('rpm') and w['id'][3:].isdigit()):
            if w['id'] in ('spd_km0', 'rpm0'):
                ws.extend(x for x in new_scale if x['id'].startswith('spd_km' if w['id'] == 'spd_km0' else 'rpm'))
            continue
        if w['type'] == 'mview':
            w['band'] = mode['band']
            # the map window: a wide rounded rectangle from just right of km/h (x 693) to just left of the gear
            # column (x 1228), top of BMW's map slot (y 110) to just above the consumption row (y 550)
            # the map window: wide, its edge fading into the black over 100 px, out to where the speed (right
            # edge x ~690) and the gear (x 1270) are read; fully shown x 700-1220, y 200-500
            w['hole'] = [600, 100, 720, 500]           # down to y 600: nothing under the map now
            w['holeOval'] = -100
            w['holeRadius'] = 60
            # 0-260 km/h with a number every 20 and a mark every 10; 0-7000 rpm with a mark every 500
            w['speedMax'] = SPEED_MAX
            w['rpmMax'] = RPM_MAX
            w['ticks'] = [SPEED_MAX // SPEED_STEP, 2, RPM_MAX // 1000, 2]
        ws.append(w)

    # Layout (G20 Cluster 0.1.7): few things, each with room round it
    #   left scale, under the speed: the speed limit ring with cruise control beside it, then coolant
    #   right of the gear (where BMW's black box shows only until the first gear change): the trip, km and time
    #   right scale, under the gear: the consumption block, instant and average, the chart of the last 20 km under
    #   the middle: the map alone, down to the bottom line
    # Fonts (ink heights measured from the atlases): labels in s_label, BMW's capitals (22 px), values in s_val (digits
    # 22 px), units in s_unit (18 px capitals). Box widths fit the longest value each shows (tools/audit.py).

    # one effect layer: the consumption chart (right) and the speed limit ring (left) (shaders.js g20x)
    ws.append({'id': 'g20x', 'type': 'g20x', 'class': 'content', 'z': 4, 'x': 256, 'y': 400, 'w': 1440, 'h': 160, 'conn': 1,
               'bars': [1240, 528, 300, 28], 'range': [0, 15], 'ring': [306, 452, 34],
               'barColor': [52, 62, 76], 'highColor': [110, 52, 52], 'lastColor': mode['band']})

    # under the speed: the speed limit in its ring (g20x draws it, r 34 round 306, 452), cruise control beside it
    ws.append(text('limit', 276, 438, 60, 29, '{{limit}}', 's_unit', 'fg', 'center'))
    ws.append(text('cruise_l', 360, 422, 120, 29, '{{cruiseUc}}', 's_label', 'dim'))
    ws.append(text('cruise_v', 360, 454, 200, 29, '{{cruiseTxt}}', 's_unit', 'fg', 'left'))
    # then coolant
    ws.append(text('water_l', 276, 506, 96, 29, 'ACQUA', 's_label', 'dim'))
    ws.append(text('water_v', 376, 508, 84, 26, '{{coolant}}', 's_val', 'fg', 'right'))
    ws.append(text('water_u', 466, 506, 34, 29, '{{u:temp}}', 's_unit', 'dim'))

    # right of the gear: the trip, its km over its driving time
    ws.append(text('trip_l', 1440, 294, 120, 29, 'VIAGGIO', 's_label', 'dim'))
    ws.append(text('trip_v', 1420, 330, 112, 26, '{{trip}}', 's_val', 'fg', 'right'))
    ws.append(text('trip_u', 1540, 328, 40, 29, '{{u:distLc}}', 's_unit', 'dim'))
    ws.append(text('trip_tv', 1408, 364, 124, 26, '{{tripTime}}', 's_val', 'fg', 'right'))
    ws.append(text('trip_tu', 1540, 362, 40, 29, 'h', 's_unit', 'dim'))

    # under the gear: the consumption block, instant over average, the chart of the last 20 km under them
    ws.append(text('cons_nl', 1236, 456, 120, 29, 'ADESSO', 's_label', 'dim'))
    ws.append(text('cons_nv', 1350, 458, 96, 26, '{{consNow}}', 's_val', 'fg', 'right'))
    ws.append(text('cons_nu', 1454, 456, 98, 29, 'l/100 km', 's_unit', 'dim'))
    ws.append(text('cons_al', 1236, 490, 120, 29, 'MEDIA', 's_label', 'dim'))
    ws.append(text('cons_av', 1350, 492, 96, 26, '{{consAvg}}', 's_val', 'fg', 'right'))
    ws.append(text('cons_au', 1454, 490, 98, 29, 'l/100 km', 's_unit', 'dim'))
    ws.append(text('cons_cu', 1552, 526, 70, 29, '20 km', 's_unit', 'dim'))

    # now playing (HmiMediaState), in the top middle between the scales' top lines (x 742 / 1178) and above the map
    # window (y 110); empty while nothing plays. Sport: one line under turbo, the G-meter keeps its place
    if not mode['sport']:
        ws.append(text('song', 760, 24, 400, 42, '{{g20Title}}', 'v_title', 'fg', 'center', ellipsis=True))
        ws.append(text('artist', 760, 71, 400, 31, '{{g20Artist}}', 'v_artist', 'dim', 'center', ellipsis=True))
    else:
        ws.append(text('song', 784, 72, 220, 31, '{{g20Title}}', 'v_artist', 'fg', 'left', ellipsis=True))

    if mode['sport']:
        # the top middle, clear of the left scale's "330" and of the hood
        ws.append(text('boost_l', 770, 34, 80, 29, 'TURBO', 's_label', 'dim'))
        ws.append(text('boost_v', 856, 36, 96, 26, '{{boost}}', 's_val', 'fg', 'right'))
        ws.append(text('boost_u', 958, 34, 40, 29, '{{u:boostLc}}', 's_unit', 'dim'))
        ws.append({'id': 'gmeter', 'type': 'gmeter', 'class': 'content', 'z': 4, 'x': 1012, 'y': 24, 'w': 116, 'h': 116, 'conn': 1})
    # the left scale's texts on their own connection (8 layers each), so the texts pack into small sheets and the
    # theme stays well inside cluster-render's 16 MiB of pixel memory
    left = ('spd_', 'speed', 'limit', 'cruise', 'water')
    for w in ws:
        if w['type'] in ('text', 'icon') and w['id'].startswith(left):
            w['conn'] = 2
    lay['widgets'] = ws
    out = os.path.join(LAYOUTS, key + '.json')
    with open(out, 'w', encoding='utf-8') as f:
        json.dump(lay, f, indent=1, ensure_ascii=False)
        f.write('\n')
    print('wrote', os.path.relpath(out), len(ws), 'widgets')


if __name__ == '__main__':
    for k, m in MODES.items():
        build(k, m)
