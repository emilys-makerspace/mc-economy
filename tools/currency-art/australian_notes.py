"""Original Australian polymer note artwork. SPDX-License-Identifier: CC0-1.0"""
import math
from functools import partial

from art import Canvas, color, lettering_width
from australian_birds import bird
from australian_portraits import portrait
from note_type import lettering
from notes import blend


print_lettering = partial(lettering, edge_contrast=1.5)


SITTERS = {
    5: (('QUEEN', 'QUEEN ELIZABETH II'),),
    10: (('PATERSON', 'BANJO PATERSON'), ('GILMORE', 'DAME MARY GILMORE')),
    20: (('REIBEY', 'MARY REIBEY'), ('FLYNN', 'JOHN FLYNN')),
    50: (('UNAIPON', 'DAVID UNAIPON'), ('COWAN', 'EDITH COWAN')),
    100: (('MELBA', 'DAME NELLIE MELBA'), ('MONASH', 'SIR JOHN MONASH')),
}


def wattle(paper, x, y, size, stem, bloom):
    """A sprig with narrow phyllodes and round flower heads."""
    sprig = Canvas(21, 24)
    sprig.line(3, 22, 16, 4, stem)
    for points in (
        [(6,18),(5,12),(6,9),(8,15)], [(9,15),(14,13),(20,13),(16,16)],
        [(12,10),(11,4),(12,1),(14,7)], [(15,6),(17,2),(20,0),(18,4)],
    ):
        sprig.polygon(points, stem)
    for bx, by in ((3,13),(2,10),(10,5),(15,10),(18,8)):
        sprig.line(bx, by, bx + 3, by + 3, stem)
        sprig.rect(bx-1, by-1, bx+2, by+2, bloom)
        sprig.line(bx-2, by, bx+2, by, bloom)
    paper.blit(sprig, x, y, size, round(size * 24 / 21))


def parliament(paper, shadow, mid, pale):
    # Flag mast and grassed roof of Parliament House, Canberra.
    paper.line(155, 48, 155, 74, shadow)
    paper.polygon([(156,48),(165,49),(163,51),(156,51)], shadow)
    for foot in (143, 149, 161, 167):
        paper.line(155, 59, foot, 77, shadow)
    paper.polygon([(128,87),(144,76),(165,76),(179,87)], mid)
    paper.rect(133, 84, 176, 92, shadow)
    paper.rect(134, 85, 175, 87, pale)
    for x in range(136, 174, 5):
        paper.rect(x, 88, x + 2, 91, pale)
    paper.line(129, 93, 178, 93, shadow)


# Ink at the cut edges, secondary ink around the portrait and the wattle bloom.
INKS = {
    5:   ('#B986AC', '#D7A78C', '#F1CA4E'),
    10:  ('#57A5BF', '#98BB91', '#ECD975'),
    20:  ('#D77A58', '#DDAB60', '#F5CF53'),
    50:  ('#DCAC4F', '#CAB665', '#FFE076'),
    100: ('#74A67C', '#82B5AD', '#EFC442'),
}
WORDS = {5: 'FIVE', 10: 'TEN', 20: 'TWENTY', 50: 'FIFTY', 100: 'ONE HUNDRED'}


def printed_polymer(width, base, accent):
    paper = Canvas(width, 100)
    # A broad, warm transition around the window and two crossing fans of fine lines.
    for y in range(paper.h):
        bend = 4 * math.sin(y / 19)
        for x in range(width):
            t = x / width
            light = math.exp(-((t - .43 - bend / width) / .23) ** 2)
            field = blend(base, accent, .72 * light)
            field = blend(field, '#FFF8DD', .12 + .53 * light)
            a = (x + round(4 * math.sin(y / 9)) + y) % 7
            b = (x + round(7 * math.sin(y / 18)) - y) % 9
            if a == 0 or b == 0:
                field = blend(field, '#FFF7DB', .30)
            paper.pixel(x, y, field)
    return paper


def floral_window(paper, centre, value, bloom):
    # Curved polymer edges frame tinted leaves, flower heads and the native bird.
    for y in range(paper.h):
        drift = round(2.5 * math.sin(y / 16))
        half = 12 + round(2 * math.cos(y / 11))
        for dx in range(-half, half + 1):
            alpha = 136 if abs(dx) >= half - 1 else 62
            paper.pixel(centre + drift + dx, y, (236, 240, 223, alpha))
    stem = (109, 137, 119, 170)
    for x, y, size in ((centre-11, 0, 22), (centre-14, 23, 18),
                       (centre-10, 68, 23), (centre-14, 87, 15)):
        wattle(paper, x, y, size, stem, blend(bloom, '#FFFFD9', .12)[:3] + (216,))
    for dx, y, radius in ((-7,17,3),(8,32,4),(-8,69,4),(6,82,3)):
        cx = centre + dx
        for dy in range(-radius, radius + 1):
            for offset in range(-radius, radius + 1):
                if offset**2 + dy**2 <= radius**2:
                    shade = .6 if (offset + 2*dy) % 4 == 0 else .14
                    paper.pixel(cx+offset, y+dy, blend(bloom, '#FFF3B5', shade)[:3] + (224,))
    paper.blit(bird(value), centre - 13, 41, 26, 26)


def australian_note(value):
    base, accent, bloom = INKS[value]
    width = {5: 200, 10: 211, 20: 222, 50: 233, 100: 244}[value]
    paper = printed_polymer(width, base, accent)
    ink = blend(base, '#121923', .83)
    centre = round(width * .367)
    floral_window(paper, centre, value, bloom)
    wattle(paper, 2, 1, 19, blend(base, '#365F50', .58), blend(bloom, '#FFF8CC', .43))
    sitters = SITTERS[value]
    hero_x = centre + 17
    hero_width = round(width * .36)
    # Place the signature-side sitter large on the right with the reverse subject
    # across the window. Mirror both engravings so they face into the composition.
    for index, (subject, name) in enumerate(sitters):
        plate = portrait(subject, '#37383D', '#746E71', '#ACA5A0', '#E7DED0')
        plate.p = [plate.p[y*plate.w + plate.w-1-x] for y in range(plate.h) for x in range(plate.w)]
        if index == 0:
            paper.blit(plate, hero_x, 4, hero_width, 85)
            print_lettering(paper, name, hero_x, 91, ink, 1, 1, max_width=width - hero_x - 4)
        else:
            paper.blit(plate, 7, 20, centre - 28, 48)
            print_lettering(paper, name, 4, 71, ink, 1, 1, max_width=centre - 19)
    if value == 5:
        scene = Canvas(180, 96)
        parliament(scene, ink, blend(base, accent, .5), '#F1E8D3')
        paper.blit(scene.crop(127, 46, 53, 49), 5, 21, 48, 44)
        print_lettering(paper, 'PARLIAMENT HOUSE', 4, 71, ink, 1, 1, max_width=centre - 19)

    # The number sits in the upper right, with the written value along the short edge.
    amount = str(value)
    amount_width = min(lettering_width(amount, 4, 3), width - hero_x - hero_width - 3)
    print_lettering(paper, amount, width - amount_width - 3, 3, ink, 4, 3, max_width=amount_width)
    legend = WORDS[value] + ' DOLLARS'
    strip = Canvas(min(61, lettering_width(legend, 1, 1)), 7, base)
    print_lettering(strip, legend, 0, 0, ink, 1, 1, max_width=strip.w)
    for x in range(strip.w):
        for y in range(strip.h):
            pigment = strip.p[y * strip.w + x]
            if pigment != color(base):
                paper.pixel(width - 9 + y, 33 + strip.w - 1 - x, pigment)
    print_lettering(paper, 'AUSTRALIA', 5, 86, ink, 2, 3, max_width=centre - 21)
    sprite = Canvas(256, 256)
    sprite.blit(paper, (256 - width) // 2, (256 - paper.h) // 2)
    return sprite
