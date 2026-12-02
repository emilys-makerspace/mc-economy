"""Original issuer illustrations for the western card collection."""
from math import cos, pi, sin


PALETTES = {
    "orchard_direct": ("#ce520c", "#562d22", "#3e2630", "#43352b"),
    "tidecrest": ("#145e74", "#782f49", "#497e80", "#30333f"),
    "crosswind": ("#144b86", "#162644", "#527b96", "#433e57"),
    "lantern_union": ("#74352e", "#962c3a", "#bac5cd", "#403a30"),
    "mesa_trail": ("#933f32", "#70364d", "#294950", "#41332e"),
    "atlas_reserve": ("#22495d", "#605a4c", "#275464", "#3f403d"),
    "asterbridge": ("#324f77", "#c1c5c6", "#327d88", "#373a48"),
    "greenhaven": ("#246044", "#172d31", "#78704b", "#303e38"),
    "meridian_grove": ("#195665", "#264044", "#34655a", "#343d3a"),
    "slate_harbor": ("#37566e", "#263848", "#823e20", "#333d49"),
    "obsidian_capital": ("#413b52", "#252633", "#746047", "#322f38"),
}

# Shadow, middle tone and highlight inks for each original emblem.
INKS = {
    "orchard_direct": ("#773212", "#f5932e", "#ffde89"),
    "tidecrest": ("#124054", "#49b9bd", "#c8f0df"),
    "crosswind": ("#182e52", "#73b6df", "#e1f3ea"),
    "lantern_union": ("#35262c", "#d08447", "#ffe4a0"),
    "mesa_trail": ("#562e39", "#d77c55", "#f9c884"),
    "atlas_reserve": ("#142f41", "#a38e61", "#f1daa0"),
    "asterbridge": ("#2a2b50", "#9a9bc7", "#e0dcef"),
    "greenhaven": ("#163d36", "#70a871", "#c6d994"),
    "meridian_grove": ("#183f3e", "#70aa8a", "#d2ddac"),
    "slate_harbor": ("#23384b", "#90b3c1", "#eee3c2"),
    "obsidian_capital": ("#24212e", "#817a9a", "#dbcee8"),
}


def draw(p, key, network):
    shadow, mid, light = INKS[key]
    debit = network in (None, "debit")
    if key == "slate_harbor":
        p.rect(0, 205, 256, 209, "#d98543")
    cx, cy, scale = (185, 140, 0.94) if debit else (191, 143, 1)
    def xy(x, y):
        return round(cx + x * scale), round(cy + y * scale)

    def poly(color, *points):
        p.polygon([xy(*pt) for pt in points], color)

    def line(color, *points, width=1):
        pts = [xy(*pt) for pt in points]
        for a, b in zip(pts, pts[1:]):
            p.line(*a, *b, color, width)

    def oval(color, x, y, rx, ry):
        poly(color, *((x + rx*cos(i*pi/12), y + ry*sin(i*pi/12)) for i in range(24)))

    def arc(color, x, y, rx, ry, start, end):
        line(color, *((x + rx*cos(i*pi/180), y + ry*sin(i*pi/180))
                     for i in range(start, end+1, 4)))

    if debit:
        for radius in (55, 52):
            arc(shadow, 0, 0, radius, radius, 0, 360)
        for i in range(0, 360, 15):
            a = i*pi/180
            line(mid, (50*cos(a), 50*sin(a)), (53*cos(a), 53*sin(a)))
    else:
        _credit_scene(key, network, poly, oval, line, arc)
        return

    if key == "orchard_direct":
        line(shadow, (-38,29), (-11,8), (8,-22), (35,-37), width=4)
        for x,y in ((-26,12),(7,-21),(20,-29)):
            poly(mid,(x,y),(x-16,y-4),(x-22,y-15),(x-6,y-12))
            line(light,(x-17,y-11),(x-3,y-2))
        for x,y,r in ((-12,13,17),(20,1,21)):
            oval(shadow,x+2,y+3,r,r)
            oval(mid,x,y,r,r)
            arc(light,x,y,r-3,r-3,188,284)
            line(shadow,(x-4,y-r),(x,y-r+3),(x+4,y-r))
    elif key == "tidecrest":
        poly(mid,(-50,28),(-33,16),(-22,0),(-10,-18),(5,-29),(20,-32),(34,-27),(41,-16),(28,-20),(18,-15),(14,-6),(19,7),(36,16),(49,17),(42,26),(19,33),(-16,36))
        line(light,(-39,19),(-25,5),(-14,-13),(2,-25),(18,-29),(30,-26),(37,-20),width=2)
        line(shadow,(-28,27),(-12,13),(-4,0),(6,-10),(13,-12))
        for x in (-25,-6,15):
            line(light,(x,29),(x+9,26),(x+14,26))
    elif key == "crosswind":
        for x,y,s in ((-8,3,1),(22,-25,.48),(-30,28,.4)):
            pts=[(-37,-17),(-11,-10),(3,-3),(23,-20),(41,-30),(26,-8),(10,3),(4,10),(-5,12),(-22,24),(-14,9),(-30,12),(-13,2)]
            poly(mid,*[(x+a*s,y+b*s) for a,b in pts])
            line(light,(x-36*s,y-17*s),(x+3*s,y-3*s),(x+39*s,y-29*s),width=2)
    elif key == "lantern_union":
        arc(mid,0,-24,13,16,180,360)
        poly(shadow,(-26,-17),(0,-31),(26,-17),(19,-11),(14,23),(22,30),(0,37),(-22,30),(-14,23),(-19,-11))
        poly(mid,(-16,-11),(16,-11),(10,20),(-10,20))
        poly(light,(0,-6),(7,6),(5,15),(0,19),(-6,15),(-7,8))
        line(mid,(-24,-17),(0,-28),(24,-17))
        line(mid,(-17,29),(0,33),(17,29))
    elif key == "mesa_trail":
        oval(light,24,-24,11,11)
        poly(mid,(-52,15),(-36,7),(-30,-15),(-14,-16),(-12,-25),(1,-25),(6,-7),(13,-3),(19,9),(34,14),(48,23),(-52,23))
        poly(shadow,(-52,24),(-24,18),(-15,5),(-12,-12),(-7,-12),(-3,3),(8,10),(12,19),(52,25),(52,34),(-52,34))
        line(light,(-36,8),(-30,-15),(-14,-16),(-12,-25),(1,-25))
        line(mid,(-38,30),(-8,24),(7,26),(-5,30),(24,32))
    elif key == "atlas_reserve":
        arc(mid,0,0,32,32,0,360)
        for i in range(8):
            a = i*pi/4-pi/2
            r = 44 if i%2 == 0 else 26
            tip = (r*cos(a),r*sin(a))
            for side,col in ((1,light),(-1,mid)):
                poly(col,(0,0),tip,(9*cos(a+side*pi/3),9*sin(a+side*pi/3)))
        oval(shadow,0,0,5,5)
        oval(light,0,0,2,2)
    elif key == "asterbridge":
        for x in (-38,-13,12):
            poly(mid,(x,-8),(x+25,-8),(x+25,22),(x+21,22),(x+20,8),(x+16,3),(x+11,2),(x+6,5),(x+4,12),(x+4,22),(x,22))
        line(light,(-46,-12),(44,-12),width=3)
        line(mid,(-46,-18),(44,-18))
        for x in range(-42,45,7):
            line(mid,(x,-18),(x,-13))
        for x,y in ((-28,27),(-3,30),(19,25)):
            line(mid,(x-9,y),(x+10,y))
        for x,y in ((-17,-32),(4,-25),(28,-37)):
            line(light,(x-3,y),(x+3,y))
            line(light,(x,y-3),(x,y+3))
    elif key == "greenhaven":
        for x,y,r in ((-23,0,15),(-14,-14,17),(3,-22,17),(18,-13,16),(29,-1,14),(4,-3,21)):
            oval(mid,x,y,r,r-3)
            arc(light,x,y,r-2,r-5,208,284)
        poly(shadow,(-18,32),(-7,25),(-4,6),(-22,-6),(-7,0),(-9,-14),(0,0),(7,-19),(5,0),(24,-8),(7,8),(6,25),(20,32))
        line(light,(-27,33),(28,33))
    elif key == "meridian_grove":
        for x,y,h in ((-31,22,41),(28,21,48),(-14,26,56),(10,24,61)):
            poly(mid,(x,y-h),(x+8,y-h*.63),(x+10,y-h*.32),(x+4,y-6),(x,y-3),(x-8,y-11),(x-9,y-h*.45))
            line(light,(x,y-h+5),(x-5,y-h*.54),(x-4,y-h*.37))
            line(shadow,(x,y+6),(x,y-h*.48))
        line(mid,(-42,29),(-10,31),(8,28),(40,27))
    elif key == "slate_harbor":
        poly(mid,(-47,27),(-19,16),(7,19),(19,15),(45,29),(47,35),(-47,35))
        poly(light,(-10,20),(-5,-19),(6,-19),(12,21))
        poly(shadow,(-9,11),(9,3),(8,-5),(-7,1))
        poly(mid,(-11,-21),(0,-33),(12,-21))
        poly(light,(-5,-20),(6,-20),(6,-13),(-5,-13))
        line(shadow,(0,-20),(0,-13))
        line(mid,(-11,-12),(12,-12),width=2)
        line(light,(-42,32),(-24,28),(-8,30))
    elif key == "obsidian_capital":
        pts=[(-33,-14),(-15,-29),(15,-30),(35,-12),(22,12),(0,35),(-23,12)]
        poly(mid,*pts)
        poly(shadow,(-33,-14),(-10,-9),(0,35),(-23,12))
        poly(shadow,(15,-30),(35,-12),(12,-8))
        poly(light,(-15,-29),(-10,-9),(2,-24))
        line(light,*pts,pts[0])
        line(light,(-33,-14),(-10,-9),(12,-8),(35,-12))
        line(light,(-10,-9),(0,35),(12,-8))


def _credit_scene(key, network, poly, oval, line, arc):
    """Broad off-centre engraved scenes extend to the card's right edge."""
    dark, tone, foil = INKS[key]
    orbit = network == "orbit"
    if key == "orchard_direct":
        # Cropped orange wheel, with individually outlined segments and pulp.
        ox, oy = 64, 0
        for radius, ink in ((61, tone), (57, foil), (52, dark)):
            oval(ink, ox, oy, radius, radius)
        for angle in range(92, 270, 24):
            pts = [(ox-5, oy)]
            for a in range(angle, angle+21, 4):
                pts.append((ox+49*cos(a*pi/180), oy+49*sin(a*pi/180)))
            poly(tone, *pts)
            for r in (24, 37):
                a = (angle+9)*pi/180
                x, y = ox+r*cos(a), oy+r*sin(a)
                line(foil,(x,y),(x+4*cos(a),y+4*sin(a)))
    elif key == "tidecrest":
        if network == "wayline":
            oval("#ffbe91", 28,-20,26,26)
            for y in range(1,28,7):
                poly("#c87578",(-67+y,y),(65,y-3),(65,y+2),(-49+y,y+3))
            poly("#40324c",(-61,40),(-31,20),(-7,19),(13,10),(27,13),(65,6),(65,57),(-34,57))
        elif orbit:
            for shift,ink in ((0,"#27525d"),(7,"#e1d1a0"),(11,"#3e8a89"),(16,"#9ad3b7")):
                poly(ink,(-62+shift,48),(-29+shift,25),(-20+shift,1),(10+shift,-20),(24+shift,-39),(54+shift,-59),(65,-59),(65,57),(-62+shift,57))
        else:
            for x,y,w in ((-40,21,26),(-5,-10,32),(35,-32,27),(24,33,34)):
                poly("#e9dfc9",(x-w,y),(x-10,y-12),(x+11,y-13),(x+w,y-2),(x+4,y+9))
                poly("#68aabe",(x-w,y),(x+4,y+9),(x+w,y-2),(x+w-4,y+9),(x+4,y+17),(x-w+5,y+7))
    elif key == "crosswind":
        if orbit:
            poly("#b4d7de",(-75,32),(54,-48),(64,-47),(25,-7),(64,-22),(64,-13),(-24,33))
            poly("#315870",(-75,32),(25,-7),(64,-22),(3,9),(-26,36))
            line(foil,(-53,32),(-20,33),(15,16))
        else:
            for y in (12,18,26):
                arc(tone,-47,-13,101,y+24,8,153)
            poly(foil,(-14,5),(4,-9),(-7,-37),(0,-38),(19,-17),(42,-36),(52,-38),(48,-26),(29,-7),(47,15),(42,19),(18,5),(2,20),(3,29),(-2,32),(-9,19),(-20,13))
    elif key == "lantern_union":
        if orbit:
            for x,y,h in ((-51,31,17),(-36,31,35),(-18,31,25),(0,31,54),(22,31,40),(45,31,63)):
                poly("#4b647a",(x,y),(x,y-h),(x+13,y-h),(x+13,y))
                for yy in range(y-h+5,y-3,7):
                    line("#ffe4a0",(x+3,yy),(x+7,yy))
            for y in (36,41,48):
                line("#748ca2",(-52+y//4,y),(62,y-1))
        else:
            for n in range(5):
                y = n*13-34
                poly(("#ef9a80","#f5cf9c")[n%2],(-58+n*3,y+18),(-3,y+12),(30,y-4),(65,y-16),(65,y-8),(31,y+4),(0,y+21))
    elif key == "mesa_trail":
        if orbit:
            for d,ink in ((0,"#c1af80"),(9,"#a87858"),(19,"#6a4a45"),(34,"#343e46")):
                poly(ink,(-62+d,54),(-43+d,22),(-8+d,6),(-4+d,-13),(28+d,-28),(34+d,-49),(65,-62),(65,57))
            line("#e9bb77",(-47,54),(-31,27),(2,12),(7,-7),(38,-23),(44,-44))
        else:
            oval("#f4bb88",23,-22,23,23)
            for y,ink in ((-7,"#c47778"),(7,"#945267"),(21,"#55384c")):
                poly(ink,(-70,y+25),(-42,y+4),(-19,y+12),(9,y-5),(29,y+5),(49,y-13),(65,y-10),(65,57),(-43,57))
            line("#e7ab87",(-42,54),(-8,40),(18,40),(12,34),(34,26))
    elif key == "atlas_reserve":
        for rx in (20,39,57):
            arc(foil,22,0,rx,54,0,360)
        for ry in (15,34,53):
            arc(tone,22,0,56,ry,0,360)
        line(foil,(-64,34),(-28,28),(1,12),(29,-11),(58,-38),width=2)
    elif key == "asterbridge":
        if orbit:
            for x,h in ((-50,18),(-31,32),(-8,48),(19,30),(45,59)):
                poly("#244659",(x,35),(x,35-h),(x+7,26-h),(x+15,35-h),(x+15,35))
                line("#d2e6d6",(x+8,32-h),(x+8,22))
            for y in range(40,54,6):
                line("#9bc9c8",(-54+y//3,y),(64,y))
        else:
            for x in (-20,45):
                line("#294b65",(x,39),(x,-44),width=4)
                for x2 in range(x-39,x+40,10):
                    line("#327589",(x,-40),(x2,14))
            line("#294b65",(-69,16),(65,16),width=5)
            line("#62a6ae",(-69,15),(65,15))
    elif key == "greenhaven":
        if orbit:
            for y,ink in ((-24,"#d1c78f"),(-4,"#a6ac76"),(16,"#648064"),(35,"#334f46")):
                poly(ink,(-65,y+20),(-36,y+7),(-8,y+8),(22,y-8),(65,y-14),(65,57),(-52,57))
            for x in range(-25,61,13):
                line("#a5b18a",(x,55),(x+18,38),(x+35,28))
        else:
            poly(tone,(-57,40),(-39,8),(-13,-16),(26,-34),(65,-48),(58,-17),(35,7),(1,25))
            line(foil,(-68,49),(-20,19),(17,-5),(59,-42),width=2)
            for n in range(4):
                x,y=-26+n*18,22-n*13
                line(dark,(x-9,y-18),(x,y),(x+23,y-3))
    elif key == "slate_harbor":
        for x,y,w in ((-12,21,34),(34,5,29)):
            poly("#f3dab8",(x,y),(x,y-w*1.5),(x+w*.68,y))
            poly("#df8f52",(x-4,y),(x-4,y-w*1.15),(x-w*.66,y))
            poly(dark,(x-w*.75,y+3),(x+w*.8,y+3),(x+w*.47,y+11),(x-w*.44,y+11))
        for y in (39,44,51):
            line("#e9b58c",(-55+y//4,y),(8,y-3),(42,y),(65,y-3))
    elif key == "obsidian_capital":
        for x,y,w in ((-52,30,36),(-29,8,47),(2,-9,53),(31,-30,56)):
            poly("#41394b",(x,y),(x+w,y-21),(x+w+11,y-10),(x+11,y+14))
            poly("#e1cbad",(x,y),(x+w,y-21),(x+w+4,y-17),(x+4,y+5))
            line("#a69bad",(x+11,y+14),(x+w+11,y-10))
