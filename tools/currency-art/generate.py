#!/usr/bin/env python3
"""Generate cash sprites, their item models and review sheets. SPDX-License-Identifier: CC0-1.0"""
from pathlib import Path
import argparse
import json
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / 'banking-assets'))
from art import ASSETS, Canvas, PAPER
from american_coins import american_coin
from american_notes import american_note
from australian_coins import australian_coin
from australian_notes import australian_note
from british_notes import british_note
from british_coins import british_coin
from canadian_coins import canadian_coin
from canadian_notes import canadian_note
from coins import DENOMINATIONS
from hong_kong_coins import hong_kong_coin
from hong_kong_notes import hong_kong_note
from japanese_coins import japanese_coin
from japanese_notes import japanese_note
from new_zealand_coins import new_zealand_coin
from new_zealand_notes import new_zealand_note
from notes import PALETTES
from chinese_notes import chinese_note
from chinese_coins import chinese_coin
from chinese_commemoratives import aerospace_note, olympic_note
from danish_coins import danish_coin
from danish_notes import danish_note
from euro_notes import euro_note
from euro_coins import euro_coin
from swiss_coins import swiss_coin
from swiss_notes import swiss_note


CNY_EDITIONS = {
    'cny_bill_20': ('skating', 'skiing'),
    'cny_bill_100': ('aerospace',),
}


HKD_ISSUERS = ('hsbc', 'bochk', 'scbhk')
HKD_BANK_NOTES = tuple(value for value in sorted(PALETTES['hkd']) if value != 10)


def save_item(key, sprite):
    currency = key.split('_', 1)[0]
    texture = f'item/cash/{currency}/{key}'
    sprite.save(ASSETS / 'textures' / (texture + '.png'))
    model = {'parent': 'minecraft:item/generated', 'textures': {'layer0': 'economy:' + texture}}
    if any(0 < pixel[3] < 255 for pixel in sprite.p):
        model.update(parent='neoforge:item/default', loader='neoforge:item_layers',
                     render_types={'minecraft:translucent': [0]})
    if key == 'cad_bill_10_horizontal':
        model['overrides'] = [{'predicate': {'economy:four_portraits': 1},
                               'model': 'economy:item/cad_bill_10_horizontal_four_portraits'}]
    if key in CNY_EDITIONS:
        model['overrides'] = [
            {'predicate': {'economy:cny_commemorative': index},
             'model': f'economy:item/{key}_{edition}'}
            for index, edition in enumerate(CNY_EDITIONS[key], start=1)
        ]
    if key in {f'hkd_bill_{v}' for v in HKD_BANK_NOTES}:
        model['overrides'] = [
            {'predicate': {'economy:hkd_issuer': index}, 'model': f'economy:item/{key}_{issuer}'}
            for index, issuer in enumerate(HKD_ISSUERS[1:], start=1)
        ]
    (ASSETS / 'models/item' / (key + '.json')).write_text(json.dumps(model, indent=2) + '\n')


def catalog_rows(currency):
    for code in sorted(PALETTES):
        if currency and code != currency:
            continue
        values = sorted(PALETTES[code])
        coins = sorted(DENOMINATIONS[code])
        if code == 'hkd':
            yield 'HKD GOV', 'notes', [('hkd_bill_10', hong_kong_note(10, 'government'))]
            for issuer in HKD_ISSUERS:
                suffix = '' if issuer == 'hsbc' else '_' + issuer
                yield 'HKD ' + issuer.upper(), 'notes', [
                    (f'hkd_bill_{v}{suffix}', hong_kong_note(v, issuer)) for v in HKD_BANK_NOTES
                ]
            yield 'HKD', 'coins', [(f'hkd_coin_{v}', hong_kong_coin(v)) for v in coins]
            continue
        if code == 'aud':
            notes = [australian_note(v) for v in values]
            faces = [australian_coin(v) for v in coins]
        elif code == 'cad':
            notes = [canadian_note(v) for v in values]
            faces = [canadian_coin(v) for v in coins]
        elif code == 'chf':
            notes = [swiss_note(v) for v in values]
            faces = [swiss_coin(v) for v in coins]
        elif code == 'cny':
            notes = [chinese_note(v) for v in values]
            faces = [chinese_coin(v) for v in coins]
        elif code == 'dkk':
            notes = [danish_note(v) for v in values]
            faces = [danish_coin(v) for v in coins]
        elif code == 'eur':
            notes = [euro_note(v) for v in values]
            faces = [euro_coin(v) for v in coins]
        elif code == 'gbp':
            notes = [british_note(v) for v in values]
            faces = [british_coin(v) for v in coins]
        elif code == 'jpy':
            notes = [japanese_note(v) for v in values]
            faces = [japanese_coin(v) for v in coins]
        elif code == 'nzd':
            notes = [new_zealand_note(v) for v in values]
            faces = [new_zealand_coin(v) for v in coins]
        elif code == 'usd':
            notes = [american_note(v) for v in values]
            faces = [american_coin(v) for v in coins]
        else:
            raise ValueError(f'No currency artwork for {code}')
        yield code.upper(), 'notes', [(f'{code}_bill_{v}', sprite) for v, sprite in zip(values, notes)]
        if code == 'cny':
            editions = [('cny_bill_100_aerospace', aerospace_note())]
            editions.extend((f'cny_bill_20_{sport}', olympic_note(sport))
                            for sport in CNY_EDITIONS['cny_bill_20'])
            yield 'CNY LTD', 'notes', editions
        if code == 'cad':
            items = [(f'cad_bill_{v}_horizontal', canadian_note(v, True)) for v in values]
            items.insert(2, ('cad_bill_10_horizontal_four_portraits', canadian_note(10, True, True)))
            yield 'CAD H', 'notes', items
        yield code.upper(), 'coins', [(f'{code}_coin_{v}', sprite) for v, sprite in zip(coins, faces)]


def preview(rows, path):
    # Composite the actual sprite alpha over alternating light and dark tiles.
    width = 56 + max(sum(sprite.w + 4 for _, sprite in items) for _, items in rows)
    height = sum(max(sprite.h for _, sprite in items) + 6 for _, items in rows)
    sheet = Canvas(width, height, '#26323B')
    top = 0
    for label, items in rows:
        # Keep issuer names inside the label gutter on the Hong Kong rows.
        labels = label.split() if label.startswith('HKD ') else [label]
        for line, caption in enumerate(labels):
            sheet.lettering(caption, 5, top + 29 + 10*line, PAPER)
        left = 54
        for _, sprite in items:
            for y in range(sprite.h):
                for x in range(sprite.w):
                    pixel = sprite.p[y * sprite.w + x]
                    alpha = pixel[3]
                    if alpha != 255:
                        bg = (155, 158, 151, 255) if (x // 16 + y // 16) % 2 else (94, 98, 98, 255)
                        if alpha == 0:
                            pixel = bg
                        else:
                            rgb = tuple((v * alpha + base * (255 - alpha) + 127) // 255
                                        for v, base in zip(pixel[:3], bg[:3]))
                            pixel = rgb + (255,)
                    sheet.pixel(left + x, top + 3 + y, pixel)
            left += sprite.w + 4
        top += max(sprite.h for _, sprite in items) + 6
    sheet.save(path)


def generate(currency=None):
    rows = {'notes': [], 'coins': []}
    for label, kind, items in catalog_rows(currency):
        for key, sprite in items:
            save_item(key, sprite)
        rows[kind].append((label, items))
    for code, filename in (('aud', 'australian.png'), ('cad', 'canadian.png'), ('chf', 'swiss.png'),
                           ('cny', 'chinese.png'), ('dkk', 'danish.png'), ('eur', 'euro.png'),
                           ('gbp', 'british.png'), ('hkd', 'hong_kong.png'), ('jpy', 'japanese.png'),
                           ('nzd', 'new_zealand.png'), ('usd', 'american.png')):
        if currency in (None, code):
            country_rows = [(label, items) for entries in rows.values() for label, items in entries
                            if label.split()[0] == code.upper()]
            preview(country_rows, HERE / filename)
    if currency is None:
        for kind, entries in rows.items():
            preview(entries, HERE / (kind + '.png'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--currency', choices=sorted(PALETTES))
    generate(parser.parse_args().currency)
