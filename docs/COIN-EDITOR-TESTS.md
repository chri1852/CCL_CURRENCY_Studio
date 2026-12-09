# Focused coin editor checks

## 1.18.6 release checks

The standalone EXE checker now generates its own 15-shape coin project and
optional normal/height/scan/face-height inputs. A reviewer does not need private
native-test projects or a local game to run it. `--native-fixture <report.json>`
is optional for maintainers reusing an older native fixture. The default check
still hides source templates, blocks external Python discovery, verifies native
banknote regression and compares every emitted Lua byte with the source tree.
Runtime contract checks: `lua Tools/test_pr4_collectibles.lua Source/Scripts/CFQuests.lua`,
`lua Tools/test_pr5_currency_rules.lua Source/Scripts/CFQuests.lua` and
`lua Tools/test_scheduler.lua Source/Scripts/CFAssets.lua` (Lua 5.4).
See VALIDATION.md for the four retained native compatibility runs and limits.

## Optional roll paper — 1.18.4 Beta

`python Tools/test_coin_roll_artwork.py` retains a two-coin fixture with one
custom perfect wrapper, one automatic perfect wrapper and a common custom mixed
wrapper. It verifies512-square handling, native guide bounds, alpha-on-white,
portable source paths, package import/rebuild, Clear-to-automatic cleanup,
denomination/currency UI scope, preview/zoom and callback errors. It captures
only its own Tk window. All outputs stay in ignored Build/Tests.

`python Tools/test_coin_roll_artwork_exe.py` exports guide/blank templates through
the actual compiled EXE and compares the custom/automatic package textures with
source output. External Python discovery is blocked. CLI template export:
`CurrencyStudio.exe --roll-template guide --output Roll-guide.png --report result.json`.

The retained workspace adapter currency-coin-roll-artwork-probe/check reuses
the existing private native integration runner and verifies actual paper material
selection for custom perfect/mixed and automatic perfect rolls, including pool
restoration and captures. No actual user save or installation is used by the test.

Release metadata: `python Tools/prepare_coin_roll_release.py` verifies retained
source/EXE/native evidence and prepares README, changelog and source provenance.
After packaging, `python Tools/prepare_coin_roll_release.py --finalize` records
the final ZIP/EXE hashes in Nexus review and validation documents. Both preserve
previous documents under ignored Build/History. They do not compile or publish.

`python Tools/prepare_coin_templates.py` creates exact-size native atlas contour
guides from the retained UV masks and writes CoinTemplate/library-manifest.json.
It preserves earlier generated guides in ignored Build/History. No game needed.

`python Tools/test_coin_editor.py` checks the15-shape resource manifest, native
UV placement, front/back/hole previews, fractional values, relative image copies,
project reopening, currency switching, new-project clearing, original-byte PNG
template saves, zoom viewer and scroll reachability at1280x900/1120x790. Optional
`--capture` retains screenshots of this test's own window. It has its own workspace
and does not install a mod or read player saves.

`python Tools/test_coin_editor_exe.py` checks the actual development EXE with
external Python blocked and this checkout's CoinTemplate temporarily hidden.
It exports original contour PNGs for all15 shapes and a front/back/rim atlas,
compares them to source results, restores resources in finally and checks the
standalone EXE overlay. Do not run resource-hiding tests concurrently.

The ModdingWork retained native-mesh fixture also has
`Tools/check-coin-uv-templates.py --studio-backend`: it reuses the original
15-model/60-decoded-LOD fixture and11268 asymmetric-coordinate samples to verify
the Studio compositor instead of the standalone template helper. Results are
outside releases under Diagnostics/latest-studio-coin-uv-validation.json.

Build locally with Tools/build.py --development --mode standalone --tools-dir
<packaging-tools>, then package_auto_reserve_dev.py --output <releases>
--coin-editor-proof <latest-studio-coin-uv-validation.json>. Released1.17.0
provenance stays unchanged: this is an uncommitted development snapshot, not a
new source-reviewed public release. Runtime Lua/native inputs remain unchanged.

Coin material/registration/roll/pile integration is pending. The mod builder
rejects coin drafts explicitly instead of silently omitting their data. Older
banknote-only projects still build; the focused compiled banknote regression is
Tools/test_review_exe.py --mode standalone. No full game suite is needed for this
authoring-only change. Preserve failed scripts/logs under Build/Tests/History.


## Native coin integration (1.18 Beta)

Root ModdingWork runners: `Tools/test-coin-integration-build.py` creates/reopens/
rebuilds a coin-only15-shape package; `Tools/Run-CoinIntegration.ps1` uses the
retained private game/save harness. `-ColdReload` verifies the private Slot2
written by that check. Native checks cover fractional values,15 meshes/materials,
30 renderers,450 mixed loose coins, two20-coin perfect/mixed rolls, pool restore,
readable front/back/rim captures and clean menu/exit. No user saves are touched.
Coin and aggregate accounting are checked through native denomination data;
the actor CalculateMoneyValue callback exists on single coins, not pile actors.
Old failed callback probes are retained and are not production failures.

`Tools/test_coin_editor.py` checks current GUI/project validation.
`Tools/test_coin_editor_exe.py` checks original15 templates, exact atlas export,
the actual compiled15-coin package and banknote/native-currency regression with
external Python blocked and source coin template/reserve folders hidden.
`Tools/build.py --mode standalone --development --tools-dir PATH` builds the
single top-level EXE. The runtime/core is rebuilt from current15 Lua files.


## Optional relief — 1.18.1 Beta

`Tools/test_coin_relief.py` checks neutral/ramp normals, polarity,0 strength,
16-bit input reduction, scan estimates, map portability and GUI Apply/Cancel.
Root `Tools/test-coin-integration-build.py --relief` adds three optional modes
and twelve flat defaults to the retained15shape fixture. ZIP import/edit/rebuild
checks preserve maps/settings and exact generated HDR bytes.
`Tools/Run-CoinIntegration.ps1` and `-ColdReload` check all normal/height/scan
materials, shared pile/roll materials and native save identities. The HDR importer
leaves SRGB=true metadata by default; CFCoins makes the data flag false on its
floating-point HDR import. The earlier guard-only failed probe is retained.
Native relief proof:20261209-002303; cold proof:20261209-002503, both exit0.
Actual compiled EXE covers the three maps and flat default with hidden source
templates/blocked Python; no native compile or network is needed by the user.

UAH1992 images are separate game-test artwork, generated by built-in image_gen
from the user-provided catalogue. `Tools/package-uah1992-coins.py` packs six
denominations into native UVs and an image/project ZIP. Source/photo/AI-height
approximations and native-size limitations are documented in that ZIP. Root
`Tools/test-uah1992-coin-package.py` builds the six via the actual EXE; the
retained `currency-uah1992-coins-*` adapter reuses the native focused harness.


## Separate height images —1.18.2

test_coin_relief.py verifies separate/one-side/flat height input, no type picker,
direct Generate button, source paths, Apply/Cancel and side relief previews.
Root test-coin-integration-build.py --relief keeps legacy atlas modes and adds
one automatic face-height coin. Import/edit/rebuild preserves its source pictures
and generated normal bytes. test_coin_editor_exe.py checks this fourth optional
coin as well as previous modes, stock banknotes and hidden-source packaging.
Updated UAH1992 image/project set uses height_front/height_back, not a user atlas.
Runtime15Lua is byte-identical to1.18.1; only editor/build inputs were simplified.

## 1.18.5 release verification

The focused native stock-sorter check used one random 500-coin UAH pile across
seven denominations. It accounted for all IDs and 74.22 UAH: 12 complete rolls,
52 coins in locked outlets and 208 returned. Native USD control, foreign rejection,
four occupied partial outlets, button/screen icons, pooling, GC and clean exit
passed. Only CFMachines.lua changes among the runtime files for this release.

New compiled-editor checks run `Tools/test_coin_editor_exe.py` and
`Tools/test_coin_roll_artwork_exe.py`, without external Python and with source
templates hidden. Source build instructions are in README.md and NEXUS_REVIEW.md.
Prior material/story/cold-save checks cover unchanged code and are historical;
this is not a full game-suite or fresh full-save cold-reload result.
