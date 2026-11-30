"""Original Australian circulation coin engravings. SPDX-License-Identifier: CC0-1.0"""
import math

from coins import inscription
from art import Canvas, color, shade


def stroke(c, points, ink, width=1):
    for (x, y), (xx, yy) in zip(points, points[1:]):
        c.line(x, y, xx, yy, ink, width)


def star(c, x, y, radius, tips, ink):
    points = []
    for i in range(2 * tips):
        angle = i * math.pi / tips - math.pi / 2
        r = radius if i % 2 == 0 else radius * .4
        points.append((x + r * math.cos(angle), y + r * math.sin(angle)))
    c.polygon(points, ink)


def echidna(c, dark, mid, light):
    # Dome of layered quills, digging claws and a tapered toothless snout.
    c.polygon([(4,38),(8,26),(19,15),(32,10),(45,12),(57,19),(63,28),
               (65,34),(77,43),(74,45),(57,40),(53,44),(51,48),(44,49),
               (42,43),(27,44),(22,49),(16,49),(16,43),(8,42)],dark)
    c.polygon([(50,28),(59,27),(63,35),(74,42),(60,38),(54,38)],mid)
    c.line(62,36,73,42,light)
    c.pixel(60,32,dark)
    for x,y in ((7,33),(10,26),(16,21),(23,16),(31,14),(39,14),(47,17),
                (13,35),(19,29),(25,24),(33,22),(40,23),(47,25),(53,28),
                (16,40),(24,36),(32,32),(39,32),(46,34),(29,40),(37,39)):
        c.polygon([(x-4,y+4),(x+1,y-5),(x+4,y+3)],mid)
        c.line(x-3,y+3,x+1,y-5,light)
    for x in (16,20,44,48):
        c.line(x,47,x-2,50,light)


def lyrebird(c, dark, mid, light):
    # Each outer tail feather turns back on itself to form the lyre.
    for outer in (
        [(38,39),(29,33),(15,26),(8,20),(7,14),(10,10),(14,10),(17,13),(16,17),(13,18)],
        [(38,39),(37,28),(33,18),(33,10),(37,5),(42,5),(46,9),(46,13),(42,16),(40,15)]
    ):
        stroke(c,outer,dark,3)
        stroke(c,outer,light)
    for i in range(6):
        x,y = 12+i*4,8+abs(i-3)*2
        stroke(c,[(38,38),(28+i,28),(x,y)],mid)
        for step in (.25,.5,.72):
            fx,fy = round(38+(x-38)*step),round(38+(y-38)*step)
            c.line(fx,fy,fx-3,fy-1,light)
    c.polygon([(31,36),(40,34),(48,33),(54,29),(57,22),(60,19),(65,19),
               (68,22),(76,24),(68,26),(65,26),(62,33),(60,40),(52,45),
               (44,45),(39,42),(31,39),(24,40)],dark)
    c.polygon([(41,37),(49,35),(57,30),(54,38),(48,42),(39,40)],mid)
    stroke(c,[(42,38),(49,37),(54,33)],light)
    c.pixel(64,22,light)
    for x,y in ((46,45),(54,43)):
        stroke(c,[(x,y),(x-1,50),(x+2,52),(x+6,52)],dark)
        c.line(x+2,52,x-2,54,dark)


def platypus(c, dark, mid, light):
    # Broad paddle tail at left, webbed feet and a flat bill at right.
    c.polygon([(2,32),(7,26),(15,24),(23,27),(30,25),(38,19),(47,18),
               (54,20),(59,23),(64,23),(69,27),(68,30),(75,31),(79,34),
               (77,37),(70,37),(64,34),(57,34),(51,36),(46,39),(53,44),
               (53,47),(46,46),(42,43),(40,45),(37,41),(31,40),(28,43),
               (27,48),(24,46),(21,48),(21,44),(18,45),(21,39),(26,35),
               (21,32),(14,34),(6,35)],dark)
    c.polygon([(5,31),(12,27),(19,28),(22,30),(13,32)],mid)
    c.polygon([(26,31),(35,24),(46,21),(54,23),(61,25),(59,29),
               (50,31),(43,36),(33,36)],mid)
    stroke(c,[(30,29),(37,24),(47,22),(53,24)],light)
    c.line(68,32,75,34,light)
    c.pixel(63,26,light)
    for x,y,w in ((6,40,10),(10,20,13),(35,14,15),(57,41,14),(34,49,8)):
        stroke(c,[(x,y),(x+4,y-1),(x+w,y)],mid)


def kangaroo(c, dark, mid, light):
    # A long counterbalancing tail, folded hind leg, ears and narrow forearms.
    c.polygon([(1,39),(13,37),(23,33),(31,26),(41,24),(47,21),(52,15),
               (53,9),(51,2),(56,6),(56,10),(59,3),(60,5),(59,11),
               (63,12),(68,16),(65,19),(59,18),(57,24),(53,29),(58,33),
               (62,32),(61,36),(56,37),(49,32),(43,37),(35,40),(29,43),
               (34,47),(44,47),(47,50),(33,51),(21,44),(22,40),(29,36),
               (23,37),(14,40),(5,41)],dark)
    c.polygon([(24,35),(32,29),(41,26),(48,25),(41,32),(32,36)],mid)
    stroke(c,[(29,33),(36,28),(41,27)],light)
    stroke(c,[(41,37),(36,39),(30,41)],mid)
    c.pixel(61,14,light)


def five_kangaroos(c, dark, mid, light):
    roo = Canvas(70,53)
    kangaroo(roo,dark,mid,light)
    for x,y,w in ((11,5,22),(38,1,18),(51,9,22),(51,30,25),(3,15,49)):
        c.blit(roo,x,y,w,round(w*53/70))


def coat_of_arms(c, dark, mid, light):
    # Supporters flank the six-part shield under the seven-point Commonwealth Star.
    roo = Canvas(70,53)
    kangaroo(roo,dark,mid,light)
    c.blit(roo,0,12,31,33)
    c.polygon([(53,25),(58,24),(61,18),(61,12),(57,12),(52,10),(57,8),
               (63,8),(66,11),(66,19),(65,24),(70,25),(74,29),(78,36),
               (73,34),(75,38),(70,37),(66,34),(63,35),(58,32)],dark)
    stroke(c,[(64,12),(64,19),(62,24)],light)
    stroke(c,[(59,27),(66,26),(71,30)],mid,2)
    for x in (62,67):
        stroke(c,[(x,33),(x-2,39),(x+1,44),(x-3,45)],dark)
    c.polygon([(25,18),(53,18),(52,33),(48,40),(40,46),(32,41),(27,34)],dark)
    c.polygon([(28,21),(50,21),(49,33),(46,38),(40,42),(33,38),(30,33)],light)
    for x in (35,43):
        c.line(x,21,x,39,dark)
    c.line(29,29,49,29,dark)
    for x,y in ((31,25),(39,24),(46,25),(33,34),(39,36),(46,33)):
        c.line(x-1,y+1,x+1,y-1,mid,2)
    star(c,39,10,8,7,dark)
    star(c,39,10,5,7,light)
    for side in (-1,1):
        for j in range(6):
            x,y = 40+side*(7+4*j),51-j
            c.line(x,y,x+side*4,y-4,mid)
            c.pixel(x+side*3,y-4,light)
    stroke(c,[(21,49),(32,51),(40,52),(48,51),(59,49)],dark,2)


def elder(c, dark, mid, light):
    # An original profile study beside the Southern Cross and native grass.
    c.polygon([(24,52),(28,46),(36,43),(39,39),(36,36),(34,28),(34,20),
               (37,13),(43,8),(51,6),(58,7),(63,10),(65,15),(64,19),
               (66,22),(65,24),(70,29),(69,31),(65,31),(65,34),(64,36),
               (64,40),(60,43),(54,44),(53,47),(62,50),(67,54),(30,55)],dark)
    c.polygon([(40,22),(44,17),(51,15),(60,16),(63,20),(61,22),
               (64,25),(68,29),(63,30),(62,33),(57,33),(53,36),
               (47,33),(43,29),(40,29)],mid)
    c.polygon([(46,20),(53,17),(60,18),(61,20),(54,20),(50,23),(47,24)],light)
    c.polygon([(52,25),(57,22),(62,23),(59,25),(54,26)],dark)
    c.polygon([(43,30),(47,33),(52,35),(56,33),(61,33),(63,36),(61,41),
               (56,43),(50,41),(45,37)],mid)
    for x,y in ((45,34),(48,35),(51,37),(54,36),(56,38),(59,36)):
        c.line(x,y,x+1,y+3,light)
    for x,y in ((36,20),(38,16),(40,13),(44,11),(48,9),(53,9),(57,10)):
        stroke(c,[(x,y+2),(x+1,y),(x+3,y)],mid)
    stroke(c,[(43,44),(48,47),(53,47)],mid,2)
    c.line(36,47,31,51,light)
    for x,y,r in ((11,18,3),(20,11,3),(28,23,3),(18,36,3),(23,26,2)):
        star(c,x,y,r,5,dark)
    for x,y in ((5,41),(7,37),(11,39),(15,41),(18,44)):
        stroke(c,[(12,50),(12,46),(x,y)],mid)
    c.line(12,49,10,37,dark)


# Keep the real diameter ordering while retaining readable inventory legends.
DIES = {
    5: (43,'5 CENTS',echidna),
    10: (48,'10 CENTS',lyrebird),
    20: (54,'20 CENTS',platypus),
    50: (58,'50 CENTS',coat_of_arms),
    100: (50,'1 DOLLAR',five_kangaroos),
    200: (45,'2 DOLLARS',elder),
}


def australian_coin(value):
    radius, legend, draw = DIES[value]
    metal = color('#D3B166' if value >= 100 else '#BEC7CD')
    face = Canvas(128,128)
    for y in range(64-radius,65+radius):
        for x in range(64-radius,65+radius):
            dx,dy = x-64,y-64
            angle = math.atan2(dy,dx)
            distance = math.hypot(dx,dy)
            if value == 50:
                # A flat at the top and opposing parallel facets.
                sector = math.tau / 12
                distance *= math.cos((angle + sector/2) % sector - sector/2) / math.cos(sector/2)
            depth = radius - distance
            if depth < 0:
                continue
            gleam = round(17 * math.cos(angle+2.25))
            tone = (int((x*.7+y)/12) % 6 - 3) * 2
            if depth < 1:
                tone = -57
            elif depth < 3:
                tone = 17 + gleam
            elif depth < 4:
                tone = -25
            face.pixel(x,y,shade(metal,tone))
    die = Canvas(80,60)
    draw(die,shade(metal,-95),shade(metal,-44),shade(metal,42))
    width = round(radius * 1.35)
    height = round(width * .75)
    face.blit(die,64-width//2,64-height//2,width,height)
    inscription(face,'AUSTRALIA',radius,metal,top=True)
    inscription(face,legend,radius,metal)
    return face
