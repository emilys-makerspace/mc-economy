"""Original Canadian coin dies in 128-pixel relief. SPDX-License-Identifier: CC0-1.0"""
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'banking-assets'))
from art import Canvas, color, lettering_width, shade


def beaver(c, dark, mid, bright):
    # Broad paddle tail, hunched back, blunt snout and prominent incisors.
    c.polygon([(3,39),(10,37),(24,40),(33,45),(31,50),(21,52),(9,49),(2,44)], dark)
    c.polygon([(4,40),(11,39),(25,43),(28,47),(19,48),(9,45)], mid)
    for x in (8,14,20):
        c.line(x,41,x+3,46,dark)
        c.line(x,45,x+3,42,dark)
    c.polygon([(22,42),(24,33),(29,25),(38,19),(48,17),(58,18),(61,21),(65,18),
               (69,19),(70,24),(75,26),(79,32),(78,37),(74,39),(70,38),(67,42),
               (60,43),(56,48),(62,49),(61,52),(48,52),(46,47),(38,48),(39,51),
               (44,52),(42,54),(29,54),(25,50)], dark)
    c.polygon([(25,39),(28,31),(34,25),(43,21),(50,20),(58,21),(61,25),(58,30),
               (49,34),(43,40),(32,44),(25,44)], mid)
    c.polygon([(29,32),(36,25),(45,21),(54,21),(45,24),(39,28)], bright)
    c.polygon([(58,29),(62,25),(66,22),(71,26),(74,30),(73,33),(77,33),(75,36),
               (69,35),(64,38),(60,36)], mid)
    c.rect(68,27,70,29,dark)
    c.rect(74,38,76,41,bright)
    c.line(62,42,65,46,dark,2)
    for x, y in ((31,37),(35,33),(39,35),(44,28),(48,29),(53,26)):
        c.line(x,y,x+3,y-1,bright)


def schooner(c, dark, mid, bright):
    # Two gaff-rigged masts and a low raked hull with a bowsprit.
    c.line(23,15,27,45,dark,2)
    c.line(47,7,51,44,dark,2)
    c.line(47,8,55,10,mid)
    c.line(49,42,78,36,dark)
    c.polygon([(3,41),(21,43),(52,42),(72,38),(64,47),(53,51),(20,52),(10,49)],dark)
    c.polygon([(7,43),(24,46),(50,45),(67,41),(61,46),(47,48),(19,49)],mid)
    c.line(15,46,50,46,bright)
    c.polygon([(22,19),(18,32),(8,40),(24,40)],mid)
    c.polygon([(25,18),(38,23),(42,38),(28,40)],dark)
    c.polygon([(27,21),(36,25),(39,35),(29,37)],bright)
    c.polygon([(46,12),(32,19),(39,22),(44,37),(49,40)],mid)
    c.polygon([(49,10),(63,19),(67,34),(53,39)],dark)
    c.polygon([(51,14),(61,21),(64,32),(54,36)],bright)
    c.line(51,12,73,37,mid)
    for x,y,w in ((4,54,18),(27,55,18),(53,53,15),(20,58,15)):
        c.line(x,y,x+w,y-1,mid)


def caribou(c, dark, mid, bright):
    # Bust in profile. The tall branching rack and broad brow tine frame the head.
    c.polygon([(18,55),(33,42),(39,34),(36,30),(25,24),(26,22),(36,22),(45,26),
               (52,26),(60,29),(64,35),(73,40),(72,45),(67,46),(54,42),
               (49,45),(43,55),(45,59),(25,59)],dark)
    c.polygon([(26,55),(37,43),(43,34),(42,30),(52,29),(59,32),(61,38),
               (66,40),(67,43),(55,39),(50,39),(43,48),(38,56)],mid)
    c.polygon([(43,30),(50,28),(58,31),(61,34),(54,33),(50,32)],bright)
    c.line(32,25,41,28,bright)
    c.rect(56,34,59,36,dark)
    c.rect(69,40,73,43,dark)
    branches = [
        [(49,29),(43,23),(31,19),(19,12),(13,7)],
        [(32,19),(29,12),(28,6)], [(24,15),(19,7),(19,2)],
        [(39,22),(38,15),(36,11)], [(44,24),(45,18),(43,12)],
        [(50,28),(53,21),(62,17),(66,10),(67,4)],
        [(55,20),(56,12),(53,7)], [(61,17),(62,10),(60,5)],
        [(55,24),(64,23),(70,18)], [(65,23),(69,22),(72,19)],
    ]
    for branch in branches:
        for a,b in zip(branch, branch[1:]):
            c.line(*a,*b,dark,2)
    c.line(32,19,44,23,bright)
    c.line(54,21,61,18,bright)


def arms(c, dark, mid, bright):
    # Quartered shield, crowned crest, rampant supporters and motto scroll.
    c.polygon([(31,14),(48,14),(52,10),(51,18),(30,18),(27,10)],dark)
    c.polygon([(30,9),(34,12),(36,6),(40,11),(44,6),(46,12),(51,9),
               (48,15),(32,15)],mid)
    c.line(33,16,47,16,bright)
    c.rect(39,2,41,8,dark)
    c.rect(37,4,43,6,dark)
    shield = [(25,20),(55,20),(54,38),(50,46),(41,52),(31,46),(27,40)]
    c.polygon(shield,dark)
    c.polygon([(28,23),(52,23),(51,38),(48,43),(41,48),(33,43),(29,37)],bright)
    c.rect(30,24,40,32,mid)
    c.rect(41,33,51,39,mid)
    c.rect(39,23,41,40,dark)
    c.rect(29,32,52,34,dark)
    for y in (25,28):
        c.line(32,y,36,y,dark)
    c.polygon([(43,30),(45,26),(47,27),(48,25),(49,27),(47,30)],dark)
    c.polygon([(32,35),(37,35),(33,40)],dark)
    c.line(45,35,47,38,bright)
    c.polygon([(36,41),(39,42),(40,39),(42,42),(45,41),(43,45),(40,46)],dark)
    # Lion with a looped tail, unicorn with a single projecting horn.
    for left in (True,False):
        def path(points, ink):
            c.polygon([(x if left else 80-x,y) for x,y in points], ink)
        path([(8,39),(12,34),(15,29),(13,25),(16,20),(18,17),(23,16),
              (26,20),(23,23),(19,23),(20,27),(26,25),(28,26),(26,29),
              (20,32),(19,38),(23,43),(28,44),(27,47),(21,46),(16,42),
              (14,46),(10,49),(6,48),(9,44)],dark)
        path([(13,37),(16,30),(16,25),(19,20),(22,19),(20,22),(18,24),
              (18,31),(16,37),(14,40)],mid)
        path([(6,38),(3,34),(2,26),(5,21),(8,21),(8,24),(5,25),(5,32),(9,35)],dark)
    c.polygon([(60,18),(55,8),(58,10),(64,17)],bright)
    c.polygon([(8,49),(24,50),(36,54),(44,54),(57,50),(72,49),(68,54),
               (72,56),(59,56),(43,60),(35,60),(21,56),(9,56),(12,53)],dark)
    c.line(17,53,36,57,bright)
    c.line(44,57,63,53,bright)


def loon(c, dark, mid, bright):
    # Low diving body, upright black head, straight pointed bill, checked mantle.
    c.polygon([(3,40),(16,40),(24,35),(37,32),(46,32),(51,34),(53,29),
               (52,23),(53,19),(57,15),(62,14),(67,16),(69,20),(79,22),
               (70,25),(66,25),(63,30),(65,37),(63,44),(56,48),(25,49),
               (15,46),(8,45)],dark)
    c.polygon([(9,41),(22,39),(30,35),(42,34),(51,36),(53,39),(41,44),
               (24,45),(17,43)],mid)
    for row, (start,end) in enumerate(((30,45),(25,48),(20,43))):
        for x in range(start+row%2,end,5):
            c.rect(x,35+row*3,x+3,37+row*3,bright)
    c.polygon([(53,28),(58,29),(63,26),(62,31),(56,34),(53,32)],bright)
    c.line(55,29,55,32,dark)
    c.line(59,28,59,30,dark)
    c.pixel(64,19,bright)
    c.line(65,39,59,45,mid,2)
    for x,y,w in ((4,49,16),(31,52,29),(52,50,21),(19,55,17)):
        c.line(x,y,x+w,y,mid)


def polar_bear(c, dark, mid, bright):
    # Long neck, small ears, massive shoulders and four broad paws over an ice floe.
    c.polygon([(4,33),(7,26),(13,23),(25,22),(33,18),(41,16),(49,17),
               (55,21),(61,22),(65,20),(68,21),(70,25),(74,27),(79,28),
               (79,32),(73,35),(65,34),(59,32),(55,34),(57,41),(62,46),
               (61,50),(53,50),(47,43),(44,37),(39,39),(34,39),(29,43),
               (22,48),(19,51),(12,51),(12,47),(18,41),(16,37),(11,39),
               (9,45),(6,48),(1,47),(1,43),(4,37)],dark)
    c.polygon([(6,31),(12,26),(23,25),(34,20),(43,18),(49,20),(56,24),
               (63,24),(66,22),(68,25),(74,29),(77,29),(75,32),(68,31),
               (57,29),(52,31),(49,37),(44,34),(34,36),(28,39),(23,39),
               (18,34),(12,36),(7,40)],bright)
    c.polygon([(6,32),(14,28),(22,29),(20,34),(14,35),(9,39),(5,42)],mid)
    c.polygon([(31,24),(39,21),(43,20),(47,21),(40,22),(34,27)],mid)
    c.polygon([(45,33),(50,30),(49,37),(54,44),(57,48),(54,47),(48,41)],mid)
    c.rect(68,26,70,28,dark)
    c.rect(76,28,79,30,dark)
    c.polygon([(6,52),(20,50),(32,52),(45,51),(66,49),(73,52),(61,53),
               (54,57),(18,57),(10,55)],mid)
    c.line(14,53,30,54,bright)
    c.line(44,53,65,51,bright)


DIES = {
    5: (48, '5 CENTS', beaver), 10: (45, '10 CENTS', schooner),
    25: (51, '25 CENTS', caribou), 50: (54, '50 CENTS', arms),
    100: (55, '1 DOLLAR', loon), 200: (58, '2 DOLLARS', polar_bear),
}


def inscription(face, legend, radius, metal, *, top=False, banded=False):
    # Unwrap each destination pixel into straight lettering; the baseline and
    # individual strokes then follow the same arc without gaps between pixels.
    width = lettering_width(legend)
    letters = Canvas(width, 7)
    letters.lettering(legend, 0, 0, '#FFFFFF')
    outer = radius - (5.5 if banded else 6)
    scale = min(1.85, outer * 1.75 / width)
    # On the Toonie, leave a clear silver margin before the inner bevel
    # while retaining the full arc length and spacing of the letters.
    radial_scale = min(scale, 1.42) if banded else scale
    rows = range(64 - radius, 64) if top else range(64, 64 + radius)
    ink = shade(metal, -104)
    for y in rows:
        for x in range(64 - radius, 65 + radius):
            dx, dy = x - 64, y - 64
            depth = outer - math.hypot(dx, dy)
            angle = math.atan2(dx, -dy if top else dy)
            gx = math.floor(width / 2 + angle * outer / scale)
            gy = math.floor(depth / radial_scale if top else 7 - depth / radial_scale)
            if 0 <= gx < width and 0 <= gy < 7 and letters.p[gy * width + gx][3]:
                face.pixel(x, y, ink)


def canadian_coin(value):
    radius, legend, draw = DIES[value]
    silver, gold = color('#B9C7CB'), color('#D8B45E')
    metal = gold if value >= 100 else silver
    rim = silver if value == 200 else metal
    face = Canvas(128,128)
    for y in range(64-radius,65+radius):
        for x in range(64-radius,65+radius):
            dx,dy = x-64,y-64
            angle = math.atan2(dy,dx)
            distance = math.hypot(dx,dy)
            if value == 100:
                segment = math.tau/11
                distance *= math.cos((angle+math.pi/2) % segment-segment/2)/math.cos(segment/2)
            depth = radius-distance
            if depth < 0:
                continue
            shine = round(-3*math.cos(angle-math.pi/4))*8
            # The two-dollar die has a broad silver band and its own inner lip.
            material = rim if value == 200 and depth < 20 else metal
            tone = (3 - int((x+y*.55)/16) % 7)*3
            if depth < 1: tone = -68
            elif depth < 3: tone = 16+shine
            elif depth < 4: tone = -29
            elif value == 200 and 19 <= depth < 21: tone = -40+shine//2
            face.pixel(x,y,shade(material,tone))
    motif = Canvas(80,60)
    draw(motif,shade(metal,-88),shade(metal,-31),shade(metal,49))
    motif_width = min(80, int(radius*1.48))
    motif_height = round(motif_width*.75)
    face.blit(motif,64-motif_width//2,64-motif_height//2,motif_width,motif_height)
    inscription(face, 'CANADA', radius, rim, top=True, banded=value == 200)
    inscription(face, legend, radius, rim, banded=value == 200)
    return face
