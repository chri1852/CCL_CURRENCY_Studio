# PR #5 compatibility trial — separate development branch

Release note: the corrected trial is included in 1.18.6 Beta. The text below is
the retained pre-release investigation record; its references to a local trial
and unchanged 1.18.5 describe that stage. See RELEASE_NOTES.md and VALIDATION.md
for the final release scope. The same-tag UAH limitation still applies.

Reviewed PR head: `267a19c66aaf0ca5b0e4763dd293aa76b05a67e5`.
Trial base: main after PR #4 (`4251282`). Branch: `dev-pr5-compat`.
Actual installed More Currencies identified itself as **NewCurrencyCore 1.3.6**.
This is a local trial, not a release or a main/dev merge. Published 1.18.5
provenance and binaries remain unchanged; use --development for this source.

## Changes

- Dedicated Config/Tags/CurrencyFramework.ini, with legacy Windows tag-file
  reading for import/rebuild. Coin tags are retained in additions, inclusion and
  removal; historical chapter tags survive.
- Current-core Lua refresh enumerates the script files rather than an old fixed
  list. Source studio_cli.py now has a working __main__ entry.
- PickMoneyCurrency and ValidationRulesToDenomination share the same currency
  pinning logic. Complete registered codes support underscores/digits and a
  denomination suffix. The live catalog is read only for explicit money rules;
  failed reads recover on the next call, without a permanent partial cache.
- A module-load driver schedules our Lua tasks. Four installers no longer add
  engine delayed actions from inside delayed callbacks. Two joint startup access
  violations occurred before this change; the checked corrected runs exited
  cleanly. The scheduler unit test covers interval, completion, nested additions
  and error isolation. This does not delegate our runtime to another mod.

## Confirmed conflict: two currencies named UAH with the same tag

The actual installed set has our UAH1992 and More Currencies' UAH, both tagged
Object.Property.Denomination.UAH. The external mod explicitly logs that it keeps
ownership of that tag and restores its rate to **45**, overwriting our **1:1**.
A full-set native check reproduced the overwrite. PR #5 does not resolve this
identity collision. Do not fight it with another periodic rate setter, or silently
rename existing tags: that would affect currency identity and existing saves.

For the checked combined configuration, **only the external UAH pack was moved
out of Currencies in a diagnostic snapshot**. Our UAH1992 stayed unchanged, as did
the other external currencies. The user's installed foreign UAH was not disabled.
With that configuration, all 9 personal currencies, 44 notes and 7 coins loaded;
our UAH artwork and rate 1 remained correct through GC and a clean exit.
To keep two distinct UAH series together would require separate stable tags and
a separately planned save migration, not this narrow compatibility correction.

## Focused checks

- PR4 rare-pool contract and PR5 rule contracts passed: foreign bills/coins/rolls,
  native requirements, underscore/digit codes, failure recovery, late registration,
  generic currency choices and precedence of our own explicit rules.
- Source builds passed stock-currency edits, independent collectible artwork,
  story/frame generation, old/new ZIP tag merging, coin selection/removal and
  historical story-tag preservation.
- The actual development EXE built mixed bills/coins, coin-only currencies and
  an old ZIP upgrade with external Python discovery blocked. All output Lua
  matched this branch, including the scheduler. Ordinary unpacked Lua resources
  were refreshed after that Lua-only change; the compiled Python EXE did not
  change. Source CLI entry was checked. This is not an immutable release ZIP.
- Native cold-start checks passed standalone, with More Currencies, and with
  More Currencies plus installed New Banknotes/NewDenoms. Own bill and coin-story
  shipments were nonempty and correctly typed; RUB/PLN/AMD/KZT/BYN/LSD choices
  stayed foreign. RUB5000 objective accepted a 5000 note and rejected a 100 note.
  Mixed incoming bonus notes are allowed, not mistaken for a denomination error.
- A fourth native pass checked the complete personal set with only external UAH
  disabled in the snapshot. All four final native runs returned to menu and
  exited with code 0. Actual CF files matched their existing installation receipt;
  the actual external mod matched its initial snapshot and kept its UAH pack.

No full game suite, new full-save cold-reload test, large-pile benchmark, or
statistical rare-drop test is claimed. All failed probes/crashes and diagnostic
corrections were retained. Real game installation and user saves were not changed.

## Reuse

Run public Lua checks in Tools: test_pr4_collectibles.lua,
test_pr5_currency_rules.lua and test_scheduler.lua against the respective runtime.
Prepare resources, run Tools/test_review_source.py --development, then compile
Tools/build.py --mode standalone --development using the README prerequisites.
Private game/package runners remain in the maintainer CurrencyFramework/Tools:
test-pr5-packages.py, test-pr5-exe.py, prepare-pr5-installed-fixture.py,
currency-pr5-{probe,check}.lua and currency-pr5-installed-{probe,check}.lua.
They reuse Test-ReserveBenchmark.ps1 and the isolated profile, never actual saves.
