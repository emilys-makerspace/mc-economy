# Economy

![Economy — Banking. Cash. Commerce.](docs/branding/economy-banner.png)

![CircleCI](https://img.shields.io/circleci/build/github/emilys-makerspace/mc-economy?style=flat-square&logo=circleci)
[![Codecov](https://img.shields.io/codecov/c/github/emilys-makerspace/mc-economy?style=flat-square&logo=codecov)](https://codecov.io/gh/emilys-makerspace/mc-economy)
[![Codacy grade](https://img.shields.io/codacy/grade/ccf84f4c7752479aae00fa4013374edb?style=flat-square&logo=codacy)](https://app.codacy.com/gh/emilys-makerspace/mc-economy/dashboard)


Banking, physical cash and player shops for Minecraft, with credit, loans and a persistent world economy. Stage A implementation is complete and Economy is in alpha.

**Requires Minecraft 1.21.1 · NeoForge 21.1.252 · Java 21.** No additional mods are required.

## What's included

- Eleven currencies, activity-driven exchange rates and currency-specific loan prime every 20 real minutes, plus collectible notes and coins.
- Accounts at 23 fictional banks, deposit interest and issued debit cards.
- ATMs, tellers, branch kiosks, banker desks and registers with original artwork.
- Cash deposits and withdrawals, account transfers, player shops and monetary villager/wandering-trader commerce.
- Credit cards, fixed unsecured loans, credit reports and Collection Agents.
- Optional automatic payments, transaction history and recovery of interrupted payments and item deliveries.
- Reference item values derived from supported recipes, with operator-controlled activation for villager and wandering-trader pricing.

Craft an ATM or kiosk in a crafting table with seven cobblestone, any bank note in the top-middle slot, and a dispenser (ATM) or book (kiosk) in the centre. The bank note is consumed. Combine any ATM with one dye to recolour it; all 16 dye colours are supported, including recolouring an already dyed ATM. Crafted machines start unbound; choose their bank in owner/operator settings after placement.

New kiosks are two blocks wide and two blocks high. Existing narrow kiosks remain usable and offer a free **Upgrade kiosk** action in owner/operator settings when space and support are clear.

New eligible vanilla villages use the same 17×15×17 bank design across plains, desert, savanna, snowy and taiga. Each branch has its bank’s colors, two ATMs for its native currency, one branded kiosk and a desk for one banker. Right-click an active kiosk and open **Branch Services** to see that bank’s account options. Choose **Open primary account** or **Open \<native currency\> account** when offered to submit the request. You can also ask the banker questions through private dialogue.

Choose the world's currency before exploring for new banks. Operators can use `/locate structure #economy:banks` to find bank locations in unexplored areas. The coordinates lead to the source village, with its bank nearby. Existing explored villages are preserved, and difficult terrain can leave a selected branch pending. Superflat village/bank generation has an unresolved limitation tracked in [issue #3](https://github.com/emilybelnavis/economy/issues/3). See the [server guide](docs/SERVER_GUIDE.md#village-branch-diagnostics) for supported generation, status and safe terrain retry.

Active branches staff their assigned desks with persistent bankers. Operators can inspect `/economy branch status <branch-id>` and pause or resume staffing with `/economy branch staffing <branch-id> pause|resume`. A confirmed banker death starts a replacement wait of 24,000 eligible loaded ticks. Saved progress resumes after a normal restart. Accounts, balances and debts survive the loss of a branch, kiosk, desk or banker.

A player-placed banker desk is decorative and unbound. Older vanilla desk furniture remains unchanged; it is not automatically upgraded into a staffed job station.

Securities trading, variable-rate loans and collateral-backed loans are future work. The Stock Trading Computer is currently decorative.

## Get started

1. Install the Economy jar in your NeoForge instance's `mods` folder.
2. Start a world and choose its currency when prompted; `/economy choose CAD` also supports selection.
3. At a bank kiosk, open **Branch Services** and select **Open primary account**. You can also open your first account at the local bank’s active ATM without a card. Your first account uses that bank’s currency, including when it differs from the world currency. You can do this directly without speaking to a banker. Machine owners bind their own terminals to a bank through **sneak + empty-hand right-click** and enable cash services separately.
4. Use an ATM or teller to deposit, withdraw or exchange funds. An active issued card provides remote banking access.

### Run a company

1. Open `/economy corp gui` and choose **Register a corporation**. Enter a unique company name of up to 32 characters, the number of Class A shares, their price per share, and your business currency. Then choose the personal account for the registration fee (equivalent to CAD 500), review the details, and approve.
2. After approval, select **Choose a bank**. Pick a bank and open the company’s first account. The list shows banks that use its business currency. Opening the account issues a corporate debit card. Choose a personal funding account and contribute the required share capital. For example, 100 shares at CAD 2.50 require a CAD 250 deposit.
3. Select your company from the office. Use **People and permissions** for appointments and permissions, or **Company settings** to rename or wind down. The public identifier for **ABC Corporation LTD** is `abc-corporation-ltd`. Renaming releases the previous identifier. Find receipts and connected mods under **More options**.
4. Branch kiosks also offer **Branch Services → Companies**. A corporate card at a kiosk gives access according to the player’s current company permissions. Check **Last company receipt** if a banking operation was interrupted.
5. From a funded company’s account, choose **Corporate credit** to apply for a credit card, borrow into the company account, repay, or close a paid-off facility. The account must use the company’s business currency. The founder can give a manager borrowing permission for selected accounts.

Personal credit cash advances have a base fee of **3.00 CAD**. ATMs also charge a base fee of **2.50 CAD** when the card/account belongs to another bank or has no bank provider; tellers have no ATM surcharge. Both fees convert from CAD using the current published exchange rate into the card or funding-account currency, then round to the nearest **0.25** (**25 JPY** for yen); exact halfway values round up. Review shows the converted fees before confirmation. Advance fees are added to the card balance and count toward the 20% advance cap; withdrawing physical cash is a separate transaction.

FX rates display eight decimal places. New conversions use an eight-place pair rate and truncate the calculated amount to eight places before settlement: received amounts truncate to cents, while yen rounds to the nearest whole unit. A requested exact payout charges the nearest account cent or yen. Interest accruals retain eight decimal places and settle to the nearest cent or yen; exact halfway settlements round up.

Terminal Home provides **My Accounts**, **Deposit**, **Withdrawal** and **Bill Payments**. Kiosks also provide **Branch Services** for accounts, credit, loans, cards and currency exchange. Credit cards and cards from another bank restrict ATM Home to withdrawals. **My Accounts** shows accounts at that bank, with balances and paged activity. In **Account Settings**, change your primary bank by authorizing the switch at the current bank and confirming it at the new bank; your main account keeps its currency. Eligible account closures pay an exact batch of physical cash into your inventory; make room before confirming. Review current terms before confirming a payment. If the outcome needs checking, use **Check original outcome** first. A confirmed absent operation requires a fresh review and is never automatically resubmitted. Item delivery and retained claims are separate from financial completion.

Accounts are limited to four per player, with one per currency. Creative cards are collectibles and do not grant banking access. Financial time continues while the server is offline: one financial day lasts 20 real minutes, and a month lasts 28 financial days.

Covered terminal navigation, account activity, financial reviews, filtered history and banker/collection explanations support English (UK), French (Canada) and French (France), selected through Minecraft's language setting. Some asset names and operator diagnostics remain English. Displayed amounts use the selected language's number formatting and retain their currency code. Enter amounts with ASCII digits, a decimal point and no grouping separators (for example `12.50`); commas and grouped numbers are rejected. UTC date filters and command syntax keep their documented format.

Bank accounts allow a small fee-free overdraft. Apply for overdraft protection under bank services at a kiosk for a larger allowance; review the monthly fee, interest rate and recovery deadline before confirming. Unrecovered protected overdrafts close after 90 financial days and go to collections. See the [player guide](docs/PLAYER_GUIDE.md#overdrafts) for thresholds and pre-authorized debit fees.

Banking, banker, trader and collection menus support a minimum 320×240 logical GUI viewport. Use the visible arrows or Page Up/Page Down to read long terms, and Tab to reach controls. Dialogue choices have separate pages and full-label tooltips. Resizing preserves drafts; changed server terms require a fresh review.

Local multiplayer has been checked with two authenticated sessions. External-client testing remains pending. The [server guide](docs/SERVER_GUIDE.md#operational-reference-measurements) records the separate 20-synthetic-owner workload and its limits; those measurements do not establish 20 connected players or a minimum hardware specification.

## Villager trading and economic rates

Right-click a villager or wandering trader to choose an offer, quantity and payment rail. Select a specific account, or select the currency of the cash you want to present. Review the quote and confirm it; foreign trades show conversion costs and fees. Goods, secondary ingredients, stock and inventory capacity are checked again before checkout. Retained outputs appear under **Claims**. Interrupted or uncertain deliveries remain protected for reconciliation rather than being paid or delivered again.

Cash checkout requires exact representable change in the selected currency. If it is unavailable, choose another cash currency, quantity or account explicitly. Unsupported offers or missing pricing inputs remain unavailable.

Operators can opt captured traders into reference item prices after reviewing coverage with `/economy valuation review <trader UUID>`. Activated trades show unit and total prices; unsupported offers are omitted. See [activation controls and limits](docs/SERVER_GUIDE.md#opt-in-reference-price-trader-activation).

Villagers share their local market prices while keeping individual sale stock. Their stock replenishes after 10,000 eligible loaded work ticks; wandering traders do not restock. Banker guides remain separate from traders.

After currency selection and source preparation, prime and exchange rates start with a future full observation day, then update every 20 real minutes. The rolling window covers up to seven complete financial days, with no invented pre-activation history. Empty observed windows hold rates. Existing fixed-loan terms remain unchanged. Operators can inspect `/economy macro status` and schedule future pause/manual/resume policies; see the [simulation server guide](docs/SERVER_GUIDE.md#economic-simulation-and-trading).

## Creative Collection Agents

Use `/summon economy:collection_agent ~ ~ ~` to place a Collection Agent, or find the **Collection Agent Spawn Egg** in the Economy and Spawn Eggs creative tabs. Operators can also use `/give @s economy:collection_agent_spawn_egg`.

Placed agents stay where you put them and persist with the world. Right-click within six blocks to review and pay your own eligible collection cases. Each player sees only their own debts. Placing an agent creates no debt and does not change the cooldown of automatic agents.

## Guides

[Browse all documentation](docs/README.md), including market catalog procedures, card rewards and the API reference.

- [Player guide](docs/PLAYER_GUIDE.md): accounts, terminals, cash, shops, credit, loans and automatic payments.
- [Server guide](docs/SERVER_GUIDE.md): configuration, diagnostics, upgrades, backups and restore.
- [Server integration API](docs/INTEGRATION_API.md): versioned banking entry points and downstream contracts.
- [Changelog](CHANGELOG.md): completed features and notable fixes.
- [Roadmap](ROADMAP.md) covers delivered milestones and planned features.

**Upgrading an existing world?** Run `/economy upgrade review` with cheats enabled in singleplayer or as a server operator. Click **Confirm upgrade**, press Enter and wait for approval. Reopen the world or restart the server. Economy backs up the world and applies the approved upgrade before loading the levels. [Server guide](docs/SERVER_GUIDE.md#schema-upgrades)

## Build and run

With Java 21 selected:

```sh
./gradlew build -x test
./gradlew runClient
./gradlew runServer
```

The jar is written to `build/libs/` using the configured project version. Development client and server data are separate in `run/client` and `run/server`; use disposable development worlds.

## License

Economy is licensed under the [MIT License](LICENSE). Third-party assets and market data retain their respective terms. The [catalog release guide](docs/markets/publish-catalog.md) documents the private catalog’s use and redistribution restrictions.
