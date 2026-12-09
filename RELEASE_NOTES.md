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
