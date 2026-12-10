# Local exact57 experimental installation

Installed at the user's explicit request after the stationary-pile experiment.
This is a local mod package, not a new Studio EXE or public release/main merge.

- Preserved 10 currencies, 57 distinct tags/70 banknote variants, 7 coins,
  248 images/maps and original quest definitions. No quest reauthoring.
- Original visual, pack, dryer, coin, quest and frame containers stay unchanged.
- Separate `CurrencyFrameworkVisuals_MeshArray_1005_P` contains only the bill
  Niagara system and 57 model copies (58 packages). Unused prototype imports/FX
  are excluded. The _1000 container remains alongside it.
- The packaged CFPiles explicitly enables the experimental startup path.
  CFMeshArrayConfig is generated inside Scripts, with the original diagnostic
  metadata location retained as a fallback in the module.
- A focused private run verified the actual 19 Lua files, three bill renderers,
  original Pack114/Dryer57, two denomination/material/image controls and exit0.
  The earlier full-size FPS comparison applies to this rendering strategy;
  the minimal deployment container was not separately rebenchmarked at 480k.
- Installed files/receipt and the complete rollback payload were verified.
  Saves and unrelated mods were not written; the actual player game was not run.

Use the full experimental ZIP for this existing 57-tag package only. Restore the
sibling Rollback ZIP before changing currencies or rebuilding through normal Studio.
The normal editor/core is intentionally not patched to produce arbitrary packages
with this experimental renderer. T3 feeding, UV/rare/damage variants and the two
previous crashes are not certified/fixed by this limited rendering check.

Reusable maintainer commands are recorded in the native project's Tools/TESTING.md:
Package.py --manual --mesh-array-experiment --source-repo <this checkout>,
Test-MeshArrayRelease.ps1, install-native-release.py --manual --mesh-array-experiment,
record-mesh-array-installed.py. Retained diagnostics are not distributed.
