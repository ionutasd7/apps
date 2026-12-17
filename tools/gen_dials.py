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
    """Heritage (v5, Dec 2026): an E90 3 Series cluster for the 330e. Two separate big dials with chrome rings and silver
    hubs on flat black faces: the speedo (0-260, the fuel gauge in its lower face) and the tach (0-7, the red block, the
    econometer 0-20 l/100 km in its lower face), and between them the E90's display: drive mode, the trip computer, the
    warm-up check and what's playing. Outboard, small: the hybrid battery (left) and an old M3's split boost / oil gauge
    (right). A warning over the display only while something is wrong; clock, range and outside temperature in the strip."""
    r, cy = 272, 322
    scx, tcx = 558, 1362                          # two dials apart, the display between them (830..1090)
    big = dict(start=225, sweep=270, band=0, bandW=7, needle=True, face=True, glow=0.0, tickScale=1.0)
    sub = dict(start=225, sweep=90, bandW=3, needle=True, face=False, glow=0.0, bezel=False, tickScale=0.5, band=0)
    spd = dial(scx, cy, r, 'speed', ['fg', 'fg', 'fg'], ticks=26, major=2, linear=True, max=260, **big)
    tach = dial(tcx, cy, r, 'rpm', ['fg', 'fg', 'fg'], ticks=35, major=5, max=7000, redW=16, coldRed=True, **big)
    # the lower faces, as on the E90: fuel in the speedo, the econometer in the tach (quarter dials, left of the bottom)
    # an arc under the hub, 0 at lower left round the bottom to full at lower right (a negative sweep runs anticlockwise)
    sy, sr = cy + 100, 86
    fuel = dial(scx, sy, sr, 'fuel', ['fg', 'fg', 'fg'], ticks=4, major=2, min=0, max=1, **dict(sub, start=240, sweep=-120))
    eco = dial(tcx, sy, sr, 'l100', ['fg', 'fg', 'fg'], ticks=4, major=2, min=0, max=20, **dict(sub, start=240, sweep=-120))
    # outboard, small: the hybrid battery (left, lit i blue) and the split boost / oil gauge (right)
    ocy, orr = 318, 92
    lcx, rcx = 150, 1770
    out = dict(needle=True, face=True, bandW=4, tickScale=0.55, glow=0.0)
    hv = dial(lcx, ocy, orr, 'hvSoc', ['evlo', 'ev', 'ev'], start=240, sweep=240, ticks=8, major=4, min=0, max=100, band=1,
              low=15, **dict(out, glow=0.3))
    boost = dial(rcx, ocy, orr, 'boost', ['fg', 'fg', 'fg'], start=300, sweep=120, ticks=8, major=4, min=0, max=1.6,
                 red=1.4, band=0, **out)
    oil = dial(rcx, ocy, orr, 'oil', ['fg', 'fg', 'fg'], start=240, sweep=-120, ticks=10, major=5, min=70, max=170,
               red=150, band=0, **dict(out, face=False))
    D0, D1 = 846, 1074                            # the display between the dials
    w = [fill('bg', 0, 0, 1920, 660),
         pdash([hv, spd, fuel], id_='dash_l', rect=(0, 0, 832, 660), needleColor='needle', faceColor='panel', tickColor='fg',
               trackColor='track'),
         pdash([tach, eco], id_='dash_r', rect=(1088, 0, 560, 660), needleColor='needle', faceColor='panel', tickColor='fg',
               stripe=[tcx - 36, cy - 150, 72, 12]),
         pdash([boost, oil], id_='dash_o', rect=(1648, 190, 272, 260), needleColor='needle', faceColor='panel',
               tickColor='fg', z=1, conn=2),
         {'id': 'lcd', 'type': 'box', 'class': 'content', 'z': 1, 'x': D0, 'y': 70, 'w': D1 - D0, 'h': 520,
          'fill': 'well', 'line': 'frame', 'border': 1.5, 'radius': 10, 'conn': 1}]
    # the scales: the E90's numerals
    w += labels('spd_l', spd, [str(v) for v in range(0, 261, 20)], 'scale', 'fg', inset=60)
    w += labels('rpm_l', tach, [str(i) for i in range(8)], 'b_val', 'fg', inset=70)
    w += [ctext('spd_u', scx + 46, cy - 64, 100, 'km/h', 'r_label', 'fg'),
          ctext('rpm_u', tcx + 50, cy - 64, 170, '1/min x 1000', 'r_label', 'fg'),
          ctext('eng', tcx, cy - 108, 200, '{{engineState}}', 'm_label', 'dim', spacing=1)]
    # the lower faces' marks: fuel 0 1/2 1 and the pump; econometer 0 10 20 and l/100km
    R = sr + 16
    for k, d, marks in (('fu', fuel, ('0', '1/2', '1')), ('ec', eco, ('0', '10', '20'))):
        for j, t in enumerate(marks):
            a = math.radians(d['start'] + d['sweep'] * j / 2)
            w.append(ctext('%s_m%d' % (k, j), d['cx'] + R * math.sin(a), d['cy'] - R * math.cos(a), 60, t, 'r_label', 'fg'))
    w += [{'id': 'fuel_icon', 'type': 'icon', 'icon': 'fuel', 'z': 5, 'x': scx + 34, 'y': sy + 8, 'w': 20, 'h': 24,
           'color': 'fg'},
          ctext('ec_u', tcx, sy - 30, 110, 'l/100km', 'r_label', 'fg')]
    # outboard readings under the small dials
    for j, t in enumerate(('0', '1/2', '1')):
        a = math.radians(hv['start'] + hv['sweep'] * j / 2)
        w.append(ctext('hv_m%d' % j, lcx + (orr - 32) * math.sin(a), ocy - (orr - 32) * math.cos(a), 60, t, 'r_label', 'fg'))
    w += [ctext('hv_e', lcx, ocy + 40, 100, 'eDrive', 'r_label', 'ev'),
          ctext('hv_v', lcx, ocy + orr + 38, 200, '{{hvSoc}} %  {{eRange}} km', 'r_label', 'fg', showWhen='!low', lowOf=['hvSoc', 15]),
          ctext('hv_lo', lcx, ocy + orr + 38, 200, '{{hvSoc}} %  {{eRange}} km', 'r_label', 'warning', showWhen='low', lowOf=['hvSoc', 15]),
          ctext('hv_kw', lcx, ocy + orr + 68, 200, '{{hvKw}} kW', 'r_label', 'dim')]
    for k, d, ends in (('bo', boost, ('0', '1.6')), ('oi', oil, ('70', '170'))):
        for j, t in enumerate(ends):
            a = math.radians(d['start'] + d['sweep'] * j)
            w.append(ctext('%s_e%d' % (k, j), rcx + (orr - 30) * math.sin(a), ocy - (orr - 30) * math.cos(a), 60, t, 'r_label', 'dim'))
    w += [ctext('bo_v', rcx, ocy + orr + 38, 240, 'BOOST {{boost}} bar', 'r_label', 'fg'),
          ctext('oi_v', rcx, ocy + orr + 68, 240, 'OIL {{oil}} °C', 'r_label', 'fg')]
    # the display: drive mode, the trip, the warm-up check, what's playing
    cx, x0, x1 = (D0 + D1) // 2, D0 + 18, D1 - 18
    W = x1 - x0
    w += [ctext('mode', cx, 102, W, '{{mode}}', 'm_label', 'accent', spacing=2),
          fill('lcd_r1', x0, 128, W, 1, 'frame', z=2),
          text('t_h', x0, 142, W, 'TRIP', 'm_label', 'dim', 'left', spacing=3),
          text('t_fuel', x0 - 4, 166, 120, '{{tripFuel}}', 'c_val', 'fg', 'left'),
          text('t_fuel_u', x0 + 118, 196, 100, 'l/100km', 'r_label', 'dim', 'left')]
    for i, (h, v, col) in enumerate((('DIST', '{{trip}} km', 'fg'), ('TIME', '{{tripTime}}', 'fg'), ('AVG', '{{avgSpeed}} km/h', 'fg'),
                                     ('EV', '{{hvUsed}} %', 'ev'))):
        y = 244 + i * 28
        w += [text('t_r%d_h' % i, x0, y, 100, h, 'm_label', 'dim', 'left', spacing=1),
              text('t_r%d' % i, x0 + 90, y - 2, W - 90, v, 'r_label', col, 'right')]
    w += [fill('lcd_r2', x0, 366, W, 1, 'frame', z=2),
          text('r_h', x0, 380, W, 'ENGINE', 'm_label', 'dim', 'left', spacing=3),
          text('r_cold', x0, 402, W, '{{ready}}', 'b_val', 'ev', 'left', showWhen='ready:COLD'),
          text('r_warm', x0, 402, W, '{{ready}}', 'b_val', 'warning', 'left', showWhen='ready:WARMING'),
          text('r_ok', x0, 402, W, '{{ready}}', 'b_val', 'ok', 'left', showWhen='ready:READY'),
          meter('r_bar', x0, 456, W, 10, 'oil', 20, 90, ['ev', 'warning', 'ok'], [0.43, 0.86], segments=12, gap=3,
                trackColor='track', conn=3),
          text('r_note', x0, 472, W, '{{readyNote}}', 'r_label', 'fg', 'left'),
          text('r_water', x0, 498, W, 'WATER {{coolant}} °C', 'm_label', 'dim', 'left'),
          fill('lcd_r3', x0, 528, W, 1, 'frame', z=2),
          ctext('m_title', cx, 548, W, '{{mediaTitle}}', 'm_label', 'fg', showWhen='media', ellipsis=True),
          ctext('m_artist', cx, 570, W, '{{mediaArtist}}', 'm_label', 'dim', showWhen='media', ellipsis=True),
          ctext('now_v', cx, 558, W, 'NOW {{l100}} l/100', 'r_label', 'fg', showWhen='!media')]
    # a warning over the display, only while something is wrong
    w += [ctext('warn1', cx, 40, 300, '{{status}}', 'm_label', 'warning', spacing=2, showWhen='warn'),
          ctext('warn2', cx, 40, 300, '{{status}}', 'm_label', 'hot', spacing=2, showWhen='alarm')]
    return {
        'schemaVersion': 2, 'name': 'Heritage', 'theme': 'heritage', 'units': 'metric', 'clock': '24h', 'packWaste': 8,
        'engine': {'powerKw': 135, 'torqueNm': 300},
        '_about': 'Heritage cluster (v5): an E90 3 Series cluster for the 330e, generated by tools/gen_dials.py (edit that and '
                  'regenerate), always in km/h, C and 24-hour time. Two separate chrome-ringed dials with silver hubs (speed '
                  '0-260 with fuel in its lower face; revs 0-7 with the econometer), the E90 display between them (mode, trip, '
                  'warm-up check, now playing), outboard the hybrid battery and an old M3 split boost / oil gauge. Widget '
                  'reference: shared/hud.js.',
        'widgets': _zoned(w) + strip(),
    }


def _zoned(ws):
    """Heritage: texts and icons on a connection by where they sit (left, middle, right), so each sheet packs neighbours
    and no sheet spans the panel (pixel memory, layers)."""
    for d in ws:
        if d.get('type') in ('text', 'icon'):
            cx = d['x'] + d['w'] / 2
            d['conn'] = 1 if cx < 780 else (3 if cx > 1140 else 2)
    return ws

def main():
    for name, fn in (('heritage', heritage),):
        with open(os.path.join(OUT, name + '.json'), 'w') as f:
            json.dump(fn(), f, indent=2)
            f.write('\n')
        print('wrote', name)


if __name__ == '__main__':
    main()
