"""Original reliefs for familiar US circulating reverses. SPDX-License-Identifier: CC0-1.0"""
from math import atan2, cos, hypot

from art import Canvas, lettering_width, shade
from british_coins import gray, oval, relief, stroke
from note_type import lettering


def monticello(die):
    die.rect(15,45,81,60,gray(156))
    for x in range(18,80,7):
        die.rect(x,48,x+3,56,gray(79))
    stroke(die, [(12,44),(34,44),(38,41),(61,41),(64,43),(83,43)],84,2)
    relief(die, [(33,40),(37,36),(37,31),(41,27),(46,25),(48,22),
                 (50,25),(55,27),(60,32),(60,36),(64,40)],161)
    for x in (40,46,52,58):
        stroke(die, [(x,35),(x,32)],102)
    relief(die, [(27,46),(48,35),(69,46)],175)
    stroke(die, [(33,44),(48,38),(63,44)],88)
    for x in (33,42,52,61):
        die.rect(x,47,x+4,59,gray(190))
        stroke(die, [(x+3,47),(x+3,59)],88)
    for y in (60,63,66):
        stroke(die, [(15-(y-60)//2,y),(81+(y-60)//2,y)],96)
        stroke(die, [(16,y-1),(80,y-1)],179)


def sprig(die, points):
    stroke(die,points,85,2)
    for (x,y),(nx,ny) in zip(points[1:-1],points[2:]):
        lean = 1 if nx>x else -1
        for sign in (-1,1):
            dx=4*sign
            dy=-5 if sign==lean else -2
            relief(die, [(x,y),(x+dx,y+dy+2),(x+2*dx,y+dy-2),
                         (x+dx,y+dy-1)],166)


def torch(die):
    sprig(die,[(42,65),(36,60),(30,53),(28,45),(29,37),(26,30),(24,25)])
    sprig(die,[(53,64),(58,58),(64,52),(67,44),(68,37),(66,30),(70,23)])
    relief(die, [(44,61),(45,43),(42,39),(42,35),(54,35),(54,39),
                 (51,43),(52,61),(54,64),(42,64)],161)
    for y in (36,39,60):
        stroke(die, [(43,y),(53,y)],85)
    relief(die, [(42,34),(39,29),(40,23),(43,26),(43,21),(47,16),
                 (47,20),(51,17),(50,24),(55,21),(56,26),(53,33)],180)
    stroke(die,[(45,32),(44,28),(48,23)],109)


def spread_wings(die, heraldic):
    for side in (-1,1):
        def mirror(points):
            return [(48+side*x,y) for x,y in points]
        if heraldic:
            wing=[(4,45),(10,32),(17,27),(29,15),(26,23),(32,19),
                  (29,28),(32,25),(29,34),(31,32),(27,41),(28,40),
                  (23,49),(18,53),(13,51),(8,54)]
            ends=[(28,19),(28,26),(27,33),(24,41),(20,47)]
        else:
            wing=[(4,45),(12,35),(19,29),(31,25),(38,21),(34,29),(36,27),
                  (31,35),(33,33),(29,41),(30,39),(26,48),(21,53),(18,53),
                  (15,58),(9,56),(6,52)]
            ends=[(35,25),(32,32),(29,39),(25,46),(19,52)]
        relief(die,mirror(wing),162)
        for i,(x,y) in enumerate(ends):
            stroke(die,mirror([(x,y),(14+i//2,39+i*2),(9,46+i)]),102)


def perched_eagle(die, heraldic):
    spread_wings(die,heraldic)
    relief(die,[(41,42),(43,38),(43,34),(39,33),(35,34),(36,30),
                (42,27),(47,27),(52,31),(54,39),(57,45),(54,52),
                (50,55),(55,61),(50,60),(48,64),(45,60),(40,62),
                (44,54),(40,52),(38,47)],170)
    oval(die,43,30,1,1,66)
    if heraldic:
        relief(die,[(39,40),(57,40),(56,50),(48,56),(40,50)],187)
        for x in (42,45,48,51,54):
            stroke(die,[(x,43),(x,min(51,54-abs(48-x)//2))],95)
        stroke(die,[(39,44),(57,44)],83)
        sprig(die,[(49,63),(40,60),(34,57),(27,55),(22,52)])
        for dy in (0,3,6):
            stroke(die,[(47,63),(71,49+dy),(67,50+dy)],94)
        for x,y in ((34,24),(39,20),(45,18),(51,18),(57,20),(62,24)):
            die.line(x-1,y,x+1,y,gray(180))
            die.line(x,y-1,x,y+1,gray(180))
    else:
        for x,y in ((44,40),(48,43),(43,46),(50,48)):
            stroke(die,[(x,y),(x+2,y+2),(x+3,y)],103)
        for y in (56,59):
            stroke(die,[(24,y+1),(70,y-1),(67,y-3)],84)
        sprig(die,[(48,67),(40,66),(32,63),(27,61)])
        sprig(die,[(48,67),(56,66),(65,63),(71,60)])


def soaring_eagle(die):
    # The far wing sweeps downward, the near wing arcs high over the bird.
    relief(die,[(45,44),(49,44),(54,48),(61,52),(71,54),(79,54),(73,58),
                (79,58),(71,61),(75,62),(65,64),(56,61),(49,56),(44,50)],146)
    relief(die,[(34,47),(30,38),(26,28),(17,18),(26,21),(34,26),(30,19),
                (39,25),(37,19),(46,26),(46,21),(52,30),(54,27),(57,35),
                (56,41),(52,46),(45,50)],178)
    for x,y in [(21,21),(31,23),(39,23),(47,25),(53,31)]:
        stroke(die,[(x,y),(x+4,33),(x+9,42)],109)
    relief(die,[(13,54),(24,50),(34,47),(42,43),(52,41),(59,41),(64,36),
                (70,34),(76,35),(78,37),(84,38),(79,40),(74,39),(68,44),
                (61,48),(51,52),(39,54),(27,58),(18,61),(21,57),(14,59)],178)
    oval(die,74,36,1,1,65)
    stroke(die,[(25,55),(38,50),(49,47)],109)
    for x,y in ((17,33),(15,39),(12,45),(65,22),(72,27)):
        stroke(die,[(x-1,y),(x+1,y)],188)
        die.pixel(x,y-1,gray(188))


# US Mint diameters in millimetres. Use the largest denomination's blank
# to set a common scale and leave room around the half dollar.
BLANKS = {5:(21.21,'#BDBEB7'),10:(17.91,'#BCC2C4'),
          25:(24.26,'#BCC2C4'),50:(30.61,'#BCC2C4'),100:(26.49,'#C8AC65')}


def american_coin(value):
    diameter,metal=BLANKS[value]
    die=Canvas(96,96,gray(128))
    if value in (25,50):
        perched_eagle(die,heraldic=value==50)
    else:
        {5:monticello,10:torch,100:soaring_eagle}[value](die)
    numeral=str(value if value<100 else 1)
    left=48-lettering_width(numeral,2,1)//2
    lettering(die,numeral,left+1,72,gray(198),2,1)
    lettering(die,numeral,left,71,gray(59),2,1,edge_contrast=1.45)
    radius=diameter*1.96
    coin=Canvas(128,128)
    for y in range(128):
        for x in range(128):
            dx,dy=x-63.5,y-63.5
            depth=radius-hypot(dx,dy)
            if depth<0:
                continue
            u,v=int(48+47*dx/radius),int(48+47*dy/radius)
            tone=die.p[v*96+u][0]-128-round((dx+dy)*6/radius)
            if depth<1:
                tone=-64
            elif depth<3:
                angle=atan2(dy,dx)
                tone=round(20+30*cos(angle+2.4))
                if value in (10,25,50) and cos(100*angle)>.5:
                    tone-=17
            elif depth<4:
                tone=-20
            coin.pixel(x,y,shade(metal,tone))
    return coin
