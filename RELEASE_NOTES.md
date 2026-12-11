# Currency Studio 1.20.1 Beta — Scanner icon colors

Changes since 1.20.0 Beta. Includes the existing Framework 0.13 native pile library.

- Configure scanner background and border colors for individual banknote
  denominations and coins. Blank fields keep the game's default appearance.
- Regular and collectible versions of one denomination share scanner colors,
  matching the game's combined denomination count. Editing either version updates
  both. Existing conflicting settings are normalized deterministically.
- Keep bill and coin rows separate when their denomination tags coincide; scanner
  rows are ordered by currency, money type and descending denomination.
- Reject invalid banknote scanner colors during validation, before output staging.
- Preserve scanner settings when saving, importing and rebuilding packages.

## Upgrade

Extract the complete standalone folder and run its top-level CurrencyStudio.exe.
Open your complete existing project/package, keep the currencies and artwork you
want, then rebuild and install with the game closed. Rebuilding is required to add
the scanner runtime/settings to previously exported mods. Back up your saves.

One actual main EXE, DLLs beside it, resources under CashStudioData/App and guides
under Documents. No startup self-extraction or nested core ZIP. Source-only ZIP
and build instructions are supplied separately for Nexus review.
