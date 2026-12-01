"""Issuer artwork shared by the physical terminals and their GUI header."""
from functools import lru_cache
from math import ceil, floor
from pathlib import Path
from zipfile import ZipFile
from art import ASSETS, Canvas, INK, color, contrast
from card_emblems import device
from crownstone import crown_device
from east_card_art import FOILS, PALETTES as EAST
from west_card_art import INKS, PALETTES as WEST


def palette(bank):
    key = bank['key']
    if key == 'crownstone':
        return '#184984', '#EFC761'
    if key in WEST:
        return WEST[key][0], INKS[key][1]
    primary = EAST[key][0]
    return primary, '#344B55' if contrast(primary) == INK else FOILS[key]


def tinted_mask(width, coverage, ink):
    visible = [i for i, alpha in enumerate(coverage) if alpha]
    xs = [i % width for i in visible]
    left, right = min(xs), max(xs) + 1
    top, bottom = visible[0] // width, visible[-1] // width + 1
    graphic = Canvas(right - left, bottom - top)
    rgba = [color(ink)[:3] + (alpha,) for alpha in range(256)]
    graphic.p = [rgba[coverage[y * width + x]]
                 for y in range(top, bottom) for x in range(left, right)]
    return graphic


def emblem(bank, ink):
    key = bank['key']
    mask = crown_device(6) if key == 'crownstone' else device(key, 6)
    return tinted_mask(mask.w, bytes(pixel[3] for pixel in mask.p), ink)


@lru_cache(maxsize=None)
def inscription(key, ink):
    # The signage plates are set at four times the card type size, so the
    # letterforms stay sharp on the larger panels and scale down for the GUI.
    plates = Path(__file__).parent / 'sources/wordmarks/terminal-plates.zip'
    with ZipFile(plates) as archive:
        _, size, _, pixels = archive.read(key + '.pgm').split(b'\n', 3)
    width, height = map(int, size.split())
    assert len(pixels) == width * height, key
    return tinted_mask(width, pixels, ink)


@lru_cache(maxsize=None)
def weights(source, target):
    # Box filter when reducing a plate, linear interpolation when enlarging it.
    result = []
    for i in range(target):
        if source > target:
            start, end = i * source / target, (i + 1) * source / target
            result.append([(idx, (min(end, idx+1) - max(start, idx)) / (end-start))
                           for idx in range(floor(start), ceil(end))])
        else:
            pos = min(source - 1, max(0, (i + .5) * source / target - .5))
            low, high = floor(pos), ceil(pos)
            result.append([(low, 1)] if low == high else [(low, high-pos), (high, pos-low)])
    return result


def stamp(canvas, graphic, x, y, width, height):
    """Resize the coverage of a single-ink plate, then composite over the enamel."""
    pigment = graphic.p[0][:3]
    x_weights, y_weights = weights(graphic.w, width), weights(graphic.h, height)
    for dy, ys in enumerate(y_weights):
        for dx, xs in enumerate(x_weights):
            alpha = round(sum(graphic.p[sy*graphic.w+sx][3] * wx * wy
                              for sy, wy in ys for sx, wx in xs))
            if not alpha:
                continue
            idx = (y+dy)*canvas.w + x+dx
            bg = canvas.p[idx]
            remaining = bg[3] * (255-alpha) / 255
            total = alpha + remaining
            canvas.p[idx] = tuple(round((fg*alpha + old*remaining)/total)
                                  for fg, old in zip(pigment, bg)) + (round(total),)


def fit(canvas, graphic, left, top, width, height):
    scale = min(width/graphic.w, height/graphic.h)
    w, h = max(1, round(scale*graphic.w)), max(1, round(scale*graphic.h))
    stamp(canvas, graphic, left+(width-w)//2, top+(height-h)//2, w, h)


def screen_lockup(bank, background=(0,0,0,0)):
    primary, _ = palette(bank)
    ink = contrast(primary)
    header = Canvas(256, 32, background)
    fit(header, emblem(bank, ink), 1, 1, 30, 30)
    name = inscription(bank['key'], ink)
    scale = min(216/name.w, 21/name.h)
    w, h = round(scale*name.w), round(scale*name.h)
    stamp(header, name, 39, (32-h)//2, w, h)
    return header


def gui_asset(bank):
    key = bank['key']
    sprite = 'banking/terminals/' + key
    screen_lockup(bank).save(ASSETS / 'textures/gui/sprites' / (sprite + '.png'))
    primary, accent = palette(bank)
    return {'terminal_wordmark': 'economy:' + sprite,
            'terminal_palette': {'primary': primary, 'accent': accent}}
