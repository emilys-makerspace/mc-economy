"""Original commemorative renminbi artwork. SPDX-License-Identifier: CC0-1.0"""
import math

from art import Canvas
from chinese_notes import ISSUER, NOTE_HEIGHT, NOTE_WIDTH
from note_type import lettering
from notes import blend


def issuer(paper, x, y):
    for index, glyph in enumerate(ISSUER):
        for path in glyph:
            for (a,b),(c,d) in zip(path,path[1:]):
                paper.line(x+15*index+a,y+b,x+15*index+c,y+d,'#273E61')


def issue_paper(width, height, base, wash):
    paper = Canvas(width,height)
    for y in range(height):
        for x in range(width):
            depth = .25 + .55*(.5+.5*math.sin(x/40+y/55))
            pigment = blend(base,wash,depth)
            if (x+y+round(4*math.sin(y/8)))%13 == 0:
                pigment = blend(pigment,'#FBF6DF',.28)
            paper.pixel(x,y,pigment)
    return paper


def mounted(paper):
    sprite = Canvas(256,256)
    sprite.blit(paper,(256-paper.w)//2,(256-paper.h)//2)
    return sprite


def aerospace_note():
    paper = issue_paper(NOTE_WIDTH,NOTE_HEIGHT,'#7799C4','#E0E4EE')
    issuer(paper,9,8)
    # Docked spacecraft in an oblique view above the bright limb of Earth.
    for x in range(62,paper.w):
        horizon = 110-round(25*math.sin((x-60)/122))
        paper.line(x,horizon,x,paper.h-1,'#889CC0')
        paper.pixel(x,horizon,'#FAEDD5')
    def point(u,v):
        return (round(155+.93*u+.37*v), round(58-.37*u+.93*v))
    def plate(points,colour):
        paper.polygon([point(u,v) for u,v in points],colour)
    def line(a,b,colour):
        paper.line(*point(*a),*point(*b),colour)
    for pos in (-37,24):
        for sign in (-1,1):
            plate([(pos-2,sign*4),(pos+1,sign*4),(pos+1,sign*29),(pos-2,sign*29)],'#405372')
            plate([(pos-8,sign*11),(pos+8,sign*11),(pos+8,sign*40),(pos-8,sign*40)],'#3D5986')
            for v in range(12,40,5):
                line((pos-8,sign*v),(pos+8,sign*v),'#8CA9CB')
            for u in (-7,0,7):
                line((pos+u,sign*11),(pos+u,sign*40),'#ACBFD0')
    hull = '#354664'
    plate([(-58,-5),(-54,-8),(-32,-8),(-28,-5),(-24,-7),(-17,-5),(-12,-4),
           (-10,-5),(-3,-5),(0,-3),(5,-4),(9,-7),(21,-7),(24,-10),
           (48,-10),(53,-7),(53,7),(48,10),(24,10),(21,7),(8,7),(5,4),
           (-3,4),(-5,6),(-12,6),(-17,5),(-24,8),(-30,5),(-33,8),
           (-54,8),(-58,5)],hull)
    plate([(-54,-6),(-33,-6),(-31,-2),(-32,5),(-54,5)],'#ACB2AE')
    plate([(-30,-3),(-24,-6),(-16,-4),(-13,2),(-23,6),(-29,4)],'#CCAA78')
    plate([(-13,-3),(-4,-4),(0,-2),(-1,3),(-11,4)],'#C4C8C3')
    plate([(7,-3),(11,-5),(22,-5),(22,4),(11,5)],'#CDD4D2')
    plate([(24,-8),(47,-8),(51,-5),(50,4),(25,7)],'#B89D74')
    for u in (-49,-44,-39,14,19,28,33,38,43,48):
        line((u,-5),(u,5),'#758089')
    line((-52,-6),(-35,-6),'#EBEEE4')
    line((25,-8),(47,-8),'#FFF0C3')
    # Faceted Dong Fang Hong 1 with its four whip aerials.
    for tip in ((11,32),(44,27),(50,58),(16,62)):
        paper.line(29,45,*tip,'#60728A')
    paper.polygon([(21,40),(26,35),(34,35),(39,42),(36,49),(27,53),(21,48)],'#485A73')
    paper.polygon([(21,40),(27,36),(32,41),(27,47),(21,46)],'#BDACA0')
    paper.polygon([(32,41),(37,41),(35,48),(27,51),(27,47)],'#8895A2')
    lettering(paper,'100',7,70,'#344668',4,4,edge_contrast=1.5)
    lettering(paper,'YUAN',8,102,'#344668',1,2,edge_contrast=1.5)
    lettering(paper,'2015',197,102,'#344668',1,2,edge_contrast=1.5)
    return mounted(paper)


def ribbon(paper, points, widths, colour):
    """Tapered articulated limbs following the action line of the athlete."""
    for ((ax,ay),(bx,by)),(a,b) in zip(zip(points,points[1:]),zip(widths,widths[1:])):
        length = math.hypot(bx-ax,by-ay)
        nx,ny = (ay-by)/length,(bx-ax)/length
        paper.polygon([(ax+a*nx,ay+a*ny),(bx+b*nx,by+b*ny),
                       (bx-b*nx,by-b*ny),(ax-a*nx,ay-a*ny)],colour)


def head(paper,x,y,helmet=False):
    paper.polygon([(x-4,y-3),(x-2,y-6),(x+2,y-6),(x+5,y-3),
                   (x+4,y+2),(x+2,y+5),(x-2,y+4),(x-4,y+1)],'#CB9E94')
    paper.polygon([(x-5,y),(x-5,y-4),(x-2,y-7),(x+2,y-7),
                   (x+5,y-4),(x+5,y-2),(x,y-3),(x-2,y)],'#314C70')
    if helmet:
        paper.line(x-4,y-1,x+4,y-2,'#A3D9DF',2)


def skating(p):
    dark, blue, skin = '#334F78','#608EBA','#DAB8A2'
    # A pair spiral: one long outside edge and the partner's raised free leg.
    ribbon(p,[(72,114),(81,126),(93,141)],[4,3,2],dark)
    ribbon(p,[(68,113),(63,132),(58,150)],[5,3,2],dark)
    p.polygon([(65,87),(71,84),(78,89),(76,101),(73,116),(63,117),(61,110)],blue)
    ribbon(p,[(72,90),(83,77),(91,62)],[3,2,1],blue)
    ribbon(p,[(66,89),(54,91),(44,85)],[3,2,1],blue)
    head(p,70,80)
    for x,y in ((58,150),(93,142)):
        p.line(x-2,y,x+3,y+2,dark,2)
        p.line(x-4,y+4,x+7,y+4,'#5F7990')
    ribbon(p,[(46,108),(31,100),(16,94)],[4,3,1],skin)
    ribbon(p,[(48,109),(50,129),(44,145)],[4,3,2],skin)
    p.polygon([(51,85),(57,86),(57,93),(51,100),(54,107),(60,111),
               (53,115),(43,114),(36,109),(44,103),(47,95)],'#5966A1')
    ribbon(p,[(52,89),(40,79),(31,65)],[2.4,1.9,1],skin)
    ribbon(p,[(55,89),(62,80),(70,77)],[2.3,1.8,1],skin)
    head(p,55,80)
    p.line(40,148,49,148,dark)
    p.line(12,93,17,92,dark)
    for x,y,length in ((11,152,40),(61,155,34),(22,159,48)):
        p.line(x,y,x+length,y-2,'#91B5C2')


def skiing(p):
    dark,blue = '#304469','#578BAD'
    # Compact aerial tuck, poles trailing and the two skis pitched across the jump.
    for dx,dy in ((0,0),(7,9)):
        ribbon(p,[(11+dx,135+dy),(17+dx,137+dy),(83+dx,112+dy),(89+dx,108+dy)],
               [1,2,1.7,.7],dark)
    ribbon(p,[(56,100),(42,113),(64,118)],[5,4,2.5],dark)
    ribbon(p,[(51,101),(32,111),(41,127)],[5,4,2.5],blue)
    p.polygon([(63,76),(70,81),(68,90),(57,104),(47,105),(44,100),
               (50,91),(55,81)],'#7A557E')
    p.polygon([(58,81),(63,78),(68,80),(61,88),(53,95),(50,94)],'#B993A9')
    head(p,66,74,True)
    ribbon(p,[(61,82),(75,89),(86,82)],[3,2.4,1.4],blue)
    ribbon(p,[(57,84),(46,76),(37,68)],[3,2.4,1.4],dark)
    p.line(37,67,14,99,'#60758C')
    p.line(86,82,99,113,'#60758C')
    p.line(38,127,45,126,dark,3)
    p.line(61,119,68,117,dark,3)


def olympic_note(sport):
    if sport not in ('skating','skiing'):
        raise ValueError('Unknown Beijing 2022 sport: ' + sport)
    ice = sport == 'skating'
    p = issue_paper(NOTE_HEIGHT,NOTE_WIDTH,'#8DBDD6' if ice else '#8DA5CF','#EDF3E9')
    issuer(p,7,9)
    lettering(p,'BEIJING',7,32,'#396384',1,2)
    lettering(p,'20',78,40,'#2F5479',2,3,edge_contrast=1.5)
    for y,shade in ((173,'#C7DAE5'),(186,'#A5C5D8')):
        p.polygon([(0,y),(12,y-5),(24,y-18),(36,y-7),(51,y-22),(71,y-8),
                   (82,y-13),(96,y-5),(p.w,y-11),(p.w,y+12),(0,y+12)],shade)
    if ice:
        skating(p)
        for y in range(173,211):
            for x in range(12,43):
                d=((x-27)/15)**2+((y-192)/19)**2
                if d < 1:
                    p.pixel(x,y,(173,210,225,155 if d>.83 else 70))
        for i in range(6):
            a = math.tau*i/6
            p.line(27,192,27+round(9*math.cos(a)),192+round(9*math.sin(a)),(229,245,245,190))
    else:
        skiing(p)
        # Silhouette of the Snow Ruyi ski-jump venue.
        p.polygon([(8,190),(12,185),(20,185),(25,189),(22,193),(15,194)],'#627C9B')
        ribbon(p,[(18,192),(24,199),(37,205),(51,206),(58,203)],[2,2,2,1.5,1],'#566F8E')
        for x,y in ((25,201),(32,204),(40,206)):
            p.line(x,y,x,212,'#869BB1')
    lettering(p,'2022',64,195,'#3F5780',1,2,edge_contrast=1.5)
    lettering(p,'YUAN',66,208,'#3F5780',1,2,edge_contrast=1.5)
    return mounted(p)
