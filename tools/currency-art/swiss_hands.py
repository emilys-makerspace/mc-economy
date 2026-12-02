"""Original Swiss ninth-series gesture illustrations. SPDX-License-Identifier: CC0-1.0"""
import math

from art import Canvas, color
from notes import blend


def stroke(plate, points, ink):
    for a, b in zip(points, points[1:]):
        plate.line(*a, *b, ink)


def contour(plate, points, ink, fill):
    plate.polygon(points, fill)
    stroke(plate, points + [points[0]], ink)


def pinching_hand(plate, dark, mid, pale):
    # A side view: the index hooks over the stem, the thumb closes underneath.
    contour(plate, [(4,55),(14,48),(19,40),(25,34),(36,28),(44,27),(49,29),
                    (54,34),(54,38),(51,39),(47,35),(43,33),(37,35),(33,39),
                    (40,39),(48,36),(53,36),(55,38),(54,41),(46,45),
                    (43,51),(39,54),(35,54),(32,58),(27,60),(23,60),(13,68)],
            dark, mid)
    plate.polygon([(5,54),(16,48),(23,39),(35,32),(44,29),(50,32),
                   (43,31),(35,34),(27,41),(23,47),(14,52)], pale)
    plate.polygon([(24,47),(31,42),(41,41),(51,37),(53,38),(45,43),
                   (36,45),(30,49)], pale)
    stroke(plate, [(25,47),(31,42),(36,40)], dark)
    stroke(plate, [(43,46),(39,49),(34,50),(31,53)], dark)
    stroke(plate, [(36,53),(31,55),(27,55)], dark)
    stroke(plate, [(16,50),(20,49),(23,50)], pale)
    plate.line(47,39,50,38,mid)


def baton(plate, dark, mid, pale):
    plate.polygon([(72,2),(73,2),(48,42),(46,42)], pale)
    plate.line(48,42,73,2,dark)
    plate.line(47,43,42,51,dark,2)
    pinching_hand(plate, dark, mid, pale)


def prism(plate, dark, mid, pale):
    contour(plate, [(4,61),(12,53),(20,41),(29,34),(36,30),(41,25),
                    (43,26),(42,31),(37,36),(31,42),(42,40),(49,36),
                    (53,31),(56,29),(59,30),(59,33),(53,41),(49,50),
                    (42,55),(34,56),(29,60),(20,68)], dark, mid)
    plate.polygon([(6,60),(15,52),(21,43),(30,36),(39,30),
                   (35,35),(28,43),(20,51),(17,57)], pale)
    stroke(plate, [(26,49),(34,44),(41,43),(50,38)], pale)
    stroke(plate, [(47,47),(40,51),(34,52)], dark)
    stroke(plate, [(42,54),(35,54),(30,57)], dark)
    glass = [(36,31),(46,9),(63,33),(57,36),(38,36)]
    contour(plate, glass, dark, pale)
    plate.polygon([(46,11),(62,32),(56,34)], blend(mid, '#8DB9C2', .6))
    plate.line(46,11,56,34,mid)
    plate.line(37,32,60,32,mid)
    plate.line(25,21,40,24,pale)
    for y, hue in ((20,'#D96366'),(23,'#D69E53'),(26,'#73A0A6')):
        plate.line(55,24,75,y,hue)


def dandelion(plate, dark, mid, pale):
    stroke(plate, [(45,47),(51,34),(52,25),(49,17)], dark)
    for i in range(16):
        angle = math.tau * i / 16
        x = 49 + round(10 * math.cos(angle))
        y = 17 + round(10 * math.sin(angle))
        plate.line(49,17,x,y,mid)
        plate.line(x-1,y-1,x+1,y+1,pale)
        plate.pixel(x+1,y-1,pale)
    for x,y in ((61,11),(68,15),(72,6)):
        plate.line(x-2,y+3,x,y,mid)
        stroke(plate, [(x-2,y-1),(x,y),(x+2,y-2)], pale)
    pinching_hand(plate, dark, mid, pale)


def water(plate, dark, mid, pale):
    # Two cupped palms hold a reflective pool. Fingertips project above its rim.
    outline = [(3,22),(4,18),(7,18),(14,29),(11,18),(12,14),(15,16),
               (22,29),(19,15),(20,12),(23,13),(30,29),(29,19),(31,16),
               (34,18),(37,30),(41,38),(44,46),(42,54),(35,60),
               (28,67),(15,60),(18,54),(15,46),(9,38)]
    for mirror in (True, False):
        def side(points):
            return [(79-x if mirror else x, y) for x,y in points]
        contour(plate, side(outline), dark, mid)
        plate.polygon(side([(4,20),(13,30),(22,37),(30,41),(36,49),(28,45),
                            (16,40),(10,34)]), pale)
        stroke(plate, side([(18,46),(25,48),(31,54)]), dark)
        stroke(plate, side([(15,29),(20,34),(26,36)]), dark)
    contour(plate, [(16,30),(26,28),(35,30),(42,27),(53,29),(63,27),
                    (59,33),(51,36),(47,40),(39,41),(32,38),(23,36)],
            dark, blend(mid, '#6DAED6', .65))
    for x,y,length in ((21,31,8),(37,32,7),(49,30,8),(35,37,8)):
        plate.line(x,y,x+length,y,pale)
    for x,y in ((41,46),(44,55),(39,60)):
        plate.polygon([(x,y),(x+2,y+4),(x,y+6),(x-1,y+4)], pale)


def handshake(plate, dark, mid, pale):
    contour(plate, [(2,22),(12,21),(22,24),(29,21),(35,20),(45,23),
                    (56,32),(61,37),(63,40),(61,43),(59,43),(58,47),
                    (55,48),(53,51),(50,51),(47,54),(44,53),(36,48),
                    (27,45),(18,39),(13,37),(4,40)], dark, mid)
    plate.polygon([(3,23),(12,22),(22,26),(30,23),(35,22),(46,26),
                   (49,30),(36,27),(27,30),(22,30),(13,26)], pale)
    contour(plate, [(77,16),(65,20),(54,22),(48,20),(42,19),(36,20),
                    (31,24),(25,30),(25,33),(28,34),(33,32),(38,28),
                    (43,28),(52,32),(60,40),(67,35),(77,33)], dark, pale)
    plate.polygon([(27,32),(36,24),(42,23),(48,24),(54,26),(66,24),(77,20),
                   (77,24),(66,27),(54,29),(44,26),(38,26),(31,32)], mid)
    for x,y in ((30,39),(35,42),(40,45),(45,48)):
        contour(plate, [(x-4,y+3),(x-3,y),(x,y-2),(x+2,y-1),(x+3,y+1),
                        (x,y+5),(x-2,y+5)], dark, pale)
    for x,y in ((46,34),(49,40),(45,43)):
        plate.line(x,y,x+8,y+6,dark)


GESTURES = {10: baton, 20: prism, 50: dandelion, 100: water, 1000: handshake}


def hand(value, dark, mid, pale):
    plate = Canvas(80, 70)
    GESTURES[value](plate, dark, mid, pale)
    # Short burin strokes model the shaded planes without obscuring the contours.
    body = color(mid)
    hatch = blend(mid, dark, .28)
    for y in range(2, plate.h - 2):
        for x in range(2,78):
            i = y * plate.w + x
            if plate.p[i] == body and (x + 2*y) % 9 == 0:
                plate.pixel(x,y,hatch)
    return plate
