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
    """Heritage (v4, Dec 2026): an F80 M3's cluster for the 330e, filling the panel. Two big chrome-ringed dials that touch:
    the speedo (digital speed over the hub, the hybrid battery in its lower face) and the tach (M stripe, drive mode, the
    cold-engine red zone, eDrive power in its lower face). Outboard, smaller: the fuel tank with the trip's consumption
    (left) and an old M3's split gauge (right): boost over the top, oil temperature round the bottom, one hub. Along the
    bottom: the trip computer (left), the warm-up check (right: COLD / WARMING / READY with the oil's progress and the
    shift point to keep under), and in the middle what's playing, else the fuel used now. A warning over the dials only
    while something is wrong; clock, range and outside temperature in the strip."""
    r, cy = 282, 318
    scx, tcx = 960 - r, 960 + r                   # the two dials touch in the middle
    big = dict(start=230, sweep=260, band=0, bandW=6, needle=True, face=True, glow=0.0, tickScale=0.95)
    sub = dict(start=240, sweep=240, bandW=4, needle=True, face=False, glow=0.0, bezel=False, tickScale=0.45)
    spd = dial(scx, cy, r, 'speed', ['fg', 'fg', 'fg'], ticks=28, major=2, linear=True, max=280, **big)
    tach = dial(tcx, cy, r, 'rpm', ['fg', 'fg', 'fg'], ticks=35, major=5, max=7000, redW=18, coldRed=True, **big)
    # the big dials' lower faces: the hybrid battery (lit i blue) in the speedo, eDrive power in the tach
    sy, sr = cy + 132, 74
    hv = dial(scx, sy, sr, 'hvSoc', ['evlo', 'ev', 'ev'], ticks=8, major=4, min=0, max=100, low=15, **dict(sub, band=1, bandW=4, glow=0.3))
    pwr = dial(tcx, sy, sr, 'hvKw', ['fg', 'fg', 'fg'], ticks=12, major=4, min=-40, max=80, **dict(sub, band=0))
    # outboard, smaller: the fuel tank (left) and the split boost / oil gauge (right)
    ocy, orr = 280, 100
    lcx, rcx = 212, 1920 - 212
    out = dict(needle=True, face=True, bandW=4, tickScale=0.55, glow=0.0)
    fuel = dial(lcx, ocy, orr, 'fuel', ['fg', 'fg', 'fg'], start=240, sweep=240, ticks=8, major=4, min=0, max=1, band=1,
                low=0.10, **out)
    boost = dial(rcx, ocy, orr, 'boost', ['fg', 'fg', 'fg'], start=300, sweep=120, ticks=8, major=4, min=0, max=1.6,
                 red=1.4, band=0, **out)
    oil = dial(rcx, ocy, orr, 'oil', ['fg', 'fg', 'fg'], start=240, sweep=-120, ticks=10, major=5, min=70, max=170,
               red=150, band=0, **dict(out, face=False))
    w = [fill('bg', 0, 0, 1920, 660),
         pdash([fuel, spd, hv], id_='dash_l', rect=(0, 0, 960, 660), needleColor='needle', faceColor='panel', tickColor='fg',
               trackColor='track'),
         pdash([tach, pwr], id_='dash_r', rect=(960, 0, 600, 660), needleColor='needle', faceColor='panel', tickColor='fg',
               stripe=[tcx - 40, cy - 150, 80, 13]),
         pdash([boost, oil], id_='dash_o', rect=(1560, 160, 360, 270), needleColor='needle', faceColor='panel',
               tickColor='fg', z=1, conn=2)]
    # the big scales
    w += labels('spd_l', spd, [str(v) for v in range(0, 281, 20)], 'scale', 'fg', inset=64)
    w += labels('rpm_l', tach, [str(i) for i in range(8)], 'b_val', 'fg', inset=72)
    # speedo face: the speed in numbers over the hub
    w += [ctext('speed', scx, cy - 118, 200, '{{speed}}', 'c_val', 'fg', conn=2),
          ctext('spd_u', scx, cy - 76, 120, 'km/h', 'r_label', 'dim')]
    # tach face: 1/min x 1000, the drive mode (the M stripe is in the shader)
    w += [ctext('rpm_u', tcx, cy - 108, 200, '1/min x 1000', 'r_label', 'dim'),
          ctext('mode', tcx, cy - 72, 260, '{{mode}}', 'm_label', 'accent', spacing=2, conn=2)]
    # the lower faces' gauges: ends just outside the open bottom, readings under the hub
    for k, d, ends in (('hv', hv, ('0', '1')), ('pw', pwr, ('CHG', 'PWR'))):
        for j, t in enumerate(ends):
            w.append(ctext('%s_e%d' % (k, j), d['cx'] + (-1 if j == 0 else 1) * 80, d['cy'] + 44, 70, t, 'm_label', 'dim', conn=3))
    w += [ctext('hv_v', scx, sy + 40, 120, '{{hvSoc}} %', 'r_label', 'fg', showWhen='!low', lowOf=['hvSoc', 15], conn=3),
          ctext('hv_lo', scx, sy + 40, 120, '{{hvSoc}} %', 'r_label', 'warning', showWhen='low', lowOf=['hvSoc', 15], conn=3),
          ctext('hv_r', scx, sy + 70, 160, '{{eRange}} KM E', 'm_label', 'ev', spacing=1, conn=3),
          ctext('pw_v', tcx, sy + 40, 120, '{{hvKw}} kW', 'r_label', 'fg', conn=3),
          ctext('pw_h', tcx, sy + 70, 170, '{{engineState}}', 'm_label', 'dim', spacing=1, conn=3)]
    # the fuel tank: 0 1/2 1 round it, the pump, the level and the trip's l/100 in its face
    R = orr - 34
    for j, t in enumerate(('0', '1/2', '1')):
        a = math.radians(fuel['start'] + fuel['sweep'] * j / 2)
        w.append(ctext('fuel_m%d' % j, lcx + R * math.sin(a), ocy - R * math.cos(a), 60, t, 'm_label', 'fg', conn=3))
    w += [{'id': 'fuel_icon', 'type': 'icon', 'icon': 'fuel', 'z': 5, 'x': lcx - 10, 'y': ocy + 22, 'w': 20, 'h': 24,
           'color': 'dim', 'conn': 3},
          ctext('fuel_v', lcx, ocy + orr + 40, 200, 'FUEL {{fuelPct}} %', 'r_label', 'fg', showWhen='!low', lowOf=['fuel', 0.10]),
          ctext('fuel_lo', lcx, ocy + orr + 40, 200, 'FUEL {{fuelPct}} %', 'r_label', 'warning', showWhen='low', lowOf=['fuel', 0.10])]
    # the split gauge: boost's ends over the top, oil's round the bottom, both readings and names in the face
    for k, d, ends in (('bo', boost, ('0', '1.6')), ('oi', oil, ('70', '170'))):
        for j, t in enumerate(ends):
            a = math.radians(d['start'] + d['sweep'] * j)
            w.append(ctext('%s_e%d' % (k, j), rcx + (orr - 30) * math.sin(a), ocy - (orr - 30) * math.cos(a), 60, t, 'r_label', 'dim', conn=3))
    w += [ctext('bo_v', rcx, ocy + orr + 40, 240, 'BOOST {{boost}} bar', 'r_label', 'fg'),
          ctext('oi_v', rcx, ocy + orr + 70, 240, 'OIL {{oil}} °C', 'r_label', 'fg')]
    # bottom left: the trip computer (no boxes): the trip's consumption big, battery used beside it, then distance, time, average
    x0, y0 = 46, 478
    w += [text('t_h', x0, y0, 300, 'TRIP', 'm_label', 'dim', 'left', spacing=3),
          text('t_fuel', x0 - 4, y0 + 22, 130, '{{tripFuel}}', 'c_val', 'fg', 'left'),
          text('t_fuel_u', x0 + 130, y0 + 48, 120, 'l/100 km', 'r_label', 'dim', 'left'),
          text('t_ev_h', x0 + 250, y0 + 26, 90, 'EV', 'm_label', 'dim', 'left', spacing=2),
          text('t_ev', x0 + 250, y0 + 50, 100, '{{hvUsed}} %', 'r_label', 'ev', 'left')]
    for i, (h, v) in enumerate((('DIST', '{{trip}} km'), ('TIME', '{{tripTime}}'), ('AVG', '{{avgSpeed}} km/h'))):
        w += [text('t_c%d_h' % i, x0 + i * 112, y0 + 92, 110, h, 'm_label', 'dim', 'left', spacing=2),
              text('t_c%d' % i, x0 + i * 112, y0 + 116, 112, v, 'r_label', 'fg', 'left')]
    # bottom right: the warm-up check, by the oil: COLD (blue) / WARMING (amber) / READY (green), its bar, what to keep under
    x1, y0 = 1560, 478
    w += [text('r_h', x1, y0, 330, 'ENGINE', 'm_label', 'dim', 'left', spacing=3, conn=2),
          text('r_cold', x1 - 4, y0 + 24, 330, '{{ready}}', 'b_val', 'ev', 'left', showWhen='ready:COLD', conn=2),
          text('r_warm', x1 - 4, y0 + 24, 330, '{{ready}}', 'b_val', 'warning', 'left', showWhen='ready:WARMING', conn=2),
          text('r_ok', x1 - 4, y0 + 24, 330, '{{ready}}', 'b_val', 'ok', 'left', showWhen='ready:READY', conn=2),
          meter('r_bar', x1, y0 + 92, 320, 12, 'oil', 20, 90, ['ev', 'warning', 'ok'], [0.43, 0.86], segments=14, gap=4,
                trackColor='track', conn=3),
          text('r_note', x1, y0 + 114, 330, '{{readyNote}}', 'm_label', 'fg', 'left', spacing=1, conn=2),
          text('r_water', x1, y0 + 144, 330, 'WATER {{coolant}} °C', 'm_label', 'dim', 'left', spacing=1, conn=2)]
    # bottom middle, under where the dials meet: what's playing, else the fuel used now
    w += [ctext('m_title', 960, 586, 230, '{{mediaTitle}}', 'm_label', 'fg', showWhen='media', ellipsis=True, conn=2),
          ctext('m_artist', 960, 612, 230, '{{mediaArtist}}', 'm_label', 'dim', showWhen='media', ellipsis=True, conn=2),
          ctext('now_h', 960, 586, 200, 'NOW', 'm_label', 'dim', spacing=3, showWhen='!media', conn=2),
          ctext('now_v', 960, 614, 220, '{{l100}} l/100', 'r_label', 'fg', showWhen='!media', conn=2)]
    # a warning over the dials, only while something is wrong (amber: fuel low, warming up; red: oil, coolant, a tyre)
    w += [ctext('warn1', 960, 30, 240, '{{status}}', 'm_label', 'warning', spacing=2, showWhen='warn', conn=2),
          ctext('warn2', 960, 30, 240, '{{status}}', 'm_label', 'hot', spacing=2, showWhen='alarm', conn=2)]
    return {
        'schemaVersion': 2, 'name': 'Heritage', 'theme': 'heritage', 'units': 'metric', 'clock': '24h', 'packWaste': 8,
        'engine': {'powerKw': 135, 'torqueNm': 300},
        '_about': 'Heritage cluster (v4): an F80 M3 for the 330e, generated by tools/gen_dials.py (edit that and regenerate), '
                  'always in km/h, C and 24-hour time. Two big dials that touch (speed with the hybrid battery in its lower '
                  'face; revs with the cold-engine red zone, M stripe, drive mode and eDrive power), outboard the fuel tank '
                  'and an old M3 split gauge (boost over the top, oil round the bottom). Along the bottom the trip computer, '
                  'the warm-up check and what is playing. Widget reference: shared/hud.js.',
        'widgets': _zoned(w) + strip(),
    }


def _zoned(ws):
    """Heritage: texts and icons on a connection by where they sit (left, middle, right), so each sheet packs neighbours
    and no sheet spans the panel (pixel memory, layers)."""
    for d in ws:
        if d.get('type') in ('text', 'icon'):
            cx = d['x'] + d['w'] / 2
            d['conn'] = 1 if cx < 560 else (3 if cx > 1360 else 2)
    return ws

def main():
    for name, fn in (('heritage', heritage),):
        with open(os.path.join(OUT, name + '.json'), 'w') as f:
            json.dump(fn(), f, indent=2)
            f.write('\n')
        print('wrote', name)


if __name__ == '__main__':
    main()
