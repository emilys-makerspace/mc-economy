"""Original fifth-series renminbi landscape engravings. SPDX-License-Identifier: CC0-1.0"""
from art import Canvas


def strokes(c, points, ink):
    for a, b in zip(points, points[1:]):
        c.line(*a, *b, ink)


def west_lake(c, dark, mid, pale):
    # Three perforated stone lanterns rise above the lake at different distances.
    c.polygon([(1,26),(14,18),(22,21),(38,14),(52,20),(67,16),(81,22),
               (91,19),(99,24),(99,28),(1,28)], pale)
    strokes(c, [(2,29),(16,27),(27,29),(47,27),(68,28),(79,26),(96,27)], mid)
    for x, y, r in ((20,34,3),(70,35,3),(43,46,6)):
        c.line(x,y-3*r,x,y-r,dark)
        c.polygon([(x,y-2*r-2),(x+r,y-2*r+1),(x+1,y-r),
                   (x+r,y-r+2),(x+r,y+1),(x,y+3),(x-r,y+1),
                   (x-r,y-r+2),(x-1,y-r),(x-r,y-2*r+1)], mid)
        c.line(x-r,y-2*r+1,x+r,y-2*r+1,dark)
        c.rect(x-1,y-r+1,x+1,y, dark)
        c.line(x-r-2,y+3,x+r+2,y+3,dark)
    for x,y,w in ((4,39,11),(26,38,12),(58,40,16),(9,48,19),(30,54,21),(62,49,24)):
        c.line(x,y,x+w,y,pale)


def mount_tai(c, dark, mid, pale):
    c.polygon([(0,28),(14,17),(23,20),(31,9),(37,8),(47,2),(52,8),
               (61,7),(72,18),(80,14),(99,26),(99,40),(0,44)], pale)
    c.polygon([(0,33),(13,22),(22,21),(31,15),(39,19),(44,11),(51,16),
               (59,14),(71,24),(80,19),(98,29),(92,40),(15,48)], mid)
    for x,y in ((15,23),(32,16),(44,14),(58,16),(79,22)):
        strokes(c, [(x,y),(x-2,y+5),(x-8,y+10),(x-10,y+14)], pale)
    # The broad inscription rock with chisel marks sits on the near ridge.
    c.polygon([(5,52),(14,44),(19,34),(27,30),(40,31),(45,36),(54,39),
               (60,48),(75,50),(87,54),(83,56),(6,56)], dark)
    c.polygon([(13,49),(22,35),(28,32),(40,33),(48,39),(50,44),(39,43)], mid)
    for x,y in ((24,36),(29,36),(34,35),(39,36)):
        c.line(x,y,x+2,y,pale)
        c.line(x+1,y,x,y+3,pale)
    strokes(c, [(2,49),(11,46),(17,41),(20,41)], mid)


def kuimen(c, dark, mid, pale):
    c.polygon([(0,7),(12,9),(21,15),(26,14),(36,24),(43,27),(46,38),
               (57,39),(44,43),(22,45),(0,52)], mid)
    c.polygon([(48,38),(54,30),(58,29),(63,18),(72,15),(80,8),(87,11),
               (95,5),(99,8),(99,50),(77,44)], mid)
    for x,y,bottom in ((3,9,46),(14,13,44),(24,18,40),(32,24,39),
                       (66,20,40),(75,15,40),(84,11,43),(94,8,45)):
        strokes(c, [(x,y),(x+2,y+6),(x-2,bottom-6),(x-1,bottom)], dark)
        strokes(c, [(x+3,y+2),(x+5,y+7),(x+2,bottom-3)], pale)
    for x,y,w in ((32,46,18),(51,43,13),(18,52,20),(62,49,11),(48,55,16)):
        c.line(x,y,x+w,y,pale)
    c.polygon([(43,49),(54,49),(51,51),(46,51)],dark)


def guilin(c, dark, mid, pale):
    # Isolated limestone towers above a long, level river reach.
    for outline, ink in (
        ([(0,36),(7,26),(12,27),(17,16),(21,15),(27,30),(36,34),
          (42,23),(46,21),(53,34),(59,31),(69,14),(74,14),(81,31),
          (89,21),(94,20),(99,29),(99,39),(0,39)],pale),
        ([(0,40),(8,36),(15,15),(18,10),(22,11),(26,18),(30,34),
          (35,32),(39,23),(43,20),(48,23),(52,37),(56,38),
          (67,34),(74,20),(78,19),(82,25),(86,35),(92,33),
          (96,27),(99,26),(99,41),(0,41)],mid)):
        c.polygon(outline, ink)
    for x,y in ((20,13),(39,26),(77,22),(96,30)):
        strokes(c, [(x,y),(x-1,y+6),(x-5,37)], dark)
    for x,y,w in ((1,44,16),(23,42,11),(33,47,13),(52,43,19),(80,46,15),(15,53,22)):
        c.line(x,y,x+w,y,pale)
    c.line(58,50,77,50,dark)
    c.line(62,51,74,51,mid)
    c.line(64,49,66,45,dark)
    c.line(66,46,70,52,dark)


def potala(c, dark, mid, pale):
    c.polygon([(1,53),(10,45),(19,43),(26,34),(37,31),(52,25),(77,34),
               (83,41),(92,44),(99,54),(95,56),(2,56)],mid)
    for x,y,w,h,ink in ((10,34,20,13,pale),(22,24,25,19,pale),(41,15,27,23,dark),
                         (67,26,16,17,pale),(77,36,13,10,pale),(28,38,40,10,pale)):
        c.polygon([(x,y),(x+w,y),(x+w+2,y+h),(x-2,y+h)],ink)
        c.line(x-1,y,x+w+1,y,mid)
        for row in range(y+3,y+h-1,4):
            for col in range(x+2,x+w-1,4):
                c.rect(col,row,col+2,row+2,mid if ink==dark else dark)
    for x,y,w in ((23,22,12),(42,12,9),(55,10,9),(68,23,10)):
        c.polygon([(x-2,y+2),(x+1,y),(x+w//2,y-3),(x+w-1,y),(x+w+2,y+2)],dark)
    strokes(c,[(7,53),(24,50),(26,47),(42,46),(48,43)],pale)


def great_hall(c, dark, mid, pale):
    c.polygon([(2,28),(25,24),(72,22),(98,28),(98,48),(2,48)],mid)
    c.rect(20,20,82,48,pale)
    c.rect(20,24,82,27,mid)
    c.rect(23,28,79,46,dark)
    for x in range(24,79,5):
        c.rect(x,27,x+3,46,pale)
        c.line(x+2,29,x+2,45,mid)
    for x in (4,9,14,84,89,94):
        c.rect(x,31,x+2,41,dark)
    c.polygon([(14,20),(23,16),(74,16),(85,19),(84,22),(16,23)],dark)
    c.line(17,20,82,19,pale)
    c.rect(43,16,58,23,mid)
    c.rect(49,17,53,21,pale)
    c.line(50,15,50,6,dark)
    c.polygon([(51,6),(59,7),(57,10),(51,9)],mid)
    for x,y in ((18,47),(14,49),(10,51)):
        c.line(x,y,100-x,y,mid)


VIEWS = {1: west_lake, 5: mount_tai, 10: kuimen, 20: guilin, 50: potala, 100: great_hall}


def landscape(value, dark, mid, pale):
    plate = Canvas(100, 58)
    VIEWS[value](plate, dark, mid, pale)
    return plate
