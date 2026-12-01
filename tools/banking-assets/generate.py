#!/usr/bin/env python3
"""Deterministic original A6-05 art. No financial IDs, entities or hardware are activated.
SPDX-License-Identifier: CC0-1.0
"""
import card_faces
import terminal_brand
from pathlib import Path
import json
from art import ASSETS, BANKS, NETWORKS, Canvas, PAPER, INK, color, mark, output
HERE=Path(__file__).resolve().parent

def key_path(kind,key):return ASSETS/kind/(key+'.png')
def tier_badge(tier):
    p=Canvas(16,16);p.rect(0,1,16,15,PAPER);p.rect(1,2,15,14,INK)
    if tier==2:
        p.rect(4,4,6,12,PAPER);p.rect(10,4,12,12,PAPER)
    else:p.rect(7,4,9,12,PAPER)
    return p

def write_icon_sources():
    for name in ['accounts','debit','credit','loan','replace','deposit','withdraw','fx','history','tier2','collections','branch']:
        p=Canvas(16,16);c=PAPER
        if name=='accounts':
            p.rect(2,4,14,14,c);p.rect(4,6,12,12,INK);p.rect(4,1,12,3,c)
        elif name in ('debit','credit'):
            p.rect(1,3,15,13,c);p.rect(2,4,14,12,INK)
            if name=='debit':p.rect(3,6,7,10,c);p.rect(9,8,13,10,c)
            else:p.polygon([(3,5),(8,5),(11,8),(8,11),(3,11)],c)
        elif name=='loan':
            p.polygon([(2,7),(8,1),(14,7)],c);p.rect(3,8,5,13,c);p.rect(7,8,9,13,c);p.rect(11,8,13,13,c);p.rect(2,14,14,16,c)
        elif name=='replace':
            p.line(2,4,12,4,c,2);p.line(12,4,12,8,c,2);p.polygon([(9,6),(15,6),(12,10)],c)
            p.line(13,12,3,12,c,2);p.line(3,12,3,8,c,2);p.polygon([(0,9),(6,9),(3,5)],c)
        elif name in ('deposit','withdraw'):
            p.rect(2,11,14,15,c);p.rect(4,12,12,14,INK)
            if name=='deposit':p.rect(7,1,9,8,c);p.polygon([(3,5),(13,5),(8,10)],c)
            else:p.rect(7,4,9,10,c);p.polygon([(3,5),(13,5),(8,0)],c)
        elif name=='fx':
            p.line(1,5,13,5,c,2);p.polygon([(10,1),(15,6),(10,9)],c);p.line(3,11,14,11,c,2);p.polygon([(5,7),(0,12),(5,15)],c)
        elif name=='history':
            p.rect(2,1,14,15,c);p.rect(4,3,12,13,INK)
            for y in (4,7,10):p.rect(5,y,11,y+1,c)
        elif name=='tier2':p=tier_badge(2)
        elif name=='collections':
            for x,y in [(1,10),(6,6),(11,2)]:p.rect(x,y,x+4,y+4,c)
            p.line(2,14,14,14,c)
        else:
            p.rect(4,1,12,15,c);p.rect(5,3,11,8,INK);p.rect(6,10,10,12,INK);p.rect(2,14,14,16,c)
        p.svg(HERE/'sources/icons'/f'{name}.svg')

def cards_and_marks():
    cards=[];issuers=[];lang={}
    columns = (None, 'wayline', 'orbit', 'keystone')
    column_width, row_height, header = 272, 184, 36
    width = len(columns) * column_width + 8
    overview = Canvas(width // 2, header + len(BANKS) * row_height // 2, '#192631')
    for col, network in enumerate(columns):
        overview.lettering(network or 'Debit', 6 + col * column_width // 2, 14, PAPER)
    pilot = Canvas(840, 228, '#172332')
    for idx,bank in enumerate(BANKS):
        key=bank['key'];accent=color(bank['accent'])
        logo=mark(key,accent);logo.save(key_path('textures','gui/sprites/banking/issuers/'+key));logo.svg(HERE/'sources/issuers'/f'{key}.svg')
        issuers.append({'key':key,'institution':'economy:bank/'+key,'name':bank['name'],'currency':bank['currency'],
                        'tier':bank['tier'],'networks':[n.lower() for n in bank['networks']],
                        'palette':{'primary':bank['primary'],'accent':bank['accent']},
                        'sprite':'economy:banking/issuers/'+key,'texture':'economy:gui/sprites/banking/issuers/'+key,
                        **terminal_brand.gui_asset(bank)})
        lang['bank.economy.'+key]=bank['name']
        row = idx % 8
        if row == 0:
            page_rows = min(8, len(BANKS) - idx)
            page = Canvas(width, header + page_rows * row_height, '#192631')
            for col, network in enumerate(columns):
                page.lettering(network or 'Debit', 12 + col * column_width, 12, PAPER, scale=2)
        for product,network in [('debit',None)]+[('credit',n.lower()) for n in bank['networks']]:
            item=key+'_'+product+('_'+network if network else '')
            art = card_faces.face(bank, network)
            texture = f'item/banking/{key}/{item}'
            art.save(key_path('textures', texture))
            if key == 'crownstone':
                column = columns.index(network)
                left = 18 + column * 274
                pilot.blit(art, left, -25)
                pilot.lettering(network or 'Debit', left, 196, '#DBE3EA')
            model='item/banking/'+item
            output(ASSETS/'models'/f'{model}.json',{'parent':'minecraft:item/generated','textures':{'layer0':'economy:'+texture}})
            output(ASSETS/'models/item'/f'issued_{item}.json', {'parent':'economy:'+model})
            label=bank['name']+' '+(network.title()+' Credit Card' if network else 'Debit Card')
            lang['item.economy.'+item]=label
            cards.append({'key':item,'institution':'economy:bank/'+key,'product':product,'network':network,
                          'texture':'economy:'+texture,'model':'economy:'+model,'translation':'item.economy.'+item,
                          'registered':False,'financial_authority':False})
            col = columns.index(network)
            left = 12 + col * column_width
            page.blit(art, left, header + row * row_height - 43)
            overview.blit(art, left // 2, header + idx * row_height // 2 - 21, 128, 128)
        if row + 1 == page_rows:
            page.save(HERE / 'previews' / f'cards_{idx // 8 + 1}.png')
    for network in NETWORKS:
        key=network['key'];logo=mark(key,network['accent']);logo.svg(HERE/'sources/networks'/f'{key}.svg')
        lang['network.economy.'+key]=network['name']
    pilot.save(HERE/'previews/crownstone.png')
    overview.save(HERE/'previews/cards.png')
    # Monochrome/native-scale review supplements enlarged card/brand presentations.
    marks=Canvas(560,128,'#192631')
    for i,bank in enumerate(BANKS):
        x=(i%12)*46;y=(i//12)*44
        marks.blit(mark(bank['key'],PAPER),x+4,y+2,32,32);marks.text(str(i+1),x+12,y+36,PAPER)
    for i,network in enumerate(NETWORKS):marks.blit(mark(network['key'],PAPER),10+i*66,92,32,32)
    marks.save(HERE/'previews/marks.png')
    return issuers,cards,lang

def generate():
    import hardware,agent
    issuers,cards,lang=cards_and_marks()
    write_icon_sources()
    hardware_data=hardware.generate();agent_data=agent.generate()
    for bank in BANKS:
        for kind,title in [('atm','ATM'),('teller','Teller Station'),('kiosk','Branch Kiosk')]:
            lang['block.economy.'+bank['key']+'_'+kind]=bank['name']+' '+title+' ('+bank['currency']+')'
    lang.update({'art.economy.preview_only':'Art preview only; usable cards require server issuance.',
                 'entity.economy.collection_agent':'Collection Agent','art.economy.tier1':'Tier 1','art.economy.tier2':'Tier 2'})
    manifest={'version':1,'license':'CC0-1.0','source':'tools/banking-assets/generate.py','sources':['art.py','brands.json','hardware.py','agent.py','crownstone.py','card_faces.py','card_emblems.py','west_card_art.py','east_card_art.py','terminal_brand.py','sources/wordmarks/'],
              'scope':'Artwork and model resources only. No issuer, facility, entity, hardware registration or world migration.',
              'issuers':issuers,'networks':NETWORKS,'cards':cards,'hardware':hardware_data,'agent':agent_data,
              'localization':lang}
    output(ASSETS/'banking/art_manifest.json',manifest)
    existing=json.loads((ASSETS/'lang/en_us.json').read_text())
    for key,value in lang.items():
        if key in existing and existing[key]!=value:raise ValueError('Localization collision '+key)
        existing[key]=value
        if key.startswith('item.economy.'):
            existing[key.replace('item.economy.', 'item.economy.issued_', 1)] = value
    output(ASSETS/'lang/en_us.json',existing)
    output(HERE/'resource_inventory.json',manifest)
    import corporate_cards
    corporate_cards.generate()
    print(f'{len(issuers)} issuers, {len(NETWORKS)} networks, {len(cards)} card variants')

if __name__=='__main__':generate()
