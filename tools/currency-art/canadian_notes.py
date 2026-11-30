"""Original Canadian portrait engravings for Economy. SPDX-License-Identifier: CC0-1.0"""
import math

from art import Canvas, lettering_width
from note_type import lettering
from notes import PALETTES, blend, window


# Subjects follow the mod's portrait and landscape series, in that order.
SUBJECTS = {
    5: ('FOX', 'LAURIER'),
    10: ('DESMOND', 'MACDONALD'),
    20: ('CHARLES III', 'ELIZABETH II'),
    50: ('LAURIER', 'KING'),
    100: ('MACDONALD', 'BORDEN'),
}
GROUP = ('MACDONALD', 'CARTIER', 'MACPHAIL', 'GLADSTONE')
CAPTIONS = {
    'LAURIER': ('WILFRID', 'LAURIER'), 'FOX': ('TERRY', 'FOX'),
    'DESMOND': ('VIOLA', 'DESMOND'), 'MACDONALD': ('JOHN A', 'MACDONALD'),
    'CHARLES III': ('CHARLES III',), 'ELIZABETH II': ('ELIZABETH II',),
    'KING': ('W L MACKENZIE', 'KING'), 'BORDEN': ('ROBERT', 'BORDEN'),
}

# Profile landmarks, from forehead down the near side to the neck. Differences
# in brow, nose, jaw and chin survive even in the four small medallions.
PROFILES = {
    'LAURIER': [(28, 8), (29, 15), (32, 21), (34, 23), (30, 25), (31, 30), (27, 34), (18, 33)],
    'FOX': [(28, 9), (29, 16), (30, 19), (33, 22), (29, 24), (30, 27), (27, 31), (20, 34)],
    'MACDONALD': [(28, 9), (30, 15), (31, 19), (35, 23), (31, 25), (32, 29), (28, 33), (18, 33)],
    'CARTIER': [(29, 9), (30, 16), (32, 21), (35, 22), (32, 25), (32, 30), (28, 34), (17, 32)],
    'MACPHAIL': [(28, 8), (29, 15), (30, 19), (32, 22), (29, 24), (30, 28), (26, 33), (18, 32)],
    'GLADSTONE': [(29, 9), (31, 15), (32, 20), (35, 23), (31, 25), (32, 30), (27, 35), (16, 33)],
    'DESMOND': [(28, 9), (30, 15), (31, 20), (34, 22), (30, 24), (32, 27), (28, 32), (19, 33)],
    'ELIZABETH II': [(28, 8), (30, 15), (31, 20), (33, 22), (29, 24), (30, 29), (26, 32), (17, 32)],
    'CHARLES III': [(28, 8), (30, 15), (31, 19), (35, 23), (31, 25), (32, 29), (27, 33), (17, 32)],
    'KING': [(29, 9), (31, 17), (32, 20), (34, 23), (32, 25), (33, 30), (29, 34), (17, 35)],
    'BORDEN': [(28, 8), (29, 16), (31, 19), (34, 23), (30, 25), (32, 30), (28, 34), (17, 33)],
}
HAIR = {
    'LAURIER': [(7, 23), (6, 14), (10, 7), (18, 3), (27, 4), (30, 7), (24, 8), (20, 11), (13, 13), (14, 21), (11, 26)],
    'FOX': [(7, 24), (5, 20), (6, 16), (4, 13), (7, 9), (7, 6), (11, 5), (14, 2), (19, 3), (23, 1), (27, 4), (30, 4), (32, 9), (29, 13), (26, 11), (24, 14), (21, 11), (18, 14), (16, 13), (13, 22), (10, 25)],
    'MACDONALD': [(7, 28), (5, 23), (6, 19), (4, 15), (7, 10), (6, 7), (11, 5), (14, 2), (20, 3), (25, 2), (30, 5), (31, 10), (28, 12), (28, 8), (23, 7), (20, 10), (15, 11), (15, 19), (13, 21), (13, 27), (10, 30)],
    'CARTIER': [(6, 22), (7, 12), (11, 6), (17, 4), (27, 5), (30, 9), (25, 8), (17, 10), (14, 15), (15, 22), (19, 29), (15, 29), (10, 23)],
    'MACPHAIL': [(5, 24), (6, 13), (9, 6), (16, 3), (24, 3), (30, 7), (28, 12), (24, 10), (20, 9), (14, 13), (15, 20), (13, 28), (9, 30), (5, 28)],
    'GLADSTONE': [(6, 23), (7, 13), (11, 6), (19, 4), (27, 6), (30, 10), (26, 9), (21, 8), (16, 12), (13, 19), (13, 24), (10, 27)],
    'DESMOND': [(6, 29), (4, 25), (5, 21), (3, 17), (5, 11), (9, 8), (10, 4), (17, 2), (22, 3), (26, 2), (30, 5), (31, 9), (28, 12), (23, 12), (20, 9), (16, 13), (15, 22), (12, 28), (9, 31)],
    'ELIZABETH II': [(7, 26), (4, 22), (6, 16), (5, 12), (10, 7), (17, 5), (25, 6), (30, 10), (29, 14), (25, 13), (21, 10), (16, 13), (14, 18), (15, 22), (12, 26)],
    'CHARLES III': [(7, 22), (6, 15), (10, 8), (17, 5), (23, 5), (28, 8), (23, 7), (19, 10), (14, 12), (13, 17), (10, 19), (11, 23)],
    'KING': [(7, 24), (6, 17), (9, 10), (14, 7), (21, 5), (24, 6), (17, 8), (13, 13), (12, 20), (10, 25)],
    'BORDEN': [(7, 23), (7, 13), (11, 6), (16, 4), (24, 5), (29, 8), (28, 11), (24, 8), (19, 8), (14, 12), (14, 22), (11, 25)],
}


def portrait(subject, dark, shadow, mid, pale):
    # Profile landmarks are expressed on the original forty-two-unit grid.
    # Rasterize the contours directly onto the finer engraving plate.
    p = Canvas(84, 100)

    def polygon(points, pigment):
        p.polygon([(2 * x, 2 * y) for x, y in points], pigment)

    def line(x1, y1, x2, y2, pigment):
        p.line(2 * x1, 2 * y1, 2 * x2, 2 * y2, pigment, 2)

    def rect(x1, y1, x2, y2, pigment):
        p.rect(2 * x1, 2 * y1, 2 * x2, 2 * y2, pigment)

    def dot(x, y, pigment):
        p.pixel(2 * x, 2 * y, pigment)

    # The sitter's far shoulder rises into the neck. The jacket is cut away
    # to reveal shirt, stiff collar and cravat, or a runner's singlet.
    polygon([(0, 50), (1, 45), (9, 39), (15, 37), (18, 32), (26, 31),
               (28, 37), (36, 40), (41, 46), (42, 50)], dark)
    polygon([(4, 48), (10, 41), (15, 40), (20, 49)], shadow)
    polygon([(15, 36), (20, 32), (26, 32), (28, 37), (23, 44)], mid)
    if subject == 'FOX':
        polygon([(4, 48), (11, 40), (14, 37), (17, 37), (20, 42),
                   (25, 43), (29, 37), (33, 39), (36, 46), (40, 50), (4, 50)], pale)
        line(15, 38, 18, 43, shadow)
        line(18, 43, 25, 45, shadow)
        line(25, 45, 31, 39, shadow)
    elif subject in ('DESMOND', 'ELIZABETH II', 'MACPHAIL'):
        polygon([(13, 39), (16, 37), (23, 42), (28, 37), (31, 39), (24, 47)], pale)
        line(11, 41, 18, 48, mid)
        if subject == 'ELIZABETH II':
            for x, y in ((14, 37), (16, 39), (19, 40), (22, 41), (25, 40), (27, 38)):
                rect(x, y, x + 2, y + 2, pale)
        elif subject == 'DESMOND':
            rect(13, 41, 16, 43, pale)
    else:
        polygon([(14, 37), (19, 36), (24, 40), (27, 36), (29, 39), (25, 49)], pale)
        polygon([(23, 40), (26, 40), (26, 43), (28, 48), (25, 50), (23, 43)], dark)
        line(12, 40, 18, 45, mid)
        line(18, 45, 17, 47, mid)
        line(17, 47, 21, 49, mid)

    profile = PROFILES[subject]
    polygon([(8, 15), (12, 7), (20, 5)] + profile + [(11, 28)], dark)
    polygon([(9, 15), (13, 8), (20, 6)] + [(x - 1, y) for x, y in profile] + [(12, 27)], mid)
    polygon([(17, 11), (24, 8), (27, 10), (29, 16), (26, 15),
               (22, 16), (17, 15)], pale)
    polygon([(22, 19), (27, 18), (29, 20), (29, 23), (24, 25), (19, 24)], pale)
    line(23, 16, 27, 15, dark)
    rect(25, 18, 28, 19, dark)
    dot(29, 22, shadow)
    line(25, 27, 30, 26, shadow)
    line(23, 31, 27, 31, pale)
    for x, y in ((17, 25), (18, 27), (20, 28)):
        line(x, y, x + 2, y - 1, shadow)

    gray = subject in ('LAURIER', 'BORDEN', 'ELIZABETH II', 'CHARLES III')
    polygon(HAIR[subject], shadow if gray else dark)
    glint = pale if gray else mid
    if subject in ('MACDONALD', 'FOX', 'DESMOND', 'ELIZABETH II'):
        for x, y in ((8, 12), (12, 8), (18, 5), (24, 6), (7, 18)):
            line(x, y + 2, x + 1, y, glint)
            line(x + 1, y, x + 3, y, glint)
    else:
        line(9, 14, 13, 9, glint)
        line(13, 9, 18, 7, glint)
    if subject == 'ELIZABETH II':
        polygon([(10, 8), (8, 2), (14, 5), (17, 0), (20, 5), (24, 1),
                   (25, 7), (29, 5), (27, 10)], dark)
        line(11, 7, 26, 9, pale)
        dot(17, 4, pale)
        rect(14, 24, 16, 26, pale)
    elif subject == 'BORDEN':
        polygon([(23, 25), (27, 23), (30, 24), (33, 25), (31, 27), (28, 26), (23, 28)], dark)
        line(25, 25, 29, 24, mid)
    elif subject == 'MACPHAIL':
        rect(22, 16, 30, 20, dark)
        rect(23, 17, 28, 19, pale)
        line(15, 16, 22, 17, dark)
    elif subject == 'CHARLES III':
        polygon([(10, 17), (14, 17), (15, 20), (13, 24), (10, 23), (9, 20)], mid)
        line(11, 19, 13, 19, pale)
        line(20, 13, 26, 12, shadow)
    # Fine cut lines follow the shoulder and the shaded side of the cheek.
    cut = blend(dark, shadow, .60)
    for y in range(66, 100):
        for x in range(84):
            if (x - y // 2) % 7 == 0 and p.p[y * p.w + x] == dark:
                p.pixel(x, y, cut)
    for x, y in ((39, 45), (40, 48), (42, 51), (44, 54)):
        p.line(x, y, x + 4, y - 2, shadow)
    return p


def maple(p, x, y, ink):
    p.polygon([(x, y + 6), (x + 3, y + 7), (x + 2, y + 3), (x + 4, y + 4),
               (x + 6, y), (x + 8, y + 4), (x + 10, y + 3), (x + 9, y + 7),
               (x + 12, y + 5), (x + 11, y + 9), (x + 8, y + 11), (x + 6, y + 10),
               (x + 5, y + 13), (x + 5, y + 10), (x + 3, y + 11)], ink)


def canadian_note(value, horizontal=False, commemorative=False):
    if commemorative and (value != 10 or not horizontal):
        raise ValueError('The four-person note is a horizontal ten.')
    base = PALETTES['cad'][value]
    dark = blend(base, '#081D2C', .83)
    shadow = blend(base, '#253745', .48)
    pale = blend(base, '#FFFAE1', .79)
    mid = blend(base, pale, .28)
    w, h = (240, 128) if horizontal else (120, 240)
    paper = Canvas(w, h, base)
    text_ink = blend(base, '#000000', .76)
    border = 2
    paper.rect(border, border, w - border, h - border, mid)
    hairline = blend(mid, pale, .55)
    ridge = blend(mid, shadow, .29)
    for x in range(border, w - border):
        crest = round(4 * math.sin(x / 13) + 3 * math.sin(x / 27))
        trough = round(5 * math.cos(x / 17))
        for y in range(border, h - border):
            if (y - crest) % 12 == 0:
                paper.pixel(x, y, hairline)
            elif (y - trough) % 12 == 0:
                paper.pixel(x, y, ridge)

    subject = SUBJECTS[value][1 if horizontal else 0]
    amount = str(value)
    small_width = lettering_width(amount, 2, 3)

    if horizontal:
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

        title_x, title_scale, tracking = 12, 2, 3
        title_y = 10
        if commemorative:
            for i, sitter in enumerate(GROUP):
                paper.blit(portrait(sitter, dark, shadow, mid, pale),
                           61 + i * 29, 43, 29, 39)
            for i, label in enumerate(('MACDONALD  CARTIER', 'MACPHAIL  GLADSTONE')):
                lettering(paper, label, 12, 100 + 11 * i, text_ink, 1, 2)
        else:
            paper.blit(portrait(subject, dark, shadow, mid, pale), 81, 15, 78, 93)
            lettering(paper, ' '.join(CAPTIONS[subject]), 12, 111, text_ink, 1, 2)
        window(paper, 178, 0, 18, h, base)
        # Leave six pixels after the edge mark and at least ten before the portrait.
        portrait_left = 61 if commemorative else 81
        lettering(paper, amount, 22, 70, text_ink, 4, 5,
                           max_width=portrait_left - 22 - 11)
        lettering(paper, amount, w - 11 - small_width, 10, text_ink, 2, 3)
    else:
        title_scale, tracking = 1, 3
        title_x = w - 8 - lettering_width('CANADA', title_scale, tracking)
        title_y = 13
        lettering(paper, amount, 8, 12, text_ink, 3, 4)
        paper.blit(portrait(subject, dark, shadow, mid, pale), 28, 61, 82, 100)
        window(paper, 0, 178, w, 18, base)
        for i, label in enumerate(CAPTIONS[subject]):
            lettering(paper, label, 8, 208 + 11 * i, text_ink, 1, 2)
        lettering(paper, amount, w - 8 - small_width, 216, text_ink, 2, 3)

    lettering(paper, 'CANADA', title_x, title_y, text_ink, title_scale, tracking)
    title_center = title_x + lettering_width('CANADA', title_scale, tracking) // 2
    maple(paper, title_center - 6, title_y + 7 * title_scale + 4, (0, 0, 0, 0))

    sprite = Canvas(256, 256)
    sprite.blit(paper, (256 - w) // 2, (256 - h) // 2)
    return sprite
