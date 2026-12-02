"""Original Bank of Japan-inspired yen illustrations. SPDX-License-Identifier: CC0-1.0"""
from math import cos, hypot, pi, sin

from art import Canvas, color
from notes import blend
from note_type import lettering


# Paper, engraving, secondary inks and the legend beneath the vignette.
PLATES = {
    1000: ('#E0E9DD', '#374F60', '#7CAFAF', 'KITASATO SHIBASABURO'),
    2000: ('#DFE4BD', '#535940', '#98A67D', 'SHUREIMON GATE'),
    5000: ('#F1DEDF', '#644A63', '#BD94AE', 'TSUDA UMEKO'),
    10000: ('#EAE2D0', '#51463F', '#B29579', 'SHIBUSAWA EIICHI'),
}

# Hand-lettered strokes for the issuer 日本銀行.
KANJI = (
    [[(2,1),(2,12),(10,12),(10,1),(2,1)], [(3,6),(9,6)]],
    [[(0,4),(12,4)],[(6,0),(6,13)],[(5,5),(3,8),(0,11)],
     [(7,5),(9,8),(12,10)],[(3,10),(9,10)]],
    [[(0,4),(3,0),(5,3)],[(1,4),(5,4)],[(0,7),(5,7)],[(3,4),(3,12)],
     [(0,9),(1,11)],[(5,9),(4,10)],[(0,13),(5,12)],
     [(7,13),(7,1),(12,1),(12,7),(7,7)],[(8,4),(12,4)],[(7,13),(9,12)],
     [(9,7),(10,10),(13,13)],[(12,8),(10,10)]],
    [[(4,0),(1,3)],[(5,4),(1,8)],[(3,7),(3,13)],
     [(7,1),(12,1)],[(6,5),(13,5)],[(11,5),(11,12),(9,13)]],
)


def path(face, points, colour, width=1):
    for a, b in zip(points, points[1:]):
        face.line(*a, *b, colour, width)


def oval(face, x, y, rx, ry, colour):
    for dy in range(-ry, ry+1):
        extent = round(rx * (max(0, 1-(dy/ry)**2))**.5)
        face.rect(x-extent,y+dy,x+extent+1,y+dy+1,colour)


def issuer(face, x, y, ink):
    for strokes in KANJI:
        for points in strokes:
            path(face, [(x+a,y+b) for a,b in points], ink)
        x += 16


def rosette(face, x, y, rx, ry, ink):
    for phase in range(4):
        pts = []
        for step in range(181):
            t = step*pi/90
            r = .85+.13*cos(10*t+phase*pi/2)
            pts.append((round(x+rx*r*cos(t)),round(y+ry*r*sin(t))))
        path(face, pts, ink)


def portrait(value, ink, accent, paper):
    face = Canvas(82,87)
    mid = blend(ink,accent,.52)
    flesh = blend('#EBDFCB',accent,.16)
    shadow = blend(flesh,ink,.34)
    highlight = blend(flesh,'#FCF3DA',.53)
    hair = blend(ink,'#302C33',.42)
    if value == 5000:
        # Tsuda's swept-up pompadour, soft jawline and broad kimono collar.
        face.polygon([(3,86),(7,75),(26,64),(33,57),(53,55),(60,63),
                      (73,70),(81,86)],mid)
        face.polygon([(25,62),(31,58),(50,72),(61,63),(66,66),(43,86)],paper)
        face.polygon([(30,59),(36,53),(52,51),(55,61),(48,72)],shadow)
        face.polygon([(18,25),(19,16),(26,9),(36,5),(50,5),(61,10),(64,18),
                      (63,28),(58,32),(57,45),(50,55),(42,60),(34,59),
                      (25,54),(20,44)],flesh)
        face.polygon([(17,31),(14,24),(17,15),(23,10),(24,6),(32,3),(44,2),
                      (50,4),(57,3),(64,7),(66,14),(64,22),(60,27),(57,36),
                      (53,32),(52,24),(49,18),(41,17),(32,20),(24,22),(21,30)],hair)
        for pts in [[(17,22),(23,14),(37,9),(48,9)],[(23,14),(30,8),(42,5)],
                    [(47,11),(54,12),(58,19)],[(54,7),(61,10),(63,15)]]:
            path(face,pts,mid)
        eyes = [(26,33),(43,32)]
        path(face,[(34,36),(32,43),(36,44)],shadow)
        path(face,[(30,50),(34,49),(40,49)],mid)
        path(face,[(41,85),(54,69),(62,64)],ink,2)
    else:
        # Shibusawa has a wide jaw, high bald crown and frock coat. Kitasato
        # has round spectacles, a silver moustache and a narrow wing collar.
        kitasato = value == 1000
        face.polygon([(0,86),(5,74),(25,65),(34,56),(51,55),(61,63),
                      (75,70),(82,78),(82,87)],ink)
        face.polygon([(25,65),(32,60),(45,72),(57,59),(60,65),(44,86)],paper)
        face.polygon([(31,59),(33,51),(53,48),(54,60),(44,71)],shadow)
        face.polygon([(20,27),(22,17),(28,10),(37,6),(48,6),(57,10),(62,18),
                      (63,31),(60,43),(56,51),(49,57),(41,60),(33,58),
                      (25,54),(20,47),(18,37)],flesh)
        face.polygon([(17,30),(18,20),(22,13),(30,7),(39,5),(51,6),(58,11),
                      (60,15),(53,12),(44,10),(34,11),(27,16),(23,22),(22,31),
                      (21,39),(18,36)],mid if kitasato else shadow)
        face.polygon([(58,15),(63,20),(65,30),(63,39),(59,42),(58,37)],mid)
        oval(face,59,36,3,5,shadow)
        path(face,[(24,23),(28,17),(35,14)],highlight)
        eyes = [(24,31),(43,30)]
        path(face,[(35,34),(32,42),(34,45),(39,44)],mid)
        if kitasato:
            for x,y in eyes:
                pts = [(round(x+3+7*cos(i*pi/16)),round(y+3+5*sin(i*pi/16)))
                       for i in range(33)]
                path(face,pts,ink)
            path(face,[(34,32),(37,31),(40,32)],ink)
            path(face,[(53,31),(59,28)],ink)
            face.polygon([(24,48),(31,44),(36,45),(40,44),(49,47),(45,50),
                          (38,48),(32,49),(26,51)],mid)
            path(face,[(28,48),(34,46),(38,47)],paper)
            path(face,[(32,52),(39,52),(43,50)],mid)
        else:
            path(face,[(25,22),(33,20),(43,20)],shadow)
            path(face,[(24,37),(28,36),(31,37)],shadow)
            path(face,[(40,37),(46,35),(51,35)],shadow)
            path(face,[(28,50),(34,49),(44,48)],mid)
        face.polygon([(40,70),(46,69),(49,73),(45,76),(47,83),(42,87),
                      (39,82),(42,76),(38,73)],mid)
        for pts in [[(25,65),(17,71),(24,73),(20,76),(33,85)],
                    [(59,64),(67,70),(61,73),(65,75),(52,85)]]:
            path(face,pts,accent)
    for x,y in eyes:
        path(face,[(x-1,y-2),(x+2,y-3),(x+6,y-3)],mid)
        path(face,[(x,y+2),(x+3,y+1),(x+6,y+2)],ink)
        face.pixel(x+3,y+2,ink)
    # Fine sloping lines across the clothes and the shadowed cheek.
    coat_colour = color(ink)
    for y in range(52,86):
        for x in range(4,79):
            if (x+2*y)%7==0 and face.p[y*face.w+x] == coat_colour:
                face.pixel(x,y,mid)
    for y in range(37,51,3):
        path(face,[(54,y),(52,y+2)],shadow)
    return face


def shureimon(face,ink,accent):
    tile = blend(ink,accent,.48)
    wood = '#A07558'
    # Three passages between four pillars, bracketed beams and two tiled roofs.
    for x in (112,133,171,192):
        face.rect(x,57,x+5,93,wood)
        face.line(x+4,58,x+4,93,ink)
        face.rect(x-1,91,x+7,95,tile)
    for left,top,right in ((97,43,211),(109,26,199)):
        points = [(left,top+5),(left+12,top+5),(left+23,top+1),
                  (left+29,top-5),(right-26,top-5),(right-18,top+1),
                  (right-8,top+4),(right,top+3),(right-4,top+9),
                  (left+6,top+12)]
        face.polygon(points,tile)
        path(face,points[:8],ink,2)
        for x in range(left+19,right-14,5):
            face.line(x,top+2,x-4,top+7,accent)
        path(face,[(left+5,top+11),(left+29,top+12),(right-5,top+8)],ink,2)
        if top == 26:
            face.rect(120,top+12,188,top+17,wood)
    face.rect(106,57,201,61,wood)
    face.rect(131,54,173,61,ink)
    face.rect(143,53,163,61,'#C9AD73')
    for x in (146,150,154,158):
        face.line(x,55,x+1,58,ink)
    for x in range(110,197,7):
        face.rect(x,61,x+3,64,tile)
    path(face,[(102,97),(148,95),(209,94)],tile,2)


def japanese_note(value):
    paper_tint, ink, accent, subject = PLATES[value]
    paper = Canvas(228,112,paper_tint)
    tones = [blend(paper_tint,accent,i/42) for i in range(31)]
    for y in range(112):
        for x in range(228):
            distance = hypot((x-111)/36,(y-58)/38)
            grain = .5+.5*sin(x/21+sin(y/17))
            tone = round(5+6*grain+8*min(1,abs(y-56)/50))
            if distance < 1:
                tone = round(tone*distance**4)
            elif (y+round(4*sin(x/11))+x//9)%7 == 0:
                tone += 4
            paper.pixel(x,y,tones[tone])
    # Woven marginal bands frame an opaque, pale watermark field.
    for y0 in (5,103):
        for row in range(3):
            path(paper,[(x,y0+row+round(2*sin(x/5+row*1.7))) for x in range(5,222)],
                 blend(accent,ink,.12))
    rosette(paper,26,56,22,35,blend(paper_tint,accent,.74))
    rosette(paper,204,62,22,38,blend(paper_tint,accent,.8))
    title_x = 64
    issuer(paper,title_x,12,ink)
    lettering(paper,'BANK OF JAPAN',title_x,30,ink,1,2,50 if value == 2000 else 76)
    if value == 2000:
        shureimon(paper,ink,accent)
        lettering(paper,'2000',11,12,ink,2,1,36)
        lettering(paper,'2000',12,65,ink,3,2,57)
    else:
        # 1000 uses a patch, while the larger denominations have a vertical foil.
        foil = ('#AEAAA6','#A2B9B0','#C8AFBD','#A5ADC6','#CDC7A9')
        fx,fy,fw,fh = (19,30,20,20) if value == 1000 else (40,6,12,96)
        for y in range(fh):
            for x in range(fw):
                if value != 1000 or hypot((x-10)/10,(y-10)/10) < 1:
                    paper.pixel(fx+x,fy+y,foil[((x+y//3)//4)%len(foil)])
        paper.blit(portrait(value,ink,accent,paper_tint),145,15)
        lettering(paper,str(value),61,48,ink,4,1,81,edge_contrast=1.55)
        lettering(paper,str(value),9,12,ink,2,1,30)
    lettering(paper,subject,8,92,ink,1,1,110,edge_contrast=1.55)
    # A vermilion seal is a strong colour accent shared by the four fronts.
    oval(paper,127,86,7,7,'#A35A4D')
    oval(paper,127,86,5,5,paper_tint)
    for dx in (-3,0,3):
        paper.line(127+dx,83,127+dx,89,'#A35A4D')
    paper.line(124,85,130,85,'#A35A4D')
    sprite = Canvas(256,256)
    sprite.blit(paper,14,72)
    return sprite
