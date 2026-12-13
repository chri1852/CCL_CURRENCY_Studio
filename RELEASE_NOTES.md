# Currency Studio 2.0.2 Beta — native pile artwork and ribbons

Changes since 2.0.1 Beta. Includes CurrencyFramework Core **0.14.1 Beta**.

- Fix native banknote artwork changing to another denomination when added bills
  alter palette indices. Bill mesh arrays use the same captured startup palette;
  native pack-pile and dryer renderers are matched by their material denomination.
- Add separate ribbon **base/paper color** alongside the existing stripe color.
  An empty base-color field uses the cream default **#F6EDBB**, including older packs.
- Add **Use base-game strap texture** with the native 341 x 114 mask bundled in
  Studio. No manual extraction is needed. **Override PNG...** accepts another mask.
- Preserve ribbon options, colors and images through project saving, package
  imports, rebuilding and reopening.

## Updating

Close the game. Install the new **Core 0.14.1** to receive the pile-rendering fix
and cream ribbon default. Existing Project Packs remain installed; they do not
need rebuilding for the runtime fix. Rebuild a pack only to add/change the new
ribbon settings or artwork. Keep existing project/currency IDs.

Extract the complete Studio Standalone ZIP to a writable folder and run its one
top-level CurrencyStudio.exe. Keep Documents, CashStudioData and DLLs together.
Players need **UE4SS + Core + selected Project Packs**; Core alone adds no money.
Studio is the editor and is not required to play an already-built pack.

In Studio Settings select the inner **CashCleanerSimulator** directory containing
Binaries and Content, then use **Game installation -> Install ZIPs...** for Core
and your packs. For manual installation extract game ZIPs into the parent
**Cash Cleaner Simulator** directory. Archives already start with
CashCleanerSimulator/. Vortex users deploy Core and each pack as separate mods.

## Make and share a pack

New package -> add currencies and banknote/coin pictures -> review Package
contents -> save project -> Build (ZIP / Folder / Both). Share the generated
Project Pack ZIP with links to UE4SS and Core. Keep JSON and its .assets folder
for editing. Old combined mods can be opened/imported or migrated through Studio.

## Verification

Focused source and compiled standalone checks passed, including build/reopen,
native-currency preservation, wrapped ZIP/folder output and dummy installation.
The actual EXE builds the bundled ribbon without an external PNG; atlas pixels
match the supplied native mask. Two successful isolated game launches used the
full installed 39-mod set and a copied save: authored and vanilla USD10 alongside
USD1/USD2, UAH artwork, native pack/dryer visibility and ribbon colors. Both
exited cleanly with code 0. Existing cooked Niagara chunks are unchanged.
No full quest/performance suite or antivirus certification is claimed.
