"""Original 2024 French cent portrait reliefs. SPDX-License-Identifier: CC0-1.0"""
import math

from note_type import lettering

CUT = '#4E4E4E'
SHADOW = '#646464'
MID = '#909090'
LIGHT = '#AEAEAE'


def stroke(die, points, pigment):
    for a, b in zip(points, points[1:]):
        die.line(*a, *b, pigment)


def veil(d):
    # A mature, near-frontal face framed by a high roll of swept-back hair.
    d.polygon([(30,70),(33,65),(44,61),(45,54),(56,53),(59,61),
               (66,65),(69,71),(61,76),(48,78),(38,75)],SHADOW)
    d.polygon([(37,65),(43,62),(51,68),(56,65),(58,60),(63,64),
               (56,72),(51,74),(44,69)],LIGHT)
    d.polygon([(33,49),(30,43),(31,36),(33,34),(32,30),(36,26),(37,22),
               (43,21),(47,18),(52,19),(56,18),(61,21),(64,24),(65,30),
               (67,33),(65,41),(62,47),(59,47),(54,42),(39,48)],CUT)
    d.polygon([(36,36),(41,31),(49,28),(57,30),(61,34),(62,41),
               (61,50),(57,57),(51,61),(45,59),(39,54),(36,48)],MID)
    d.polygon([(36,37),(42,32),(49,30),(54,31),(57,34),(54,36),
               (48,35),(45,37),(40,36)],LIGHT)
    stroke(d,[(34,35),(38,29),(44,25),(51,24)],MID)
    stroke(d,[(38,27),(44,23),(51,21)],LIGHT)
    stroke(d,[(54,23),(59,25),(62,29)],MID)
    for x,y in ((39,40),(51,39)):
        stroke(d,[(x,y),(x+3,y-1),(x+6,y)],CUT)
        d.line(x+1,y+3,x+5,y+2,SHADOW)
        d.pixel(x+3,y+3,CUT)
    stroke(d,[(48,42),(46,49),(49,50),(51,49)],SHADOW)
    stroke(d,[(42,45),(39,47),(42,51)],LIGHT)
    stroke(d,[(44,54),(48,53),(53,53)],CUT)
    d.line(46,56,51,56,LIGHT)
    d.rect(61,48,64,51,LIGHT)


def baker(d):
    # Sculpted finger waves, a forehead curl and a turned face above a beaded collar.
    d.polygon([(32,71),(36,66),(45,61),(48,53),(58,52),(59,61),
               (64,65),(68,71),(60,76),(50,78),(40,76)],SHADOW)
    d.polygon([(43,63),(48,58),(50,54),(55,53),(55,59),(52,63),
               (48,66)],MID)
    d.polygon([(36,42),(35,34),(37,26),(42,22),(49,20),(57,20),
               (62,23),(66,30),(67,38),(63,46),(58,49),(48,48)],CUT)
    d.polygon([(39,34),(46,29),(53,29),(58,32),(60,37),(61,41),
               (59,47),(54,52),(48,56),(42,54),(39,51),(38,49),(35,48),
               (36,46),(32,45),(37,40)],MID)
    d.polygon([(39,33),(47,28),(55,28),(60,31),(59,35),(54,31),
               (51,32),(50,35),(47,36),(46,34),(47,32),(42,34)],CUT)
    stroke(d,[(38,29),(43,25),(48,24),(54,25),(58,24)],MID)
    stroke(d,[(45,23),(50,22),(56,23),(61,26)],LIGHT)
    stroke(d,[(57,28),(62,31),(63,36)],MID)
    stroke(d,[(38,37),(41,36),(44,36)],CUT)
    stroke(d,[(48,38),(53,36),(56,37)],CUT)
    stroke(d,[(47,41),(51,40),(54,39)],SHADOW)
    stroke(d,[(41,40),(37,44),(35,45),(40,45)],LIGHT)
    d.polygon([(46,43),(54,41),(53,44),(47,47)],LIGHT)
    stroke(d,[(39,49),(43,48),(46,48)],CUT)
    d.line(40,51,44,50,LIGHT)
    d.line(60,44,60,52,CUT)
    d.rect(59,51,62,54,LIGHT)
    for x,y in ((41,66),(44,68),(47,69),(50,70),(53,69),(56,67),(58,64)):
        d.rect(x,y,x+2,y+2,LIGHT)


def curie(d):
    # A low chignon and centre-parted waves above a high-necked dress.
    d.polygon([(30,70),(34,64),(43,61),(46,55),(55,52),(58,60),
               (65,65),(68,71),(59,77),(47,78),(37,75)],CUT)
    stroke(d,[(37,67),(45,63),(51,67),(57,63)],MID)
    stroke(d,[(43,70),(50,73),(51,77)],SHADOW)
    d.polygon([(35,40),(34,34),(36,27),(41,24),(45,21),(53,20),
               (59,22),(63,26),(64,33),(62,41),(65,43),(64,49),(60,52),
               (56,50),(49,46)],CUT)
    d.polygon([(37,34),(44,29),(47,27),(53,31),(59,33),(60,39),
               (58,46),(56,53),(51,59),(47,61),(42,57),(39,51),
               (36,48),(33,47),(36,43)],MID)
    stroke(d,[(35,34),(39,28),(45,26),(47,23)],LIGHT)
    stroke(d,[(49,24),(53,28),(60,30)],MID)
    stroke(d,[(51,22),(56,25),(60,26)],LIGHT)
    stroke(d,[(60,45),(62,42),(63,46),(60,49)],MID)
    d.polygon([(37,37),(43,31),(47,30),(52,33),(50,36),(44,35)],LIGHT)
    stroke(d,[(37,39),(41,38),(43,39)],CUT)
    stroke(d,[(47,39),(51,37),(55,38)],CUT)
    stroke(d,[(47,42),(51,41),(54,41)],SHADOW)
    stroke(d,[(42,40),(40,44),(38,47),(42,48)],SHADOW)
    stroke(d,[(43,51),(47,50),(50,50)],CUT)
    stroke(d,[(44,54),(47,54),(50,53)],LIGHT)
    stroke(d,[(49,56),(54,51),(56,46)],SHADOW)


def draw_portrait(die, value):
    # The unhatched central stripe sits between two differently engraved fields.
    for y in range(16,81):
        for x in range(16,81):
            if math.hypot(x-48,y-48) > 32:
                continue
            if x < 37 and (x+y//4)%4 == 0:
                die.pixel(x,y,'#747474')
            elif x > 59 and (x-y)%4 == 0:
                die.pixel(x,y,'#999999')
    {10:veil,20:baker,50:curie}[value](die)
    lettering(die,'RF',19,47,'#B5B5B5',1,1,edge_contrast=1.5)
    lettering(die,'RF',18,46,CUT,1,1,edge_contrast=1.5)
