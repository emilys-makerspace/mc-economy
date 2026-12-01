"""Print the bank's engraved illustration, issuer device and product imprint."""
from functools import lru_cache
from math import cos, sin
from pathlib import Path
import card_emblems
import crownstone
import east_card_art
import west_card_art
from art import Canvas, color, contrast, shade


@lru_cache(maxsize=None)
def type_plate(key):
    path = Path(__file__).parent / 'sources' / 'wordmarks' / (key + '.pgm')
    _, size, _, coverage = path.read_bytes().split(b'\n', 3)
    width, height = map(int, size.split())
    assert len(coverage) == width * height, path
    return width, coverage


def print_mask(p, x, y, width, coverage, ink):
    pigment = color(ink)
    for i, alpha in enumerate(coverage):
        if alpha:
            at = (y + i // width)*p.w + x + i % width
            p.p[at] = tuple((fg*alpha + bg*(255-alpha) + 127)//255
                            for bg, fg in zip(p.p[at], pigment))


def chip(p, x, y):
    # Segments with beveled corners and a fine rim, like an inset metal contact.
    def outline(left, top, w, h, r, ink):
        p.polygon([(left+r,top),(left+w-r,top),(left+w,top+r),(left+w,top+h-r),
                   (left+w-r,top+h),(left+r,top+h),(left,top+h-r),(left,top+r)], ink)
    outline(x,y,29,21,3,'#816c4b')
    outline(x+1,y+1,27,19,2,'#e7d4a2')
    for left in (x+8,x+20):
        p.line(left,y+1,left,y+19,'#9b8561')
    for dy in (6,14):
        p.line(x+1,y+dy,x+27,y+dy,'#9b8561')
    outline(x+8,y+6,13,9,2,'#9b8561')
    outline(x+9,y+7,11,7,1,'#f3dfa7')


def engraving(p, network):
    """Print fine tonal lines below the illustration as on patterned card stock."""
    stock = p.p.copy()
    if network is None:
        # Interlaced lathe cuts around the debit seal. Keep the centre open.
        for n in range(14):
            for step in range(520):
                a = step / 520 * 6.283185
                r = 54 + n*.64 + 2.8*cos(15*a + n*.21)
                x = round(188 + r*cos(a))
                y = round(140 + r*sin(a))
                at = y*p.w+x
                p.p[at] = shade(stock[at], 9 if n % 4 else -5)
    else:
        # Bundles of security lines spread out from the unprinted chip field.
        for n in range(19):
            for x in range(256):
                t = x / 255
                if network == 'wayline':
                    y = 149 + n*1.2 - 24*sin(4.4*t+n*.07) - 22*t
                elif network == 'orbit':
                    y = 164 + n*1.1 + 18*sin(6.1*t+n*.08) - 25*t
                else:
                    y = 153 + n*1.4 - 40*abs(t-.45) - 6*cos(t*6+n*.13)
                at = round(y)*p.w+x
                p.p[at] = shade(stock[at], (4 if x < 68 else 7) if n % 5 else -5)


def face(bank, network):
    key = bank['key']
    if key == 'crownstone':
        return crownstone.face(network)
    product = network or 'debit'
    artist = west_card_art if key in west_card_art.PALETTES else east_card_art
    base = color(artist.PALETTES[key][('debit','wayline','orbit','keystone').index(product)])
    canvas = Canvas(256, 256)
    inks = [shade(base, delta) for delta in (10, 7, 4, 1, -2, -5, -8, -11)]
    for y in range(47,209):
        for x in range(256):
            grain = ((x ^ y) & 1)*8
            canvas.p[y*256+x] = inks[min(7, (x + y-47 + grain) // 54)]
    engraving(canvas, network)
    artist.draw(canvas, key, product)
    title_ink = contrast(canvas.p[66*256+40])
    print_mask(canvas, 12, 54, 24, card_emblems.coverage(key), title_ink)
    print_mask(canvas, 42, 55, *type_plate(key), title_ink)
    chip(canvas, 16, 113)
    imprint = contrast(canvas.p[188*256+38])
    if network:
        print_mask(canvas, 13, 176, 24, card_emblems.coverage(network), imprint)
        print_mask(canvas, 41, 176, *type_plate(network), imprint)
    else:
        canvas.line(16, 183, 81, 183, imprint)
        print_mask(canvas, 15, 182, *type_plate(bank['currency'].lower()), imprint)
    # All four outer tangents coincide with the Crownstone pilot.
    for y in range(256):
        for x in range(256):
            dx = max(8-x, 0, x-247)
            dy = max(55-y, 0, y-200)
            if dx*dx + dy*dy > 64:
                canvas.p[y*256+x] = (0,0,0,0)
    return canvas
