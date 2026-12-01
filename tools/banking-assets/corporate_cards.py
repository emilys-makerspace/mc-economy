"""Generate the corporate item variants from the same original issuer artwork."""
from art import ASSETS, BANKS, output


def generate():
    for bank in BANKS:
        products = [('debit', None)] + [('credit', n.lower()) for n in bank['networks']]
        for product, network in products:
            suffix = bank['key'] + '_' + product + ('_' + network if network else '')
            output(ASSETS / 'models/item' / ('issued_corporate_' + suffix + '.json'),
                   {'parent': 'economy:item/banking/' + suffix})


if __name__ == '__main__':
    generate()
