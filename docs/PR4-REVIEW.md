# PR #4 — collectible banknotes in native random deliveries

Reviewed head: `2250d7f635750456d212edd8a97f6d91b5cd3945`.
Base used for integration: 1.18.5 Beta, including its coin-sorter adapter.

The change adds authored collectible denominations to the native quest generator's
RareMoneyWeights on the class defaults and live world subsystem. Existing entries
and RareMoneyChance stay unchanged; new entries use the median positive native
weight, with fallback 1. The native InjectRareMoney path retains its own chance,
collection priorities and collectible marking. Registration is idempotent and
repeats for a new map/world. No replacement quest generator or dependency is added.

CFVisuals also retains property-name strings instead of building temporary keys
when reading top/bottom pack and stack materials, addressing older UE4SS binding
lifetimes. Normal, fake and collectible variant selection is preserved.

## Integration correction

The proposed Python RuntimeScripts lookup was omitted. It referred to a directory
not emitted by Tools/build.py, so the compiled editor would fail to find frame,
quest and visual scripts. The existing current-core refresh already distributes
the runtime; frame scripts continue to use the existing FrameRuntime directory.
The failure and corrected lookup check are retained in the maintainer workspace.
Released 1.18.5 provenance and published binaries are not relabelled or overwritten.

## Focused validation

- `lua Tools/test_pr4_collectibles.lua Source/Scripts/CFQuests.lua`: median/fallback
  weights, existing authored/native values, unchanged chance, repeated calls,
  map transition, empty pool and absent world.
- `python Tools/prepare_resources.py --tools-dir ThirdParty/bin`, then
  `python Tools/test_review_source.py --development`: current runtime bytes,
  generated currency, stock-currency changes, story/frame builds and independent
  ordinary/collectible variants. Development mode explicitly records differences
  from released provenance; default mode still requires exact release hashes.
- Private native gameplay: the generated RRT fixture entered both class/live
  rare pools. Collectible bill artwork and a native 100-bill collectible pack
  passed. Weights/chance survived repeated timers and GC. Menu return and process
  exit were clean (code 0). Existing private harness/profile was reused; the
  user's installation and saves were not modified.

The native check verifies registration and material/accounting integration; it
does not statistically measure rare-drop frequency. No new compiled EXE or full
game release suite is claimed for this source merge.
