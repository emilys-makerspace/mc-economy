"""Original engraved busts for US currency sprites. SPDX-License-Identifier: CC0-1.0"""
from art import Canvas
from notes import blend
from modern_portraits import modern_portrait


def stroke(c, pts, colour, width=1):
    for a,b in zip(pts,pts[1:]):
        c.line(*a,*b,colour,width)


# Head and hair contours, with individual placements for the eyes, nose and mouth.
JEFFERSON = ([(22,22),(26,13),(34,9),(46,10),(54,16),(57,26),(54,38),(50,50),
         (43,56),(35,55),(31,50),(30,44),(25,40),(23,33)],
        [(16,38),(17,31),(15,27),(17,19),(16,16),(20,10),(25,8),(27,5),
         (35,6),(40,3),(46,6),(51,6),(57,11),(58,17),(61,21),(59,27),
         (62,32),(59,38),(60,43),(56,48),(51,46),(52,38),(51,31),(50,23),
         (47,16),(40,13),(35,16),(29,16),(24,21),(23,27),(25,31),(21,37)],
        (27,27,42,26,37,42,39,48))


def washington(ink, paper):
    c = Canvas(80,86)
    coat = blend(ink,'#161E1C',.65)
    deep = blend(ink,paper,.10)
    line = blend(ink,paper,.36)
    tone = blend(ink,paper,.61)
    pale = blend(ink,paper,.84)

    # Turn the shoulders away from the head. The diagonal black lapel and
    # long folded stock at the right give this bust its characteristic pose.
    c.polygon([(0,86),(0,75),(9,67),(21,62),(31,54),(48,49),(59,57),
               (66,64),(79,68),(80,86)],coat)
    c.polygon([(33,52),(48,51),(55,54),(61,64),(57,74),(55,86),
               (46,86),(45,72),(39,62)],paper)
    c.polygon([(23,58),(29,51),(37,55),(41,61),(48,86),(36,72)],deep)
    stroke(c,[(25,60),(36,66),(44,81)],line)
    for y in range(60,72,3):
        stroke(c,[(41+(y-60)//3,y),(49,y+2),(56,y)],tone)
    for x in range(3,32,4):
        stroke(c,[(x,82),(x+3,77),(x+10,72)],deep)

    # Swept-back silver hair with a roll beside the ear and a tied queue.
    c.polygon([(12,47),(9,40),(10,34),(9,31),(12,24),(12,19),(17,13),
               (23,8),(31,4),(39,3),(46,4),(52,8),(54,14),(52,31),
               (45,43),(33,49),(24,53),(20,58),(15,57),(19,51)],line)
    for points in (
        [(12,32),(16,22),(24,13),(33,8),(42,6),(49,9)],
        [(12,36),(18,25),(26,17),(33,13),(40,11)],
        [(13,41),(17,34),(21,29),(25,26)],
        [(17,48),(13,46),(12,42),(16,39),(20,41),(19,45),(16,46)],
        [(18,54),(22,49),(24,44)]):
        stroke(c,points,pale,2)
    c.polygon([(12,49),(18,50),(23,47),(22,54),(18,52),(13,55)],coat)

    # The illuminated forehead and cheek turn toward the viewer's right.
    c.polygon([(25,22),(30,15),(39,11),(47,10),(52,12),(56,17),(58,24),
               (57,30),(59,35),(60,38),(57,40),(57,46),(55,51),(50,55),
               (44,57),(36,55),(31,51),(27,44),(24,42),(21,37),(22,32),(25,32)],pale)
    c.polygon([(30,22),(34,15),(43,12),(49,12),(54,16),(56,22),(51,21),
               (46,23),(39,23),(35,22)],paper)
    c.polygon([(25,32),(28,34),(29,42),(34,49),(39,53),(47,55),(51,54),
               (47,57),(38,56),(33,53),(28,48),(25,42),(22,39),(22,35)],tone)
    c.polygon([(32,32),(36,31),(41,32),(44,36),(42,39),(36,38),(32,35)],paper)
    c.polygon([(48,23),(49,28),(51,33),(54,36),(52,38),(47,38),(45,36),(47,33)],tone)
    stroke(c,[(33,26),(36,24),(40,24),(43,25)],line,2)
    stroke(c,[(50,24),(53,23),(56,24)],line)
    stroke(c,[(33,29),(37,27),(41,28),(42,29)],deep)
    stroke(c,[(50,27),(53,26),(56,27)],deep)
    c.line(38,28,38,30,deep)
    c.line(54,27,54,28,deep)
    stroke(c,[(34,32),(38,33),(42,31)],tone)
    stroke(c,[(50,30),(53,30),(55,29)],tone)
    stroke(c,[(47,27),(47,31),(45,35),(46,37),(49,38),(52,37)],line)
    c.line(50,37,52,36,deep)

    # Wide compressed mouth, broad chin and soft jowls of Stuart's sitter.
    stroke(c,[(39,40),(37,43),(37,47)],tone)
    stroke(c,[(39,46),(43,44),(47,44),(50,43),(54,44)],deep)
    stroke(c,[(42,47),(47,47),(51,46)],tone)
    stroke(c,[(43,52),(47,53),(51,51)],tone)
    for pts in ([(27,28),(28,25),(30,23)],[(29,39),(31,42),(34,44)],
                [(30,43),(32,46),(35,48)],[(34,49),(38,51),(40,51)],
                [(35,19),(39,17),(45,16)],[(37,20),(42,18),(47,18)]):
        stroke(c,pts,blend(tone,pale,.55))
    return c


# Highlights in the hair follow the sitter's part and the direction of the locks.
# Facial lines pick out the structure around the cheeks, brow and chin.
JEFFERSON_CUTS = (
        [[(17,25),(19,18),(23,14),(31,11)],[(19,20),(23,13),(31,8),(39,7)],
         [(31,11),(39,8),(44,9)],[(49,11),(54,15),(55,21)],
         [(55,26),(59,31),(55,38)],[(55,35),(58,39),(55,44)]],
        [[(29,21),(36,18),(43,18)],[(25,35),(27,37),(30,37)],
         [(45,34),(49,32),(51,31)],[(47,39),(44,41),(43,44)],
         [(30,44),(32,49),(37,52)]])


def american_portrait(value, ink, paper):
    if value == 1:
        return washington(ink, paper)
    if value != 2:
        return modern_portrait(value, ink, paper)
    face, hair, landmarks = JEFFERSON
    c = Canvas(80,86)
    dark = blend(ink,'#191E1B',.45)
    middle = blend(dark,paper,.40)
    shadow = blend(dark,paper,.64)
    skin = blend(paper,'#E9E0C7',.52)
    highlight = blend(skin,'#FFF4D8',.44)
    hair_ink = middle

    # Coat, white stock or shirt and the crossing lapels of the bust.
    c.polygon([(0,86),(4,74),(13,69),(26,62),(29,55),(47,50),(56,57),
               (65,63),(76,70),(79,77),(80,86)],dark)
    c.polygon([(27,61),(31,49),(49,46),(50,57),(45,67),(35,71)],shadow)
    c.polygon([(24,61),(30,54),(38,62),(46,59),(51,53),(54,59),
               (46,71),(39,83),(30,71)],highlight)
    c.polygon([(5,80),(14,70),(24,64),(29,62),(26,69),(34,76),(31,78),
               (38,85),(7,85)],middle)
    stroke(c,[(52,62),(58,67),(51,71),(52,74),(42,84)],middle,2)
    for x in range(3,29,3):
        c.line(x,84,x+4,79,middle)
    for x in range(53,74,3):
        c.line(x,82,x+4,76,middle)
    for y in (64,67,70):
        stroke(c,[(32,y),(38,y+2),(44,y-1)],shadow)

    c.polygon(face,skin)
    c.polygon([(47,17),(53,20),(55,29),(52,38),(52,44),(47,51),
               (40,55),(35,54),(41,51),(46,46),(49,36)],shadow)
    c.polygon(hair,hair_ink)
    for y in range(6,59,3):
        for x in range(12+(y%2),67,5):
            if c.p[y*c.w+x] == hair_ink and c.p[(y+1)*c.w+x-1] == hair_ink:
                c.line(x,y,x-1,y+1,shadow)
    ex,ey,fx,fy,nx,ny,mx,my = landmarks
    for x,y,w in ((ex,ey,6),(fx,fy,8)):
        stroke(c,[(x-1,y),(x+2,y-2),(x+w,y-1)],middle,2)
        stroke(c,[(x,y+3),(x+2,y+2),(x+w-1,y+2)],dark)
        c.pixel(x+3,y+3,dark)
        c.line(x+2,y+5,x+w-2,y+4,shadow)
    stroke(c,[(nx+3,fy+6),(nx+2,ny-5),(nx-1,ny-1),(nx,ny),(nx+4,ny)],middle)
    stroke(c,[(mx-6,my),(mx-2,my-1),(mx+1,my),(mx+5,my-1)],dark)
    c.line(mx-3,my+2,mx+3,my+2,shadow)
    locks, creases = JEFFERSON_CUTS
    for path in locks:
        stroke(c,path,shadow)
    for path in creases:
        stroke(c,path,blend(skin,middle,.55))
    # Jefferson's high coat collar and light, loosely wrapped neckcloth.
    c.polygon([(15,69),(24,58),(30,55),(28,65),(37,81),(24,72)],dark)
    stroke(c,[(31,60),(35,64),(42,65),(48,62)],shadow,2)
    stroke(c,[(33,67),(39,69),(45,66)],middle)
    return c
