# PR #1 — integration resolution for 1.18.7 Beta

The refreshed Series revision was merged into an intermediate branch and corrected
before release. The findings below describe the incoming revision, not the final
release. Final changes reject case-insensitive full-ID/Pack-ID collisions, support
multiple same-code series in authoring and ZIP imports, generate independent
regular/collectible frame assets, and keep the Currency form usable at minimum
window size. Empty-series identities and old frame paths remain unchanged.

Generated-fixture source/UI and actual compiled EXE checks passed. The exact Lua
passed two focused private native runs with two UAH series and NewCurrencyCore
1.3.6: separate currencies/rates, 100-bill pack, four frame classes with native
insertion and cross-series rejection, objectives, generic/story coin supplies and
five-object cold reload, with clean exits. The original private save was restored.
No full game/stress suite was run. Existing conflicting plain-UAH packs are not
silently migrated. No bridge or third-party-mod dependency was introduced.

See [currency series](CURRENCY-SERIES.md) and [validation](../VALIDATION.md).

## Incoming-revision review (historical)

# PR #1 — refreshed optional currency series review

Reviewed head: `3be801f7bfa93e976a56774b21d959eba2b9b3d3`.
Trial base: Studio 1.18.6, `0805f496648236af97052ed83171b48f6b9268c8`.
Intermediate branch: `review-pr1-series`. No main/dev or published release changes.

## Scope of this revision

This is a seven-file optional-series change, not the old NewCurrencyCore bridge.
There is no CFInterop module, readiness handshake, dependency or delegation of
our machine/quest/rendering ownership. It is rebased onto 1.18.6 and retains the
coin/tag/quest/scheduler fixes already released there.

An optional Series field creates a distinct root identity such as
`Object.Property.Denomination.UAH_1992` while keeping code/symbol UAH. Banknotes,
coins and story-generation identities follow that root. Empty Series preserves
legacy tags. Imported packages keep their stored identity and the Series field
is locked when editing a base currency. This does not migrate old saved UAH
money or existing quests into a new series.

## Verdict

The intended UAH-series use case works, including alongside the installed
NewCurrencyCore 1.3.6 UAH and after a cold save reload. Request the full-tag
validation fix below before merging into main. No production code fixes were
silently added to this trial; the incoming implementation is preserved for review.

### Blocking: distinct codes can generate the same currency tag

Reproduced using real generated bill/coin artwork:

| Pack | Code | Series | Generated root |
| --- | --- | --- | --- |
| A | UAH | 1992 | Object.Property.Denomination.UAH_1992 |
| B | UAH_1992 | empty | Object.Property.Denomination.UAH_1992 |

`builder.validate_project` accepts both, and `builder.build` produces a package.
Loading that actual package with the unchanged `CFRegistry.load` fails at its
duplicate-tag assertion (`Invalid/duplicate currency tag`), disabling CF startup.
The old uniqueness check compares code/pack ID, not the final root produced by
currency_tag. Validate the final enabled currency tags case-insensitively across
new currencies and included base packs, before writing the package. Add a test
covering this collision and the imported-base variant. Keep ordinary ID and
native-currency validation intact.

### Limitation: two series of one code in one Studio package are still rejected

UAH/1992 plus UAH/2004, using distinct pack IDs and roots, is rejected by the
existing duplicate-code check. That does not block UAH/1992 from this framework
coexisting with another mod's UAH. Clarify the promised scope, or consistently
update builder, ZIP import and editor selection identity handling if supporting
multiple same-code series inside one package is intended.

### Minor UI issue

The added field/hint pushes the icon preview and footer text beyond the bottom
of Currency details at the default 1280x900 window (owned-window capture reviewed).
Add scrolling or tighten the layout; verify the supported minimum 1120x790 too.

## Checks performed

| Check | Result |
| --- | --- |
| 1.18.6 source regression: stock edits, collectibles, stories/frames | PASS in development mode |
| PR4 rare pool, PR5 currency rules, scheduler Lua contracts | PASS |
| Series format and native-currency restrictions | PASS |
| Series tags on regular/collectible notes and coins | PASS |
| UI store, portable save/reopen, imported identity locking | PASS |
| New-series ZIP import/rebuild; empty-series legacy identity | PASS |
| Actual compiled EXE: mixed, coin-only, legacy and imported package builds | PASS |
| Standalone native gameplay | PASS, clean menu/exit 0 |
| Native joint gameplay with both UAH packs enabled | PASS, clean menu/exit 0 |
| Private save and fresh-process reload of both UAH identities | PASS, clean menu/exit 0 |
| Full-tag collision accepted by Studio, rejected by runtime | FAIL, reproduced |

The native joint run retained our UAH_1992 rate 1 and foreign UAH rate 45 without
disabling either UAH pack. A generated series bill, 100-bill native pack and coin
worked. The own bill objective rejected the foreign UAH bill; the coin objective
accepted series coins. Generic coin currency selection included the series and
the native story pipeline supplied actual series coins. Cold reload preserved
the GUIDs/tags/currencies of a series bill, series coin and foreign UAH bill.

The development EXE built all four reviewed package cases with external Python
discovery blocked and exact emitted Lua hashes. No full game suite, every-machine
stress test or migration of the user's installed UAH was performed. All game work
used the retained isolated installation/profile; actual installed mods and saves
were not edited. Failed helper versions and results remain in diagnostics.

## Reuse / evidence

Maintainer Tools/test-pr1-series.py generates source/UI fixtures, tests optional
series and builds the native fixture. Tools/test-pr1-edge-cases.py builds the
ambiguous pair and runs the actual registry loader to retain the startup failure.
Tools/test-pr1-exe.py tests the actual compiled trial editor. Native adapters
currency-pr1-probe.lua / currency-pr1-check.lua reuse Test-ReserveBenchmark.ps1.
All fixtures and outputs remain outside release ZIPs under ignored Build and
CurrencyFramework/Diagnostics; no reviewer-private artwork is committed here.
