# Nexus Mods source review — 1.20.0-beta

Creator: Crazy Metal with Codex/GPT.

- Exact source: https://github.com/ekibanu4/CCL_CURRENCY_Studio/tree/v1.20.0-beta
- Application: 36 Python modules compiled with Nuitka4.3.4, Python3.12.
- Framework0.13.0-alpha: 19 readable Lua modules.
- Distribution: `CurrencyStudio-1.20.0-beta-Standalone.zip` (33,615,349 bytes).
- ZIP SHA-256: `125f26a09d05f1a0419bf5858aa4230b84a1d3652674a38da0be41b2b5e60d29`.
- EXE SHA-256: `115685d8bcdea5e0bf6ef5060a8057dbd5a3129e270764257eba983916087a2a`.

## Build and focused checks

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
# Build/provide repak.exe and retoc.exe in ThirdParty/bin; see README.md.
.\.venv\Scripts\python.exe -B Tools/prepare_resources.py --tools-dir ThirdParty/bin
.\.venv\Scripts\python.exe -B Tools/test_review_source.py
.\.venv\Scripts\python.exe -B Tools/build.py --mode standalone --tools-dir ThirdParty/bin
.\.venv\Scripts\python.exe -B Tools/test_review_exe.py --mode standalone
```

The submitted EXE was compiled with `--development` and then bound to these exact
source and resource hashes. An exact-tag source build may omit that flag. Compiler
timestamps/paths can change whole-EXE hashes; byte-identical EXE rebuilds are not
claimed. Source-only ZIP is a separate release asset, without binaries, currencies,
user artwork, saves or diagnostic outputs.

## What changed since1.19.0

Two connected MeshIndex renderers for loose bill piles; Insides drawing removed
while native simulation remains. Startup selects complete4..128-position templates
independently for bills and coins. The universal library includes native/other-mod
palette entries without per-pile Lua scanning. Fixed custom pile material parents.
See RELEASE_NOTES.md and docs/NIAGARA-TWO-RENDERER-RESULTS.md.

## Verification scope

Freshly compiled standalone EXE builds custom and modified native currencies,
including story/frame output; exact Lua bytes verified. GUI starts/closes as the
single main process, external Python discovery blocked, temporary files local.
Source package, native UV/frame validation and collectible checks passed. Native
uncompressed resource chunks match the previously tested installed two-renderer
library. Prior full-mod native visual/save restoration checks and the uncapped
16x30000 bill benchmark are documented; the release build did not rerun a full
game suite. This is not an antivirus certification or a guaranteed performance gain.

## Inspectable behavior

One top-level executable with ordinary DLL/data files; no startup self-extraction
or nested core ZIP. Settings/cache remain under CashStudioData. The currency-free
core is an unpacked folder. No updater, telemetry, credential collection, service
or scheduled task is added. The EXE can invoke bundled repak/retoc tools to build
mod containers. User-directed install/cleanup writes only framework-owned files
in the selected game folder and keeps backups. Imported Lua data is parsed as
literal data. Maintainer publication scripts are not part of the application.
