# Nexus Mods source review — 1.18.7-beta

Creator: **Crazy Metal with Codex/GPT**.

- Source: https://github.com/ekibanu4/CCL_CURRENCY_Studio/tree/v1.18.7-beta
- Build instructions: [README.md](README.md).
- Changes: [RELEASE_NOTES.md](RELEASE_NOTES.md).
- Archive: `CurrencyStudio-1.18.7-beta-Standalone.zip` (32,415,052 bytes).
- ZIP SHA-256: `0aac9bdc78b788b0a77878db599b41dba6042bd71974fecdbbdf9d1c92215e75`.
- EXE SHA-256: `ba9c6e98448e0f0eb3fa50d2cb2448ddf8e935ca61d3b2abcfe5837d7db7520d`.
- Application: 32 Python modules compiled with Nuitka;15 Lua runtime files; Framework 0.11.5-alpha.

## Build the reviewed code

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
# Build/provide repak and retoc in ThirdParty/bin as described in README.md.
.\.venv\Scripts\python.exe -B Tools/prepare_resources.py --tools-dir ThirdParty/bin
.\.venv\Scripts\python.exe -B Tools/test_currency_series.py
.\.venv\Scripts\python.exe -B Tools/test_review_source.py
.\.venv\Scripts\python.exe -B Tools/test_coin_editor.py
.\.venv\Scripts\python.exe -B Tools/test_coin_relief.py
.\.venv\Scripts\python.exe -B Tools/test_coin_roll_artwork.py
.\.venv\Scripts\python.exe -B Tools/build.py --tools-dir ThirdParty/bin --mode standalone
.\.venv\Scripts\python.exe -B Tools/test_currency_series_exe.py
.\.venv\Scripts\python.exe -B Tools/test_coin_editor_exe.py
.\.venv\Scripts\python.exe -B Tools/test_coin_roll_artwork_exe.py
```

The submitted artifact was compiled as a development snapshot, then verified and
bound to this exact source/resource tree. No byte-identical independent compiler
rebuild is claimed. Output: Build/standalone/CurrencyStudio and its complete folder.

## New in 1.18.7

Optional Series gives newly authored currency sets distinct gameplay tags while
keeping their display code. Several series can be built/imported in one package.
Final currency IDs and Pack IDs are checked case-insensitively. Regular and
collectible frame assets are separate per series, with legacy class paths retained.
The currency form scrolls; series labels and minimum-window controls stay usable.
See [CURRENCY-SERIES.md](docs/CURRENCY-SERIES.md) for identity and save behavior.

The exact Lua passed focused native checks with two UAH series and third-party
NewCurrencyCore 1.3.6 enabled: currency/rate separation, native 100-bill packs,
four distinct frame classes with insertion and cross-series rejection, bill/coin
objectives, generic coin selection and story coin supplies. Five native objects
retained their GUID/tag/currency after cold reload; both runs exited cleanly.
No full automated game release or performance suite was run. Existing conflicting
plain-UAH IDs are not silently migrated. No external mod is required.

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
