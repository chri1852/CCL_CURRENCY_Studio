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
