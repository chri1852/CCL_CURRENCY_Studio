# Currency Studio 2.0.3 Beta — pack-pile contamination fix

Changes since 2.0.2 Beta. Includes Currency Framework Core **0.14.2 Beta**.

- Restore dirt, goo and ink on consolidated piles of custom banknote packs.
- Restore complete native Niagara material bindings for added denominations.
- Keep contamination material state separate for each pile, preventing one pile
  from changing another pile's dirt/goo/ink appearance.
- Configure authored textures and ribbon colors at startup through Niagara
  renderer parameters, without additional per-pile Lua scans.
- Update Studio's bundled Core so newly built/exported packages include the fix.

## Updating Studio and the game

1. Extract the complete **CurrencyStudio-2.0.3-beta-Standalone.zip** into a new
   writable folder. Run its one top-level **CurrencyStudio.exe** and retain all
   DLLs, Documents and CashStudioData/App files. Keep your projects and .assets
   folders; do not replace them with empty folders from another installation.
2. Close the game. In Studio Settings select the inner **CashCleanerSimulator**
   folder containing Binaries and Content. Use **Game installation -> Install
   ZIPs...** to install **CurrencyFramework-Core-0.14.2-beta.zip**.
3. Keep your existing Project Packs installed. They do **not** need rebuilding
   for this runtime fix. Updating Studio alone does not update the game's Core.

Manual installation: extract the Core ZIP into the parent **Cash Cleaner
Simulator** folder. It already contains the CashCleanerSimulator/ root.
Vortex users update the Core as a separate mod and retain their Project Packs.
Do not clean/remove your packs or saves to install this update.

Players need **UE4SS + Core + selected Project Packs**. Core alone adds no money;
Studio is the editor and is not needed to play existing packs. For old 1.x
combined installations, use Studio's **Migrate combined...** workflow first.

## Make a new pack

New package -> add currencies, banknotes/coins and images -> configure quests,
frames and ribbons -> review Package contents -> save project -> Build
(ZIP / Folder / Both). Install Core plus the Project Pack, or share the Project
Pack with links to UE4SS and Core. Keep the project JSON and .assets for editing.

## Verification

Focused Lua, source/package and compiled standalone checks passed. The compiled
editor builds, reopens and installs packages into a dummy game; its exported
Core contains the corrected runtime. Native checks used all 39 installed mods
and copied saves, including restored piles of perfect 100-bill UAH packs.
Dirt, goo and ink produced distinct material states and rendered captures; the
game exited cleanly. The user also confirmed dirt and ink during normal play.
Goo was verified by the isolated probe, not by that user check.

The clean control actor was active with zero contamination, but its first
render-target capture was blank, so that visual control remains inconclusive.
No full gameplay/performance suite or antivirus certification is claimed.
Native cooked Niagara chunks are unchanged. The local Core update preserved
all installed Project Packs, artwork, quests, other mods and save-file hashes.
