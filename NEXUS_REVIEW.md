# Nexus Mods source review — 1.18.6-beta

Creator: **Crazy Metal with Codex/GPT**.

- Source: https://github.com/ekibanu4/CCL_CURRENCY_Studio/tree/v1.18.6-beta
- Build instructions: [README.md](README.md).
- Changes: [RELEASE_NOTES.md](RELEASE_NOTES.md).
- Archive: `CurrencyStudio-1.18.6-beta-Standalone.zip` (32,405,082 bytes).
- ZIP SHA-256: `972a66bcbddff09662cb1306abc2503ef1dfd5f7ebe6c314ed53cfb70a65b53c`.
- EXE SHA-256: `0a41531105bf8f817d09201c97828f438539c99a5470933f4e4622adf2745447`.
- Application: 32 Python modules compiled with Nuitka;15 Lua runtime files; Framework 0.11.4-alpha.

## Build the reviewed code

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
# Build/provide repak and retoc in ThirdParty/bin as described in README.md.
.\.venv\Scripts\python.exe -B Tools/prepare_resources.py --tools-dir ThirdParty/bin
.\.venv\Scripts\python.exe -B Tools/test_review_source.py
.\.venv\Scripts\python.exe -B Tools/test_coin_editor.py
.\.venv\Scripts\python.exe -B Tools/test_coin_relief.py
.\.venv\Scripts\python.exe -B Tools/test_coin_roll_artwork.py
.\.venv\Scripts\python.exe -B Tools/build.py --tools-dir ThirdParty/bin --mode standalone
.\.venv\Scripts\python.exe -B Tools/test_coin_editor_exe.py
.\.venv\Scripts\python.exe -B Tools/test_coin_roll_artwork_exe.py
```

The submitted artifact was compiled as a development snapshot, then verified and
bound to this exact source/resource tree. No byte-identical independent compiler
rebuild is claimed. Output: Build/standalone/CurrencyStudio and its complete folder.

## New in 1.18.6

Native collectible-drop pool registration, dedicated startup tag file with legacy
ZIP import, coin-aware tag preservation, complete core runtime refresh, source CLI
entry point and explicit foreign-currency quest pinning. Internal delayed tasks
share a driver registered at module load rather than registering engine actions
inside callbacks. No bridge, external-mod requirement, runtime downloader or
updater is introduced. Native generation still creates shipments.

Four focused native configurations passed with clean exit, using the installed
NewCurrencyCore 1.3.6 for joint checks. Same-tag UAH ownership conflict was also
reproduced and documented: it requires disabling one conflicting pack or choosing
a unique identity for a new series, not a runtime fight or silent save migration.
Fresh compiled-editor checks cover 15 shapes/optional relief, coin wrappers,
stock-currency banknotes and exact emitted runtime. Earlier broader saved-phone,
material and stress evidence remains historical; no full game suite or new full
save-file cold reload is claimed for this release.

## Changes and behavior

Adds native monetary coin registration,15 mesh/artwork templates, offline UV and
normal-map composition, optional grayscale face heights, labelled rolls, coin pile
resources, package checkboxes and coin quest support. No per-coin network work or
per-pile Lua composition scan. Heights derived from pictures are approximate.

The application has no updater, telemetry, credential collection, service,
scheduled task or elevation mechanism. Imported Lua currency files are parsed as
literal data. GitHub publishing scripts used by the maintainer are not bundled in
the application. Runtime uses UE4SS and local game resources.

Distribution has one actual top-level CurrencyStudio.exe, adjacent DLLs, ordinary
support files under CashStudioData/App and separate Documents. No startup
self-extraction, appended EXE payload or nested core ZIP. The outer ZIP is transport.
Local child processes are repak.exe, retoc.exe and Windows tasklist; building the
source also uses Python, pip, Nuitka and MSVC. No tool downloads occur at runtime.

User-selected game installation backs up/replaces only CurrencyFramework and its
named native containers, with rollback and a closed-game check. Settings, caches,
projects and backups use CashStudioData beside the EXE unless another folder is
chosen. Saves and other mods are not installation targets. No antivirus
certification or guarantee of Nexus approval is claimed.

## Validation scope

See [VALIDATION.md](VALIDATION.md) and [validation-summary.json](validation-summary.json).
Focused native coin/story checks, saved-phone cold reload and compiled builds
passed. Full random-quest completion and a full automated release suite were not
performed. Original source tags and hashes remain available for previous releases.
