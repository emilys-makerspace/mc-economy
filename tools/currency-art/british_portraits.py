"""Original British banknote portrait engravings. SPDX-License-Identifier: CC0-1.0"""
from art import Canvas
from notes import blend


# The silhouettes capture the different hairlines, shoulders and jaw shapes of
# the sitters. Each head has its own orientation and eye line on the engraving.
HEADS = {
    'CHARLES': [(14,18),(16,11),(22,7),(31,7),(37,12),(39,21),(38,31),
                (35,37),(32,42),(27,45),(22,43),(17,37),(14,30)],
    'CHURCHILL': [(9,25),(11,16),(16,10),(24,7),(32,8),(37,12),(40,20),
                  (40,27),(43,33),(40,38),(38,44),(30,48),(21,47),(14,43),(9,36)],
    'AUSTEN': [(14,20),(16,14),(23,11),(31,12),(36,16),(36,24),(39,29),
               (36,30),(35,35),(30,39),(26,40),(20,37),(16,32)],
    'TURNER': [(12,22),(14,14),(20,10),(28,9),(34,11),(37,17),(37,23),
               (40,28),(37,30),(36,35),(31,39),(25,40),(19,37),(14,32)],
    'TURING': [(12,20),(16,13),(23,9),(32,10),(38,16),(39,23),(38,31),
               (35,36),(29,42),(24,43),(18,39),(15,33),(12,28)],
}
HAIR = {
    'CHARLES': [(12,26),(11,20),(13,14),(12,11),(16,10),(18,6),(23,4),
                (27,5),(30,3),(34,5),(38,7),(40,13),(41,17),(38,24),(36,17),
                (33,13),(34,10),(28,9),(20,11),(17,15),(16,23)],
    'CHURCHILL': [(8,33),(7,26),(9,19),(12,15),(15,13),(13,19),(12,25),
                  (14,30),(12,34)],
    'AUSTEN': [(8,27),(7,20),(9,17),(9,12),(14,9),(19,6),(27,5),(34,7),
               (38,12),(37,16),(34,18),(31,16),(28,14),(23,15),(19,18),
               (16,19),(17,22),(14,26),(15,28),(12,31)],
    'TURNER': [(8,28),(7,23),(8,20),(7,17),(10,15),(10,11),(14,8),
               (19,7),(22,4),(26,5),(31,4),(36,7),(39,11),(39,16),(36,18),
               (33,14),(31,12),(27,14),(22,12),(18,17),(16,18),(15,26),
               (17,29),(15,33),(12,31),(11,34),(9,32)],
    'TURING': [(9,25),(9,18),(11,14),(15,9),(16,5),(21,6),(25,3),(32,4),
               (37,7),(40,12),(41,18),(39,24),(36,22),(35,16),(32,12),
               (27,13),(22,16),(17,17),(14,20),(13,26)],
}
# Endpoints of the nearer and further eyebrows, nose bridge/wing, mouth and chin.
FEATURES = {
    'CHARLES': ((16,24,23,24),(28,23,35,22),(26,25,24,32,29,32),(21,37,32,36),(24,41,30,41)),
    'CHURCHILL': ((14,26,23,27),(29,25,37,23),(26,28,24,34,30,33),(20,40,34,38),(24,44,32,43)),
    'AUSTEN': ((17,23,24,22),(30,21,35,21),(28,24,28,29,32,29),(26,34,34,33),(27,37,31,37)),
    'TURNER': ((16,23,23,22),(29,21,36,21),(26,24,26,30,31,29),(24,34,33,34),(25,38,30,38)),
    'TURING': ((15,23,23,22),(28,21,36,21),(25,24,24,31,30,30),(20,35,32,34),(23,40,29,39)),
}


def portrait(subject, dark, mid, pale):
    p = Canvas(52, 64)
    shadow = blend(dark, mid, .56)
    skin = blend(mid, pale, .68)
    soft = blend(mid, pale, .35)
    p.polygon([(0,64),(3,56),(10,51),(17,48),(20,43),(30,39),(35,43),
               (36,47),(44,51),(49,55),(52,64)], dark)
    p.polygon([(17,49),(21,42),(23,37),(32,36),(34,43),(33,49),
               (27,55),(21,53)], soft)

    if subject == 'AUSTEN':
        # High-waisted gown with gathered shoulders and a broad, light neckline.
        p.polygon([(1,64),(3,55),(9,52),(17,48),(20,50),(23,53),(28,54),
                   (34,50),(35,46),(42,49),(49,53),(52,64)], mid)
        p.polygon([(12,51),(17,48),(22,52),(28,54),(35,48),(37,48),
                   (34,54),(28,57),(23,56),(18,54)], pale)
        for x in (7,10,14,39,43,46):
            p.line(x,54,x-2,62,shadow)
    elif subject == 'TURNER':
        # The painter's wide dark coat and pale wrapped stock.
        p.polygon([(12,48),(17,43),(21,42),(23,47),(28,49),(33,44),
                   (35,40),(39,43),(37,51),(29,57),(20,55)], pale)
        p.polygon([(4,55),(17,44),(18,51),(25,60),(20,58),(16,55),(10,55)], shadow)
        p.line(21,51,28,54,soft)
        p.line(29,55,34,51,soft)
    else:
        p.polygon([(15,49),(19,45),(26,52),(32,47),(35,44),(37,47),
                   (30,60),(25,61)], pale)
        if subject == 'CHURCHILL':
            p.polygon([(18,49),(26,52),(32,48),(33,56),(26,54),(19,57)], dark)
            for x,y in ((20,51),(22,54),(29,52),(31,54)):
                p.pixel(x,y,pale)
        else:
            p.polygon([(24,52),(28,51),(30,53),(28,56),(30,62),(27,64),(25,59),(26,55)], shadow)
        p.line(12,52,20,58,mid)
        p.line(20,58,18,60,mid)
        p.line(38,50,32,58,mid)
    p.polygon(HEADS[subject], dark)
    p.polygon([(x,y-1) for x,y in HEADS[subject]], skin)
    left,right,nose,mouth,chin = FEATURES[subject]
    for x,y,xx,yy in (left,right):
        p.line(x,y,xx,yy,shadow)
        p.line(x+1,y+2,xx-1,yy+2,dark)
        p.pixel((x+xx)//2, (y+yy)//2+3,dark)
        p.line(x+2,y+4,xx-1,yy+4,soft)
    x,y,bx,by,tx,ty = nose
    p.line(x,y,bx,by,soft)
    p.line(bx,by,tx,ty,shadow)
    p.pixel(tx,ty-1,soft)
    p.line(*mouth,shadow)
    p.line(*chin,soft)
    p.polygon(HAIR[subject], shadow if subject in ('CHARLES','CHURCHILL') else dark)

    if subject == 'CHARLES':
        for x,y in ((10,25),(37,23)):
            p.polygon([(x,y),(x+2,y-2),(x+5,y),(x+5,y+4),(x+2,y+9),
                       (x,y+7)],soft)
            p.line(x+2,y+1,x+3,y+4,shadow)
        for x,y in ((14,15),(16,11),(20,8),(25,7),(31,6),(35,8),(37,12)):
            p.line(x,y,x+2,y-2,pale)
        p.line(21,17,29,16,soft)
        p.line(19,33,20,37,soft)
        p.line(34,32,33,36,mid)
    elif subject == 'CHURCHILL':
        p.polygon([(13,18),(16,12),(23,9),(30,9),(33,11),(24,11),(20,13)],pale)
        p.line(16,21,23,20,soft)
        p.line(28,18,35,19,soft)
        p.line(15,33,18,37,mid)
        p.line(34,34,36,37,mid)
        p.line(20,44,25,46,mid)
    elif subject == 'AUSTEN':
        # Lace cap, with dark ringlets exposed along the cheek.
        p.polygon([(6,23),(5,16),(8,11),(11,10),(12,6),(16,5),(18,3),
                   (23,4),(27,3),(31,6),(36,8),(37,11),(32,10),(28,8),
                   (21,8),(16,10),(13,13),(12,18),(10,19),(10,25)], pale)
        for x,y in ((9,15),(13,10),(18,7),(24,6),(29,7),(13,22),(12,26)):
            p.line(x,y,x+2,y-1,mid)
        p.line(19,32,23,35,soft)
    else:
        locks = ((10,21),(10,16),(14,11),(18,10),(22,7),(28,7),(32,8),(36,11))
        for x,y in locks:
            p.line(x,y,x+3,y-2,mid)
        if subject == 'TURING':
            p.line(20,34,22,36,mid)
            p.line(30,34,32,32,mid)
            p.line(17,39,22,42,soft)
    return p
