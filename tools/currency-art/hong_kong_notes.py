"""Original Hong Kong note sprites, inspired by the 2018 series. SPDX-License-Identifier: CC0-1.0"""
from math import cos, hypot, pi, sin

from art import Canvas
from notes import blend
from note_type import lettering


# Blue, green, red, brown and gold distinguish the five denominations across issuers.
COLOURS = {10: ('#8A719F', '#85B5BF'), 20: ('#426BA4', '#80B9CA'),
           50: ('#43887C', '#9FBB79'), 100: ('#BC515E', '#ECAD86'),
           500: ('#976D54', '#CE9978'), 1000: ('#BD9240', '#E2AF75')}
ISSUER_NAMES = {'hsbc': 'HSBC', 'bochk': 'BANK OF CHINA', 'scbhk': 'STANDARD CHARTERED'}


def linework(paper, points, colour, width=1):
    for a,b in zip(points,points[1:]):
        paper.line(*a,*b,colour,width)


def petals(paper, x, y, radius, fill, vein):
    # The five uneven, overlapping petals of a bauhinia.
    for i in range(5):
        angle = -pi/2+i*2*pi/5
        def point(u,v):
            return (round(x+radius*(u*cos(angle)-v*sin(angle))),
                    round(y+radius*(u*sin(angle)+v*cos(angle))))
        paper.polygon([point(u,v) for u,v in ((0,0),(.40,-.24),(.69,-.32),
                      (.93,-.24),(1,-.08),(.95,.13),(.75,.26),(.47,.23))],fill)
        linework(paper,[point(.13,0),point(.46,-.07),point(.79,-.05)],vein)


def guilloche(paper, cx, cy, rx, ry, colour):
    # Closed, fine-line loops give the issuer plates a woven rather than stippled field.
    for ring in range(4):
        pts = []
        for n in range(161):
            t = n*pi/80
            depth = .85+.12*cos(9*t+ring*pi/3)
            pts.append((round(cx+(rx-ring)*depth*cos(t)),round(cy+(ry-ring)*depth*sin(t))))
        linework(paper,pts,colour)


def stitt(paper, ink, mid, light, pale):
    # HSBC's suspended floors and diagonal trusses appear behind the bronze lion.
    for x,top in ((157,26),(170,21),(183,25),(196,32)):
        paper.rect(x,top,x+3,84,mid)
        paper.line(x,top,x,83,light)
    for y in (36,48,60,72):
        paper.rect(157,y,197,y+2,mid)
        for x in (158,171,184):
            paper.line(x,y,x+11,y+9,mid)
            paper.line(x+11,y,x,y+9,light)
    # Seated lion, facing left: mane rises above the muzzle and falls down the chest.
    paper.polygon([(95,86),(100,82),(103,72),(102,61),(99,53),(95,52),
                   (89,52),(86,49),(87,45),(92,43),(95,37),(101,34),
                   (104,29),(110,27),(115,28),(118,25),(121,27),(122,33),
                   (130,39),(132,46),(137,49),(139,55),(148,60),(154,67),
                   (156,74),(153,80),(161,82),(163,86)],ink)
    paper.polygon([(99,40),(103,36),(111,33),(116,35),(112,39),(104,40),
                   (101,46),(96,48),(91,47),(95,45)],light)
    paper.polygon([(103,49),(108,46),(110,42),(115,40),(114,48),(110,52),
                   (114,50),(111,56),(106,60),(104,56),(100,54)],mid)
    paper.polygon([(119,32),(124,39),(123,43),(129,46),(130,53),(125,50),
                   (126,57),(120,54),(120,60),(114,64),(117,54),(115,47)],mid)
    paper.polygon([(132,55),(143,60),(150,65),(153,72),(150,76),(142,76),
                   (143,69),(136,65),(130,66),(124,73),(125,65)],mid)
    paper.polygon([(109,61),(115,62),(114,75),(112,81),(117,82),(118,85),
                   (105,85),(107,81)],light)
    paper.polygon([(135,69),(142,69),(140,77),(136,80),(144,83),(145,85),
                   (126,85),(125,82),(130,78)],light)
    for pts in ([(101,42),(104,41),(106,42)],[(89,49),(95,50),(99,48)],
                [(111,36),(114,32),(117,31)],[(118,57),(116,61),(113,64)],
                [(121,42),(119,46),(118,48)]):
        linework(paper,pts,ink)
    paper.rect(93,87,164,90,mid)
    paper.rect(90,90,166,93,ink)
    paper.line(95,87,159,87,pale)


def bank_of_china(paper, ink, mid, light, pale):
    # The tower steps down from two masts in triangular, diagonally braced bays.
    paper.polygon([(128,90),(128,54),(139,43),(139,28),(150,18),(160,27),
                   (160,41),(170,49),(170,67),(180,73),(180,90)],mid)
    paper.polygon([(139,28),(150,18),(150,90),(139,90)],light)
    paper.polygon([(150,18),(160,27),(160,42),(150,52)],ink)
    paper.polygon([(160,42),(170,49),(170,68),(160,62)],light)
    paper.polygon([(128,54),(139,43),(139,67),(128,77)],ink)
    for x,top in ((128,54),(139,28),(150,18),(160,27),(170,49),(180,73)):
        paper.line(x,top,x,90,pale)
    for pts in ([(128,54),(150,74),(170,50)],[(139,29),(160,48),(128,78)],
                [(150,19),(160,28)],[(139,90),(160,68),(179,86)]):
        linework(paper,pts,pale)
    paper.line(149,10,149,20,mid)
    paper.line(153,11,153,22,mid)
    petals(paper,109,61,24,mid,light)
    petals(paper,110,60,15,light,pale)
    linework(paper,[(106,64),(102,75),(96,82)],mid,2)
    paper.polygon([(103,74),(108,68),(118,67),(113,73)],mid)


def chartered(paper, ink, mid, light, pale):
    # Cantilevered concrete ledges on the stepped tower, beside the faceted Forum.
    for left,top,right in ((116,45,129),(125,33,142),(137,21,153),(150,17,162)):
        paper.polygon([(left,top+3),(right-3,top),(right,top+2),
                       (right,90),(left,90)],mid)
        for y in range(top+5,88,5):
            paper.line(left,y+2,right-2,y,light,2)
        paper.line(right-2,top+2,right-2,86,ink)
    paper.polygon([(145,78),(163,64),(183,66),(196,83),(186,92),(146,92)],ink)
    paper.polygon([(148,78),(164,66),(181,68),(191,82),(183,89),(150,89)],light)
    for pts in ([(148,78),(165,81),(164,66)],[(165,81),(181,68),(179,83)],
                [(165,81),(156,88)],[(179,83),(190,82)],[(179,83),(171,89)]):
        linework(paper,pts,mid)


def paper_field(issuer, base, accent):
    paper = Canvas(228,112)
    cream = '#F7F0DD'
    tones = [blend(cream,base,n/32) for n in range(33)]
    for y in range(112):
        for x in range(228):
            wave = sin(x/26+y/33)
            if issuer == 'hsbc':
                intensity = 4+11*x/228+4*wave
                weave = (x+y+round(5*sin(y/7)))%10 == 0 and x > 85
            elif issuer == 'bochk':
                intensity = 3+13*(1-abs(x-126)/140)+3*wave
                weave = (x-y+round(4*sin(x/9)))%9 == 0 and 60 < x < 186
            elif issuer == 'scbhk':
                intensity = 4+12*y/112+3*wave
                weave = (y+round(6*sin(x/16+y/19)))%7 == 0 and y > 52
            else:
                intensity = 3+13*(1+sin(x/27-y/36))/2
                weave = (x+y+round(7*sin(x/16)))%9 == 0
            paper.pixel(x,y,tones[round(intensity)+(3 if weave else 0)])
    return paper


def government():
    # Layered rose and indigo panels on the front of the polymer ten.
    paper = Canvas(228,112,'#C79AAD')
    for y in range(112):
        for x in range(228):
            if x < 9 or x > 218:
                colour = '#4D628B' if (y//5)%2 else '#7188A4'
            elif x < 81 and y < 32:
                colour = '#C3D2DC'
            elif (x//24 + y//15)%3 == 0:
                colour = '#AB91AD'
            else:
                colour = '#DCA6AF'
            if (x + y//4)%6 == 0:
                colour = blend(colour,'#75698E',.13)
            paper.pixel(x,y,colour)

    # Sweeping blue strokes cross the rectangular bands on the right.
    for i in range(5):
        y = 32+i*11
        paper.polygon([(78,y),(207,y),(198,y+6),(78,y+5)],
                      '#6D9DB0' if i%2 else '#597DA0')
    for i in range(4):
        points = [(110+i*8+round(43*sin(t*pi/2)),83-round(48*t*t)) for t in
                  [j/40 for j in range(41)]]
        paper.polygon(points+[(144+i*8,65),(130+i*7,76)],'#596482')
    for i in range(3):
        linework(paper,[(198,43+i*9),(207,38+i*9)],'#F6CF65',2)

    # Pale sweeping field surrounding the smaller irregular clear window.
    for y in range(26,108):
        for x in range(9,118):
            if hypot((x-41)/71,(y-61)/44) < 1 and x < 72+max(0,y-50):
                paper.pixel(x,y,'#F0E9E8' if (x+y)%9 else '#E6DFE5')
    paper.polygon([(22,68),(27,55),(39,44),(48,40),(58,41),(65,49),
                   (68,60),(73,68),(71,79),(64,86),(49,89),(34,86),(24,79)],
                  (207,216,226,94))
    petals(paper,45,58,13,(219,213,230,154),(168,158,187,143))
    for points in ([(29,69),(40,58),(50,57),(58,59),(54,63),(41,65),(32,71)],
                   [(57,45),(63,50),(67,61),(69,72),(65,80),(55,85),
                    (43,84),(36,80)]):
        linework(paper,points,(182,123,159,175),3)
    lettering(paper,'10',49,69,'#F1ECF4',1,1,12)

    # Small hexagonal register above the centre, with the horse in silhouette.
    paper.polygon([(84,16),(92,6),(106,6),(114,16),(106,26),(92,26)],'#BEC4D2')
    paper.polygon([(89,16),(95,9),(104,9),(110,16),(104,23),(95,23)],'#E7EACF')
    linework(paper,[(95,20),(99,16),(101,12),(104,11),(103,15),(100,17),(101,21)],
             '#547D9C',2)
    ink = '#374977'
    lettering(paper,'10',5,4,ink,4,1,29,edge_contrast=1.6)
    lettering(paper,'GOVERNMENT OF HONG KONG',122,7,ink,1,1,93)
    paper.rect(150,26,216,39,'#394E7F')
    lettering(paper,'HONG KONG',155,28,'#F5CA77',1,2,57)
    lettering(paper,'TEN HONG KONG DOLLARS',122,97,ink,1,1,92)
    return paper


def hong_kong_note(value, issuer):
    base,accent = COLOURS[value]
    if (value == 10) != (issuer == 'government'):
        raise ValueError('The Hong Kong government issues the ten-dollar note')
    ink = blend(base,'#211D32',.67)
    mid = blend(base,'#44425C',.22)
    light = blend(base,'#F3DCC1',.56)
    pale = blend(base,'#FAF3DB',.82)
    if issuer == 'government':
        paper = government()
    else:
        paper = paper_field(issuer,base,accent)
        thread = {'hsbc':74,'bochk':193,'scbhk':80}[issuer]
        for y in range(0,112,21):
            paper.rect(thread,y,thread+3,min(y+11,112),blend(mid,accent,.56))
            paper.rect(thread+1,y,thread+2,min(y+8,112),pale)
        if issuer == 'hsbc':
            guilloche(paper,175,78,46,33,blend(light,accent,.4))
            stitt(paper,ink,mid,light,pale)
            # Geometric hexagon echoes the issuer's red-and-white house mark.
            for pts in ([(8,14),(14,8),(14,20)],[(14,8),(26,8),(20,14)],
                        [(14,20),(26,20),(20,14)],[(26,8),(32,14),(26,20)]):
                paper.polygon(pts,mid)
            title_x,title_y,title_width = 37,8,50
        elif issuer == 'bochk':
            guilloche(paper,129,72,51,31,blend(light,accent,.4))
            bank_of_china(paper,ink,mid,light,pale)
            title_x,title_y,title_width = 9,9,110
        else:
            paper.polygon([(0,69),(28,63),(46,68),(67,60),(88,63),(102,55),
                           (113,54),(130,43),(140,43),(156,53),(173,54),(194,62),
                           (227,53),(227,88),(0,88)],blend(light,pale,.47))
            chartered(paper,ink,mid,light,pale)
            title_x,title_y,title_width = 8,8,106
        lettering(paper,ISSUER_NAMES[issuer],title_x,title_y,ink,2,1,title_width,edge_contrast=1.6)
        lettering(paper,'HONG KONG',10,30,ink,1,2,67,edge_contrast=1.5)
        lettering(paper,str(value),9,65,ink,4,2,65,edge_contrast=1.6)
        lettering(paper,'HONG KONG DOLLARS',10,97,ink,1,1,93,edge_contrast=1.5)
        lettering(paper,str(value),180,6,ink,2,1,43,edge_contrast=1.5)
        petals(paper,209,65,11,light,pale)
    sprite = Canvas(256,256)
    sprite.blit(paper,14,72)
    return sprite
