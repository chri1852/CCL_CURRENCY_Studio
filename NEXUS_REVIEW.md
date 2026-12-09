# Nexus Mods source review — 1.19.0-beta

Creator: **Crazy Metal with Codex/GPT**.

- Source: https://github.com/ekibanu4/CCL_CURRENCY_Studio/tree/v1.19.0-beta
- Build instructions: [README.md](README.md).
- Changes: [RELEASE_NOTES.md](RELEASE_NOTES.md).
- Archive: `CurrencyStudio-1.19.0-beta-Standalone.zip` (32,595,901 bytes).
- ZIP SHA-256: `b5528460b48aea55d94f30f185c8a3651a4bf8a2d33b7c1b62df437446ee1e48`.
- EXE SHA-256: `702c9f3b239101065c331b1f84393f1190e2a4a71a14c80328c035b8b15ba57a`.
- Application: 36 Python modules compiled with Nuitka;17 Lua runtime files; Framework 0.12.0-alpha.

## Build the reviewed code

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
# Build/provide repak and retoc in ThirdParty/bin as described in README.md.
.\.venv\Scripts\python.exe -B Tools/prepare_resources.py --tools-dir ThirdParty/bin
.\.venv\Scripts\python.exe -B Tools/test_currency_series.py
.\.venv\Scripts\python.exe -B Tools/test_quest_authoring.py
.\.venv\Scripts\python.exe -B Tools/test_review_source.py
.\.venv\Scripts\python.exe -B Tools/test_coin_editor.py
.\.venv\Scripts\python.exe -B Tools/test_coin_relief.py
.\.venv\Scripts\python.exe -B Tools/test_coin_roll_artwork.py
.\.venv\Scripts\python.exe -B Tools/build.py --tools-dir ThirdParty/bin --mode standalone
.\.venv\Scripts\python.exe -B Tools/test_currency_series_exe.py
.\.venv\Scripts\python.exe -B Tools/test_quest_authoring_exe.py
.\.venv\Scripts\python.exe -B Tools/test_coin_editor_exe.py
.\.venv\Scripts\python.exe -B Tools/test_coin_roll_artwork_exe.py
```

The submitted artifact was compiled as a development snapshot, then verified and
bound to this exact source/resource tree. No byte-identical independent compiler
rebuild is claimed. Output: Build/standalone/CurrencyStudio and its complete folder.

## New in 1.19.0

The reviewed Quest Editor PR adds custom Darknet clients with optional PNG
portraits, optional use of those clients for random jobs, branching conversations
in the native phone Messenger, custom chapter titles/rewards and several specific
banknote amount requirements in one chapter. Integration fixes preserve titles
and conversations for coin chapters and remove overlapping currency controls.
The editor bundles/refreshed all 17 Lua files together when rebuilding old packs.
See [quest editor](docs/QUEST-EDITOR.md) for use and save compatibility.

Generated-fixture source/editor and actual compiled CLI checks passed, including
portable portraits, branching data, Lua keyword serialization and imported packs
missing the two new runtime modules. Three focused native clean-exit runs used
NewCurrencyCore 1.3.6: five shipment variants with genuine 5-15% buffers, objective
validation, clients/portrait, a native generated random job, native phone replies
and cold reload of active multi-objective progress, a pending conversation and a
saved coin offer with pre-acceptance shipment repair. The previous private save
was restored. No full game/stress suite was run; no external mod is required.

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
