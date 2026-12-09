# Validation — Currency Studio 1.18.7 Beta

Focused generated-fixture source/UI checks cover full-ID and Pack-ID collisions
including letter case, two same-code series with notes/coins/collectibles, separate
regular/collectible frames, ZIP merge/rebuild, portable projects, imported identity
locking and the 1120x790 scrollable currency form. Legacy tags/frame paths remain.
Fresh compiled CLI checks cover two series, coin-only, legacy, import/rebuild and
rejected collisions with external Python blocked and exact emitted Lua hashes.
Existing source and compiled coin checks passed for 15 shapes, optional relief,
stock-banknote regressions, perfect/mixed wrappers and independent rare artwork.

The exact 15 Lua files passed two private native clean-menu/exit-0 runs with
NewCurrencyCore 1.3.6 enabled: two UAH series plus foreign plain UAH, separate
currency/rates and bill/coin objective validation, native 100-bill packs, four
frame classes with native insertion and cross-series rejection, generic coin
selection and story coin supplies. Cold reload restored five saved object GUIDs,
tags and currencies. The previous private save was restored afterward.

No full game release/stress suite or statistical rare-drop test was run. Older
sorter/large-pile/broader quest results remain historical. No automatic migration
of old plain-UAH identities is performed. Independent builds need not be byte
identical; no antivirus certification or Nexus approval guarantee is claimed.

Standalone packaging verifies one top-level application EXE, zero appended
payload, no nested ZIPs/private projects/diagnostics, archive CRC and file hashes.
