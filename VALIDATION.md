# Validation — Currency Studio 1.18.6 Beta

Fresh source build and compiled editor checks passed: mixed banknote/coin,
coin-only and old-package upgrade, 15 coin templates and optional relief modes,
stock-currency changes, independent collectible artwork, frames, story plans and
coin wrappers. External Python was blocked for compiled checks, with source coin
templates hidden. Exact output Lua hashes match this release; one main EXE,
zero appended payload, no nested ZIP, archive CRC and per-file SHA256 verified.

The exact runtime passed four retained private native runs: standalone; with
NewCurrencyCore 1.3.6; with it plus New Banknotes/NewDenoms; and the full personal
9-currency, 44-note, 7-coin set with only the conflicting external UAH disabled in
a diagnostic snapshot. Cold tags and native supplies worked; explicit foreign
currencies were retained and a RUB5000 objective accepted 5000, rejecting 100.
All four runs returned to menu and exited cleanly. User files/saves were unchanged.

Same-tag conflict is confirmed, not fixed by this release: external UAH rewrites
the common UAH conversion rate to 45. Keeping our UAH rate 1 requires disabling
that external pack or using distinct identities for newly authored series.

Native contract checks cover scheduler intervals, stop/nested-add/error behavior,
collectible pool weights/chance and both currency handlers including late catalog
registration and read failure. Older stock sorter 500-coin, saved-phone cold-load,
large-pile and material results are historical, not newly rerun here. No full game
release suite, new full-save cold reload or statistical drop-rate test was run.
Independent builds need not be byte-identical. No antivirus certification or
Nexus approval guarantee is claimed.
