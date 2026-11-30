"""Original 48 × 56 pixel portrait dies for the Australian notes. SPDX-License-Identifier: CC0-1.0"""
from art import Canvas, color
from notes import blend


# Landmark contours run from the temples down around the jaw. Draw these in
# three-quarter view so the far cheek and eye can still catch reflected light.
FACES = {
    'QUEEN': [(14,15),(18,9),(29,8),(35,12),(36,19),(35,24),(36,27),(34,33),(30,37),(25,38),(18,34),(14,27)],
    'PATERSON': [(14,14),(19,7),(28,6),(34,11),(36,18),(35,25),(36,28),(33,35),(28,38),(24,37),(17,32),(14,24)],
    'GILMORE': [(13,15),(18,8),(29,7),(35,12),(35,18),(36,24),(34,26),(35,29),(33,34),(29,36),(23,35),(17,31),(13,25)],
    'REIBEY': [(14,16),(18,10),(26,9),(32,11),(35,16),(36,22),(35,27),(33,33),(29,35),(23,35),(18,32),(14,26)],
    'FLYNN': [(13,14),(17,7),(25,5),(32,8),(35,13),(36,18),(35,24),(37,27),(35,32),(32,36),(26,38),(20,34),(15,29)],
    'UNAIPON': [(12,16),(15,10),(21,7),(28,7),(34,12),(35,18),(35,24),(37,27),(34,31),(34,34),(29,37),(23,36),(17,31),(13,25)],
    'COWAN': [(14,14),(18,8),(28,7),(34,12),(36,19),(35,23),(36,26),(34,31),(31,36),(26,37),(19,33),(14,26)],
    'MELBA': [(13,15),(18,9),(26,8),(32,11),(35,17),(36,23),(35,28),(32,33),(28,35),(23,35),(17,32),(13,25)],
    'MONASH': [(13,16),(15,10),(21,6),(29,6),(34,10),(36,16),(35,22),(37,26),(36,30),(33,34),(29,37),(23,37),(17,32),(13,26)],
}

HAIR = {
    'QUEEN': [(10,26),(8,22),(9,17),(8,14),(10,9),(14,7),(15,5),(20,3),(24,4),(29,3),(33,5),(34,8),(37,10),(36,14),(32,15),(29,12),(26,12),(22,10),(19,13),(16,13),(15,18),(13,19),(14,24)],
    'PATERSON': [(11,24),(10,17),(12,11),(15,7),(22,4),(29,5),(34,8),(35,12),(31,10),(26,9),(22,10),(18,13),(16,18),(14,19),(15,23)],
    'GILMORE': [(11,28),(7,25),(8,20),(6,16),(9,12),(9,8),(14,6),(18,3),(25,3),(29,5),(34,6),(36,11),(34,13),(30,11),(27,11),(25,8),(23,10),(19,11),(16,16),(14,17),(15,21),(13,24)],
    'REIBEY': [(11,27),(9,20),(10,14),(14,9),(20,7),(29,6),(34,10),(35,14),(32,15),(29,12),(25,12),(21,14),(17,13),(17,18),(14,19),(15,24)],
    'FLYNN': [(12,25),(10,20),(11,15),(12,10),(17,6),(21,5),(25,5),(23,7),(18,9),(16,13),(16,17),(14,19),(15,23)],
    'UNAIPON': [(11,25),(9,20),(10,15),(11,13),(11,10),(14,9),(15,6),(18,6),(20,4),(23,5),(25,4),(29,5),(32,7),(34,10),(31,11),(28,9),(25,10),(22,9),(20,10),(18,10),(16,13),(15,17),(13,19),(14,23)],
    'COWAN': [(10,27),(7,23),(7,18),(9,15),(8,11),(12,7),(17,5),(22,3),(29,4),(34,6),(36,10),(34,13),(30,12),(28,9),(24,10),(20,12),(17,13),(15,17),(13,19),(14,23)],
    'MELBA': [(10,27),(7,24),(8,21),(6,18),(8,15),(7,11),(10,7),(13,7),(16,4),(21,4),(25,2),(29,3),(32,5),(35,6),(36,10),(34,14),(31,14),(28,11),(25,12),(22,10),(19,12),(18,15),(15,15),(14,19),(15,22),(13,27)],
    'MONASH': [(11,26),(9,21),(10,15),(13,9),(18,5),(22,4),(28,4),(33,7),(35,10),(30,8),(26,7),(22,8),(18,10),(16,14),(15,17),(14,19),(15,23)],
}


def portrait(subject, dark, shadow, mid, pale):
    plate = Canvas(48, 56)
    poly, line = plate.polygon, plate.line
    dark, shadow, mid, pale = map(color, (dark, shadow, mid, pale))
    cut = blend(dark, shadow, .5)
    light = blend(mid, pale, .5)
    face = mid if subject == 'UNAIPON' else light
    lit = light if subject == 'UNAIPON' else pale

    poly([(0,56),(3,48),(9,44),(17,41),(20,35),(29,34),(33,40),
          (40,43),(45,48),(48,56)], dark)
    poly([(3,55),(6,49),(17,43),(13,48),(15,52),(11,56)], cut)
    poly([(18,39),(21,33),(29,33),(32,40),(27,46),(22,44)], mid)
    if subject in ('PATERSON', 'FLYNN', 'UNAIPON', 'MONASH'):
        poly([(17,40),(21,38),(26,42),(30,37),(33,41),(28,53),(23,51)], pale)
        poly([(23,42),(26,43),(28,41),(29,44),(27,46),(29,54),(27,56),(24,50),(25,46)], shadow)
        line(14,44,20,47,mid)
        line(20,47,18,49,mid)
        line(18,49,24,55,shadow)
    else:
        poly([(15,42),(19,39),(24,43),(28,44),(32,39),(35,42),(30,48),(24,50)], mid)
        line(10,45,18,52,shadow)
        line(35,44,31,50,shadow)

    for y in range(43,56):
        for x in range(48):
            if plate.p[y*48+x] == dark and (x + y//2) % 5 == 0:
                plate.pixel(x,y,cut)

    jaw = FACES[subject]
    poly(jaw, dark)
    poly([(x-1,y) for x,y in jaw], face)
    poly([(14,15),(18,12),(21,15),(20,19),(18,21),(20,25),(18,28),
          (21,31),(24,35),(19,32),(15,27),(12,25)], mid)
    poly([(22,13),(27,11),(31,12),(32,16),(28,17),(24,16)], lit)
    poly([(19,23),(23,21),(26,22),(26,25),(22,28),(20,27)], lit)
    # Near brow, far brow, nose bridge and the narrow shadow under the nose.
    line(19,19,23,18,shadow)
    line(23,18,25,19,shadow)
    line(30,18,33,18,shadow)
    line(20,21,24,20,dark)
    line(31,20,33,20,dark)
    plate.pixel(23,21,shadow)
    line(28,20,28,23,mid)
    line(28,23,30,26,lit)
    line(27,27,30,26,shadow)
    line(25,30,29,30,shadow)
    line(29,30,32,29,shadow)
    line(26,33,30,33,lit)
    line(14,20,16,20,shadow)
    line(16,20,15,24,shadow)

    gray = subject in ('GILMORE', 'COWAN', 'FLYNN', 'MONASH')
    hair_ink = shadow if gray else dark
    poly(HAIR[subject], hair_ink)
    glint = light if gray else mid
    line(11,16,14,11,glint)
    line(14,11,19,8,glint)
    if subject in ('GILMORE', 'QUEEN', 'COWAN', 'MELBA'):
        for x,y in ((10,14),(13,9),(18,7),(24,6),(29,8),(10,21)):
            line(x,y+1,x+2,y-1,glint)
            line(x+2,y-1,x+3,y-1,glint)
    if subject == 'QUEEN':
        # The Australian portrait has dressed curls, earrings and pearls.
        plate.rect(14,25,16,27,pale)
        for x,y in ((17,40),(19,42),(22,44),(25,45),(28,45),(31,43),(33,41)):
            plate.rect(x,y,x+2,y+2,pale)
    elif subject in ('PATERSON','MONASH'):
        poly([(22,29),(25,27),(29,27),(31,26),(34,28),(35,30),(32,29),
              (29,29),(26,30),(22,31)], dark)
        line(24,29,27,28,shadow)
        if subject == 'PATERSON':
            # Broad felt brim and creased crown of Paterson's bush hat.
            poly([(9,13),(11,3),(15,1),(24,4),(31,2),(35,4),(37,12)], shadow)
            poly([(12,10),(14,3),(23,6),(32,4),(34,10)], mid)
            poly([(10,10),(36,9),(37,13),(10,14)], dark)
            poly([(3,12),(11,12),(27,11),(45,12),(46,14),(33,16),(12,15)], shadow)
            line(5,12,29,11,light)
        if subject == 'MONASH':
            for x,y in ((7,46),(9,45),(11,44)):
                plate.pixel(x,y,pale)
            line(34,47,39,46,mid)
            line(35,49,40,48,shadow)
    elif subject == 'REIBEY':
        # Gathered muslin bonnet, scalloped brim and a ribbon under the chin.
        poly([(9,27),(7,24),(8,20),(6,17),(7,14),(6,11),(9,8),(10,5),
              (14,5),(16,3),(21,3),(23,2),(27,4),(30,4),(32,7),(35,8),
              (35,12),(32,12),(30,10),(28,11),(26,9),(23,10),(21,9),
              (18,11),(16,11),(15,14),(13,15),(13,19),(12,23)], pale)
        for x,y in ((8,16),(9,12),(12,8),(16,6),(21,5),(26,6),(30,8)):
            line(x,y,x+2,y+3,mid)
        line(12,23,18,33,pale)
        line(18,33,23,37,pale)
        poly([(17,40),(22,37),(21,35),(24,37),(28,36),(26,40),(23,39),(21,44)], pale)
    elif subject == 'UNAIPON':
        line(18,18,23,17,dark)
        line(28,25,32,25,mid)
        line(25,28,29,28,shadow)
        line(24,31,29,31,light)
        for x,y in ((11,15),(12,11),(15,10),(18,7),(22,6),(27,7)):
            line(x,y+1,x+1,y,light)
        line(9,46,15,42,mid)
    elif subject == 'COWAN':
        # The gumnut brooch is a small light accent at her lapel.
        line(15,44,19,46,pale)
        plate.rect(15,46,17,49,light)
        plate.rect(18,47,20,50,mid)
        line(20,23,23,24,mid)
    elif subject == 'MELBA':
        poly([(11,42),(15,40),(19,43),(24,48),(30,49),(35,43),(37,43),
              (34,48),(29,52),(23,51),(16,46)], pale)
        plate.rect(13,24,15,27,pale)
        for x,y in ((16,43),(19,45),(22,47),(26,49),(30,48),(33,46)):
            plate.pixel(x,y,shadow)
    elif subject == 'GILMORE':
        line(20,23,24,22,mid)
        line(25,17,28,16,mid)
        line(21,29,22,32,mid)
        poly([(13,43),(16,40),(24,45),(28,45),(32,41),(34,43),(29,48),(24,49)], pale)
        plate.rect(24,47,27,50,shadow)
    elif subject == 'FLYNN':
        line(23,12,29,11,mid)
        line(22,14,28,13,mid)
        line(24,24,23,27,mid)
        line(24,28,23,31,mid)
        plate.rect(23,41,28,43,pale)

    if subject in ('GILMORE','FLYNN','COWAN','MONASH'):
        # The two portraits on a note turn towards one another.
        plate.p = [plate.p[y*48 + 47-x] for y in range(56) for x in range(48)]
    return plate
