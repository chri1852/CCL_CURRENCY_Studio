# Niagara mesh-array experiment

Branch: `experiment/niagara-mesh-array`, based on `106ce2d` / 1.19.0 Beta.
Maintainer experiment only; no main merge, release, or player-game installation.

The actual package has 10 currencies, 57 distinct banknote tags, 70 authored
normal/collectible variants and 7 coins. The existing ordinary-pile behavior for
collectible artwork is preserved; this experiment does not introduce a rarity
channel into Niagara.

Control uses the installed visual containers and runtime. Alternative keeps the
three native GPU emitters and native bill composition, replaces the bill renderer
lists with one mesh-array renderer per emitter, and binds MeshIndex to the native
VisibilityTag. No per-pile or per-bill Lua callback is added. Startup binds cloned
bill meshes to native/authored materials. A 128-entry lookup covers the native
palette plus authored tags; this is not 128 new-denomination slots or renderers.
The Studio authoring limit remains 64. Packs/dryer keep the checked 57-slot inputs.

A follow-up trims the mesh lookup to the **observed native palette maximum+1**,
57 for this installed package. Native replacements already occupy their existing
indices, so they must not be counted a second time. `trim-mesh-array-experiment.py
--run <case> --meshes 57` reuses the same cooked prototype/geometry and truncates
only its three mesh lists. `run-mesh-array-benchmark.py --run <case> --series exact
--variants exact exact` runs two full-size checks after A/B/B/A. The loader asserts
that every authored index fits the chosen size; no pile-dependent lookup or
rebinding is introduced. Compare it separately from the 128-position prototype.

This first prototype duplicates cooked mesh resources. It may use more memory and
still issue multiple mesh/material draws; fewer renderer objects do not guarantee
better frame time. A shared-atlas shader is a separate experiment, not implemented.

## Method

Reuse the established isolated game/profile and reserve benchmark. Never launch
another private probe concurrently. Actual player files/saves are not written.
Story generation is disabled identically for A/B to isolate rendering. All currency
art/coins remain in the copied fixture; only banknote piles are benchmarked.

- 16 native serialized piles, 30,000 bills each: 480,000 total.
- Each pile contains all 57 authored tags, with identical requested counts in A/B.
- Native generator/composition/shuffle; no Lua loop over individual bill states.
- 1280x720 DX11, VSync/frame limit off, fixed camera/lights and pile locations.
- Empty-scene baseline, spawning, 15-second visible warmup, 20-second sample,
  hidden-pile comparison, native screenshots and clean menu/exit.
- A/B/B/A ordering; report each run, mean frame time, FPS and p95, not best FPS.
- Native denomination arrays/counts and renderer topology checked; inspect actual
  screenshots as well. Invalid/disabled startup runs are retained but rejected.
- The logged 7,500 entries/pile are the native visual representation of 30,000
  bank states; both variants retain that native behavior.

## Reuse

Run `prepare-mesh-array-experiment.py --project <CurrencyFramework project>
--checkout <this checkout>` with the project's Python environment. This requires
the existing local Asset.ps1/UAssetAPI mappings and retoc maintainer tools. It
retains the installed package, extracts resources, bakes the alternative and writes
Diagnostics/latest-mesh-array.txt. Optional --mesh-source accepts an existing
legacy SM_MoneyBill.uasset with its matching .uexp/.ubulk files.

Run `stage-mesh-array-benchmark.py --project <project> --run <retained case>
--piles 1` for a short visual pilot, then `--piles 16` for the actual comparison.
The pilot is not a performance result. Stage writes a retained adapter for
Test-ReserveBenchmark.ps1, hardlinking immutable diagnostic art to conserve disk.

Run `run-mesh-array-benchmark.py --project <project> --run <retained case>` for
sequential A/B/B/A runs. Original installation hashes are checked afterward.
Retained data, containers, personal art, saves and diagnostics are never committed
or included in release ZIPs. Source scripts remain under Tools.

The optional source runtime path requires `CFMeshArrayExperiment=true` before
CFPiles.install, plus the baked alternative container and generated
mesh-array-materials.lua beside Scripts. It is off by default; ordinary Studio
builds do not silently enable it.

## Focused visual control

Test-MeshArrayVisuals.ps1 -Run <case> sequentially
uses the same private runner for baseline and exact lookups. Retained
mesh-array-visual-{probe,check}.lua create two native400-note piles, CAD5 and
VEF100000, with different native indices14/56. Verify the inputs, all three array
materials and camera pose, then capture VisualPair.png and cleanly exit.
record-mesh-array-visual.py retains image differences/metadata after visual review.
Camera setup mistakes and an out-of-space staging attempt are retained failures,
not renderer failures. All model-rendering comparisons use the corrected pose.

The result is a controlled stationary-pile improvement. It does not establish
T3 feeding, UV/rare/wet/damaged money parity or external-currency-mod compatibility.
Keep this opt-in branch separate until those focused integration checks are done.
