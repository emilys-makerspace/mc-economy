"""Original CC0-1.0 note engravings for the Economy cash catalog."""
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'banking-assets'))
from art import Canvas, color, lettering_width, shade

# Artist-selected sRGB swatches based on the issuers' denomination colours.
# The currency-art README records the series and specimen references.
PALETTES = {
    'aud': {5: 'CE8DB5', 10: '66ABCE', 20: 'DC7855', 50: 'E2C253', 100: '78B184'},
    'cad': {5: '619ABD', 10: '9777AD', 20: '73A682', 50: 'BB6C67', 100: 'AE8961'},
    'chf': {10: 'E7BB48', 20: 'D66468', 50: '80AD72', 100: '599EC6', 200: 'AA8059', 1000: '967EAE'},
    'cny': {1: '96A97A', 5: 'AC8AA4', 10: '7599A9', 20: 'AF916A', 50: '70A497', 100: 'CC777A'},
    'dkk': {50: 'AF9BBA', 100: 'CA8E64', 200: '90AB89', 500: '749EB3'},
    'eur': {5: 'A4A49B', 10: 'D47C72', 20: '6D9EC7', 50: 'DCA069', 100: '7BAD7B', 200: 'CAB65C'},
    'gbp': {5: '72B3C0', 10: 'D9A16B', 20: 'A18BBC', 50: 'CD797F'},
    'hkd': {10: 'AE92B6', 20: '749DBC', 50: '82AA87', 100: 'CC777B', 500: 'B28E69', 1000: 'C9A45E'},
    'jpy': {1000: '94A7B8', 2000: 'A3AB88', 5000: 'B29CB3', 10000: 'B9A58E'},
    'nzd': {5: 'D59D64', 10: '6CABC2', 20: '81AF79', 50: 'AE89B3', 100: 'C77369'},
    'usd': {1: 'A3B39A', 2: 'A3B39A', 5: 'AFABB5', 10: 'D9B794',
            20: 'A8B9A2', 50: 'A4B5C3', 100: '9DB8B2'},
}

# On contemporary US notes the secondary print is subtle beside the paper tint.
USD_ACCENTS = {5: 'B499B5', 10: 'DFA776', 20: 'DDB9A0', 50: 'C59D9E', 100: '89A3C7'}


def blend(a, b, t):
    return tuple(round(i * (1 - t) + j * t) for i, j in zip(color(a)[:3], color(b)[:3])) + (255,)


class Engraving(Canvas):
    """Draw the vignette's landmark grid directly onto the finer copperplate grid."""
    def __init__(self):
        super().__init__(66, 60)

    def stroke(self, x1, y1, x2, y2, pigment, width=1):
        super().line(3*x1, 3*y1, 3*x2, 3*y2, pigment, width + 1)

    def fill(self, points, pigment):
        super().polygon([(3*x, 3*y) for x, y in points], pigment)

    def bar(self, x1, y1, x2, y2, pigment):
        super().rect(3*x1, 3*y1, 3*x2, 3*y2, pigment)


def engraving(code, dark, ink, accent, light):
    """Small two-tone vignettes drawn as positive and negative pixel shapes."""
    c = Engraving()
    if code in ('jpy', 'chf'):
        c.fill([(0, 18), (5, 10), (8, 12), (14, 3), (21, 18)], dark)
        c.fill([(0, 18), (5, 10), (8, 12), (3, 18)], ink)
        c.fill([(14, 3), (21, 18), (11, 18)], ink)
        c.fill([(10, 9), (14, 3), (17, 9), (14, 7), (13, 9), (12, 8)], light)
        c.bar(3, 3, 6, 6, light)
        for y in (17, 19):
            c.bar(1 + y % 3, y, 20, y + 1, accent)
    elif code == 'eur':
        c.fill([(1, 18), (1, 5), (10, 2), (21, 5), (21, 18)], dark)
        c.stroke(1, 5, 10, 2, light)
        c.stroke(10, 2, 20, 5, accent)
        for x in (3, 10, 17):
            c.bar(x, 7, x + 2, 18, accent)
        for x in (6, 13):
            c.bar(x, 10, x + 3, 18, light)
            c.bar(x + 1, 9, x + 2, 10, light)
        c.bar(0, 17, 22, 19, ink)
    elif code == 'dkk':
        for x in (4, 16):
            c.bar(x, 5, x + 2, 19, ink)
            c.bar(x, 5, x + 1, 16, accent)
        for x1, y1, x2, y2 in ((0, 12, 4, 5), (5, 6, 10, 11), (10, 11, 16, 6), (17, 5, 21, 12)):
            c.stroke(x1, y1, x2, y2, dark)
        for x, y in ((2, 10), (7, 8), (10, 11), (13, 9), (19, 9)):
            c.stroke(x, y, x, 14, accent)
        c.bar(0, 14, 22, 16, ink)
    elif code == 'cny':
        c.bar(6, 8, 16, 18, ink)
        for y, span in ((2, 5), (7, 8), (12, 10)):
            c.fill([(11 - span, y + 4), (9, y + 1), (11, y - 1),
                       (13, y + 1), (11 + span, y + 4)], dark)
            c.bar(11 - span, y + 4, 12 + span, y + 5, accent)
        c.bar(10, 16, 12, 19, light)
    elif code == 'hkd':
        for x, top, w in ((0, 11, 4), (4, 5, 5), (9, 8, 5), (15, 2, 5)):
            c.bar(x, top, x + w, 18, dark)
            c.bar(x + w - 2, top + 1, x + w, 18, ink)
            for y in range(top + 2, 16, 3):
                c.bar(x + 1, y, x + 3, y + 1, light)
        c.bar(1, 18, 21, 19, accent)
    elif code == 'gbp':
        c.fill([(1, 5), (7, 10), (11, 2), (15, 10), (21, 5), (18, 16), (4, 16)], dark)
        c.bar(4, 14, 18, 16, accent)
        c.bar(3, 16, 19, 18, ink)
        for x, y in ((2, 4), (10, 1), (19, 4), (10, 12)):
            c.bar(x, y, x + 2, y + 2, light)
    elif code == 'nzd':
        c.stroke(3, 18, 17, 3, dark, 2)
        for x, y, width in ((5, 15, 5), (8, 12, 6), (11, 9, 5), (14, 6, 4)):
            c.fill([(x, y + 1), (x - width, y - 3), (x - width, y - 6), (x, y - 2)], ink)
            c.fill([(x + 1, y), (x + width + 2, y - 2), (x + width, y + 1)], dark)
        c.stroke(3, 18, 16, 5, accent)
    elif code == 'aud':
        for x, y in ((2, 7), (7, 12), (14, 4), (18, 14), (10, 17)):
            c.stroke(x - 2, y, x + 2, y, dark)
            c.stroke(x, y - 2, x, y + 2, dark)
            c.bar(x, y, x + 1, y + 1, light)
        c.stroke(3, 8, 6, 11, accent)
        c.stroke(8, 11, 13, 5, accent)
    else:  # USD winged seal
        c.fill([(0, 3), (8, 8), (10, 7), (12, 5), (16, 6), (13, 8),
                   (21, 3), (18, 11), (14, 13), (12, 13), (15, 17), (10, 16),
                   (6, 18), (8, 12), (4, 11)], dark)
        c.stroke(2, 5, 8, 9, accent)
        c.stroke(19, 5, 14, 10, accent)
        c.bar(10, 9, 13, 13, ink)
        c.pixel(13, 6, light)
    # Fine burin marks follow the filled shapes, preserving their silhouettes.
    for y in range(2, c.h - 1):
        for x in range(2, c.w - 1):
            if (x + 2*y) % 13 == 0 and c.p[y*c.w+x] == dark:
                c.pixel(x, y, ink)
    return c


def edge_ovals(paper, base, pale):
    w, h = paper.w, paper.h
    # Frontiers-style edge marks are pale half-ovals clipped at the cut edge.
    # Integrate the curved boundary over each pixel to soften the engraving.
    arc_fill = blend(base, pale, .74)
    arc_line = blend(base, pale, .42)
    margin = round(h * .20)
    half_height = h / 2 - margin
    for y in range(margin, h - margin):
        widths = [16 * math.sqrt(1 - ((y + offset - h / 2) / half_height) ** 2)
                  for offset in (.125, .375, .625, .875)]
        for dx in range(16):
            coverage = sum(min(1, max(0, width - dx)) for width in widths) / 4
            if coverage:
                tint = arc_fill
                if abs(y + .5 - h / 2) < half_height * .58:
                    if (y + dx // 2) % 5 == 0 or (y - dx // 2) % 5 == 0:
                        tint = arc_line
                for x in (dx, w - 1 - dx):
                    paper.pixel(x, y, blend(paper.p[y * w + x], tint, coverage))


def window(canvas, x, y, width, height, base):
    # Narrow holographic strip, inset plies and staggered reflective lozenges.
    tint = blend(base, '#DDF4ED', .74)
    for j in range(height):
        for i in range(width):
            edge = i in (0, width - 1)
            shine = (j + i) % 9 in (1, 2)
            alpha = 164 if edge else 122 if shine else 66
            canvas.pixel(x + i, y + j, shade(tint, 13 if shine else -8)[:3] + (alpha,))


def guilloche(paper, cx, cy, rx, ry, phase, shadow, highlight):
    """A fine, interlaced oval engine-turned around the currency emblem."""
    for offset, pigment in ((0, shadow), (math.pi, highlight)):
        points = []
        for step in range(361):
            t = math.radians(step)
            wave = 3.5 * math.cos(18*t + phase + offset)
            points.append((round(cx + (rx + wave)*math.cos(t)),
                           round(cy + (ry + wave)*math.sin(t))))
        for start, end in zip(points, points[1:]):
            paper.line(*start, *end, pigment)


def draw_currency_code(paper, code, left, top, width, ink):
    text_width = lettering_width(code, 3, spacing=5)
    paper.lettering(code, left + (width - text_width)//2, top + 4, ink, 3, spacing=5)


def draw_denomination(paper, value, left, top, right, bottom, numeral):
    # An unprinted margin keeps the numerals clear of every frame and window.
    label = str(value)
    scale = 6
    while lettering_width(label, scale, spacing=scale + 2) > right - left - 14:
        scale -= 1
    text_width = lettering_width(label, scale, spacing=scale + 2)
    paper.lettering(label, (left + right - text_width)//2, (top + bottom - 7*scale)//2,
                    numeral, scale, spacing=scale + 2)


def note(code, value):
    base = PALETTES[code][value]
    text_ink = blend(base, '#000000', .76)
    dark = blend(base, '#152B35', .79)
    ink = blend(base, '#293F46', .51)
    accent = blend(base, '#F0DCA7', .35)
    if code == 'usd' and value in USD_ACCENTS:
        accent = color(USD_ACCENTS[value])
    light = blend(base, '#FFF1D1', .78)
    vertical = code == 'chf'
    width, height = (128, 240) if vertical else (240, 128)
    phase = list(PALETTES[code]).index(value)
    body = Canvas(width, height, dark)
    body.rect(2, 2, width - 2, height - 2, light)
    body.rect(5, 5, width - 5, height - 5, base)

    # Paired hairlines, with a different phase and guilloche rosette per value.
    wave_color = blend(base, light, .48)
    for x in range(7, width - 7):
        offset = 4 * math.sin(x/17 + phase) + 1.5 * math.sin(x/6)
        for row in range(-4, height, 10):
            y = round(row + offset)
            if 7 <= y < height - 8:
                body.pixel(x, y, wave_color)
                body.pixel(x, y+1, accent)
    for x in range(8, width - 8, 4):
        body.rect(x, 3, x + 2, 4, ink)
        body.rect(x, height - 4, x + 2, height - 3, ink)
    for x, inward in ((6, 1), (width-7, -1)):
        for y, down in ((6, 1), (height-7, -1)):
            body.line(x, y, x+12*inward, y, ink)
            body.line(x, y, x, y+12*down, ink)
            body.line(x+2*inward, y+2*down, x+6*inward, y+6*down, light)

    vignette = engraving(code, dark, ink, accent, light)
    if vertical:
        draw_currency_code(body, code, 19, 15, 90, text_ink)
        guilloche(body, 64, 105, 47, 44, phase, ink, light)
        body.blit(vignette, 25, 68, 78, 71)
        draw_denomination(body, value, 9, 165, 119, 224, text_ink)
    else:
        draw_currency_code(body, code, 14, 12, 80, text_ink)
        guilloche(body, 54, 79, 40, 32, phase, ink, light)
        body.blit(vignette, 21, 48)
        plaque_left = 99
        if code in ('aud', 'nzd'):
            window(body, 100, 15, 12, 98, base)
            plaque_left = 117
        draw_denomination(body, value, plaque_left, 35, 228, 101, text_ink)
    result = Canvas(256, 256)
    result.blit(body, (256-width)//2, (256-height)//2)
    return result
