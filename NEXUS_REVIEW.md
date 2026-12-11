# Nexus Mods source review вЂ” 1.20.1-beta

Creator: Crazy Metal with Codex/GPT.

- Exact source: https://github.com/ekibanu4/CCL_CURRENCY_Studio/tree/v1.20.1-beta
- Application: 37 Python modules compiled with Nuitka4.3.4, Python3.12.
- Framework0.13.0-alpha: 19 readable Lua modules.
- Distribution: `CurrencyStudio-1.20.1-beta-Standalone.zip` (33,648,385 bytes).
- ZIP SHA-256: `18ef7edf331fe681ee37cc307507614378727fe91b08bae8b0962140e7cbebc2`.
- EXE SHA-256: `ab9a57d00d9d76a6dccdec8ad7cf240fb8e979c818c0fd047bc5e12eb70e44e3`.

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

## What changed since1.20.0

Per-denomination scanner background/border settings, separate bill/coin rows,
scanner ordering, shared regular/collectible settings and early color validation.
See RELEASE_NOTES.md and docs/SCANNER-COLORS.md. The native pile library is unchanged.

## Verification scope

Two isolated native game launches retained all39 enabled mods and native containers.
The scanner counted17 bills+7 coins, then20 bills+7 coins including a collectible
batch. Background/border linear RGB values matched the supplied hex settings;
both launches returned to the menu and exited with code0. Scripted scanning used
real generated money and native Blueprint result forwarding. The world was paused
after scanning to prevent the fixture's untargeted next scan replacing its result.
No full game suite or visual screenshot approval is claimed. The user's actual
installation and saves were unchanged.

Focused real-Tk checks cover editing either rarity, clearing shared colors,
deterministic migration, package rebuild/reload, no model mutation and rejecting
invalid selected colors before creating output. The compiled standalone checks
verify package builds, exact Lua, single main process, local temporary files and
operation without an external Python installation. Native pile resource chunks
match the1.20.0 library. This is not antivirus certification or a performance test.

## Inspectable behavior

One top-level executable with ordinary DLL/data files; no startup self-extraction
or nested core ZIP. Settings/cache remain under CashStudioData. The currency-free
core is an unpacked folder. No updater, telemetry, credential collection, service
or scheduled task is added. The EXE can invoke bundled repak/retoc tools to build
mod containers. User-directed install/cleanup writes only framework-owned files
in the selected game folder and keeps backups. Imported Lua data is parsed as
literal data. Maintainer publication scripts are not part of the application.
