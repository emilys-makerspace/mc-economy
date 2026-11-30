"""Original CC0-1.0 struck-metal coin sprites for Economy."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'banking-assets'))
from art import Canvas, color, lettering_width, shade
from note_type import lettering
from notes import blend

# In filename units. The sequence follows the project's original die sizes.
DENOMINATIONS = {
    'aud': (5, 10, 20, 50, 100, 200),
    'cad': (5, 10, 25, 50, 100, 200),
    'chf': (5, 10, 20, 50, 100, 200, 500),
    'cny': (10, 50, 100),
    'dkk': (50, 100, 200, 500, 1000, 2000),
    'eur': (1, 2, 5, 10, 20, 50, 100, 200),
    'gbp': (1, 2, 5, 10, 20, 50, 100, 200),
    'hkd': (10, 20, 50, 100, 200, 500, 1000),
    'jpy': (1, 5, 10, 50, 100, 500),
    'nzd': (10, 20, 50, 100, 200),
    'usd': (1, 5, 10, 25, 50, 100),
}

# Each entry selects the face alloy. Two-metal denominations have a separate rim.
ALLOYS = {
    'aud': 'SSSSGG', 'cny': 'SGS', 'dkk': 'CSSSBB',
    'eur': 'CCCGGGSG', 'gbp': 'CCCSSSSS', 'hkd': 'SSSSSSS',
    'jpy': 'SBCSSB', 'nzd': 'SSSGG', 'usd': 'CCSSSG',
}
METALS = {'S': '#B9C8CF', 'C': '#C88A62', 'G': '#D9B75E', 'B': '#CCB477'}
SWISS_METALS = ('#D69E66', '#BAC5CF', '#D5BF6F', '#A8C4D4',
                '#DFBB5B', '#EFECC9', '#B8C6D0')
RIM_METALS = {
    ('eur', 100): 'G', ('eur', 200): 'S',
    ('gbp', 100): 'G', ('gbp', 200): 'G',
}
PIERCED = {('jpy', 5), ('jpy', 50), ('dkk', 100), ('dkk', 200), ('dkk', 500)}
FACETS = {('gbp', 20): 7, ('gbp', 50): 7, ('aud', 50): 12}


def relief(face, base, rim, radius, facets):
    """Strike concentric relief rings and discrete diagonal highlights into the die."""
    for y in range(64):
        for x in range(64):
            dx, dy = x - 32, y - 32
            angle = math.atan2(dy, dx)
            distance = math.hypot(dx, dy)
            if facets:
                sector = math.tau / facets
                side_angle = (angle + math.pi / 2) % sector - sector / 2
                distance *= math.cos(side_angle) / math.cos(sector / 2)
            depth = radius - distance
            if depth < 0:
                continue
            # The raised rim catches light at the upper left and casts an inner shadow.
            light = round(-3 * math.cos(angle - math.pi / 4)) * 8
            if depth < 1:
                ink = shade(rim, -78 + light // 2)
            elif depth < 2.7:
                ink = shade(rim, 12 + light)
            elif depth < 4.1:
                ink = shade(rim, -13 + light)
            elif depth < 5.1:
                ink = shade(rim, -49)
            else:
                stripe = (dx + dy // 2 + radius * 2) // 6 % 9
                ink = shade(base, (3, 7, 14, 19, 12, 5, 0, -4, -4)[stripe])
            face.pixel(x, y, ink)

    # Beads are inset from the outline, including across the polygon flats.
    for bead in range(24):
        a = math.tau * bead / 24
        r = radius - 3
        if facets:
            sector = math.tau / facets
            r *= math.cos(sector / 2) / math.cos((a + math.pi / 2) % sector - sector / 2)
        x, y = round(32 + r * math.cos(a)), round(32 + r * math.sin(a))
        face.pixel(x, y, shade(rim, 28))


def stamped(face, label, center_y, base, scale=1):
    # CHF uses fractional face values with a small raised decimal stop.
    runs = label.split('.')
    widths = [lettering_width(run, scale) for run in runs]
    stop_width = 3 * scale
    x = 32 - (sum(widths) + stop_width * (len(runs) - 1)) // 2
    y = center_y - (7 * scale) // 2
    for index, (run, width) in enumerate(zip(runs, widths)):
        face.lettering(run, x + 1, y + 1, shade(base, 37), scale)
        face.lettering(run, x, y, shade(base, -108), scale)
        x += width
        if index + 1 < len(runs):
            face.rect(x + scale, y + 6 * scale, x + 2 * scale, y + 7 * scale, shade(base, -108))
            x += stop_width


def denomination(code, value):
    if code == 'chf':
        return (f'0.{value:02}' if value < 100 else str(value // 100)), ''
    if code == 'jpy':
        return str(value), 'YEN'
    if code == 'cny':
        return (str(value // 10), 'JIAO') if value < 100 else ('1', 'YUAN')
    if value < 100:
        unit = {'gbp': 'P', 'dkk': 'ORE'}.get(code, 'CENT' if value == 1 else 'CENTS')
        return str(value), unit
    unit = {'gbp': 'GBP', 'dkk': 'KR', 'eur': 'EURO'}.get(code, 'DOL')
    return str(value // 100), unit


def coin(code, value):
    index = DENOMINATIONS[code].index(value)
    radius = 22 + index % 4
    if code in ('cny', 'dkk', 'hkd', 'jpy'):
        radius = 23 + index % 3
    if code == 'chf':
        radius = 17 + index
        base = color(SWISS_METALS[index])
        rim = color('#BFC7CA') if value == 200 else base
    else:
        alloy = ALLOYS[code][index]
        base = color(METALS[alloy])
        rim = color(METALS[RIM_METALS.get((code, value), alloy)])
    face = Canvas(64, 64)
    relief(face, base, rim, radius, FACETS.get((code, value)))
    label, unit = denomination(code, value)
    if code == 'chf':
        stamped(face, 'CHF', 32 - radius + 8, base)
        face.polygon([(24, 32), (31, 25), (39, 32)], shade(base, -84))
        face.line(27, 30, 31, 26, shade(base, 40))
        face.line(31, 26, 34, 30, shade(base, 20))
        stamped(face, label, 38, base)
    else:
        pierced = (code, value) in PIERCED
        stamped(face, code, 32 - radius + 9, base)
        if pierced:
            for y in range(28, 37):
                for x in range(28, 37):
                    distance = (x - 32) ** 2 + (y - 32) ** 2
                    if distance <= 16:
                        ink = (0, 0, 0, 0) if distance <= 9 else shade(base, -65)
                        face.pixel(x, y, ink)
            stamped(face, f'{label} {unit}', 41, base)
        else:
            scale = 2 if lettering_width(label, 2) <= 2 * (radius - 6) else 1
            stamped(face, label, 32, base, scale)
            stamped(face, unit, 44, base)
            if code == 'dkk' and unit == 'ORE':
                # Engrave the diagonal stroke of the Danish Ø.
                left = 32 - lettering_width(unit) // 2
                face.line(left, 47, left + 4, 41, shade(base, -108))
    return face


def inscription(face, legend, radius, metal, *, top=False, banded=False):
    # Unwrap each destination pixel into straight lettering; the baseline and
    # individual strokes then follow the same arc without gaps between pixels.
    width = lettering_width(legend)
    # Keep subpixel detail when bending the shared banknote type around the rim.
    samples = 4
    letters = Canvas(width * samples, 7 * samples, '#000000')
    lettering(letters, legend, 0, 0, '#FFFFFF', samples, samples)
    outer = radius - (5.5 if banded else 6)
    scale = .90 * min(1.85, outer * 1.75 / width)
    # On the Toonie, leave a clear silver margin before the inner bevel
    # while retaining the full arc length and spacing of the letters.
    radial_scale = min(scale, 1.28) if banded else scale
    rows = range(64 - radius, 64) if top else range(64, 64 + radius)
    ink = shade(metal, -104)
    for y in rows:
        for x in range(64 - radius, 65 + radius):
            dx, dy = x - 64, y - 64
            depth = outer - math.hypot(dx, dy)
            if depth < -1 or depth > 7 * radial_scale + 1:
                continue
            coverage = 0
            for sx, sy in ((-.25, -.25), (.25, -.25), (-.25, .25), (.25, .25)):
                offset_y = dy + sy
                angle = math.atan2(dx + sx, -offset_y if top else offset_y)
                row = (outer - math.hypot(dx + sx, offset_y)) / radial_scale
                gx = math.floor((width / 2 + angle * outer / scale) * samples)
                gy = math.floor((row if top else 7 - row) * samples)
                if 0 <= gx < letters.w and 0 <= gy < letters.h:
                    coverage += letters.p[gy * letters.w + gx][0]
            if coverage:
                face.pixel(x, y, blend(face.p[y * face.w + x], ink, coverage / (4 * 255)))
