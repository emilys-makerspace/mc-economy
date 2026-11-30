"""Original Bank of England polymer-inspired sterling illustrations. SPDX-License-Identifier: CC0-1.0"""
import math

from art import Canvas
from british_portraits import portrait
from notes import blend
from note_type import lettering


SERIES = {
    5: ('#428E9C', '#9DAD78', 'CHURCHILL', 'WINSTON CHURCHILL', 'FIVE'),
    10: ('#AD703F', '#E1AC75', 'AUSTEN', 'JANE AUSTEN', 'TEN'),
    20: ('#81659D', '#AC8D95', 'TURNER', 'J M W TURNER', 'TWENTY'),
    50: ('#B44F62', '#CF957E', 'TURING', 'ALAN TURING', 'FIFTY'),
}


def pound_mark(paper, x, y, ink):
    points = [(10,2),(8,0),(5,0),(3,2),(3,5),(5,10),(5,14),(3,17),
              (1,18),(5,17),(9,18),(12,16)]
    for a,b in zip(points,points[1:]):
        paper.line(x+a[0],y+a[1],x+b[0],y+b[1],ink,2)
    paper.line(x+1,y+10,x+9,y+10,ink,2)


def crown(paper, x, y):
    gold = '#D4AF60'
    paper.polygon([(x,y+2),(x+4,y+5),(x+7,y),(x+10,y+5),
                   (x+14,y+2),(x+12,y+10),(x+2,y+10)], gold)
    paper.line(x+2,y+11,x+12,y+11,'#6A524A')


def window(paper, value, base):
    # A scalloped transparent field with a gilded architectural silhouette.
    for y in range(33,86):
        for x in range(22,70):
            dx,dy = (x-45)/21,(y-59)/24
            r = math.hypot(dx,dy)
            edge = 1 + .065*math.cos(8*math.atan2(dy,dx))
            if r < edge:
                colour = blend(base,'#E3E2CD',.66)
                if r > edge-.16:
                    paper.pixel(x,y,blend(base,'#483752',.24))
                else:
                    paper.pixel(x,y,colour[:3]+(85,))
    gold = '#C0964E'
    if value == 10:
        for x in (36,46):
            paper.polygon([(x,72),(x,53),(x+1,50),(x+2,53),(x+4,53),
                           (x+5,50),(x+6,54),(x+6,72)],gold)
        paper.rect(40,61,50,73,gold)
    elif value == 20:
        paper.polygon([(41,73),(43,53),(48,53),(51,73)],gold)
        paper.rect(42,50,50,54,'#B38C48')
        paper.polygon([(41,50),(46,46),(51,50)],gold)
    elif value == 50:
        paper.rect(34,50,46,62,gold)
        paper.rect(46,61,58,73,'#9B9856')
        lettering(paper,'50',35,52,'#67593D',1,1,max_width=10,edge_contrast=1.5)
        paper.line(50,65,54,65,'#E7D78D')
        paper.line(51,64,51,69,'#E7D78D')
        paper.line(50,69,55,69,'#E7D78D')
    else:
        paper.rect(42,55,51,73,gold)
        paper.polygon([(41,55),(46,43),(52,55)],gold)
        paper.rect(44,56,49,60,'#EDE1A8')
    paper.line(35,74,55,74,'#755E44')
    if value >= 20:
        for y in range(86,102):
            for x in range(210,222):
                if y > 92 or math.hypot(x-215.5,y-92) < 6:
                    paper.pixel(x,y,(209,219,224,104))


def vignette(paper, value, ink, light):
    # Small reverse-side details in the field behind the two sitters.
    if value == 50:
        for i in range(5):
            y = 44 + i*6
            paper.line(60,y,78+i*3,y,ink)
            paper.line(78+i*3,y,85+i*3,y-7,ink)
            paper.rect(85+i*3,y-8,88+i*3,y-5,light)
    elif value == 20:
        paper.polygon([(61,75),(88,75),(84,80),(68,80)],ink)
        for x in (69,76,82):
            paper.line(x,55,x,74,ink)
            paper.polygon([(x-1,56),(x-6,69),(x-1,68)],light)
        paper.line(60,82,89,82,ink)
    elif value == 10:
        paper.polygon([(64,78),(66,67),(77,53),(87,49),(83,61),(74,70)],light)
        paper.line(63,82,84,53,ink)
        paper.line(64,85,81,85,ink)
    else:
        paper.rect(62,68,94,83,light)
        for x in range(64,93,5):
            paper.line(x,71,x,82,ink)
        paper.rect(67,54,73,73,ink)
        paper.polygon([(66,55),(70,45),(74,55)],ink)
        paper.rect(69,58,72,61,light)


def british_note(value):
    main, accent, subject, name, word = SERIES[value]
    w,h = 228,112
    paper = Canvas(w,h)
    cream, ink = '#F4EBDC', blend(main,'#252133',.74)
    for y in range(h):
        for x in range(w):
            tint = .07 if x < 54 else .20 + .15*(1+math.sin(x/24-y/18))
            colour = blend(cream, main, tint)
            if x >= 63 and (x+y+round(5*math.sin(x/13-y/17)))%10 == 0:
                colour = blend(colour,accent,.4)
            paper.pixel(x,y,colour)
    for y in range(22):
        paper.rect(43,y,61,y+1,blend('#77B3A9',accent,.5+.45*math.sin(y/4)))
    crown(paper,45,5)
    window(paper,value,main)
    vignette(paper,value,blend(main,accent,.4),blend(cream,main,.4))
    # Identical plate and placement across denominations; the reverse sitter is smaller.
    paper.blit(portrait(subject,ink,blend(main,accent,.4),cream),84,36,44,55)
    paper.blit(portrait('CHARLES','#47434A','#A3958D','#EFE2CB'),143,22,62,76)
    lettering(paper,'BANK OF ENGLAND',68,7,ink,2,2,max_width=95,edge_contrast=1.5)
    pound_mark(paper,4,8,ink)
    lettering(paper,str(value),20,7,ink,3,2,max_width=22,edge_contrast=1.5)
    lettering(paper,str(value),w-6-min(35, len(str(value))*17),5,ink,3,2,edge_contrast=1.5)
    lettering(paper,name,68,96,ink,1,1,max_width=69,edge_contrast=1.5)
    lettering(paper,word+' POUNDS',5,96,ink,1,1,max_width=58,edge_contrast=1.5)
    sprite = Canvas(256,256)
    sprite.blit(paper,(256-w)//2,(256-h)//2)
    return sprite
