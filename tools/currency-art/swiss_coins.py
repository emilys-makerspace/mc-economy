"""Original Swiss denomination-side coin engravings. SPDX-License-Identifier: CC0-1.0"""
import math

from art import Canvas, color, lettering_width, shade
from note_type import lettering


# Circulating diameters in mm, including the unusually small half franc.
DIAMETERS = {5: 17.15, 10: 19.15, 20: 21.05, 50: 18.20,
             100: 23.20, 200: 27.40, 500: 31.45}

LEAVES = {
    'vine': [(0,0),(-.28,.34),(-.5,.41),(-.35,.55),(-.45,.72),
             (-.19,.68),(0,1),(.15,.68),(.43,.75),(.34,.54),(.5,.43),(.26,.37)],
    'oak': [(0,0),(-.14,.24),(-.36,.33),(-.29,.44),(-.12,.45),
            (-.34,.57),(-.29,.69),(-.11,.68),(-.18,.81),(0,1),
            (.17,.85),(.13,.71),(.29,.72),(.32,.61),(.15,.51),
            (.35,.48),(.31,.35),(.12,.31)],
    'rose': [(0,0),(-.23,.35),(-.24,.61),(0,1),(.22,.65),(.20,.29)],
}


def leaf(face, x, y, dx, dy, species, metal):
    # Coordinates run along the midrib. Each side catches light differently.
    outline = LEAVES[species]
    points = [(x + along*dx - across*dy, y + along*dy + across*dx)
              for across, along in outline]
    face.polygon(points, shade(metal, -60))
    edge = points[:1 + next(i for i, p in enumerate(outline) if p == (0,1))]
    face.polygon(edge, shade(metal, 20))
    face.line(round(x), round(y), round(x + .82*dx), round(y + .82*dy), shade(metal, -28))


def flower(face, x, y, size, petals, metal):
    outline = []
    for i in range(petals * 2):
        a = i * math.pi / petals - math.pi/2
        reach = size if i % 2 == 0 else size * .36
        outline.append((x + reach*math.cos(a), y + reach*math.sin(a)))
    face.polygon(outline, shade(metal, -70))
    face.polygon([(x + (px-x)*.75, y-0.5 + (py-y)*.75) for px, py in outline],
                 shade(metal, 35))
    face.pixel(round(x), round(y), shade(metal, -67))


def branch(face, radius, side, species, metal, shield):
    def point(degrees):
        a = math.radians(degrees)
        return round(64 + side*radius*.76*math.sin(a)), round(64 + radius*.77*math.cos(a))

    end = 112 if shield else 146
    for a in range(0, end, 2):
        face.line(*point(a), *point(a+2), shade(metal, -66))
    for i, angle in enumerate(range(14, end-2, 16)):
        x, y = point(angle)
        a = math.radians(angle)
        for spread in (-.72, .72):
            dx = side*math.cos(a - spread) * radius*.20
            dy = -math.sin(a - spread) * radius*.20
            leaf(face, x, y, dx, dy, 'rose' if species == 'edelweiss' else species, metal)
        if species == 'edelweiss' and i in (2, 4, 6):
            flower(face, x, y, radius*.095, 7, metal)
        elif species == 'rose' and i % 3 == 2:
            flower(face, x, y, radius*.06, 5, metal)
        elif species == 'vine' and i % 3 == 1:
            for ox, oy in ((0,0),(2,1),(-1,2),(1,3),(0,5)):
                face.pixel(round(x)+ox, round(y)+oy, shade(metal, -76))


def stamp(face, label, x, y, scale, metal):
    for offset, tone in ((1, 43), (0, -103)):
        lettering(face, label, x+offset, y+offset, shade(metal,tone),
                  scale, 1, edge_contrast=1.5)


def swiss_coin(value):
    radius = round(DIAMETERS[value] * 1.88)
    metal = color('#D0AF63' if value == 5 else '#BCC1C3')
    face = Canvas(128, 128)
    for y in range(64-radius, 65+radius):
        for x in range(64-radius, 65+radius):
            dx, dy = x-64, y-64
            depth = radius - math.hypot(dx, dy)
            if depth < 0:
                continue
            gleam = math.cos(math.atan2(dy, dx) + 2.3)
            tone = round(4*math.sin((x + .6*y)/9) + 3*gleam)
            if depth < 1:
                tone = -57
            elif depth < 3:
                tone = round(12 + 28*gleam)
            elif depth < 3.8:
                tone = -34
            face.pixel(x, y, shade(metal, tone))

    species = {5: ('vine','vine'), 10: ('oak','oak'), 20: ('rose','rose'),
               500: ('edelweiss','rose')}.get(value, ('oak','rose'))
    for side, plant in zip((-1, 1), species):
        branch(face, radius, side, plant, metal, value == 500)

    if value < 50:
        label = str(value)
        stamp(face, label, 64-lettering_width(label,3,1)//2, 53, 3, metal)
    else:
        top = 31 if value == 500 else 53
        number = str(value // 100)
        scale = 3 if value >= 200 else 2
        numeral_width = 13 if value == 50 else lettering_width(number,scale,1)
        x = 64 - (numeral_width + scale*7 + 3)//2
        if value == 50:
            stamp(face,'1',x,top,1,metal)
            face.line(x+1,top+14,x+10,top+1,shade(metal,-98))
            stamp(face,'2',x+8,top+8,1,metal)
        else:
            stamp(face, number, x, top, scale, metal)
        # The denomination side uses the mixed-case Fr. abbreviation.
        x += numeral_width + 3
        stamp(face, 'F', x, top, scale, metal)
        x += 5*scale + 1
        baseline = top + 7*scale - 1
        face.line(x, top+3*scale, x, baseline, shade(metal,-96), 2)
        face.line(x+1, top+4*scale, x+scale+1, top+3*scale, shade(metal,-96), 2)
        face.pixel(x+scale+4, baseline, shade(metal,-100))
        if value == 500:
            face.polygon([(47,59),(81,59),(80,76),(76,83),(64,90),(52,83),(48,76)], shade(metal,-87))
            face.polygon([(49,61),(79,61),(78,75),(74,81),(64,87),(54,81),(50,75)], shade(metal,-17))
            for sx in range(52,79,3):
                half_height = min(15, 26 - abs(64-sx))
                face.line(sx,63,sx,62+half_height,shade(metal,-34))
            face.rect(61,64,67,82,shade(metal,46))
            face.rect(55,70,73,76,shade(metal,46))
        stamp(face, '2025', 64-lettering_width('2025',1,1)//2,
              94 if value == 500 else top + 7*scale + 5, 1, metal)
    # Two stems cross and tie beneath the wreath.
    anchor = round(64 + .77*radius)
    for side in (-1, 1):
        face.line(64, anchor, 64+side*6, anchor+2, shade(metal,-63))
    return face
