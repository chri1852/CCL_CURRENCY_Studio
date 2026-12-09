# Currency Studio changelog

# Currency Studio 1.19.0 Beta — quest editor

Changes since **1.18.7 Beta**. Framework **0.12.0-alpha**.

- Custom Darknet client names and optional PNG portraits for each currency's story chain.
- Optionally use that client for random money jobs in the currency, even with its story chain disabled.
- Author phone conversations: client/player messages, selectable replies, nested branches and End chat. Accepting a story quest starts its conversation in the native Messenger.
- Set chapter titles, crypto/reputation rewards and multiple specific banknote amount requirements. Automatic generation and previous chapter unlocks remain available.
- Preserve custom titles and conversations for coin chapters. Keep quest/client controls accessible without duplicate overlapping switches.
- Refresh all 17 runtime Lua files together when rebuilding older packages; portable projects and imported client portraits are supported.

## Upgrade

Extract the standalone ZIP into a fresh folder, keeping all accompanying files.
Open your complete installed package/project in Studio, rebuild it and install the
complete output with the game closed. Existing saved quest IDs/progress are kept;
new requirements/rewards generally apply to newly created quests. A chat starts
when its quest is accepted. Do not rename released pack IDs/currency series.

Focused source/editor, compiled EXE and native smoke tests passed, including five
delivery variants, selected clients, phone reply branching and cold reload of
active progress, an available coin offer and a pending chat. No full game/stress
suite or complete play-through of every possible authored conversation was run.

See docs/QUEST-EDITOR.md, README.md and NEXUS_REVIEW.md for use/build/review details.


# Currency Studio 1.18.7 Beta — currency series

Changes since **1.18.6 Beta**. Framework **0.11.5-alpha**.

- Integrates the refreshed optional-Series PR #1, with composition, identity and UI fixes.
- Author/import several series of one currency code in the same package. Notes,
  coins, rates and quest requirements use each series' complete internal ID.
- Reject duplicate Pack IDs and full currency IDs case-insensitively, including
  code/series combinations that produce the same tag and clashes with base packs.
- Generate distinct regular/collectible frame assets for each series; frames reject
  bills belonging to another series. Existing non-series frame paths stay stable.
- Scroll currency details at smaller sizes. Show series in currency, package and
  quest lists; retain room for sidebar and top-bar controls at minimum window size.

## Upgrade

Extract the whole standalone ZIP into a fresh folder and run CurrencyStudio.exe.
Open the complete installed package or its project, rebuild it and install the
complete result with the game closed. Existing notes, coins, artwork and quests
remain part of that package. Rebuilding only an empty core replaces the package.

Optional Series is for new identities, set before publishing. Empty Series keeps
legacy tags. Imported identities stay locked. No saved money/quest migration or
automatic retagging is performed. Previously conflicting plain-UAH packs still
need one conflicting pack disabled, or a separately authored identity for a new set.

Focused source/UI and compiled EXE checks cover collisions, multiple series,
ZIP imports, legacy identities, coin artwork and wrappers. Private native tests
cover two series together, packs, independent frames, objectives, coin supplies
and cold reload. No full automated game release or stress suite was run.

Source/build and submitted-artifact details: README.md and NEXUS_REVIEW.md.


# Currency Studio 1.18.6 Beta — quest and tag compatibility

Changes since **1.18.5 Beta**. Framework **0.11.4-alpha**. Includes reviewed PRs
#4 and #5 with integration fixes; no external currency mod is required.

- Authored collectible banknotes join the native random quest rare-money pool.
  Existing weights and the game's rare-drop chance are preserved. Pack/stack
  property-name strings stay alive for older UE4SS binding versions.
- Startup tags now use a dedicated `Config/Tags/CurrencyFramework.ini` instead
  of sharing `Config/Windows/WindowsGameplayTags.ini` with other mods. Imports
  still read old packages. Banknote, coin and historical story tags are preserved.
- Both quest currency handlers keep explicit requirements for other registered
  currencies. Codes containing digits/underscores work; an early catalog-read
  failure does not permanently cache an incomplete list.
- Rebuilding an older package refreshes every current runtime Lua module. The
  source CLI entry point now runs directly as documented.
- One driver registered at module load schedules internal tasks. Installers do
  not add engine delayed actions from inside delayed callbacks, avoiding the
  startup hazard observed during joint-mod tests.

## Important: duplicate currency IDs

Two different packs using the same internal currency tag are still one currency
to the game. In testing, More Currencies/NewCurrencyCore **1.3.6** explicitly
restored its UAH rate to 45, overwriting our UAH1992 rate of 1. Disable one of
those conflicting UAH packs. For a new separate series, choose a unique code
such as UAH92; old saved UAH money/quests are not automatically migrated.
This release does not introduce a bridge or transfer our logic to another mod.

## Upgrade

Extract the complete new Studio folder. Open your existing currency project or
package, rebuild the complete mod, and install it with the game closed. Updating
the editor alone does not update an installed game mod. Keep the EXE, DLLs,
CashStudioData and Documents together. Existing artwork need not be recreated.

## Focused validation

Source and actual EXE checks cover mixed notes/coins, coin-only packages, legacy
upgrades, stock-currency changes, independent collectible artwork, coin templates,
relief, wrappers, the source CLI and exact emitted runtime hashes.
Four native runs passed with clean exit: standalone; More Currencies; More
Currencies plus New Banknotes/NewDenoms; and the complete personal 9-currency,
44-note, 7-coin set with only the external conflicting UAH disabled in a copy.
Native shipments retained their currency, and a RUB5000 objective accepted a
5000 note while rejecting a 100 note. User game files and saves were preserved.
No full game release suite or new full-save cold-reload test was run.

# Currency Studio 1.18.5 Beta — stock coin sorter support

Changes since **1.18.4 Beta**. Framework **0.11.3-alpha**.

- The stock **coin sorter** now supports authored coin currencies. Use its normal currency button to cycle through USD/EUR/JPY/GBP and enabled custom currencies containing coins.
- The currency button and screen show the selected currency's icon. Amounts, denomination labels and slot progress support authored coins.
- **Only empty outlets can change denomination.** An occupied outlet stays assigned until its complete **20-coin roll** is automatically wrapped and ejected. Denominations are never mixed to free an outlet, and partial rolls are not automatically ejected by this extension.
- Currencies with more than four denominations work through the four physical outlets. When all four hold partial rolls, other denominations are returned unchanged through the stock reject outlet. Collect them for another pass as outlets become available.
- Keeps native coin intake, counting, money accounting, paper consumption and roll creation. Routing checks at most four slot heads; no Lua pile-composition scans or virtual money buffers are added.
- Custom selection, contained coins and icons were checked through native object pooling and garbage collection. Existing banknote/T3, coin artwork, relief, wrapper and quest features remain available.

## Upgrade

Extract the complete new Studio folder. Open your existing project or mod package, **rebuild the complete currency mod and install it with the game closed**. Updating the editor alone does not update an already installed mod. Existing currencies and artwork do not need to be recreated. Keep the EXE, DLLs, CashStudioData and Documents together.

## Focused verification

A real stock sorter processed one random pile of **500 UAH coins across seven denominations**. It produced **12 full rolls (240 coins)**, retained **52 coins** in locked outlets and returned **208 coins**. All **500 IDs and 74.22 UAH** were accounted for, with no mixed-denomination or automatically ejected partial rolls. The native input capacity of 300 was retained; the test followed the stock pile's conversion of its last 50 coins into loose actors.

Vanilla USD control, rejection of foreign currency, four locked partial outlets, custom icons, pooling and clean exit passed. Button/screen render targets were visually reviewed. Fresh compiled-package checks are recorded in VALIDATION.md. No full automated game release suite or new full save-file cold-reload test was run.

# Currency Studio 1.18.4 Beta — custom coin roll wrappers

Changes since **1.18.3 Beta**. Framework **0.11.2-alpha**.

- Add a custom **perfect-roll wrapper for each coin denomination** and a shared **mixed-roll wrapper for the currency** under Coins → Roll wrappers (optional).
- Live previews with click-to-zoom and saving. View/save a **512 × 512 native UV drawing guide** with the paper band, seam and folded regions marked, or a clean blank canvas.
- Square images are resized automatically; transparency is placed on white paper. Coin ends keep their coin artwork. The common wrapper applies to mixed denominations of one currency.
- Empty fields or **Clear** retain the existing automatic wrapper. Existing packages continue to use automatic generation until artwork is assigned.
- Project saving, portable paths, folder/ZIP import and rebuilding preserve the original custom wrapper pictures. Clearing removes obsolete wrapper source files from the newly built package.
- Native monetary accounting, 20-coin rolls and all 15 Lua runtime files are unchanged from 1.18.3.

## Upgrade

Extract the complete new Studio folder and keep CurrencyStudio.exe, DLLs, CashStudioData and Documents together. Open your existing project or package, assign optional wrapper pictures, then rebuild and install the complete mod with the game closed. Updating Studio alone does not change installed artwork. The public distribution contains an empty core, without personal currencies or pictures.

## Focused verification

Checked per-denomination and shared wrappers, automatic fallback, native UV guide, square/alpha handling, previews, currency/coin switching, portable saving, import/rebuild and Clear cleanup. The actual compiled EXE exported guide/blank templates and built matching wrapper resources with external Python blocked. Existing 15-shape, optional-height and banknote compiled regressions passed.

A focused private-game run verified custom perfect, custom mixed and automatic rolls, their actual material textures, 20-coin contents and restoration from the native pool; screenshots were reviewed and the game exited cleanly. The unchanged runtime retains the 1.18.3 native coin/story and saved-phone evidence. A full automated game release suite was not run. See VALIDATION.md and NEXUS_REVIEW.md for scope, build steps and artifact hashes.

# Currency Studio 1.18.3 Beta

Changes since the previous public release **1.17.0 Beta**. Framework **0.11.2-alpha**.

- Added monetary **coin authoring**: choose one of15 native shapes and supply Front, Back and optional Rim pictures. Values support two decimal places. Existing native coin denominations retain their identity.
- Includes original UV drawing templates, contour masks and examples that can be viewed and saved from the editor.
- Authored pictures work on individual coins, native loose-coin piles and20-coin rolls. Pure and same-currency mixed rolls have labels and decorated ends. Coin-only currencies are supported.
- Optional grayscale **Height Front / Height Back** pictures add lighting relief; a missing side stays flat. Studio packs the native UV/normal maps automatically. **Generate heights from pictures** estimates grayscale relief from the artwork; it is an approximation, not measured geometry.
- **Package contents** now lists coins from ZIPs and installed/unpacked folders, with independent Include checkboxes and Front/Back previews. Excluded designs are removed only from the newly built package.
- **Coin collection** story quests request **200–2,000 currency units** in100-unit steps. Choose the amount and any included coin or a specific coin denomination manually, or randomize them. The game generates the shipment; genuine money covers the goal plus5–15%.
- Currencies with coins add4–16 incidental coins to banknote story shipments. Ordinary random cash jobs retain native coin-filler probability with a small authored-coin filler. Native random coin activities include authored currency and denomination routes.
- Coin goals use coin-compatible rules: native bill-only clean/dry/counterfeit rules no longer prevent their acceptance. Incoming and required return containers remain separate choices.
- Retained repair of unaccepted phone offers after saving/reloading. Focused cold-load tests accepted three saved offers and verified real monetary contents, including the first offer.
- Keeps banknote artwork/UV editing, ribbons, stock-currency additions without duplicate T3 entries, collection frames and custom shared frame layouts. Banknote/coin reserves are baked once during the build, up to64 authored identities each; no per-pile Lua composition selection is added.

## Upgrade

Extract the complete new Studio folder and keep CurrencyStudio.exe, DLLs, CashStudioData and Documents together. Open your project, installed mod or existing package; review the content checkboxes, then **rebuild and install the whole mod with the game closed**. Replacing the editor alone does not update existing game packages. Keep currency IDs and chapter numbers stable to retain progression. The public Studio release contains an empty core and no personal currency packs or images.

## Focused verification

Checked15 coin forms,450-coin native pile,20-coin pure/mixed rolls, values/materials, pool restoration and cold reload; both private game runs exited with code0. Coin story deliveries at200 and2,000, a pinned denomination, native objective validation, random cash filler, configured random coin routes and the native currency picker passed. Three saved phone offers were accepted after a full restart and contained sufficient money. A complete randomly generated coin mission was not played through to completion; no full automated release suite was run.

Source/UI checks cover checkbox filtering, folder/ZIP imports, coin-only rebuilding, manual coin goals,80 deterministic plan seeds and image previews. The actual compiled EXE built15 forms, story plans, a filtered one-coin package and banknote regression fixtures with external Python blocked/source templates hidden. See VALIDATION.md and NEXUS_REVIEW.md for scope, build instructions and hashes.

# Currency Studio 1.17.0 Beta

Changes since **1.16.2 Beta**. Includes Framework **0.10.0-alpha**.

- Added a **Collection Frame** editor: keep automatic frames or choose custom PNG artwork and banknote positions.
- Create named frame sets and share a frame between multiple enabled currencies.
- Custom regular frames display front and back and accept **two regular notes per denomination**. Custom collectible frames accept **one collectible note per denomination**. Automatic frames retain their one-note behavior.
- Set per-side vertical orientation and pixel positions, with previews and slot bounds validation.
- Generate store icons from frame artwork or supply your own icons. Frame artwork uses a 2048 x 2048 coordinate canvas; its top 98 px strip is outside the visible panel.
- Save/import/rebuild custom frame artwork, layouts and shared sets with projects and mod packages.
- Added scrolling to keep the new editor accessible at standard and minimum window sizes. Rebuilds always refresh both frame runtime modules, including automatic-only packages.
- Retains saved-story delivery fixes, Ctrl+F7/F8/F9 previews and automatic 1-64 pile reserves. No coin authoring or additional coin runtime is introduced.

Contribution: [PR #3](https://github.com/ekibanu4/CCL_CURRENCY_Studio/pull/3) by **chri1852**, plus the UI/runtime-packaging corrections above. The cached contributor icon preview is excluded from source releases; Paint.NET authoring projects remain under docs/CollectionFrameBuilders.

## Upgrade

Extract the complete new Studio folder. Open your project or existing package, select **Collection Frame** for a currency, then keep **Existing generation** or create/join a **Custom generation** set. Supply regular/collectible artwork only for the variants that are included. Build the complete mod and install it through Studio with the game closed. No hand editing of Lua is needed. Custom frames are optional.

## Verification

Focused source/package checks cover automatic/custom/shared sets, saved project paths, package reopen/rebuild and slot bounds. An isolated playable game accepted 11 notes into three native frames: one automatic, one shared regular and one shared collectible; artwork, store products, duplicate rejection and visual counts were verified. It returned to the menu and exited with code 0. UI controls were checked at 1280x900 and 1120x790. Compiled EXE/package checks are recorded in VALIDATION.md. No full game release suite or real installation is implied.

# Currency Studio 1.16.2 Beta

Changes since **1.16.1 Beta**. Includes Framework **0.9.2-alpha**.

- Added **Ctrl+F7**: spawn one genuine collectible banknote for every authored
  collectible variant across enabled currencies. Useful for checking rare artwork
  and collection-frame compatibility. Regular notes of the same value are skipped.
- Spawning is manual and requires a loaded game. Nothing is spawned at startup.
  With no collectible variants enabled, the shortcut only reports that fact.
- Existing Ctrl+F8 genuine / Ctrl+F9 counterfeit preview shortcuts are unchanged.
- Retains the 1.16.1 fix for empty saved story-quest deliveries. No changes to
  money-processing machinery, quests, pile reserves or currency-provider dependencies.
- Merged [PR #2](https://github.com/ekibanu4/CCL_CURRENCY_Studio/pull/2)
  by **chri1852**. Corrected stale release metadata from the contribution rather
  than reverting the current release/version/hash records.

## Upgrade

Extract the complete updated Studio folder. Open your existing project or installed
package, rebuild it, and install it through Studio with the game closed. Then load
your game and press Ctrl+F7 only when you want collectible preview notes. This
shortcut creates real banknotes; use a test save if you do not want preview money
in your normal game. Currencies and artwork do not need to be recreated.

## Verification

Focused Lua contracts cover empty/multiple currencies, ordinary and rare variants
sharing a value, genuine-only output, placement, manual key binding, unloaded game
and unready registry, plus unchanged F8/F9 behavior. The private native check
verifies real collectible tags, exact variant identity, genuine status and rare
texture for two same-value collectible variants from two copied currency packs.
The actual EXE and source/package checks are recorded in VALIDATION.md. The story
fix remains byte-identical to 1.16.1; no new full game suite was run.

# Currency Studio 1.16.1 Beta

Changes since **1.16.0 Beta**. Includes Framework **0.9.1-alpha**.

- Fixed empty incoming containers when accepting Studio-generated story quests
  that were already waiting on the phone before saving and restarting the game.
- Restores missing shipment generators from the saved currency, amount,
  denomination and incoming-container type before accepting the offer, including
  immediate acceptance after loading. Quest IDs, goals and progress are retained.
- Keeps the native money-generation pipeline and the 5–15% genuine-money buffer.
  A broken saved offer can receive a newly randomized bill mix when restored.
- Active/completed quests are not issued money again. An empty container already
  delivered before this update is not retroactively filled.

## Upgrade

Extract the complete updated Studio folder. Open your existing project or
installed package, rebuild it, and install the rebuilt package through Studio
with the game closed. This updates the shared runtime for your enabled currencies.
No manual Lua editing or recreating your currencies/artwork is required.

## Verification

The bug was reproduced in an isolated copy of an authorized saved game: a saved
UAH offer produced an empty container while a fresh offer produced money.
Focused checks passed after saving, closing the process, reloading and accepting
immediately via native StartQuest. A 120,000 UAH goal received 128,688 genuine UAH
after restart and 126,367 on immediate acceptance. The original save was unchanged.
No full automated game suite was run. Pile reserves, T3 controls and native assets
are unchanged; only CFStory.lua changes among the 13 runtime Lua files.

# Currency Studio 1.16.0 Beta

Changes since **1.15.0 Beta**. Includes the unchanged Framework **0.9.0-alpha** Lua runtime.

## Automatic pile reserve

- Builds now use exactly the enabled denomination count, from 1 to 64, instead
  of always reserving 64. Counts include selected base/new content and authored
  native-currency artwork; regular/collectible variants of one value share a slot.
- Imported packages can grow or shrink when rebuilt. Excluded banknotes do not
  consume slots. The maximum remains 64; no runtime pile scanning is added.
- Matching native resources for loose piles, pack piles and the dryer are
  selected once at build time. Rebuild and reinstall your complete package to
  apply the new reserve to an existing currency pack.

## Build-page performance guide

- Shows the current reserve, benchmark reference FPS and estimated difference
  from the 8-slot reference, with full conditions and a detailed table.
- Two runs per size used 16 stationary piles of 30,000 bills and eight active
  denominations, at 1280x720 DX11 on an i7-14700KF / RTX 4070 Ti.
  Measured means: 8 slots 113.1 FPS; 16 slots 95.9; 64 slots 50.3.
- Intermediate estimates interpolate frame time. Below eight slots there is no
  direct measurement. Results are a heavy-scene reference, not guaranteed FPS.

## Verification and compatibility

- Focused source/UI checks cover exact reserves, exclusions, import expansion,
  ZIP merging, ordinary/collectible sharing, native artwork and the 64-slot limit.
- The compiled standalone app is checked with external Python blocked and its
  source resource folders hidden, including builds with 8/12/native-8 slots.
- Prior focused native validation confirmed 12 slots, 36/24/12 added renderers
  for loose piles/pack piles/dryer, 96 material bindings and all 12 visual indices.
- All 13 runtime Lua files remain byte-identical to 1.15. The game's three pile
  emitters, T3 controls and collectible behavior are unchanged. No external core
  is required. No full automated game release suite was rerun for this release.
- Same portable standalone layout: one actual top-level editor EXE, adjacent DLLs,
  Documents and CashStudioData/App. No startup self-extraction or appended archive.

# 1.15.0 Beta / Framework 0.9.0-alpha

Changes since **1.13.1 Beta**, the previous public release.

## Collectible banknotes and frames

- New **Collectible** checkbox: one regular and one collectible version of the
  same denomination can coexist within a currency. Each has separate normal/UV
  artwork and ribbon settings, retained through project saves and ZIP imports.
- Uses the native collectible property with the same currency/denomination tag.
  T3 keeps one currency and denomination filter, without duplicate values.
- Collectible collection frames are separate shop products and appear only when
  at least one included banknote of that currency is collectible. Regular and
  collectible frames accept their own rarity only, one bill per included value.
- Editing only a collectible stock note preserves its ordinary stock artwork
  and ordinary pile renderer. Collectible-only notes are not ordinary quest filler.
- Native banknote, stack and pack material selection now respects rarity.

## Story chain progression

- Automatic amounts are random within ascending chapter bands of the
  5,000–350,000 pool, in steps of 5,000: smaller jobs first, larger jobs later.
- A chain containing only **one quest** uses the upper half, 180,000–350,000.
  With more than 70 chapters, neighboring bands share some available values.
- Default entry reputation is **14** for every currency chain. Later chapters
  unlock after completing the previous one, without an extra level gate.
- Per-chapter manual amount/level overrides remain available. Explicit level
  thresholds cannot decrease; randomization keeps manual level overrides.
- A rightmost **Chain #** column shows the chapter position, such as 1 / 10.
  The level column is wide enough to show After previous.

## Compatibility and verification

- Existing regular frame identities, installed currency artwork, quest IDs and
  saved quest progress are retained. Rebuild your existing package to include
  the new runtime and any authored variants; already received money is retained.
- Focused checks cover the real editor, project/import roundtrips, native bill
  materials, a 100-bill collectible pack, T3 filtering, shop/frame insertion and
  rejection, ordinary USD preservation and clean exit. The delivered EXE and a
  separate source-checkout resource/package build passed verification.
- The standalone layout is unchanged: one top-level EXE, adjacent DLLs and
  ordinary support files under CashStudioData; no startup self-extraction.
- Native Niagara pile palettes remain per denomination; this update does not
  add rarity-specific rendering inside mixed piles. No new full game suite,
  cold save/reload or 30,000-bill stress test was run for 1.15. Historical 1.13.1
  stress results remain documented at that tag. No antivirus or Nexus approval
  is claimed.

# 1.13.1 Beta / Framework 0.7.1-alpha

- Large-pile T3 feeding: let the game's native denomination-array code process
  the pile. Removed the second Lua pass over every bill after each top-up.
- Resolve custom renderer IDs from the native bill palette once at startup,
  keeping machine denomination settings separate. Remap conflicting donor IDs
  without changing the cooked renderer topology; retain the 64-slot reserve.
- Keep registered function objects, Lua wrappers and callbacks alive together.
- Focused native checks: random 30,000-bill stock and custom piles, frozen stationary
  T3, full 1,000-bill input, actual physical-overlap refilling over 600 frames per
  pile, rendered indices, forced Lua/Unreal GC, stable retained assets and clean
  exit, with and without New Banknotes. The final run added no profiling hooks.
- Custom pile refresh measured about 0–1 ms versus 71 ms in the earlier probe.
  This is a focused operation measurement, not a general FPS benchmark or proof
  that every game/hardware crash is resolved. Failed exploratory probes are retained.

# 1.13.0 Beta / Framework 0.7.0-alpha

## Changes since 1.11.7 Beta

### Story quest authoring and deliveries
- Seven task types: denomination sorting, clean/dry, bound packs, no counterfeit
  bills, no marked bills, no goo and no ink. Plastic-wrapped blocks can be an
  additional requirement.
- Edit or randomize each chapter's amount, task, minimum reputation, required
  denomination, containers and extra counterfeit/marked bills. Default amounts
  begin at 5,000 and increase; manual amounts use 5,000 steps up to 350,000.
- Independent incoming and required return containers: small/medium/large/XXL
  box, Barrel L/XXL, backpack, case, suitcase or pallet. Optional trash to remove.
- New authored story shipments call the game's GenerateStartingMoney method for
  denomination selection, packing, container capacity and contamination. These
  remain finite story quests with their own identity, progression and rewards;
  they are not converted into random jobs. Shared generator settings are restored.
- Genuine, unmarked money covers the requested amount plus a 5–15% buffer.
  Counterfeit and marked bills are added separately. Dirty, goo and ink tasks
  arrive with the corresponding contamination. A pinned denomination retains
  enough eligible bills to satisfy its objective.
- Mixed shipments favor large and medium denominations with a small randomized
  share of small notes. Explicit single-denomination objectives are retained.
- Loose bills are placed directly in containers using native spawn requests,
  alongside native packs when chosen by the game; no MoneyPile wrapper.
- Existing received money and quest progress are preserved. Newly constructed
  story quests use the new generation path; pending legacy recipes are normalized.

### Banknotes and equipment
- Optional user-supplied ribbon image per denomination, with preview, zoom and
  project/ZIP import/export. Use a grayscale or black-and-white mask, recommended
  341 x 114 px (about 3:1); the game applies the selected ribbon color.
- Shorter story titles and compact map summaries prevent the full requirements
  from crowding the requester/reward area.
- Custom-currency pack/block objectives no longer inherit the USD-only pack rule;
  saved custom quest rules are repaired without resetting their progress.
- Random coin/roll objectives exclude currencies without coins, preventing blank
  coin fillers for banknote-only currencies.
- Extended custom-banknote dryer rendering and independent stack materials for
  T3/XXL inputs address disappearing bills and stack reset/flicker reports.
- T3 currency/denomination button icons now follow the same custom currency as
  the screen. Removed permanent rooting of completed story quest objects.

### Validation and limits
- Delivered standalone EXE, source hashes, ZIP integrity, old-package upgrades,
  stock-currency editing, ribbons, frames, folder/ZIP builds and deployment checks
  passed. A separate source checkout rebuilt the core resources and test packages.
- Focused native checks covered 13 deliveries across all 10 incoming containers,
  independent return requirements, genuine buffers, contamination, trash, no
  pile/coin wrappers, preserved story identity and restored generator settings.
- Added EUR 200 was checked with native objectives/value aggregation as loose
  bills, 100-bill packs and plastic blocks, including alongside New Banknotes.
  The reported rejection could not be reproduced without the original quest.
- Dryer animation appearance and completely full mixed XXL inputs still need
  gameplay confirmation. No full automated in-game release suite was run.
