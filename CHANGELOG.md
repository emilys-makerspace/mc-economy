# Changelog

Gameplay changes, operator tools and integration updates appear below, newest first.

## 2026-12-06

- Integrations can browse published stock listings and their historical revisions. Operators can inspect a listing’s source, usage terms and data availability in game.
- Operators can verify and schedule a complete local market catalog against a specific rule generation. The personal catalog includes 800 listings across 18 venues, with price-dependent ticks and dated trading units.

## 2026-12-02

- Operators can review and publish exchange calendars, listing tick and lot rules, and dated instrument relationships. Published revisions retain their effective time and receipt for historical lookup.

## 2026-12-01

### Cash and inventories

- USD cash withdrawals at tellers and kiosks, NPC cash trades, and cash payouts when closing accounts round to the nearest five cents. Existing issued pennies can still be deposited at face value. USD coin deposits credit the account down to the cent.
- Returning to a world after an interrupted deposit now frees completed inventory reservations and preserves cash still owed to the player. Traders can choose payment from inventories holding more than 24 cash stacks.
- Migrated personal accounts assigned to a bank can apply for overdraft protection. Failed pre-authorized debits on those accounts now follow the same fee rules as other accounts at the bank.

### Upgrades and recovery

- Database upgrades check for interrupted SQLite writes before reading opening balances. If an earlier release left an installation pending, the recovery message identifies the schema needed to resume it.

### Companies and payments

- Migrated personal accounts can fund companies and receive corporate payments after assignment to a bank. The economic simulation records corporate credit draws and repayments using the principal amount.
- Founders can copy a company’s integration ID from `/economy corp list`. Requests for the wrong founder leave the approval slot available, and founders can grant fresh access after revoking a mod’s permissions.
- Company receipts retain the name at the time of the transaction. A blocked dissolution tells the founder to close the company’s accounts and settle its obligations.
- Looking up offline players for corporate payments or manager appointments no longer pauses server ticks.
- Eligible secondary accounts can be closed even when they use the world currency.
- Winding-down companies can repay and close existing credit facilities. New credit applications and advances are hidden.
- Clean backups of current worlds can be restored to a separate world directory.
- Corporation payment quotes now check the issued shares and the exact initial contribution. Integrations receive the recorded payment result even if they disconnect while the result is being delivered.
- Founders can revoke a mod’s access while another request is pending and look up submitted requests for ten minutes. Incorporation reviews show the mod’s external key and the resulting company ID.
- Transaction details show recorded traders, merchants and lenders. Previously issued U.S. pennies retain their artwork.

## 2026-11-30

### Bank terminals and cards

- ATMs and kiosks now match their bank’s debit card colours, emblem and lettering across cabinet signs and banking menus.
- All 23 banks now have full-width 256×256 card textures. Debit cards carry an issuer emblem, and credit cards feature illustrated network designs. Personal and corporate cards share the artwork for each product.
- Bank kiosks now offer revised credit card networks for personal and corporate applications.

### Currency artwork

- U.S. dollars feature seven portrait notes and five redesigned coins from the nickel through the dollar. Penny artwork has been removed.
- New Zealand dollars feature five Series 7-inspired polymer notes with native bird windows and five 128×128 circulating coin designs.
- Japanese yen now features three 2024-series portrait notes, the ¥2,000 Shureimon Gate note and six 128×128 circulating coin designs.
- Hong Kong cash now features all three 2018-series banknote issuers, the government $10 note and seven bauhinia coins. Each bank design appears in the HKD creative tab and can circulate at its denomination’s face value.
- The four sterling notes pair Charles III with Churchill, Austen, Turner and Turing and feature translucent polymer windows. Eight 128×128 coins carry six Royal Shield fragments, the Nations of the Crown £1 and the Britannia £2 and numeral-only values.
- The six euro notes feature Europa-series architectural styles, with translucent portrait windows on €20 and above. Eight 128×128 coins show the French national designs, from Marianne on the copper cents to the oak-and-olive tree on €1 and €2. The copper coins carry a small cent value beneath the RF monogram.
- The six regular renminbi notes share one Mao Zedong engraving and pair it with fifth-series landscapes and Chinese lettering. The aerospace 100 yuan and Beijing 2022 skating and skiing 20 yuan are collectible designs. All nine bills have the same visible dimensions. Three new 128×128 coin designs feature denomination-specific flowers.
- The four Danish notes now pair their bridges with archaeological finds, and six Danish coins have new 128×128 artwork in their circulation metals.
- Swiss francs have six vertical Series 9-inspired note designs with globes, hand gestures and a particle-collision diagram on the 200-franc note, and seven 128×128 coin engravings in their circulation colours and relative sizes.
- Australian notes feature paired portraits on the $10 through $100 and Queen Elizabeth II with Parliament House on the $5. The notes grow longer with denomination and feature a large right-hand portrait, a curved translucent window with native birds and wattle, and smooth dark lettering. Australian coins have six new 128×128 designs with curved inscriptions, including the twelve-sided 50-cent piece.
- Canadian bills have new portrait and denomination layouts in both orientations, with a clear maple leaf under CANADA. Horizontal notes have lighter semicircles spanning the middle 60% of each short edge, with smooth half-oval edges and extra space between the large value and the portrait. Canadian note lettering uses solid dark ink and smoothly curved strokes for denominations, titles and portrait names. The two-pixel borders match each denomination’s base colour, and wider polymer strips run edge to edge in both orientations.
- Banknote values and portrait names are printed directly on the engraved paper in a darker shade of each note’s base colour. Canadian coins use smaller, smoothly curved lettering with clearance around each motif. The Toonie’s bear and ice floe fit inside the gold centre. Portrait captions are smaller, and the Toonie’s curved inscriptions have more clearance from its gold centre.

## 2026-11-24

### Cash artwork

- Every bill now uses 256×256 artwork with finer engraving, wider letter spacing and more room around names and denominations.
- Canadian cash now uses double-resolution portraits and coin engravings. Both horizontal $10 designs circulate, including the four-portrait edition. The $1 and $2 coins are named Loonie and Toonie. All six coins carry CANADA along the upper rim, and the Toonie has a wider silver ring.
- Notes and coins across all 11 currencies have new pixel artwork and clearer denomination lettering. The clear windows on Australian, Canadian and New Zealand notes now show a tint over the background.

### Bank branding

- Bank names, card labels and terminal lettering use a larger pixel alphabet with clearer letter shapes.
- Kiosks, ATMs, teller stations and banker desks have richer pixel-art finishes. Bankers and Collection Agents have subtle new clothing and accessory details.
- Debit cards carry their bank’s colours. Credit cards pair the issuer’s colours with a distinct pattern and palette for each network. Corporate cards reverse the face colours and carry a CORP badge.

### Banking and company menus

- New credit cards and loans use the kiosk bank’s currency. First-time card applicants see their starter limit before confirming. Credit and loan screens use simpler wording for interest, fees and payments.
- The corporation office opens on your companies. Send payments by choosing an account or entering a player name. Banking history, credit, loans, and trader screens use amounts, dates, and account names in place of internal references. Banking wire 18 requires matching client and server versions.
- After registration, choose a matching bank and open the company account directly. Company menus show the actions available at that stage.
- Corporation registration now asks for the company and share details before asking which personal account will pay the fee.
- Fixed the inventory key closing the corporation registration form while typing a name. The same fix applies to other banking text fields.

## 2026-11-18

- Added the corporation office at `/economy corp gui` for registration, management and banking. Corporations issue Class A shares and fund their matching-currency bank account before starting business. Renaming releases the previous company identifier. Existing worlds require a reviewed upgrade to schema 60.
- Added corporate credit applications, funded advances, interest, repayments, and closure through the office and bank kiosk. Founders can delegate borrowing by company account.
- Added 64×64 corporate card variants and simplified the cash and card tooltips. Corporate debit cards issued on account opening use the holder’s current company permissions at a kiosk. Banking wire 17 requires matching clients and servers.
- The kiosk’s Companies page explains how to register a company when the player’s list is empty. The deposit screen shows the full completion message once.
- Bank kiosks accept deposits in all supported currencies and show the exchange fee and account credit before confirmation. ATM owners and operators can change a configured ATM’s bank while keeping its deposit and withdrawal mode.
- Deposits show which currency the terminal accepts and let you correct rejected cash on the same screen. ATM and teller settings now have a **Cash services** menu for choosing deposits, withdrawals, both or neither. Bound kiosks explain that both services are automatic.
- Fixed a singleplayer crash when closing the banking screen.
- Open your first personal account in the local bank’s currency at a branch kiosk or a bank ATM. Your last open personal bank account is protected from closure. Multiplayer clients and servers need matching banking wire version 16.
- Existing worlds check journal and account history in batches when reopening. Branch kiosks display a decline explanation once.
- When a world reopens after time away, Economy can process several overdue financial updates between Minecraft ticks so banking opens sooner.
- `/economy status` now tells players when banking is open, how many financial days remain during catch-up, and the estimated wait. Operators can follow startup checks and offline transaction progress in the server log every five seconds.
- Approve a database upgrade in chat, then reopen the world or restart the server. Economy backs up the world and applies the upgrade during startup. Authorized players can use the review command immediately after joining, including in singleplayer with cheats enabled.
- Players can register companies, appoint managers, and use branch kiosks to open, fund, pay from and close company accounts. Kiosks show the account owners and fees before confirmation and can recover the original payment receipt.
- Integration mods can request founder-approved corporation creation, account access and payments. Founders can review the incorporation charge in chat and revoke a provider’s access.
- Bank kiosks now offer a company selector and scoped corporate balances. Corporate banking supports four native-currency accounts per company and atomic contributions, payments, FX and funded closure through the server service.
- Schema 57 adds server-side manager appointments, account-scoped permissions and revocation. New managers begin with view access.
- Schema 56 adds server-side corporation registration, permanent name reservations and founder-controlled wind-down. Incorporation retires CAD 500 or its equivalent from the selected personal bank account.

## 2026-11-13

- Increased initial institutional seed capital from 28 billion to 2.8 trillion server-currency major units, keeping the allocation proportions. Existing funding manifests and balances are preserved without automatic top-ups.

## 2026-11-12

### Administrator-approved database upgrades

- Added in-game upgrade review and confirmation restricted to a directly connected operator, followed by an offline upgrade tool with a verified complete-world backup.
- Added import of the recognized legacy database’s account identities, primary flags, currencies and exact balances; all original tables remain as read-only archives.
- Production startup now waits for approval and conversion of older schemas. Interrupted installations can resume without importing balances twice; unknown formats and newer schemas remain unchanged.

### ATM and kiosk crafting

- Terminal placement now explains when Economy is unavailable or busy instead of silently failing.
- ATMs now use seven cobblestone, any bank note and a dispenser; kiosks use the same layout with a book instead of the dispenser.
- Added all 16 ATM dye recipes, including recolouring an already dyed ATM.

### Overdraft protection and integration overrides

- Added bank overdraft applications, credit-based 12–18% APR, a CAD 5 equivalent monthly protection fee, and kiosk review/cancellation.
- Added the small CAD 5 equivalent fee-free overdraft allowance and a CAD 49.99 equivalent fee for larger declined pre-authorized debits.
- Protected overdrafts require a full positive financial day of recovery within 90 days; unrecovered accounts close and transfer their debt to collections, including primary accounts.
- Added trusted server integration overrides for bank overdrafts and credit card over-limit transactions, with original-operation recovery and issuer-funded credit draws.
- Bank balances, trading, deposit yield and net worth now support negative bank balances. Storage upgrades to schema 55; update banking clients and servers together for transport 13. BankingIntegration is version 3.

## 2026-11-09

### Stage A core integration

- Completed Stage A implementation across banking, village branches, economic simulation, item valuation and core integration. Local multiplayer checks covered two authenticated clients, including account isolation and recovery after reconnect. External-client verification remains pending.
- Checked the linked debt lifecycle in an accelerated scenario from borrowing through default, debt sale and partial or full repayment through a Collection Agent.
- Verified restoration of a complete schema 54 world backup to a separate destination.

### Village bank generation

- New banks and their access paths reserve deeper bounded foundations to tolerate differences between predicted and generated ground, fixing the reproduced sliced-bank failure on snowy terrain.
- Natural gravel can be replaced during initial site preparation; existing banks and saved damaged structures are preserved.

### Monetary precision

- New FX rates and conversion calculations retain eight decimal places. FX rates display exactly eight places in bank screens.
- Converted proceeds truncate to cents, or round to the nearest whole yen. Exact requested payouts charge the nearest account minor unit, with halfway values rounding up.
- Interest accruals and residuals truncate to eight decimal places before settlement to cents or whole yen, with halfway values rounding up. Existing balances and historical records are preserved.

### Terminal navigation localization

- Added English and French text for current bank-scoped account, service and activity pages, including balances, holds, primary-bank instructions and paging.
- Account activity now renders localized typed amounts and footers correctly. Available funds/credit display no longer depends on English status prefixes.
- Updated player guidance for current terminal services, captured fees, original-outcome recovery and the qualified local testing limits.

### Administration

- Terminal cash settings now show an explicit review before saving and refuse drafts based on an older revision, with a direct refresh action.
- Added English and French terminal setup and legacy FX command guidance; queued FX edits lose authority when the operator session is revoked while committed original operations remain recoverable.
- Banking clients and servers now use wire12 and must be updated together.

### Integration API

- Added authenticated simulation history pages with explicit financial-day cursors and immutable API-owned captured values.

### ATM and branch menus

- Replaced the terminal overview with direct Home services, bank-scoped account pages and bill selection, plus grouped branch services at kiosks.
- Added bank-colored headers, issuer logos, cream pages and outlined controls, a Home shortcut, compact dates and five-row account history pages. Removed the bottom status bar and duplicate status tooltips.
- Removed text shadows from banking headings, page counters, buttons and amount fields; added padding between menu and cash-selection buttons.
- Cash selection shows banknote artwork, preferring horizontal notes, and loan applications have separate Loan Amount and Term fields.
- Closing an eligible account now pays its balance in physical cash through protected inventory delivery instead of transferring it to the primary account.

### Banking fees

- Added a CAD 3.00 base fee to every credit cash advance, financed on the card and included in its advance and credit limits.
- Added a CAD 2.50 base ATM surcharge for other-bank and unassigned accounts/cards, with same-bank ATMs and tellers exempt. Both fees convert at the current CAD exchange rate and round to the nearest 0.25, or 25 JPY, before confirmation.

### Debt collection

- Fixed debt sales stopping the economy service when activity tracking encountered the collector's nonspendable allowance account.
- Collection Agent reviews now name Waystone Recovery correctly after a debt sale.

## 2026-11-08

### Village banks

- Replaced biome-specific bank buildings with the shared 17×15×17 Crownstone design, recolored and equipped for all 23 banks.
- Added a grass-block border around all four sides of the base, with a cobblestone entrance threshold.
- New branches have two native-currency ATMs, one branded kiosk and one banker. Small villages plan one branch, while medium and large villages plan two with a chance of a third.

### Banker creative items

- Centered the Banker Desk inventory icon and reduced its display scale to fit within its slot.
- Added a Banker Spawn Egg to the Economy and Spawn Eggs creative tabs.
- Added the Banker Desk to the Economy tab alongside its existing Functional Blocks entry.

### Card cleanup

- Removed tier-specific debit and credit items and artwork. Each bank now has one debit appearance and one credit appearance per supported network.
- Existing saved cards and pending deliveries resolve to the current cards without changing their tokens or account eligibility.

### Terminal model fixes

- Fixed flickering overlapping header surfaces on wide banking consoles.
- Recessed the wide console monitor, lower bezel and header behind the worktop controls to keep the PIN pad visible.
- Corrected card-reader fascia mapping and turned the raised PIN pad layout and labels toward the user across all bank appearances.

### A10-03 — Small-window and GUI-scale usability

- Added responsive banker, trader and collection folios with complete text/status scrolling, paged choices and reserved payment-input space.
- Added visible banking scroll controls, keyboard scrolling and focusable status help; credit actions stay within the terminal.
- Preserved harmless drafts and navigation across resize while refusing controls retained from an older server revision. Layouts support a minimum 320×240 logical viewport.

### A10-02-03 — Core localization and explanations

- Added UK English, Canadian French and French translations for core banking, dashboard, history, financial reviews, automatic-payment consent and optional banker/collection explanations.
- Displayed money retains exact minor units and explicit currency codes with locale number formatting. Numeric input remains ASCII with a decimal point and no grouping.
- Rendered reviews are checked against existing display budgets; incomplete reviews cannot offer financial confirmation.

### A10-02-02 — Filtered history and original transaction details

- Added newest-first owner History with account, currency, recorded UTC range and transaction-type filters, frozen pages and original details.
- Added explicit captured fee/counterparty/FX availability and separate legacy-daily/effective-time FX history.
- Added additive schema53 history indexing with bounded resumable startup validation, atomic live updates and complete-world backup/restore checks; original facts and legacy cursors remain unchanged.
- Banking protocol10 carries bounded history data. Dashboard recent activity now uses the new indexed reader.

### A10-02-01 — Banking overview and operation status

- Added a bank-aware Home overview with separate account balances, sampled upcoming payments and newest-first selected-account activity.
- Added server-offered service navigation and a Payments page that preserves terminal and card restrictions.
- Replaced text-based review/retry controls with structured server state and original operation/receipt references under banking protocol9.
- Outcome checks now look up the original operation only. Confirmed absence requires a fresh review; item delivery remains separate from financial completion.

### A9-06 — Opt-in reference-price trading

- Fixed valuation refresh failing with 18–63 activated market/item scopes.
- Added operator coverage review and explicit prospective trader activation, keeping existing market/currency assignments and original receipts.
- Added exact native item valuation linkage, published unit/total review, and rounded-gap admission without new fractional carry or an emerald-price multiplier.
- Unsupported listings are omitted in activated scopes. Native required-component buybacks remain unsupported; work limits and component rules can refuse other listings.
- Added schema52 activation history and reviewed NeoForge ingredient expression capture; retained earlier source/pricing implementations.

### A9-05 — Prospective trade-source transition foundation

- Added durable reference-source epochs and account/cash quote formats that preserve original receipts across source changes.
- Added explicit retirement records for legacy fractional carry and prospective unit-rounded pricing, with no carry payout or historical balance/price rewrite.
- Added schema51 recovery validation and atomic valuation updates for already-enabled scopes. Production reference-price activation remains pending.

### A9-04 — Public item-reference API and provider data

- Added authenticated current/retained reference reads with currency, snapshot and bounded provenance identities.
- Added explicit mod-provider bases, exact selectors and supported recipe/material data, with atomic conflict rejection and retained values after removal.
- Added bounded operator valuation diagnostics and generic integration documentation. Financial qualification and trader source activation remain separate.

### A9-03-03 — Component and container reference costs

- Added compatible enchantment premiums, curse and durability discounts, stored books and name-neutral exact identities, with configurable beneficial premiums.
- Added reviewed vanilla variants and bounded container shell/content totals, including typed bucket/bee contents and potion bottles counted once.
- Retained original snapshot prices across reloads. Unsupported component state remains unavailable; public integration and trader activation remain pending.

### A9-03-02 — Potion reference brewing costs

- Added captured vanilla brewing paths for potion effects, strength, duration and forms, with standard shared ingredient/fuel allocation and one potion bottle.
- Retained exact potion snapshots and original values across material reloads. Custom brewing requires an adapter; generic variants, public integration and trader activation remain pending.

### A9-03-01 — Ordinary reference recipe costs

- Added exact ordinary crafting, stonecutting and cooking derivation with bounded acyclic search, deterministic provenance and retained recipe snapshots across reloads.
- Added canonical oak-based sticks and the approved raw/refined-food calibration, preserving explicit overrides and historical base-only values. Brewing, component valuation and trader activation remain pending.

### A9 — Item reference base snapshots

- Added validated optional base/override configuration with exact currency arithmetic and retained immutable snapshots across reloads and restarts. Recipe/component valuation and trader price replacement remain pending.
- Storage advances to schema 50; existing worlds require the stopped complete-world upgrade backup. Invalid valuation reloads preserve the prior durable snapshot.

## 2026-11-07

### A8 — Monetary trading and economic rates

- Added explicit villager/wandering-trader checkout with cash or a selected account, quantity selection, foreign conversion confirmation, protected delivery/claims and original secondary ingredients.
- Enabled local market pricing, individual loaded-work restock and single original-receipt native trade progression while blocking native checkout bypasses. Banker guides remain separate.
- Added prospective activity-driven currency prime and coherent FX every20 real minutes after full-day warm-up, retaining old FX history and fixed-loan terms.
- Added validated initial simulation settings, authenticated future pause/manual/configuration/resume controls, cached diagnostics and bounded immutable history API. Storage advances to schema49 with the existing complete-world upgrade-backup requirement.
- Fixed generated kiosks spanning chunk boundaries being permanently disabled when their neighboring chunk was unloaded.

## 2026-11-06

### A7 — Village banking foundation

- Added `/locate poi economy:bank` and `/locate poi #economy:banks` for nearby branded kiosk anchors, with existing-kiosk indexing on chunk load.
- Added the native `economy:bank` structure and `#economy:banks` structure tag for normal `/locate structure` searches, including unexplored areas, without changing village or bank placement rules.

#### A7-06 — Integrated village banking guidance

- Clarified native bank discovery, direct kiosk account opening and optional banker questions, with operator instructions for branch status, terrain retry and staffing pause/resume.
- Documented village size and staffing limits, account survival after branch or staff loss, and the deferred superflat generation limitation tracked in [issue #3](https://github.com/emilybelnavis/economy/issues/3).

#### A7-05 — Banker desks, staffing and dialogue

- Turned generated branch consoles and banker desks around 180 degrees within their existing bays.
- Refined console and desk models with detailed wood, metal, displays and controls. Bankers now have detailed 64×64 skins, textured suit details, separate eyebrows, inward-facing pupils and a compact nose.
- Added original two-wide, two-high banker desks with local wood, monitors and ledgers. New branch templates use real job stations; older vanilla furniture remains unchanged and player-placed desks stay unbound.
- Added persistent branch bankers and private dialogue that routes available banking services through the branch’s trusted kiosks and existing player permissions.
- Confirmed deaths start a 24,000 eligible loaded-tick replacement wait. Unloading, missing observations and uncertain interrupted spawns never authorize duplicate employees. Desk removal stops staffing, and operator pause/resume retains earned replacement time.
- Added durable staffing identities, death/removal history and bounded progress checkpoints. Storage advances to schema 39 with the normal stopped-world complete-world upgrade backup.

#### A7-04 — Village bank buildings and generation

- Added 230 original GenMC mid-century modern templates: compact and larger branches for all 23 banks, with five village styles, local wood, signs, furnishings and real wide kiosks.
- New eligible vanilla villages capture bank choices and generate connected branches where terrain permits. Abandoned villages and existing explored villages are preserved; exhausted terrain searches retain explicit pending plans.
- Added loaded-only operator terrain retry, durable placement provenance and conservative interruption handling. Later construction and removed branches are never automatically rebuilt. Storage advances to schema 38 with the normal stopped-world upgrade backup.

#### A7-03 — Wider kiosks and legacy upgrades

- Added original broad-screen kiosk consoles with institution/currency headers, counters, recessed bases and side panels across all 23 bank appearances and the neutral design.
- New placements are two blocks wide and two blocks high. Existing narrow kiosks keep their footprint and can be upgraded explicitly for free in owner/operator settings, preserving identity and bank bindings.
- Added recoverable geometry upgrades, stale-session invalidation, loaded space/support checks and fail-closed interrupted placement. Storage is now schema 37 with the normal stopped-world upgrade-backup requirement.

#### A7-02 — Persistent branches and trusted activation

- Added durable village/branch plans, service-anchor identities, removal history and bounded operator inspection, pause/resume and required-provider retry controls.
- Added scoped, recoverable activation for generated kiosks without creating customer accounts or institutional capital. Village bank generation, wider kiosks and bankers are not installed yet.
- Advanced storage to schema 36; existing worlds require the normal stopped-world upgrade backup.

### A6 — Banking, credit and debt

#### Creative Collection Agents

- Added `/summon economy:collection_agent` and a Collection Agent Spawn Egg in the Economy and Spawn Eggs creative tabs.
- Placed agents persist with the world and offer each visitor their own private collection payment dialogue without changing automatic debtor encounters or cooldowns.

#### Card collectibles and debit artwork

- Removed the eight old generic bank and credit cards. The Bank & Credit Cards tab now includes every current debit and credit design, with bank, type and applicable tier tooltips.
- Removed debit-card tier names and badges; each bank now has one collectible debit design. Account tiers and existing issued cards remain compatible. Banking access still requires an active, owned issued token.

#### A6-13 — Automatic payments and integrated banking fixes

- Added default-off automatic payments with reviewed consent for each facility and a selected owned bank account in the same currency.
- Added credit-card minimum, remaining statement balance and current full-payoff targets, plus loan installment payments.
- Automatic payments are all-or-nothing, retry twice daily and recover after offline time before delinquency and reporting at the same instant.
- Fixed debit issuance, lost-card reporting and branch closure failing during owner authentication.
- Corrected finance amount labels and issued-credit-card names, and made longer terms scrollable.

#### A6-12 — Bank and credit menus

- Added issuer-kiosk credit applications, limit increases, credit-token replacement and fixed bank/subprime loan applications.
- Added remote credit, loan and collection repayment, loan payoff and schedules, credit reports and net-worth explanations.
- Added held-credit-card register purchases with atomic charging and protected goods delivery, plus reviewed advances to an account before separate cash withdrawal.
- Published the version-one server banking integration API, with recovery of original operations across finance menus.

### A5 — Cash and terminals

#### Cash selection and ATM appearance

- Added bill-count controls with exact-total validation and an option to restore the default minimum-bill mix.
- Added a 1-in-20 chance of vertical artwork for each eligible withdrawn note, fixed when the batch is reviewed.
- Recessed ATM displays and bezels to keep keypads visible across plain, coloured and bank-branded models, including inventory appearances.

## 2026-11-05

### A6 — Banking, credit and debt

#### A6-11 — Collection Agent

- Added an original nonhostile Collection Agent that spawns in loaded chunks and follows only its debtor.
- Added private case and funding selection, reviewed partial/full payments, explicit FX fees and recovery of original payment receipts.
- Added persistent encounter tracking and seven-financial-day cooldowns after an agent dies.

#### A6-10 — Debt lifecycle, reporting and diagnostics

- Added late reporting, cure revisions, default boundaries and independent collection/report expiry clocks for credit cards and loans.
- Added funded debt sales, expiry write-offs and protected collection repayments in native currency or with explicit FX.
- Activated resumable 28-day credit scoring using daily utilization and captured historical exchange rates.
- Added private collection-clock, report-revision and accounting-history commands, plus audited operator explanations.
- Added historical obligation/report reconstruction. Legacy histories that cannot be safely reconstructed require reconciliation before affected financial services become ready.

#### A6-09 — Fixed loans and diagnostics

- Added fixed unsecured bank/subprime loans with captured rates, monthly amortization schedules and finite lender funding.
- Added protected partial repayment and early payoff, explicit currency conversion and separate fees without requiring another bank account.
- Included loan debt and accrued interest in net worth and shared exposure checks.
- Added owner views for contracts, schedules, installments, application decisions and payoff previews, plus audited operator diagnostics.
- Fixed full settlement leaving inconsistent borrower or lender claims.

#### A6-08 — Credit facilities and diagnostics

- Added funded credit facilities, separate network credit tokens, once-only starter issuance, underwritten increases, closure and replacement APIs.
- Added purchase/advance interest, fixed 28-day statements and minimums, balanced draws and same-currency or explicit-FX repayments.
- Included credit liabilities in net worth. New borrowing requires the accepted default/reporting lifecycle safeguards.
- Added private facility, APR, minimum, due-date and statement views, plus audited operator servicing and payment diagnostics. Older records identify unavailable detail.
- Fixed credit API owner authentication.

#### A6-07 — Credit profiles

- Added deterministic 300–900 scores, underwriting ceilings/APRs, time-weighted utilization and correction-aware inputs.
- Added persistent score history, cross-issuer inquiry grouping, owner profile/history views and audited operator reads.
- Debit cards and failed applications do not create credit profiles.

#### A6-06 — Issued debit cards

- Added bank debit-card issuance and replacement at issuer kiosks, with server-owned tokens, expiry and lost-card reporting.
- Added free first issuance and a free renewal window, plus a reviewed 25-world-unit replacement fee and any FX cost.
- Replacement revokes the old token atomically. Copies share token status; provider changes and account closure revoke old tokens.

#### A6-05 / A6-05-01 — Banking artwork and branch hardware

- Added original marks for 23 banks and four networks, debit/credit artwork, menu icons, bank-branded ATM/teller resources, branch kiosks and Collection Agent artwork, with editable sources and CC0 provenance.
- Added bank selection across 23 ATM/teller/kiosk designs and a craftable two-cell branch kiosk. ATMs dispense bills; tellers also support coins.
- Added in-person account opening, protected closure, legacy provider assignment and provider switching through both branches.
- Preserved existing machine settings and custody during migration; existing machines require owner-confirmed bank binding. Retired ATM dye recipes while retaining existing coloured block IDs.

#### A6-04 — Wealth qualification, pricing and deposit yield

- Added net-worth qualification at 100 million world-currency units, including unpaid liabilities and earned receivables.
- Added bank-owned Tier 1 FX fees, zero Tier 2 FX fees and explicit cash-exchange previews.
- Added time-weighted deposit yield funded by bank capital, deferred payouts during distress and retained claims across provider/currency changes. Account closure settles earned amounts.
- Added future-day prime-rate configuration and integration APIs for securities and trading fees.

#### A6-03 — Institution accounts

- Added a 23-bank catalog, persistent account providers and a one-time 28-billion-world-unit capital allocation across banks and two service institutions.
- Raised the open bank-account limit to four, retaining primary-account protection, currency uniqueness, balances and history.

#### A6-03-01 — CHF currency and cash

- Added CHF accounts, FX support, thirteen original notes and coins, and a CHF creative tab.
- Existing worlds activate CHF FX prospectively at the game's initial calibration of 1 CHF = 1.60 CAD, preserving earlier rates and world currency.
- Added exact CHF-cent settlement and support for fractional balances from CHF conversion.

#### A6-02-02 — Financial calendar diagnostics

- Added operator calendar diagnostics for UTC timing, elapsed periods, upcoming boundaries and work progress, with bounded reports during catch-up or storage pressure.

## 2026-11-04

### A5 — Cash, terminals and banking menus

#### Banking interface fixes

- Replaced manual account and collection numbers with selectable accounts and item batches. My accounts opens transaction history directly.
- Added a banking home page and account-management screen with balances, available currencies and an Open a new account button; separated history headings from the scrolling list.
- Restored the compact banking frame and Deposit/Withdrawal wording, restricted player inventory display to deposits, tied withdrawal currency to its account and added From/To exchange selectors.
- Added reviewed teller account closure with balance transfer to the primary account.
- Added specific deposit rejection messages and shorter completion messages that mention returned or collectible bills only when relevant.
- Made teller cash services always available, enabled all cash services on new ATMs and added owner configuration by empty-hand right-click.

#### A5-09 — Banking menus

- Added world-currency setup, accounts/history, FX review, terminal settings, cash deposit/withdrawal, register purchase and claim screens.
- Added remote banking through bank cards. Server-validated sessions reject stale or remote cash actions.
- Protected cash and goods claims survive menu changes and interrupted delivery, with player/world save checks before delivery is considered complete.

#### A5-08 — Physical terminals

- Added 17 ATM finishes, 17 register finishes and a teller, with original art, recipes, recolouring and a creative tab.
- Wide machines occupy four cells, face the player and drop once in Survival when any cell breaks. Registers fit above stock containers.
- Bound each placed terminal to its owner's policy and preserved removal records during queue pressure.

#### A5-07 — Register sales

- Added owner-priced exact-batch checkout with stock reservations, matching primary-account currencies, atomic payment receipts and protected delivery claims.
- Added stock/capacity checks, persistent duplicate-sale protection and an owner-authorized shop price command.

## 2026-11-03

### A5 — Cash and payments

#### A5-06 — Withdrawals

- Added exact ATM bill and teller bill/coin planning, editable bill counts and account debits rounded up to the settlement unit.
- Added full-batch inventory-capacity checks before debit, with protected delivery and recovery after interruption.

#### A5-05 — Deposits

- Added 24-slot deposits with reviewed account, terminal and FX terms, source-currency rounding and authentic cash reservations.
- Added exact-original cancellation, skipped-item returns and recoverable claims when inventory space is limited.

#### A5-04 — Terminal policy

- Added owner/operator controls for deposit and withdrawal modes, accepted currencies and denominations.
- Persistent placement identities reject stale settings after a machine is replaced.

#### A5-03 — Cash and cards

- Restored 118 cash collectibles, eight banking-card collectibles, twelve creative tabs and both Canadian bill artworks.
- Added world-bound cash issuance and quantity validation for trusted integrations; copied markers share the original lot's remaining quantity.

#### A5-02 — Custody foundation

- Added trusted custody APIs, persistent owner claims, capacity checks before settlement/collection and evidence-based operator resolution.
- Restored custody cases enter review before new custody operations are admitted.

### A4 — Ledger and transactions

- Added balanced settlement, persistent holds, quoted FX, funded account closure and atomic world-currency rebasing.
- Added payment, retry, balance, history and operator reconciliation commands. History retains original amounts and links entries by transaction ID.
- Added a shared ledger API for trusted server integrations. Existing worlds require a complete-world backup before upgrading.

### A2 — World currency

#### Currency setup

- Simplified initial selection to `/economy choose CAD`, with tab completion, lowercase support and no UUID to copy.

### A1 — Foundation

#### A1-05 — Scheduling and diagnostics

- Added restart-only worker, queue and storage settings, with bounded UTC catch-up that pauses affected writes while behind.
- Added public `/economy status` and operator `/economy diagnostics` for storage health, recovery progress and sanitized failures.

#### A1-04 — Recovery, backups and financial time

- Added startup validation, resumable state rebuilds and persistent financial time independent of sleep and `/time` changes.
- Added offline complete-world backup and separate-destination restore commands with integrity and compatibility checks.

#### A1-02 / A1-03 — Persistent storage and journal

- Added world-local SQLite storage, recoverable world identities and atomic schema upgrades that require a stopped-world backup.
- Added an immutable journal and persistent operation results so authorized retries recover the original outcome without duplicating effects.
- Rejects incompatible, corrupt or wrong-world stores without replacing them.

#### A1-01 — Initial foundation

- Established the Economy mod for Minecraft 1.21.1, NeoForge 21.1.252 and Java 21, with client/server development runs and a server integration API.
- Added isolated per-server services, bounded background work, readiness checks and orderly shutdown.
