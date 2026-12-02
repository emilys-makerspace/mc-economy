"""Original bird engravings for New Zealand polymer windows. SPDX-License-Identifier: CC0-1.0"""
from art import Canvas, shade


def bird_foil(value, ink):
    bird = Canvas(32,32)
    gleam = shade(ink,78)
    if value == 5:  # Upright hoiho, pale eye band and a long flipper.
        outline = [(6,28),(8,22),(8,17),(11,11),(12,6),(16,3),(20,4),(22,7),
                   (28,9),(22,10),(21,16),(23,22),(22,26),(18,29),(12,28)]
        wing = [(13,13),(17,11),(17,16),(14,21),(10,24)]
        bird.polygon(outline,ink)
        bird.polygon([(18,11),(20,11),(20,17),(22,23),(19,27),(16,26),(16,18)],gleam)
        bird.line(14,7,20,6,gleam)
    elif value == 10:  # Low floating whio, broad bill.
        bird.polygon([(1,14),(8,17),(15,16),(17,14),(17,10),(18,7),(22,6),
                      (25,8),(26,12),(31,13),(30,15),(25,15),(26,19),(24,23),
                      (19,25),(10,25),(5,23),(3,19)],ink)
        wing = [(5,18),(13,17),(19,18),(17,21),(10,23)]
        bird.line(25,13,29,14,gleam)
    elif value == 20:  # Kārearea banking, with swept wings and a fanned tail.
        bird.polygon([(1,2),(9,5),(15,9),(19,14),(22,12),(26,12),(29,15),
                      (28,17),(26,16),(22,19),(25,23),(30,28),(22,26),(17,22),
                      (9,28),(4,29),(6,24),(13,19),(10,13)],ink)
        wing = [(4,4),(12,8),(17,13),(16,16),(12,12)]
    elif value == 50:  # Long-tailed kōkako with a rounded bill and wattle.
        bird.polygon([(2,30),(8,21),(10,17),(12,13),(15,10),(15,7),(18,5),
                      (22,5),(25,7),(28,10),(25,11),(23,10),(23,14),(21,19),
                      (17,22),(13,23),(5,30)],ink)
        bird.polygon([(21,10),(24,10),(24,13),(22,14),(21,13)],gleam)
        wing = [(9,21),(14,13),(19,11),(18,16),(15,20)]
    else:  # Compact mōhua, bright head and short pointed bill.
        bird.polygon([(2,26),(8,19),(9,15),(12,12),(15,10),(15,7),(18,5),
                      (22,5),(25,8),(30,9),(25,11),(25,15),(23,19),(19,22),
                      (13,23),(7,25)],ink)
        bird.polygon([(16,10),(17,7),(21,6),(24,8),(24,11),(20,14)],gleam)
        wing = [(7,22),(11,16),(16,13),(19,14),(16,18)]
    bird.polygon(wing,shade(ink,42))
    return bird
