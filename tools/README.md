# Development tools

Run commands from the repository root. Each directory groups the scripts with the inputs or previews they maintain.

| Directory | Purpose |
| --- | --- |
| [banker-desk](banker-desk/) and [banker-entity](banker-entity/) | Generate the banker desk and banker entity assets. |
| [banking-assets](banking-assets/) | Generate card and terminal artwork, including the wide kiosk. |
| [currency-art](currency-art/) and [chf-assets](chf-assets/) | Rebuild cash textures and preview sheets. |
| [market-catalog](market-catalog/) | [Prepare starting prices](../docs/markets/prepare-starting-prices.md), inspect the [source data](market-catalog/data/candidates/README.md), and [export a reviewed personal catalog](../docs/markets/publish-catalog.md). |
| [network](network/) | Run the temporary TCP delay fixture and its transport witness. |
| [trade-catalog](trade-catalog/) | Extract trade quantities from pinned Minecraft sources. |
| [village-banks](village-banks/) | Export bank templates and audit vanilla village template resources. |

The three market commands at the top of this directory link to their implementations in `market-catalog/` so existing operator instructions still work.
