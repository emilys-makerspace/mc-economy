"""Original bauhinia reliefs for the seven Hong Kong circulation coins. SPDX-License-Identifier: CC0-1.0"""
from math import atan2, cos, hypot, sin

from art import Canvas, color, lettering_width, shade
from coins import inscription
from note_type import lettering


# Denominations in cents, diameters in millimetres.
DIAMETERS = {10: 17.5, 20: 19, 50: 22.5, 100: 25.5, 200: 28, 500: 27, 1000: 24}
BRASS = color('#CBA95E')
NICKEL = color('#B9BEC0')


def engraved_line(die, path, ink):
    for start, end in zip(path, path[1:]):
        die.line(*start, *end, ink)


def bauhinia(metal):
    """Five uneven, folded petals and the orchid tree flower's long sweeping stamens."""
    die = Canvas(70, 56)
    petals = [
        ([(32,35),(24,30),(14,28),(6,24),(2,18),(3,12),(8,8),(16,8),
          (24,12),(30,20),(35,30)], [(6,14),(15,15),(24,21),(32,31)]),
        ([(32,35),(26,23),(23,15),(22,8),(25,3),(31,1),(36,3),
          (40,10),(40,18),(36,27)], [(28,5),(32,11),(34,20),(34,29)]),
        ([(34,32),(38,18),(46,9),(52,6),(59,6),(64,10),(64,16),
          (59,22),(52,26),(44,29),(36,35)], [(59,10),(51,16),(45,22),(38,29)]),
        ([(35,34),(45,28),(53,25),(61,26),(67,30),(68,36),(63,41),
          (55,43),(46,41),(39,38)], [(62,30),(54,31),(44,34),(37,35)]),
        ([(33,34),(27,40),(20,45),(13,48),(7,46),(5,41),(7,35),
          (14,31),(22,31),(28,33)], [(9,42),(16,38),(23,35),(30,34)]),
    ]
    for points, fold in petals:
        die.polygon(points, shade(metal, 14))
        engraved_line(die, points + points[:1], shade(metal, -62))
        engraved_line(die, points[2:6], shade(metal, 49))
        engraved_line(die, fold, shade(metal, -32))
        engraved_line(die, [(x,y+1) for x,y in fold], shade(metal, 36))
    for path in [[(34,34),(36,40),(41,45),(49,45),(53,42)],
                 [(33,35),(34,41),(39,48),(46,50),(51,49)],
                 [(32,36),(31,41),(34,48),(38,52),(42,53)]]:
        engraved_line(die, path, shade(metal, -76))
        engraved_line(die, [(x+1,y-1) for x,y in path], shade(metal, 41))
        x,y = path[-1]
        die.rect(x-1,y-1,x+2,y+1,shade(metal,-80))
    return die


def hong_kong_coin(value):
    radius = round(DIAMETERS[value] * 2.08)
    scalloped = value in (20, 200)
    bimetal = value == 1000
    field = BRASS if value < 100 or bimetal else NICKEL
    face = Canvas(128, 128)
    for y in range(64-radius, 65+radius):
        for x in range(64-radius, 65+radius):
            dx, dy = x-64, y-64
            distance = hypot(dx,dy)
            angle = atan2(dy,dx)
            edge = radius
            if scalloped:
                edge -= .032*radius*(1+cos(12*angle))
            depth = edge-distance
            if depth < 0:
                continue
            metal = NICKEL if bimetal and distance > .67*radius else field
            light = cos(angle+2.35)
            tone = round(5*sin((x+y*.7)/12)+3*light)
            if depth < 1:
                tone = -72
            elif depth < 3:
                tone = round(16+33*light)
                milled = value in (50,100,500) or (bimetal and cos(8*angle)>0)
                if milled and cos(96*angle) > .42:
                    tone -= 22
            elif depth < 4:
                tone = -28
            elif bimetal and abs(distance-.67*radius) < 1.5:
                tone = round(-23+21*sin(angle*62+distance*1.9))
            face.pixel(x,y,shade(metal,tone))

    inscription(face,'HONG KONG',radius-(2 if scalloped else 0),
                NICKEL if bimetal else field,top=True,banded=bimetal)
    width = round(radius*(.82 if bimetal else 1.06))
    height = round(width*56/70)
    face.blit(bauhinia(field),64-width//2,64-height//2,width,height)
    number = str(value if value < 100 else value//100)
    scale = 2
    left = 64-lettering_width(number,scale,1)//2
    top = 64+height//2+1
    lettering(face,number,left+1,top+1,shade(field,38),scale,1)
    lettering(face,number,left,top,shade(field,-100),scale,1,edge_contrast=1.45)
    return face
