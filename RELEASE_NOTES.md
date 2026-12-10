# Currency Studio1.20.0 Beta — adaptive pile rendering

Changes since1.19.0 Beta. Includes Framework0.13.0-alpha.

- Loose banknote piles now use two MeshIndex renderers, Shape and Noise; the
  interior drawing pass is removed. Native pile composition/simulation remains.
- A shared prebuilt library provides4,8,12...128 positions. Bills and coins
  independently select a complete template once at startup from the registered
  game/mod denomination palette. No per-pile Lua scanning or template switching.
- Packages include the universal library instead of baking a reserve from only
  the selected project. The Build page explains startup selection. Authoring
  limits remain64 banknote identities and64 coin designs per package.
- Corrected authored pile materials: reskinned stock notes no longer supply a
  dynamic material as another material's parent, preventing checkerboard piles.
- Existing currencies, artwork, coins, quests, frames and equipment features
  remain available. Coin, pack and dryer rendering keep their existing layouts.

## Validation

The installed build averaged93.0FPS with16 piles of30000 bills,57 authored tags
per pile, all39 enabled mods,1280x720 DX11,15s warmup and20s uncapped sampling.
Frame limit/VSync were verified disabled. This is one stationary-pile test,
not a promised FPS for other hardware/settings or a precise2vs3 comparison.
The user and another player also reported fewer visible stalls during play;
that feedback is subjective. See docs/NIAGARA-TWO-RENDERER-RESULTS.md.

## Upgrade

Extract the complete standalone application into a fresh folder and run its
top-level CurrencyStudio.exe. Open your COMPLETE existing project, mod folder
or installed package in Studio, rebuild and install with the game closed.
Rebuilding is required to put the new runtime/library into previously exported
mods. Keep all currencies and artwork selected that you want to retain. Back up
your saves. Do not copy only the EXE or mix old/new native container files.

One real main EXE, DLLs beside it, resources under CashStudioData/App and guides
under Documents. No onefile startup extraction or nested core ZIP. Python is not
required to run the release. Source-only ZIP and build/review instructions are
provided separately for Nexus review. Public beta: bugs may occur.
