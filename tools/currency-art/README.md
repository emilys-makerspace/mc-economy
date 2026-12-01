# Currency artwork

Cash sprites are grouped by lowercase currency code under `textures/item/cash/<currency>/`. Each item model references its corresponding sprite in that folder.

Every bill uses a 256×256 RGBA texture. Every illustrated coin uses a 128×128 texture.

Run `python3 tools/currency-art/generate.py --currency cad` to rebuild the [Canadian notes and coins](canadian.png) and their item models. The four-portrait horizontal $10 shares its registered item and face value with the Macdonald horizontal $10. Its alternate model uses the same translucent polymer rendering as the other Canadian notes.

Run `python3 tools/currency-art/generate.py --currency aud` to rebuild the [Australian notes and coins](australian.png). The notes bring both sitters together on one face where the reference series has two portraits. The $5 pairs Queen Elizabeth II with Parliament House. The six coin designs use the standard circulating reverse motifs. [Reserve Bank of Australia](https://banknotes.rba.gov.au/australias-banknotes/next-generation-banknotes-program/) · [Royal Australian Mint](https://www.ramint.gov.au/collect/national-coin-collection/circulating-coins)

Run `python3 tools/currency-art/generate.py --currency chf` to rebuild the [Swiss notes and coins](swiss.png). The vertical notes follow Series 9 colours, gestures and proportions. Coin faces use the circulating denomination designs. [SNB banknotes](https://www.snb.ch/en/the-snb/mandates-goals/cash/series-9) · [SNB coins](https://www.snb.ch/en/the-snb/mandates-goals/cash/coins)

Run `python3 tools/currency-art/generate.py --currency dkk` to rebuild the [Danish notes and coins](danish.png). The four notes pair bridges and archaeological finds from the 2009/2009A series. [Danmarks Nationalbank notes](https://www.nationalbanken.dk/en/what-we-do/notes-and-coins/danish-banknotes-today) · [Danmarks Nationalbank coins](https://www.nationalbanken.dk/en/what-we-do/notes-and-coins/danish-coins-today)

Run `python3 tools/currency-art/generate.py --currency cny` to rebuild the [Chinese notes and coins](chinese.png). All CNY notes use the same 228×112 footprint, rotated for vertical designs. The six standard notes share one Mao portrait engraving. The CNY creative tab also includes the aerospace 100 yuan and both Beijing 2022 winter sports 20-yuan designs. [People’s Bank of China](https://www.pbc.gov.cn/rmyh/2019rmb/RMB2019.pdf)

Run `python3 tools/currency-art/generate.py --currency eur` to rebuild the [euro notes and coins](euro.png). The six notes depict Europa-series architectural periods at a shared 228×112 size. The eight coins use the French national sides, including the 2024 portraits and the 2022 oak-and-olive tree. [ECB banknote designs](https://www.ecb.europa.eu/euro/banknotes/current/design/html/index.en.html) · [ECB coin designs](https://www.ecb.europa.eu/euro/coins/html/fr.en.html)

Run `python3 tools/currency-art/generate.py --currency gbp` to rebuild the [British notes and coins](british.png). The four notes pair Charles III with the reverse-side sitter on a shared 228×112 footprint. The eight coins use six sections of a shared Royal Shield, the Nations of the Crown £1 and the Britannia £2 with numeral-only denominations. [Bank of England notes](https://www.bankofengland.co.uk/banknotes/current-banknotes) · [Royal Mint designs](https://www.royalmint.com/collect/collector-resources/designs-and-specifications/)

Run `python3 tools/currency-art/generate.py --currency hkd` to rebuild the [Hong Kong cash designs](hong_kong.png). HSBC, BOCHK and SCBHK each have five 2018-series designs. The government issues the polymer $10 note. [HKMA 2018 series](https://www.hkma.gov.hk/eng/key-functions/money/hong-kong-currency/notes/design-and-security-features-of-currency-notes/) · [HKMA coins](https://www.hkma.gov.hk/eng/key-functions/money/hong-kong-currency/coins/)

Run `python3 tools/currency-art/generate.py --currency jpy` to rebuild the [Japanese notes and coins](japanese.png). The ¥1,000, ¥5,000 and ¥10,000 notes follow the 2024 series. The ¥2,000 note features Shureimon Gate. The six coins include the pierced ¥5 and ¥50 and the bicolour ¥500. [Bank of Japan notes and coins](https://www.boj.or.jp/en/note_tfjgs/note/valid/issue.htm)

Run `python3 tools/currency-art/generate.py --currency nzd` to rebuild the [New Zealand notes and coins](new_zealand.png). The five Series 7 notes pair portraits with native birds in translucent windows. The five coins feature local carvings, the Endeavour, the kiwi and the kōtuku. [Reserve Bank banknotes](https://www.rbnz.govt.nz/money-and-cash/banknotes-and-coins/banknotes-in-circulation) · [Reserve Bank coin designs](https://www.rbnz.govt.nz/money-and-cash/banknotes-and-coins/coins-in-circulation/coin-specifications-and-images-by-denomination)

Run `python3 tools/currency-art/generate.py --currency usd` to rebuild the [U.S. notes and coins](american.png). The seven USD notes use original pixel engravings on full-width 256×112 faces, with the official specimens as visual references. Five coins use familiar circulating reverse designs. The registered one-cent coin uses its separately retained penny texture for exact change. [U.S. Currency Education Program](https://www.uscurrency.gov/denominations) · [U.S. Mint coins](https://www.usmint.gov/learn/coins-and-medals/circulating-coins)

Run the generator without arguments to rebuild every currency and both collection previews. The original pixel art and generators are CC0-1.0.

## Note palette references

The pixel palettes approximate the dominant and secondary inks in issuing authorities’ specimen notes. The RGB swatches are artistic choices. The Canadian designs pair the mod’s selected portraits with the established denomination colours. [Bank of Canada Museum](https://www.bankofcanadamuseum.ca/2020/11/exploring-coins-and-bank-notes/)

| Currencies | Reference galleries |
| --- | --- |
| AUD, NZD | [Reserve Bank of Australia](https://banknotes.rba.gov.au/australias-banknotes/) · [Reserve Bank of New Zealand](https://www.rbnz.govt.nz/money-and-cash/banknotes-and-coins/banknotes-in-circulation) |
| CHF, DKK | [Swiss National Bank, ninth series](https://www.snb.ch/en/the-snb/mandates-goals/cash/series-9) · [Danmarks Nationalbank](https://www.nationalbanken.dk/en/what-we-do/notes-and-coins/danish-banknotes-today) |
| EUR, GBP | [European Central Bank](https://www.ecb.europa.eu/euro/banknotes/current/html/index.en.html) · [Bank of England](https://www.bankofengland.co.uk/banknotes/current-banknotes) |
| CNY, JPY | [People’s Bank of China](https://www.pbc.gov.cn/rmyh/2019rmb/RMB2019.pdf) · [Bank of Japan](https://www.boj.or.jp/en/note_tfjgs/note/valid/issue.htm) |
| HKD | [Hong Kong Monetary Authority, banknote colours](https://www.hkma.gov.hk/media/eng/publication-and-research/quarterly-bulletin/qb200409/fa3.pdf) · [Ten-dollar note](https://www.hkma.gov.hk/media/eng/doc/key-functions/monetary-stability/notes-and-coins/Leaflet_e_ten-dollar-paper.pdf) |
| USD | [U.S. Currency Education Program](https://www.uscurrency.gov/denominations/index.html) |
