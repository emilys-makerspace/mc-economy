"""Original French national-side euro coin dies. SPDX-License-Identifier: CC0-1.0"""
import math

from art import Canvas, shade
from note_type import lettering
from french_portraits import draw_portrait


COPPER = '#C48764'
NORDIC_GOLD = '#D8B86D'
NICKEL_BRASS = '#C9AE6E'
CUPRONICKEL = '#C0C5C7'
DIAMETERS = {1:16.25, 2:18.75, 5:21.25, 10:19.75, 20:22.25, 50:24.25,
             100:23.25, 200:25.75}
FIELD = '#808080'
LIGHT = '#A6A6A6'
CUT = '#565656'
LETTER = '#282828'


def star(die, x, y):
    points = []
    for i in range(10):
        a = i * math.pi / 5 - math.pi / 2
        r = 2.8 if i % 2 == 0 else 1.25
        points.append((x + r*math.cos(a), y + r*math.sin(a)))
    die.polygon(points, CUT)


def strokes(die, points, ink):
    for a,b in zip(points, points[1:]):
        die.line(*a,*b,ink)


def marianne(die):
    # The frontal gaze and long locks belong to the copper Marianne design.
    die.polygon([(20,41),(22,26),(28,16),(39,14),(51,17),(55,25),
                 (54,35),(51,42),(50,52),(46,59),(41,62),(39,70),
                 (33,69),(30,60),(26,54),(23,46)], LIGHT)
    die.polygon([(26,25),(34,20),(44,19),(53,24),(50,19),(40,16),
                 (30,17),(24,25),(20,37),(19,45),(17,48),(17,42)], CUT)
    die.polygon([(46,31),(51,27),(52,34),(49,43),(50,49),(46,55),
                 (40,59),(37,59),(44,52)], '#929292')
    for x,y in ((26,34),(39,34)):
        strokes(die,[(x,y+1),(x+3,y-1),(x+6,y+1)],CUT)
        die.pixel(x+3,y+1,LETTER)
    strokes(die,[(35,36),(34,41),(32,44),(35,45)],CUT)
    strokes(die,[(31,50),(34,49),(38,50)],CUT)
    die.line(33,52,36,52,'#959595')
    for path in ([(24,39),(21,50),(18,57),(18,62),(21,65),(29,65),
                  (33,68),(34,74),(31,79)],
                 [(28,49),(25,56),(24,61),(27,64),(34,65),(38,70),
                  (38,75),(35,78)],
                 [(50,25),(56,24),(60,27),(58,34),(54,38),(53,48)],
                 [(39,61),(44,63),(47,70),(46,76),(49,79)]):
        strokes(die,path,CUT)
        strokes(die,[(x+1,y) for x,y in path],LIGHT)
    # Intertwined RF monogram.
    lettering(die,'R',54,26,LETTER,3,1,max_width=18,edge_contrast=1.5)
    lettering(die,'F',61,44,LETTER,3,1,max_width=16,edge_contrast=1.5)


def tree(die):
    # A hexagonal field holds three upright motto leaves and the oak/olive sprays.
    hexagon = [(48,15),(76,31),(76,63),(48,80),(20,63),(20,31),(48,15)]
    strokes(die,hexagon,CUT)
    strokes(die,[(x,y+1) for x,y in hexagon],LIGHT)
    for sign in (-1,1):
        def reflect(points):
            return [(48+sign*x,y) for x,y in points]
        strokes(die,reflect([(2,73),(3,61),(7,52),(15,46),(22,42)]),LETTER)
        for x,y,dx,dy in ((8,53,1,-12),(12,49,5,-13),(17,46,10,-9),
                          (18,46,13,0),(13,50,12,4),(10,54,8,6)):
            if sign < 0:
                leaf = [(x,y),(x+dx//3-2,y+dy//3),(x+dx,y+dy),
                        (x+dx//2+2,y+dy//2)]
            else:
                leaf = [(x,y),(x+2,y-3),(x+4,y-2),(x+5,y-4),(x+dx,y+dy),
                        (x+dx-1,y+dy+3),(x+dx//2,y+dy//2+3)]
            die.polygon(reflect(leaf),LIGHT)
            strokes(die,reflect(leaf+[leaf[0]]),CUT)
    for x,y,tipx,tipy,word in ((47,62,32,23,'LIBERTE'),(48,62,48,16,'EGALITE'),
                               (49,62,64,23,'FRATERNITE')):
        path = [(x,y),((x+tipx)//2-4,(y+tipy)//2),(tipx,tipy),
                ((x+tipx)//2+4,(y+tipy)//2),(x,y)]
        die.polygon(path,LIGHT)
        strokes(die,path,CUT)
        # Fine lettering follows the long axis of each leaf.
        legend = Canvas(31,7,LIGHT)
        lettering(legend,word,0,0,CUT,1,1,max_width=31)
        for row in range(4):
            for col in range(27):
                t = .22 + col/38
                px = round(x + (tipx-x)*t + row-1.5)
                py = round(y + (tipy-y)*t)
                die.pixel(px,py,legend.p[(row*2)*31 + col*31//27])
    die.polygon([(46,53),(48,57),(50,53),(49,68),(54,73),(48,71),
                 (42,73),(46,68)], CUT)
    lettering(die,'RF',40,71,LETTER,1,4,edge_contrast=1.5)


def coin_die(value):
    die = Canvas(96,96,FIELD)
    for i in range(12):
        angle = math.tau*i/12
        star(die,48+40*math.cos(angle),48+40*math.sin(angle))
    if value < 10:
        marianne(die)
        # The lower-right field leaves space for a value below RF and inside the stars.
        lettering(die,str(value),54,66,LETTER,2,1,edge_contrast=1.5)
        lettering(die,'C',66,70,LETTER,1,1,edge_contrast=1.5)
    elif value < 100:
        draw_portrait(die,value)
    else:
        tree(die)
    return die


def euro_coin(value):
    radius = DIAMETERS[value]*2.24
    outer = COPPER if value < 10 else NORDIC_GOLD
    inner = outer
    if value == 100:
        outer, inner = NICKEL_BRASS, CUPRONICKEL
    elif value == 200:
        outer, inner = CUPRONICKEL, NICKEL_BRASS
    die = coin_die(value)
    face = Canvas(128,128)
    for y in range(128):
        for x in range(128):
            dx,dy = x-63.5,y-63.5
            angle = math.atan2(dy,dx)
            distance = math.hypot(dx,dy)
            rim = radius
            if value == 20:
                # Seven short smooth indentations in the otherwise round rim.
                rim -= 3.1*max(0,math.cos(7*(angle+math.pi/2)))**9
            depth = rim-distance
            if depth < 0:
                continue
            seam = distance-radius*.69
            metal = inner if seam < 0 else outer
            tone = round(4*math.sin((x+y)/12)-3*dx/radius)
            if depth < 1:
                tone = -58
            elif depth < 3:
                tone = round(16+28*math.cos(angle+2.35))
            elif depth < 4:
                tone = -29
            else:
                if value >= 100 and abs(seam) < .8:
                    tone -= 36
                u,v = int(48+dx*48/radius),int(48+dy*48/radius)
                tone += die.p[v*96+u][0]-128
            face.pixel(x,y,shade(metal,tone))
    return face
