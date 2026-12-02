"""Original relief artwork for New Zealand circulating coins. SPDX-License-Identifier: CC0-1.0."""
from math import atan2, cos, hypot, sin

from art import Canvas, lettering_width, shade
from british_coins import gray, oval, relief, stroke
from note_type import lettering


def koruru(die):
    # Central gable mask flanked by sweeping painted-rafter forms.
    for sign in (-1, 1):
        for dx,dy in [(0,0), (1,11)]:
            line = [(9+dx,31+dy),(18,34+dy),(23,41+dy),(22,48+dy),
                    (17,50+dy),(14,46+dy),(17,42+dy)]
            stroke(die, [(48+sign*(48-x),y) for x,y in line], 98, 2)
    relief(die, [(31,35),(34,27),(40,22),(47,24),(55,22),(63,26),
                 (66,36),(61,50),(59,59),(53,65),(44,66),(38,60),(35,50)])
    for sign in (-1,1):
        eye = [(48+sign*x,y) for x,y in [(3,40),(8,35),(14,35),(13,41),(8,44)]]
        relief(die,eye,184)
        oval(die,48+sign*9,39,2,2,71)
        stroke(die,[(48+sign*15,45),(48+sign*12,50),(48+sign*5,53)],89)
    relief(die,[(47,39),(50,39),(53,48),(48,50),(44,48)])
    oval(die,48,56,9,4,76)
    relief(die,[(44,55),(51,55),(51,61),(48,65),(45,62)],162)


def pukaki(die):
    # The ancestor has a broad carved head, curved arms and a small figure in his lap.
    relief(die, [(32,47),(37,43),(58,43),(64,48),(69,58),(64,64),
                 (55,62),(49,65),(38,63),(30,65),(26,60)])
    for x in (35,60):
        oval(die,x,66,7,4,88)
        oval(die,x,64,6,3,165)
    relief(die,[(33,22),(38,17),(45,19),(49,17),(55,19),(61,17),
                (64,25),(62,33),(57,42),(51,47),(44,46),(38,41),(33,34)])
    for x in (40,55):
        oval(die,x,28,5,3,86)
        oval(die,x,28,3,2,193)
        oval(die,x,28,1,1,74)
    stroke(die,[(47,28),(45,34),(48,35),(51,34)],88)
    oval(die,48,39,7,3,86)
    relief(die,[(45,38),(50,38),(51,42),(48,45),(45,42)],170)
    oval(die,49,51,5,5,89)
    oval(die,49,50,3,3,176)
    for sign in (-1,1):
        stroke(die,[(48+sign*14,49),(48+sign*15,54),(48+sign*10,58),
                    (48+sign*4,55)],88,2)
        stroke(die,[(48+sign*12,22),(48+sign*6,23),(48+sign*2,25)],93)
        stroke(die,[(48+sign*11,35),(48+sign*8,37)],87)


def endeavour(die):
    # The mountain remains visible through the standing rigging.
    stroke(die, [(10,54),(20,48),(27,46),(35,35),(40,40),(53,48),
                 (61,47),(71,52),(84,53)],110,2)
    stroke(die, [(28,46),(35,36),(38,40),(35,39),(32,43)],182)
    for x,top,w in ((32,28,11),(48,18,15),(64,26,10)):
        stroke(die,[(x,top),(x,61)],74,2)
        stroke(die,[(x,top+2),(x+6,top+3),(x,top+5)],96)
        for k in range(2):
            y=top+8+k*11
            span=w-4+k*3
            relief(die,[(x-span,y),(x+span,y-1),(x+span-2,y+5),
                        (x+span,y+8),(x-1,y+9),(x-span-2,y+8)],174)
        stroke(die,[(x,top+3),(x-w-4,60)],95)
    relief(die, [(18,57),(30,60),(65,59),(79,52),(72,63),(63,67),
                 (30,68),(24,64)],146)
    stroke(die,[(26,62),(39,64),(60,63),(70,60)],193)
    for x,y in [(19,69),(41,70),(65,67)]:
        stroke(die,[(x,y),(x+5,y-1),(x+12,y)],103)


def kiwi(die):
    # Fern fronds arch behind the round-bodied bird and its long probing bill.
    for x,y,dx,dy in [(18,48,13,-25),(37,31,18,-14),(61,27,13,3)]:
        stroke(die,[(x,y),(x+dx,y+dy)],92)
        for n in range(1,6):
            a,b=round(x+n*dx/6),round(y+n*dy/6)
            stroke(die,[(a-4,b-5),(a,b),(a+6,b-1)],107)
    relief(die,[(26,48),(29,39),(37,33),(45,31),(53,32),(60,36),(65,38),
                (70,37),(74,40),(74,44),(69,47),(63,48),(57,55),(54,59),
                (43,61),(32,58),(25,55),(22,57)])
    relief(die,[(72,42),(77,44),(84,54),(87,62),(83,56),(77,49),(71,46)],147)
    oval(die,70,41,1,1,65)
    for x,y in [(31,48),(36,44),(42,40),(48,42),(47,50),(54,46),(35,52)]:
        stroke(die,[(x,y),(x-4,y+5)],126)
    for x in (40,53):
        stroke(die,[(x,58),(x-2,64),(x+2,66),(x+6,66)],81,2)


def kotuku(die):
    # Spread primary feathers, doubled-back neck and long legs trailing the body.
    relief(die,[(54,48),(58,37),(57,31),(51,17),(58,21),(66,30),
                (69,37),(69,45),(64,51)],143)
    relief(die,[(47,45),(41,37),(33,34),(20,27),(23,32),(16,28),
                (20,36),(14,34),(19,41),(15,40),(21,47),(30,52),(44,55)],170)
    for x,y in [(20,32),(20,38),(21,43),(26,46)]:
        stroke(die,[(x,y),(32,y+4),(42,49)],108)
    relief(die,[(27,57),(37,53),(45,48),(54,44),(61,45),(64,49),
                (68,48),(70,44),(68,42),(63,43),(61,40),(65,37),
                (71,37),(75,40),(86,42),(75,43),(75,48),(71,53),
                (65,56),(56,54),(48,58),(39,59)],174)
    oval(die,71,40,1,1,73)
    for y in (58,61):
        stroke(die,[(41,y-2),(31,y),(22,y+4),(14,y+4)],86)


BLANKS = {
    10: (20.5,'#B47B5C',koruru), 20: (21.75,'#B9BABA',pukaki),
    50: (24.75,'#B9BABA',endeavour), 100: (23,'#C3A35B',kiwi),
    200: (26.5,'#C3A35B',kotuku),
}


def new_zealand_coin(value):
    diameter, metal, motif = BLANKS[value]
    radius = diameter*2.2
    die = Canvas(96,96,gray(128))
    motif(die)
    number = str(value if value < 100 else value//100)
    left = 48-lettering_width(number,2,1)//2
    lettering(die,number,left+1,73,gray(195),2,1)
    lettering(die,number,left,72,gray(57),2,1,edge_contrast=1.45)
    coin = Canvas(128,128)
    for y in range(128):
        for x in range(128):
            dx,dy = x-63.5,y-63.5
            depth = radius-hypot(dx,dy)
            if depth < 0:
                continue
            u,v = int(48+47*dx/radius),int(48+47*dy/radius)
            tone = die.p[v*96+u][0]-128
            tone += round(4*sin((x+y)/16)-5*(dx+dy)/radius)
            if depth < 1:
                tone = -69
            elif depth < 3:
                angle = atan2(dy,dx)
                tone = round(18+32*cos(angle+2.3))
                if value in (100,200) and cos(angle*98)>.5:
                    tone -= 16
            elif depth < 4:
                tone = -21
            coin.pixel(x,y,shade(metal,tone))
    return coin
