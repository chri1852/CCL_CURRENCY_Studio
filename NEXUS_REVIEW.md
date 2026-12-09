# Nexus Mods source review — 1.18.4-beta

Creator: **Crazy Metal with Codex/GPT**.

- Source: https://github.com/ekibanu4/CCL_CURRENCY_Studio/tree/v1.18.4-beta
- Build instructions: [README.md](README.md).
- Changes: [RELEASE_NOTES.md](RELEASE_NOTES.md).
- Archive: `CurrencyStudio-1.18.4-beta-Standalone.zip` (32,400,102 bytes).
- ZIP SHA-256: `cfe330a9a56d7431f75adaa4e91da5f7f4e692329caca9f316893f8eaadce951`.
- EXE SHA-256: `650efbaa1cc73143a4605265a440fcc47368cf65d44ce6f5d14de619801dbbf3`.
- Application:32 Python modules compiled with Nuitka;15 Lua runtime files; Framework0.11.2-alpha.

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

## New in 1.18.4

Optional per-denomination and common same-currency coin-roll pictures, previews,
saveable native UV guides and blank canvases. Original images survive portable
projects and package import/rebuild. Empty/Clear preserves automatic generation.
All image processing is local. The 15 Lua runtime files match 1.18.3 exactly.
Focused native wrapper/material/pool tests and actual compiled wrapper/template
checks passed. Previous coin/story/saved-phone evidence applies to the unchanged
runtime; those complete scenarios were not repeated for this artwork-only update.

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
