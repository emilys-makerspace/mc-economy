"""Original illustrations for the five New Zealand Series 7 notes. SPDX-License-Identifier: CC0-1.0"""
from math import cos, pi, sin

from art import Canvas, color
from australian_portraits import portrait as australian_portrait
from new_zealand_birds import bird_foil
from note_type import lettering
from notes import blend


# Primary ink, secondary background colour, title.
PLATES = {
    5: ('#C76937','#9EC8BB','SIR EDMUND HILLARY'),
    10: ('#337C9C','#BCB4C8','KATE SHEPPARD'),
    20: ('#578153','#A8C5BD','QUEEN ELIZABETH II'),
    50: ('#80629D','#B4C2BC','SIR APIRANA NGATA'),
    100: ('#AC4248','#D9BB8F','ERNEST RUTHERFORD'),
}


def line(face, points, colour, width=1):
    for a,b in zip(points,points[1:]):
        face.line(*a,*b,colour,width)


def oval(face, x, y, rx, ry, colour):
    for dy in range(-ry,ry+1):
        span = round(rx*(max(0,1-(dy/ry)**2))**.5)
        face.rect(x-span,y+dy,x+span+1,y+dy+1,colour)


def bust(value, dark, mid, light):
    if value == 20:
        return australian_portrait('QUEEN',dark,mid,light,'#F2E7CE')
    portrait = Canvas(62,77)
    hair = blend(dark,'#302A2A',.45)
    skin = blend(light, '#E6BFA9',.38 if value == 50 else .2)
    shade = blend(skin,mid,.53)
    # Each silhouette faces left, as on the Series 7 plates.
    jaws = {
        5: [(15,22),(20,14),(33,11),(44,15),(48,25),(47,35),(43,42),(41,51),
            (36,58),(27,59),(20,56),(19,51),(15,49),(16,45),(12,43),(17,35),(15,30)],
        10: [(18,23),(23,14),(36,12),(44,19),(46,31),(44,41),(39,50),(31,55),
             (24,54),(20,50),(19,45),(16,41),(19,34),(17,30)],
        50: [(16,23),(20,16),(30,12),(40,14),(46,20),(50,32),(47,41),(48,48),
             (40,55),(31,57),(23,54),(17,48),(17,42),(13,40),(16,32)],
        100: [(16,24),(18,15),(23,9),(32,6),(40,8),(47,16),(49,27),(48,39),
              (44,47),(41,53),(33,58),(25,56),(20,52),(19,45),(14,42),(17,34)],
    }
    portrait.polygon([(0,76),(3,67),(18,59),(24,53),(39,49),(45,56),
                      (56,61),(62,68),(62,77)],dark)
    portrait.polygon([(22,49),(41,46),(42,56),(33,65),(22,60)],shade)
    portrait.polygon(jaws[value],skin)
    portrait.polygon([(41,28),(46,24),(48,29),(45,39),(42,41),(41,49),
                      (36,54),(31,55),(39,46)],shade)
    oval(portrait,44,34,3,5,skin)
    line(portrait,[(43,34),(45,32),(45,36),(43,37)],shade)
    for x,y,w in [(18,29,6),(29,27,8)]:
        line(portrait,[(x,y),(x+2,y-1),(x+w,y)],mid,2)
        line(portrait,[(x,y+4),(x+2,y+3),(x+w-1,y+3)],dark)
        portrait.pixel(x+2,y+4,dark)
    line(portrait,[(25,32),(24,36),(21,40),(24,41),(26,40)],mid)
    line(portrait,[(21,47),(26,46),(33,45)],dark)
    line(portrait,[(23,49),(27,50),(31,48)],shade)
    if value == 5:
        # Windblown forelock, high cheekbones and the zipped mountaineering jacket.
        portrait.polygon([(9,24),(12,18),(9,20),(14,13),(13,11),(20,7),(26,6),
                          (29,3),(40,5),(48,10),(51,16),(51,26),(47,32),(43,30),
                          (40,23),(37,20),(36,14),(29,14),(24,20),(18,22),(16,26)],hair)
        for pts in ([(12,20),(19,14),(25,12)],[(17,15),(23,10),(30,8)],
                    [(31,8),(38,9),(44,14)],[(36,35),(32,38),(29,39)]):
            line(portrait,pts,mid)
        portrait.polygon([(17,57),(23,54),(33,63),(41,53),(49,57),(39,69),(32,73)],mid)
        line(portrait,[(32,64),(34,76)],light,2)
        for y in range(67,77,3):
            portrait.line(5,y,24,y-5,mid)
    elif value == 10:
        # Centre-parted Victorian waves and a tall lace collar.
        portrait.polygon([(14,31),(10,28),(11,21),(8,19),(12,13),(17,12),(19,7),
                          (28,5),(32,6),(38,5),(44,8),(48,11),(49,17),(52,21),
                          (51,30),(47,37),(43,39),(41,27),(38,24),(37,17),
                          (31,11),(26,17),(20,20),(17,24)],hair)
        for x,y in [(13,20),(17,15),(20,12),(34,11),(39,15),(43,19),(45,24)]:
            line(portrait,[(x,y+3),(x+2,y),(x+4,y-1)],mid)
        portrait.polygon([(18,56),(22,53),(31,56),(39,52),(43,55),
                          (38,62),(31,66),(22,62)],light)
        for x in range(22,40,3):
            portrait.line(x,57,x+1,61,shade)
        oval(portrait,31,64,3,2,mid)
    else:
        if value == 50:
            portrait.polygon([(15,27),(13,20),(15,15),(18,10),(24,7),(31,6),
                              (39,7),(46,13),(50,21),(50,31),(46,33),(43,27),
                              (41,19),(36,15),(32,13),(25,14),(20,19)],hair)
            for x in range(18,41,4):
                line(portrait,[(x,15),(x+3,11),(x+5,10)],mid)
            portrait.polygon([(19,45),(23,42),(26,43),(31,41),(36,43),(36,46),
                              (31,45),(27,46),(23,45)],hair)
        else:
            # Rutherford's tall, receding forehead, pale side hair and broad moustache.
            portrait.polygon([(15,29),(14,22),(17,14),(24,8),(29,6),(26,10),
                              (21,14),(19,22),(19,27)],mid)
            portrait.polygon([(42,11),(48,15),(51,24),(49,34),(46,32),(43,23)],mid)
            portrait.polygon([(18,47),(20,43),(25,42),(27,43),(30,42),(34,43),
                              (38,47),(37,49),(32,47),(27,46),(24,47),(20,48)],mid)
            line(portrait,[(22,23),(29,21),(37,22)],shade)
        portrait.polygon([(20,57),(23,54),(30,61),(39,54),(43,56),(32,73)],light)
        portrait.polygon([(28,61),(31,60),(34,62),(32,65),(34,70),(31,76),(29,68),(30,65)],mid)
        for pts in [[(19,59),(12,65),(19,67),(15,70),(25,76)],
                    [(43,58),(50,64),(45,67),(48,69),(38,76)]]:
            line(portrait,pts,mid)
    for y in range(57,77):
        for x in range(62):
            if (x+2*y)%6==0 and portrait.p[y*62+x]==color(dark):
                portrait.pixel(x,y,blend(dark,mid,.40))
    return portrait


def vignette(paper,value,mid,pale,ink):
    if value == 5:
        paper.polygon([(32,77),(41,64),(52,58),(60,46),(66,47),(78,33),
                       (86,40),(91,50),(99,55),(117,75)],mid)
        for pts in ([(42,65),(59,48),(62,49),(57,59)],[(65,51),(78,34),(84,42),
                     (80,40),(80,46),(77,43),(72,51)],[(83,48),(91,53),(98,61)]):
            paper.polygon(pts,pale)
        line(paper,[(49,72),(62,61),(67,63),(77,52)],ink)
    elif value == 10:
        # The white camellia worn by supporters of women's suffrage.
        for x,y,dx in ((65,62,-15),(66,59,13),(84,54,13)):
            paper.polygon([(x,y),(x+dx,y-10),(x+dx+2,y-4),(x+3,y+1)],mid)
        for cx,cy,r in ((71,50,15),(53,62,9)):
            for ring in (r,r*.57):
                for i in range(7):
                    t = 2*pi*i/7+ring
                    x,y = round(cx+ring*.58*cos(t)),round(cy+ring*.43*sin(t))
                    oval(paper,x,y,max(2,round(ring*.42)),max(2,round(ring*.31)),mid)
                    oval(paper,x,y-1,max(1,round(ring*.38)),max(1,round(ring*.27)),pale)
            oval(paper,cx,cy,2,2,mid)
    elif value == 20:
        for floor in range(5):
            x,y = 47-floor*2,43+floor*5
            paper.rect(x,y,81+floor*2,y+4,mid)
            paper.line(x,y,81+floor*2,y,pale)
            for col in range(x+3,80+floor*2,5):
                paper.line(col,y+1,col,y+3,ink)
        paper.rect(57,39,73,43,mid)
        paper.line(65,33,65,39,ink)
        paper.rect(87,51,117,66,mid)
        for x in range(89,117,5):
            paper.rect(x,54,x+2,64,pale)
        line(paper,[(85,52),(101,44),(118,52)],ink,2)
    elif value == 50:
        paper.polygon([(38,60),(72,35),(110,59),(104,61),(72,42),(42,63)],ink)
        paper.polygon([(46,60),(72,44),(102,60),(102,71),(46,71)],mid)
        paper.rect(70,53,78,71,ink)
        for x in range(50,101,6):
            if x not in (68,74):
                paper.rect(x,59,x+2,69,pale)
        line(paper,[(69,34),(74,39),(77,33)],ink)
        for x in range(47,71,5):
            paper.pixel(x,59-(x-47)*2//3,pale)
    else:
        oval(paper,65,53,18,18,mid)
        oval(paper,65,53,16,16,pale)
        oval(paper,65,53,14,14,mid)
        paper.polygon([(55,60),(61,55),(61,51),(59,48),(62,43),(68,42),(71,45),
                       (71,48),(74,51),(70,52),(69,56),(72,60)],pale)
        for dx,dy in ((16,8),(17,-2),(13,-11),(4,-14),(-7,-10)):
            line(paper,[(90,59),(94,54),(94+dx,54+dy)],ink)


def new_zealand_note(value):
    primary,secondary,subject = PLATES[value]
    ink = blend(primary,'#272536',.57)
    mid = blend(primary,'#797888',.31)
    pale = blend('#F7EDD7',secondary,.27)
    paper = Canvas(228,112)
    for y in range(112):
        for x in range(228):
            weight = min(.86,.27+.51*abs(sin((x-72)/67))+.10*sin(y/19+x/33))
            if x<38 or x>215:
                weight = .72+.16*((x//3+y//3)%2)
            elif x<119:
                weight -= .1*((x//6+y//6)%3==0)
            base = blend(pale,primary,weight)
            if 38<x<115:
                base = blend(base,secondary,.40)
            if (x+round(2*sin(y/8))+y//2)%7==0:
                base = blend(base,pale,.18)
            paper.pixel(x,y,base)
    vignette(paper,value,blend(mid,secondary,.49),pale,blend(mid,ink,.36))
    paper.blit(bust(value,ink,mid,pale),112,6,73,92)
    lettering(paper,'RESERVE BANK OF',52,8,ink,1,1,76)
    lettering(paper,'NEW ZEALAND',43,18,ink,2,1,78,edge_contrast=1.55)
    lettering(paper,str(value),6,9,pale,3,1,29,edge_contrast=1.5)
    lettering(paper,str(value),61,78,ink,4,2,50,edge_contrast=1.6)
    lettering(paper,subject,114,101,ink,1,1,72,edge_contrast=1.5)
    paper.blit(bird_foil(value,ink),5,61,30,30)

    # The main window down the right has scalloped ends and an iridescent bird.
    window = [(190,11),(196,12),(200,8),(205,11),(211,9),(214,14),(217,17),
              (215,24),(218,30),(216,37),(218,44),(215,52),(218,62),(216,68),
              (218,76),(215,83),(217,91),(211,100),(204,103),(198,101),
              (192,103),(188,98),(187,91),(189,83),(186,78),(188,69),(186,62),
              (188,55),(186,47),(188,41),(186,34),(188,27),(186,21)]
    paper.polygon(window,(183,210,208,91))
    line(paper,window+[window[0]],blend(ink,mid,.5))
    lettering(paper,str(value),193,17,ink,1,1,18)
    paper.blit(bird_foil(value,ink),189,32,25,29)
    # Two islands below the foil bird, tapering from northeast to southwest.
    paper.polygon([(204,64),(205,67),(208,68),(209,65),(211,69),(208,73),
                   (206,75),(203,75),(202,79),(199,78),(202,73),(201,70)],
                  '#8BA9AF')
    paper.polygon([(202,78),(202,81),(198,85),(196,89),(191,90),(192,86),
                   (196,83),(198,80)],'#8297AA')
    sprite = Canvas(256,256)
    sprite.blit(paper,14,72)
    return sprite
