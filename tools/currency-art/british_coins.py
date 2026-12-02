"""Original relief-style sprites of the circulating British coin reverses."""
from functools import lru_cache
from math import atan2, cos, hypot, pi, sin

from art import Canvas, lettering_width, shade
from note_type import lettering


def gray(level):
    return (level, level, level, 255)


def stroke(die, points, level, width=1):
    for start, end in zip(points, points[1:]):
        die.line(*start, *end, gray(level), width)


def relief(die, points, level=159):
    die.polygon(points, gray(level))
    stroke(die, points + [points[0]], 83)
    stroke(die, points[:3], 197)


def oval(die, x, y, rx, ry, level):
    for j in range(-ry, ry + 1):
        for i in range(-rx, rx + 1):
            if (i / rx)**2 + (j / ry)**2 <= 1:
                die.pixel(x+i, y+j, gray(level))


def crown(die, x, y, r):
    relief(die, [(x-r,y-6),(x-r//2,y-2),(x,y-8),(x+r//2,y-2),
                 (x+r,y-6),(x+r-2,y+2),(x-r+2,y+2)])
    stroke(die, [(x-r+3,y),(x+r-3,y)], 196)


def walking_lion(field, x, y, width):
    # One walking lion in a quarter of England, including the raised forepaw.
    def points(coords):
        return [(x+round(a*width/64), y+round(b*width/64)) for a,b in coords]

    relief(field, points([(6,7),(9,4),(12,6),(16,4),(19,9),(18,12),(25,13),
                          (39,12),(46,10),(51,13),(52,20),(59,22),(59,25),(53,25),
                          (46,21),(42,18),(39,21),(42,24),(40,26),(33,25),(32,22),
                          (35,17),(23,18),(17,22),(11,25),(5,25),(6,22),(11,21),
                          (15,16),(10,17),(5,15),(1,10),(1,7),(4,8),(7,12),(10,12)]))
    tail = points([(49,15),(56,12),(61,7),(60,3),(56,2),(53,4),(54,7),(57,6)])
    stroke(field, tail, 76, 3)
    stroke(field, tail, 183)
    stroke(field, points([(9,8),(13,9),(15,8)]), 78)


@lru_cache(maxsize=1)
def royal_shield():
    shield = Canvas(156,188,gray(128))
    outline = [(8,8),(148,8),(148,86),(145,110),(137,131),(124,150),
               (105,165),(78,180),(51,165),(32,150),(19,131),(11,110),(8,86)]
    relief(shield, outline, 139)
    stroke(shield, [(78,9),(78,178)], 82, 2)
    stroke(shield, [(10,89),(147,89)], 82, 2)
    for y in (9,35,60):
        walking_lion(shield,11,y,65)
    for y,width in ((91,64),(117,52),(143,32)):
        walking_lion(shield,80,y,width)

    # Scotland's rearing lion inside the double tressure.
    for inset in (0,3):
        x,y = 82+inset,13+inset
        stroke(shield, [(x,y),(143-inset,y),(143-inset,84-inset),
                        (x,84-inset),(x,y)], 91)
    relief(shield, [(102,30),(107,27),(108,23),(113,26),(116,32),(114,38),
                    (121,45),(125,53),(123,61),(127,67),(134,70),(132,74),
                    (124,72),(117,65),(114,64),(111,71),(103,76),(97,76),
                    (99,71),(105,68),(109,59),(110,53),(101,47),(96,50),
                    (90,47),(88,41),(92,42),(96,45),(101,40),(95,35),
                    (91,33),(89,25),(93,27),(96,31),(103,34)])
    stroke(shield, [(122,55),(130,49),(128,40),(132,33),(136,29),
                    (134,23),(131,21),(130,26)], 87, 3)
    stroke(shield, [(103,30),(99,30),(98,32),(103,33)], 85)

    # The curved soundbox, pillar and graduated strings of the Irish harp.
    for x in range(27,67,4):
        stroke(shield, [(x,102+(x-27)//6),(x,118+(x-27))], 91)
    relief(shield, [(20,96),(28,97),(40,102),(51,103),(63,99),(69,97),
                    (66,105),(55,110),(44,110),(32,106),(25,105),(39,134),
                    (48,145),(60,153),(69,157),(67,162),(55,157),(43,148),
                    (31,134),(20,108),(17,101)])
    relief(shield, [(68,99),(72,95),(72,164),(64,160),(64,148)], 169)
    return shield


# Centers and spans on the same die preserve the relative positions of the quarters.
SHIELD_CROPS = {10:(40,27,82), 2:(121,44,89), 1:(29,91,72),
                5:(78,88,63), 20:(136,111,74), 50:(77,155,96)}


def shield_fragment(die, value):
    shield = royal_shield()
    cx,cy,span = SHIELD_CROPS[value]
    for y in range(68):
        sy = cy + (y-36)*span//92
        for x in range(96):
            sx = cx + (x-48)*span//92
            if 0 <= sx < shield.w and 0 <= sy < shield.h:
                die.pixel(x,y,shield.p[sy*shield.w+sx])


def rose(die, x, y, r):
    for i in range(5):
        angle = i*2*pi/5-pi/2
        for radius, petal, level in [(r*.59,r*.42,95),(r*.57,r*.34,177),
                                     (r*.27,r*.23,116)]:
            oval(die, round(x+radius*cos(angle)), round(y+radius*sin(angle)),
                 max(1,round(petal)), max(1,round(petal)), level)
    oval(die,x,y,max(1,r//6),max(1,r//6),197)


def britannia(die):
    # Helmeted left-facing bust, raised trident and the shield at her shoulder.
    stroke(die, [(27,61),(33,25)], 81, 2)
    stroke(die, [(28,20),(28,26),(33,30),(38,26),(40,20)], 87, 2)
    stroke(die, [(33,29),(35,17)], 90, 2)
    relief(die, [(46,30),(60,32),(58,41),(56,46),(58,51),(65,54),
                 (67,63),(36,63),(38,56),(45,51),(47,46),(42,46),
                 (40,43),(40,40),(37,39),(41,34),(41,31)], 173)
    stroke(die, [(42,34),(46,34)], 83)
    relief(die, [(39,32),(41,26),(46,22),(51,21),(56,23),(60,29),(62,37),
                 (58,42),(55,35),(52,29),(46,29)], 155)
    relief(die, [(44,24),(46,19),(52,16),(60,17),(66,22),(68,30),(67,37),
                 (64,31),(60,25),(55,22),(50,21)])
    oval(die,61,56,11,9,90)
    oval(die,61,55,9,8,154)
    stroke(die, [(54,50),(68,60)], 98)
    stroke(die, [(61,48),(61,62)], 192)


def nations(die):
    for x,y in ((33,32),(58,32),(64,42),(46,24)):
        stroke(die, [(48,56),(48,47),(x,y)], 90, 2)
    rose(die,33,32,8)
    relief(die, [(51,33),(50,25),(54,28),(56,22),(58,27),(62,23),(64,26),(63,34),(58,38)])
    for dx,dy in ((-4,0),(0,-4),(4,0)):
        oval(die,64+dx,41+dy,4,4,104)
        oval(die,64+dx,40+dy,3,3,163)
    relief(die, [(47,46),(39,27),(40,20),(46,34),(45,15),(49,21),(50,34),(54,20),(53,35)])
    crown(die,48,55,19)


DIAMETERS = {1:20.3, 2:25.9, 5:18, 10:24.5, 20:21.4, 50:27.3, 100:23.43, 200:28.4}


def british_coin(value):
    die = Canvas(96,96,gray(128))
    if value in SHIELD_CROPS:
        shield_fragment(die,value)
    elif value == 100:
        nations(die)
    else:
        britannia(die)
    numeral = str(value if value < 100 else value//100)
    width = lettering_width(numeral,2,1)
    left = 48-width//2
    lettering(die,numeral,left+1,70,gray(202),2,1,width)
    lettering(die,numeral,left,69,gray(64),2,1,width,edge_contrast=1.5)
    sprite = Canvas(128,128)
    radius = DIAMETERS[value]*2.06
    sides = {20:7,50:7,100:12}.get(value)
    for y in range(128):
        for x in range(128):
            dx,dy = x-63.5,y-63.5
            distance = hypot(dx,dy)/radius
            boundary = 1
            if sides:
                angle = (atan2(dy,dx)+pi/2) % (2*pi/sides)-pi/sides
                facet = cos(pi/sides)/cos(angle)
                boundary = facet if sides==12 else .32+.68*facet
            rim = (boundary-distance)*radius
            if rim < 0:
                continue
            u,v = int(48+47*dx/radius),int(48+47*dy/radius)
            tone = die.p[v*96+u][0]-128
            metal = '#b5734d' if value in (1,2) else '#b9bdc0'
            if value >= 100 and distance > .75:
                metal = '#ccac65'
                if distance < .77:
                    tone -= 28
            if rim < 1:
                tone = -63
            elif rim < 2.5:
                tone = 40 if dx+dy < 0 else -29
            elif rim < 3.5:
                tone = -16
            sprite.pixel(x,y,shade(metal,tone+round((-dx-dy)/radius*8)))
    return sprite
