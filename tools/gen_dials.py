"""
gen_dials.py - writes the dial themes drawn by the "pdash" shader (shared/shaders.js) for Cluster Themes on iDrive 7:

    Heritage       apps/cluster_themes/hud/layouts/heritage.json  F80 M3 dials, fuel / oil sub-gauges, hybrid battery and power

    python3 tools/gen_dials.py            # from the repo root; edit this file, not the JSON

Colours are the themes "heritage" and "heritage_night" in shared/hud_themes.js. Every dial is one shader layer (the bands,
glow, ticks, red zone, bezels and the M stripe), the numbers are text widgets on top. Kept clear of the hood line at the
top corners, the driver camera notch, and the seat-belt light; BMW paints its own solid black gear box at x 1406-1597,
y 342-419, so the twin-dial themes centre their right dial on it and BMW's gear letter shows in the middle of the dial.
"""
import json
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'apps', 'cluster_themes', 'hud', 'layouts')
FONT_H = {'scale': 26, 'b_val': 45, 'b_unit': 29, 'small': 45, 'c_speed': 112, 'c_val': 55, 'r_label': 30, 'y_gear': 222, 's_scale': 27, 'b_scale': 18, 'm_label': 21,
          's_hero': 115, 'n_gear': 83, 'head': 27, 'b_val': 45, 'm_speed': 66, 'm_gl': 23}
GEARBOX = (1406, 342, 1597, 419)
GB_C = ((GEARBOX[0] + GEARBOX[2]) // 2, (GEARBOX[1] + GEARBOX[3]) // 2)      # 1501, 380
SPEED_MARKS = 9                         # shared/hud.js SPEED_SCALE: 9 labels, {{spd:0}} .. {{spd:8}}


def text(id_, x, y, w, txt, font, color='fg', align='center', **kw):
    d = {'id': id_, 'type': 'text', 'z': 5, 'x': int(round(x)), 'y': int(round(y)), 'w': int(w), 'h': FONT_H[font],
         'text': txt, 'font': font, 'color': color, 'align': align, 'conn': 1}
    d.update(kw)
    return d


def ctext(id_, cx, cy, w, txt, font, color='fg', **kw):
    """Text centred on (cx, cy)."""
    return text(id_, cx - w / 2, cy - FONT_H[font] / 2, w, txt, font, color, 'center', **kw)


def fill(id_, x, y, w, h, color='bg', z=0, **kw):
    d = {'id': id_, 'type': 'fill', 'class': 'content', 'z': z, 'x': x, 'y': y, 'w': w, 'h': h, 'color': color}
    d.update(kw)
    return d


def meter(id_, x, y, w, h, signal, mn, mx, colors, at, segments=30, gap=3, **kw):
    d = {'id': id_, 'type': 'meter', 'class': 'content', 'z': 2, 'x': x, 'y': y, 'w': w, 'h': h, 'signal': signal,
         'min': mn, 'max': mx, 'segments': segments, 'gap': gap, 'colors': colors, 'at': at, 'conn': 2}
    d.update(kw)
    return d


def dial(cx, cy, r, signal, colors, start=225, sweep=270, band=24, ticks=40, major=5, **kw):
    d = {'cx': cx, 'cy': cy, 'r': r, 'band': band, 'start': start, 'sweep': sweep, 'ticks': ticks, 'major': major,
         'signal': signal, 'colors': colors}
    d.update(kw)
    return d


def pdash(dials, stripe=None, id_='dash', rect=(0, 0, 1920, 660), **kw):
    d = {'id': id_, 'type': 'pdash', 'class': 'content', 'z': 1, 'x': rect[0], 'y': rect[1], 'w': rect[2], 'h': rect[3],
         'dials': dials, 'color': 'bg', 'conn': 0}
    if stripe:
        d['stripe'] = stripe
    d.update(kw)
    return d


def labels(prefix, d, texts, font, color='dim', inset=64, red_from=None):
    """The scale's numbers round a dial, evenly spread over its sweep, inset px inside the outer edge."""
    out, n = [], len(texts)
    R = d['r'] - d['band'] - inset
    for i, t in enumerate(texts):
        a = math.radians(d['start'] + d['sweep'] * i / (n - 1))
        x, y = d['cx'] + R * math.sin(a), d['cy'] - R * math.cos(a)
        c = 'hot' if red_from is not None and i >= red_from else color
        out.append(ctext('%s%d' % (prefix, i), x, y, 110, t, font, c))
    return out


def strip():
    """The bottom row (as Cruise): clock, fuel range, outside temperature; BMW's own gear letter left uncovered."""
    return [
        fill('strip_cover_l', 0, 660, 1380, 60, stripRow='l'),
        fill('strip_cover_r', 1460, 660, 460, 60, stripRow='r'),
        text('strip_time', 184, 660, 146, '{{time}}', 'c_val', align='right', z=3, stripRow='l'),
        text('strip_ampm', 336, 689, 32, '{{ampm}}', 'r_label', 'dim', 'left', z=3, stripRow='l'),
        text('strip_range', 862, 660, 128, '{{range}}', 'c_val', align='right', z=3, stripRow='l'),
        text('strip_range_u', 996, 689, 32, '{{u:dist}}', 'r_label', 'dim', 'left', z=3, stripRow='l'),
        text('strip_out', 1668, 660, 88, '{{ambientN}}', 'c_val', align='right', z=3, stripRow='r'),
        text('strip_out_u', 1762, 689, 25, '{{u:temp}}', 'r_label', 'dim', 'left', z=3, stripRow='r'),
    ]


def readout(prefix, x, y, head, val, unit, head_color='dim', w=190, font='c_val'):
    """A small label over a number with its unit, left-aligned at x."""
    return [text(prefix + '_h', x, y, w, head, 'm_label', head_color, 'left', spacing=2),
            text(prefix, x, y + 28, 120, val, font, 'fg', 'right'),
            text(prefix + '_u', x + 126, y + 28 + FONT_H[font] - 34, 70, unit, 'r_label', 'dim', 'left')]


def heritage():
    """Heritage (v3, Dec 2026): an F80 M3's cluster (2015) for the 330e, pared back. Two big chrome-ringed dials that
    touch in the middle; the speedo carries the digital speed over its hub and the fuel gauge in its lower face, the tach
    the M stripe, the drive mode and the oil temperature in its lower face. Outboard, the plug-in hybrid's two gauges:
    the high-voltage battery (lit in BMW i blue, the electric range under it) and the eDrive power meter (CHG / 0 / PWR,
    ENGINE ON / OFF). No gear (BMW shows its own letter), no trip boxes, no status pill: a warning shows over the dials
    only while something is wrong. Clock, range and outside temperature along the bottom."""
    r, cy = 255, 330
    scx, tcx = 960 - r, 960 + r                   # the two dials touch in the middle
    big = dict(start=230, sweep=260, band=0, bandW=6, needle=True, face=True, glow=0.0, tickScale=0.9)
    sub = dict(start=240, sweep=240, band=0, bandW=4, needle=True, face=False, glow=0.0, bezel=False, tickScale=0.45)
    out = dict(start=240, sweep=240, bandW=5, needle=True, face=True, tickScale=0.55)
    spd = dial(scx, cy, r, 'speed', ['fg', 'fg', 'fg'], ticks=28, major=2, linear=True, max=280, **big)
    tach = dial(tcx, cy, r, 'rpm', ['fg', 'fg', 'fg'], ticks=35, major=5, max=7000, redW=16, coldRed=True, **big)
    # in the big dials' lower faces, as on the F80: fuel in the speedo, oil temperature in the tach
    sy, sr = cy + 122, 66
    fuel = dial(scx, sy, sr, 'fuel', ['fg', 'fg', 'fg'], ticks=8, major=4, min=0, max=1, **dict(sub, band=1, bandW=3, low=0.10))
    oil = dial(tcx, sy, sr, 'oil', ['fg', 'fg', 'fg'], ticks=10, major=5, min=70, max=170, red=150, **sub)
    # outboard: the hybrid battery (a lit i-blue band filling to the charge) and the eDrive power meter
    ocx, ocy, orr = 250, 400, 116
    hv = dial(ocx, ocy, orr, 'hvSoc', ['evlo', 'ev', 'ev'], ticks=8, major=4, min=0, max=100, band=1, glow=0.35, low=15, **out)
    pwr = dial(1920 - ocx, ocy, orr, 'hvKw', ['fg', 'fg', 'fg'], ticks=12, major=4, min=-40, max=80, band=0, glow=0.0, **out)
    w = [fill('bg', 0, 0, 1920, 660),
         pdash([hv, spd, fuel], id_='dash_l', rect=(0, 40, 960, 620), needleColor='needle', faceColor='panel', tickColor='fg',
               trackColor='track'),
         pdash([tach, pwr, oil], id_='dash_r', rect=(960, 40, 960, 620), needleColor='needle', faceColor='panel',
               tickColor='fg', stripe=[tcx - 36, cy - 140, 72, 12])]
    # the big scales: numerals inside the ticks
    w += labels('spd_l', spd, [str(v) for v in range(0, 281, 20)], 'scale', 'fg', inset=60)
    w += labels('rpm_l', tach, [str(i) for i in range(8)], 'b_val', 'fg', inset=66)
    # speedo face: the speed in numbers over the hub
    w += [ctext('speed', scx, cy - 112, 180, '{{speed}}', 'c_val', 'fg', conn=2),
          ctext('spd_u', scx, cy - 70, 120, 'km/h', 'r_label', 'dim')]
    # tach face: the M stripe (in the shader), 1/min x 1000 and the drive mode
    w += [ctext('rpm_u', tcx, cy - 100, 200, '1/min x 1000', 'r_label', 'dim'),
          ctext('mode', tcx, cy - 64, 240, '{{mode}}', 'm_label', 'accent', spacing=2, conn=2)]
    # the lower faces' gauges: their ends just outside the open bottom, the reading in the middle
    for k, d, ends in (('fuel', fuel, ('0', '1')), ('oil', oil, ('70', '170'))):
        for j, t in enumerate(ends):
            w.append(ctext('%s_l%d' % (k, j), d['cx'] + (-1 if j == 0 else 1) * 72, d['cy'] + 42, 60, t, 'm_label', 'dim'))
    w += [{'id': 'fuel_icon', 'type': 'icon', 'icon': 'fuel', 'z': 5, 'x': scx - 11, 'y': sy + 30, 'w': 22, 'h': 26,
           'color': 'dim', 'conn': 3},
          ctext('fuel_v', scx, sy + 74, 120, '{{fuelPct}} %', 'r_label', 'fg', showWhen='!low', lowOf=['fuel', 0.10], conn=3),
          ctext('fuel_lo', scx, sy + 74, 120, '{{fuelPct}} %', 'r_label', 'warning', showWhen='low', lowOf=['fuel', 0.10], conn=3),
          ctext('oil_h', tcx, sy + 42, 80, 'OIL', 'm_label', 'dim', spacing=2, conn=3),
          ctext('oil_v', tcx, sy + 74, 120, '{{oil}} °C', 'r_label', 'fg', conn=3)]
    # outboard gauges: marks round each (the power meter's 0 where 0 kW sits), the reading and one line in the face
    R = orr - 36
    for k, d, marks in (('hv', hv, ((0, '0'), (0.5, '1/2'), (1, '1'))), ('pw', pwr, ((0, 'CHG'), (1 / 3, '0'), (1, 'PWR')))):
        for j, (f, t) in enumerate(marks):
            a = math.radians(d['start'] + d['sweep'] * f)
            rr = R + (6 if t in ('CHG', 'PWR') else 0)
            w.append(ctext('%s_m%d' % (k, j), d['cx'] + rr * math.sin(a), d['cy'] - rr * math.cos(a), 70, t,
                           'm_label' if t in ('CHG', 'PWR') else 'r_label', 'dim' if t in ('CHG', 'PWR') else 'fg', conn=3))
    w += [ctext('hv_v', ocx, ocy + 46, 120, '{{hvSoc}} %', 'r_label', 'fg', showWhen='!low', lowOf=['hvSoc', 15], conn=3),
          ctext('hv_lo', ocx, ocy + 46, 120, '{{hvSoc}} %', 'r_label', 'warning', showWhen='low', lowOf=['hvSoc', 15], conn=3),
          ctext('hv_r', ocx, ocy + 74, 140, '{{eRange}} KM', 'm_label', 'ev', spacing=1, conn=3),
          ctext('pw_v', 1920 - ocx, ocy + 46, 120, '{{hvKw}} kW', 'r_label', 'fg', conn=3),
          ctext('pw_h', 1920 - ocx, ocy + 74, 150, '{{engineState}}', 'm_label', 'dim', spacing=1, conn=3)]
    # a warning over the dials, only while something is wrong (amber: fuel low, warming up; red: oil, coolant, a tyre)
    w += [ctext('warn1', 960, 84, 220, '{{status}}', 'm_label', 'warning', spacing=2, showWhen='warn', conn=2),
          ctext('warn2', 960, 84, 220, '{{status}}', 'm_label', 'hot', spacing=2, showWhen='alarm', conn=2)]
    return {
        'schemaVersion': 2, 'name': 'Heritage', 'theme': 'heritage', 'units': 'metric', 'clock': '24h', 'packWaste': 3,
        'engine': {'powerKw': 135, 'torqueNm': 300},
        '_about': 'Heritage cluster (v3): an F80 M3 (2015) for the 330e, generated by tools/gen_dials.py (edit that and '
                  'regenerate), always in km/h and C ("units": "metric"). Two big chrome-ringed dials that touch: the speed '
                  '(linear 0-280, the digital speed over the hub, fuel in the lower face) and the revs (0-7, a red block from '
                  'the Redline setting, the M stripe, the drive mode, oil temperature in the lower face). Outboard the hybrid '
                  'battery (lit band, electric range) and the eDrive power meter (CHG / 0 / PWR, ENGINE ON / OFF). No gear, '
                  'no trip boxes, no status pill; a warning over the dials only while something is wrong. Widget '
                  'reference: shared/hud.js.',
        'widgets': w + strip(),
    }

def main():
    for name, fn in (('heritage', heritage),):
        with open(os.path.join(OUT, name + '.json'), 'w') as f:
            json.dump(fn(), f, indent=2)
            f.write('\n')
        print('wrote', name)


if __name__ == '__main__':
    main()
