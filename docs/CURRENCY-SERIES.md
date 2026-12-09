# Optional currency series

Set **Series (optional)** before releasing a new currency pack. For example,
code `UAH` with series `1992` registers `Object.Property.Denomination.UAH_1992`.
Code `UAH` with series `2004` registers another currency with its own notes,
coins, exchange rate, quests, regular frame and collectible frame. Multiple
series can be authored together or imported from separate ZIPs.

Use a distinct Pack ID for each series. The final currency IDs and Pack IDs must
be unique without regard to letter case. `UAH` + series `1992` conflicts with
code `UAH_1992` and an empty series. The editor rejects that combination before
building, including collisions with included currencies from the base package.
Currencies in external mods are not inspected during an offline build: choose a
unique series before publishing if another mod already owns the plain code.

An empty series preserves existing tags and frame class paths. Imported pack
identities are locked. This feature does not rename existing installed currencies
or migrate money and quests already saved with their old tags. In particular,
old UAH packs sharing `Object.Property.Denomination.UAH` still share one identity;
updating Studio alone cannot separate them safely.

The currency form scrolls at smaller window sizes. The sidebar, package list and
quest selection show the series; the game continues to use the authored code,
name and symbol. Use distinct names/symbols to distinguish series in game.

## Reusable checks

After `Tools/prepare_resources.py`, run `Tools/test_currency_series.py` for
case-insensitive ID rejection, two-series note/coin builds, independent frame
assets, ZIP merging/rebuilding, portable projects and the 1120x790 editor form.
Run `Tools/test_currency_series_exe.py` after compiling for the same compiled CLI
build/import/rejection checks with external Python blocked. Generated fixtures,
screenshots and results stay under ignored `Build/Tests` and `Build/ExeTests`.

Private native checks also exercised two UAH series together with a third-party
UAH, native 100-bill packs, four regular/collectible frame classes and insertions,
separate bill/coin quest acceptance, generic coin selection, story coin supplies
and five saved objects after a cold reload. These focused checks are not a full
game release or performance suite.
