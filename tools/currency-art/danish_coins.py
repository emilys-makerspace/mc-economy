"""Original denomination-side engravings of the Danish circulation coins. SPDX-License-Identifier: CC0-1.0"""
import math

from art import Canvas, color, lettering_width, shade
from coins import inscription
from note_type import lettering


# Diameters in millimetres from Danmarks Nationalbank's circulation coin sequence.
DIAMETERS = {50: 21.50, 100: 20.25, 200: 24.50, 500: 28.50, 1000: 23.35, 2000: 27.00}


def linework(face, points, ink, width=1):
    for a, b in zip(points, points[1:]):
        face.line(*a, *b, ink, width)


def royal_arms(metal):
    """Christian V's closed crown above the quartered royal shield."""
    plate = Canvas(52, 73)
    dark, mid, light = (shade(metal, tone) for tone in (-90, -31, 40))
    # Paired vermilion arches swept up to the orb and cross.
    for side in (-1, 1):
        def arch(points):
            return [(26 + side*x, y) for x, y in points]
        linework(plate, arch([(1,8),(5,10),(12,9),(17,12),(18,16),(15,22)]), dark, 2)
        linework(plate, arch([(1,10),(7,13),(9,16),(9,21)]), mid, 2)
        linework(plate, arch([(4,11),(10,11),(14,12)]), light)
    plate.line(26,2,26,9,dark,2)
    plate.line(23,4,29,4,dark)
    plate.rect(24,8,29,11,light)
    plate.polygon([(8,18),(16,22),(17,17),(22,21),(26,15),(30,21),
                   (35,17),(36,22),(44,18),(40,27),(12,27)], dark)
    plate.line(13,24,39,24,light)
    for x in (16,21,26,31,36):
        plate.pixel(x,26,light)

    boundary = [(5,30),(47,30),(46,48),(43,57),(36,64),(26,70),
                (16,64),(9,57),(6,48)]
    plate.polygon(boundary, dark)
    plate.polygon([(8,32),(44,32),(43,49),(40,56),(34,62),(26,67),
                   (18,62),(12,56),(9,48)], shade(metal, 14))
    plate.line(25,32,25,66,dark,2)
    plate.line(9,48,43,48,dark,2)
    # Lions in the upper left, a horned ram upper right, an upright bear
    # lower left and the paired Schleswig lions lower right.
    for x,y,w in ((11,34,10),(11,39,10),(11,44,9),(28,52,11),(28,57,7)):
        linework(plate, [(x,y),(x+2,y-1),(x+3,y+1),(x+w-2,y+1),(x+w,y-1)], dark)
        plate.line(x+3,y+1,x+2,y+3,dark)
        plate.line(x+w-3,y+1,x+w-2,y+3,dark)
    plate.polygon([(30,37),(31,34),(34,34),(35,37),(40,37),(42,39),
                   (40,42),(36,42),(33,40),(31,40)],dark)
    linework(plate, [(32,35),(31,36),(31,38),(33,38)],light)
    for x in (34,39):
        plate.line(x,40,x-1,45,dark)
    plate.polygon([(18,50),(21,51),(21,54),(19,55),(22,57),(21,59),
                   (18,57),(17,60),(19,62),(17,63),(14,60),(14,57),
                   (15,55),(13,54),(13,53),(16,53)],dark)
    plate.polygon([(22,43),(30,43),(30,51),(26,56),(22,51)],dark)
    plate.rect(24,45,29,50,mid)
    plate.line(25,45,25,51,light)
    plate.line(27,45,27,51,light)
    return plate


def palace_mark(face, x, y, size, metal):
    # Four joined octagons reference the four palaces at Amalienborg.
    for ox, oy in ((0,-.66),(.66,0),(0,.66),(-.66,0)):
        for shift, tone in ((1,36),(0,-72)):
            points = []
            for i in range(8):
                angle = (i+.5)*math.tau/8
                points.append((round(x+(ox+.5*math.cos(angle))*size)+shift,
                               round(y+(oy+.5*math.sin(angle))*size)+shift))
            linework(face, points + points[:1], shade(metal,tone))


def danish_coin(value):
    radius = round(DIAMETERS[value]*2.05)
    pierced = value in (100, 200, 500)
    metal = color('#BD855F' if value == 50 else '#BDC3C5' if pierced else '#D3B474')
    face = Canvas(128,128)
    hole = round(radius*.20)
    for y in range(64-radius,65+radius):
        for x in range(64-radius,65+radius):
            dx, dy = x-64, y-64
            dist = math.hypot(dx,dy)
            depth = radius-dist
            if depth < 0 or (pierced and dist < hole):
                continue
            angle = math.atan2(dy,dx)
            gleam = math.cos(angle + 2.3)
            tone = round(4*math.sin((x+.8*y)/10) + 3*gleam)
            if depth < 1:
                tone = -60
            elif depth < 3:
                tone = round(18+25*gleam)
                milled = value in (100,500) or (value in (200,2000) and int((angle+math.pi)*8)%2 == 0)
                if milled and math.cos(angle*radius*1.8) > .45:
                    tone -= 25
            elif depth < 4:
                tone = -27
            elif pierced and dist-hole < 2:
                tone = round(-31-27*gleam)
            face.pixel(x,y,shade(metal,tone))

    if pierced:
        inscription(face, '1 KRONE' if value == 100 else f'{value//100} KRONER', radius, metal, top=True)
        inscription(face, 'DANMARK', radius, metal)
        for side in (-1,1):
            palace_mark(face, 64+side*round(radius*.55),64,round(radius*.14),metal)
    elif value == 50:
        for label, scale, y in (('50',4,40),('ORE',2,73)):
            x = 64-lettering_width(label,scale,2)//2
            for offset,tone in ((1,34),(0,-90)):
                ink = shade(metal,tone)
                lettering(face,label,x+offset,y+offset,ink,scale,2,edge_contrast=1.45)
                if label == 'ORE':
                    face.line(x-1+offset,y+13+offset,x+10+offset,y+offset,ink)
        face.polygon([(60,94),(61,92),(63,92),(64,94),(66,92),(68,93),(68,95),(64,99)],shade(metal,-80))
    else:
        width = round(radius*.78)
        height = round(width*73/52)
        face.blit(royal_arms(metal),64-width//2,64-height//2-6,width,height)
        for label, side in (('20',-1),('25',1)):
            lettering(face,label,64+side*round(radius*.60)-6,59,shade(metal,-93),1,2,edge_contrast=1.5)
        inscription(face,f'{value//100} KRONER',radius,metal)
    return face
