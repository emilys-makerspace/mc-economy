# Original banking art (A6-05)

Run `python3 tools/banking-assets/generate.py` from the repository root, then `python3 tools/banking-assets/verify.py`. Generation uses only Python's standard library. `brands.json` records the approved catalog, palettes and short display labels; the verifier compares these to `InstitutionCatalog` and its approved network matrix.

The project dedicates its original bank illustrations and geometry under [CC0-1.0](https://creativecommons.org/publicdomain/zero/1.0/). The banking tools use locally rendered text plates. Existing project assets and terminal geometry retain their original licenses.

## Card faces

Each of the 60 products has one PNG in `textures/item/banking/<issuer>/`. The printed face occupies 256×162 pixels in a square, transparent 256×256 texture. The debit designs pair an issuer medallion with a native-currency imprint. Each credit design has a network mark and its own illustration. Personal and corporate item models both inherit the product model. The preview sheets show the products in catalog order. [Overview](previews/cards.png) · [Sheet 1](previews/cards_1.png) · [Sheet 2](previews/cards_2.png) · [Sheet 3](previews/cards_3.png)

`card_faces.py` lays out the printed inks, chip and lettering. `card_emblems.py` contains the miniature issuer and network marks. `west_card_art.py` and `east_card_art.py` contain the product palettes and scene illustrations. The original Crownstone pilot has its own renderer and [preview](previews/crownstone.png).

Issuer names use fixed grayscale plates of Georgia capitals with 0.065 em tracking. Normal texture generation reads the plates directly. To change the typesetting for the expanded collection, edit `sources/wordmarks/plates.tsv` and run this command from `tools/banking-assets` with a local copy of the typeface.

```sh
java -Djava.awt.headless=true sources/wordmarks/Typeset.java /path/to/Georgia.ttf sources/wordmarks/plates.tsv sources/wordmarks
java -Djava.awt.headless=true sources/wordmarks/Typeset.java /path/to/Georgia.ttf sources/wordmarks/plates.tsv sources/wordmarks/terminal-plates.zip
```

The illustrations are original. Palette and finish references include orange stock for Orchard Direct, yellow and charcoal for Southern Arc, red and silver for Lantern Union, and dark platinum and champagne for Kintsugi Trust. [Tangerine card photograph, p. 64](https://www.scotiabank.com/ca/en/files/17/02/ScotiabankDigitalBankingUpdatePresentation.pdf#page=64) · [CommBank cards, p. 26](https://www.commbank.com.au/content/dam/commbank-assets/about-us/docs/Accessibility-and-Inclusion-Strategy-2024-2026.pdf#page=26) · [Bank of America card finishes](https://newsroom.bankofamerica.com/content/newsroom/press-releases/2025/12/bofa-offers-exclusive-fifa-world-cup-2026--custom-card-design-an.html) · [Sumitomo Mitsui Trust Club card redesign](https://www.sumitclub.jp/corporate/news/pdf/release_board_20220401.pdf)

Other references include Barclays’ turquoise and silver, ING’s orange card edge, Kiwibank’s local nature illustrations, and Crownstone’s Canadian client and travel card references. [Barclays card illustration, p. 31](https://home.barclays/content/dam/home-barclays/documents/investor-relations/ResultAnnouncements/2016FYResults/20170223_Barclays_Bank_PLC_Annual_Report_2016.pdf#page=31) · [ING debit card](https://nieuws.ing.nl/nl-NL/188877-ing-betaalpas-krijgt-oranje-hart/) · [Kiwibank card designs](https://www.kiwibank.co.nz/about-us/who-we-are/our-brand/card-designs/) · [RBC client card](https://www.rbcroyalbank.com/banking-services/debit-card.html) · [RBC card gallery](https://www.rbcroyalbank.com/credit-cards/cardholders.html)

`resource_inventory.json` mirrors the shipped manifest at `assets/economy/banking/art_manifest.json`. It lists issuers, networks, card art, hardware models and Collection Agent resources. Editable menu icons, network marks and geometry snapshots live under `sources/`. Teller fixtures use the original seven-pixel-high alphabet from `art.py`.

## ATM and kiosk branding

All 23 issuers use their debit card colours, emblem and full bank name on the ATM, narrow kiosk and wide kiosk. Each 256×256 block texture is drawn for the proportions of its physical sign. The ATM uses a 14×7.5 display, the narrow kiosk a 10×11 panel and the wide kiosk a 26×4 fascia. Each sign identifies the terminal and the bank’s native currency. [Sign artwork at display proportions](previews/terminal-signs.png) · [Fixture previews](previews/hardware-contact.png) · [Wide kiosks](previews/wide-kiosk-fronts.png)

`terminal_brand.py` shares the card artwork between the physical signs and the 256×32 menu headers. The signage uses four-times-scale coverage plates from the same typeface. The manifest maps each issuer to its terminal palette and GUI sprite under `textures/gui/sprites/banking/terminals/`. Edit the signs in `hardware.signature_plate`, then regenerate the base banking assets and wide kiosk assets in that order.

## Physical binding handoff

Each bank’s `networks` list in `brands.json` supplies the credit designs shown in the preview. The generator writes personal and corporate item models for those designs. Card textures live in `textures/item/banking/<issuer>/`.

These are resource-only models, loaded through `BankingArtModels` for model baking. No new items, blocks, recipes, loot, entity registrations or world migrations are introduced. A6-05-01 owns physical registration, bank binding, orientation, safe migration and support/drop semantics. Generic legacy machines retain their current presentation until then. Card art grants no authority: A6-06 must validate server-issued credentials independently of appearance. The eight generic legacy collectible cards have been retired. The Bank & Credit Cards creative tab contains the current issuer designs.

For each bank, `<key>_atm` and `<key>_teller` item models preserve existing inventory geometry. Four block cells are ordered **right, base, upper_right, upper** (0–3), using the shared detailed elements/UVs; rotate all cells together from north-front. ATM screens, bezels and attached controls are recessed four model pixels behind their original position to expose the keypad; plain, dyed, branded and inventory appearances share that recess. Original kiosk geometry has two vertically stacked cells, a slender pedestal, header and distinct base; see manifest placement notes. Every front labels the bank and its native currency, independent of the world's cash currency. Hardware sources include model snapshots and textures.

## Collection Agent handoff

`CollectionAgentGeometry.create()` supplies a 64×64 humanoid layer with nine parts (standard humanoid bones plus body-attached folio and satchel). `sources/agent/collection_agent_model.json` records cube positions and UVs; `sources/agent/collection_agent_uv.svg` is the editable skin. The original Waystone civilian wears a teal coat, brass ledger badge and carries paperwork; no weapons or hostile imagery. A6-11 owns model-layer registration, renderer, entity, animation and all behavior. No agent is spawned by this package.

No persisted entities, schema migrations, journal decoders, money effects, service packets or authorization changes occur. Resource loading is client-only. Resource existence is never evidence of an account, facility or permission.


## A7-03 wide kiosk console

Run `python3 tools/banking-assets/generate_wide_kiosk_assets.py` **after** the base banking-art generator. It writes the wide console models, issuer headers and explicit `wide=false` and `wide=true` kiosk blockstate variants. Item appearances use the wide console and the 23 custom-model-data brand mappings.

The construction source is `generate_wide_kiosk_assets.py`. The file `sources/hardware/wide-kiosk/geometry.json` records the assembled cuboids and cell origins. The [wide kiosk preview](previews/wide-kiosk-fronts.png) shows flat front elevations.

The console spans two blocks wide and two high, facing north before the normal horizontal rotation. Cell0 is the bottom anchor/right-hand world-model half; cell1 is the bottom left-hand half; cells2/3 are their upper partners. Its recessed foot, side cheeks, solid rear assembly, waist-height projecting counter, broad recessed screen and horizontal header remain within each cell's0..16 model bounds and overall north-facing Z1..15. Inventory geometry is uniformly half-sized to fit the standard0..16 item model envelope. Legacy narrow cells0/1 keep their exact old models; invalid narrow cells2/3 use a safe narrow appearance while Java integrity rejects them. Rendering never grants a bank binding or physical upgrade authority.


### Detailed mid-century console surfaces

`python3 tools/banking-assets/generate_wide_kiosk_assets.py` also authors the console-specific
textures in `assets/economy/textures/block/banking/console/`. The shared surfaces
include walnut grain, brushed metal, speckled ivory laminate, an inset green
monitor, separate numbered keycaps, card-reader and cash-throat details, louvers,
a screw-fastened rear service door and its lock. Each of the 23 banks and the
generic console receives its own enamel cabinet and accent-strip textures.
These are original CC0-1.0 pixel drawings made with the project's `Canvas`
primitives and seven-pixel-high lettering in `art.py`.

The assembled 57 cuboids include raised keys and reader controls, a recessed
screen with independent bezel rails, a cash tray, walnut side cheeks, metal
edges and rear door hardware. The version 2 geometry source in
`sources/hardware/wide-kiosk/geometry.json` records their positions and materials.
The original north-facing front, four cell origins and Z1..15 envelope are
preserved. Cell models are clipped to X/Y0..16 and the inventory version is
half scale. The generator validates those bounds, all required material names,
texture files, model parents and explicit blockstate references.
