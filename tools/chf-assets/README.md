# Original CHF cash artwork

Run `python3 tools/chf-assets/generate.py` to regenerate the six Swiss notes, seven coins and their item models. The editable [cash artwork generators](../currency-art/) use original seven-pixel lettering and the project's CC0-1.0 pixel primitives. Notes use 256×256 RGBA textures and coins use 64×64. The CHF command writes only the Swiss items.

Run `python3 tools/currency-art/generate.py` to rebuild the full collection, including the [note sheet](../currency-art/notes.png) and [coin sheet](../currency-art/coins.png). The chequered backgrounds in the previews show the difference between the tinted note windows and the empty space around each item.
