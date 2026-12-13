# Nexus source review — Currency Studio 2.0.2-beta

Creator: Crazy Metal with Codex/GPT.
Exact source: https://github.com/ekibanu4/CCL_CURRENCY_Studio/tree/v2.0.2-beta
Core runtime: 0.14.1-beta. Python3.12/Nuitka4.3.4 standalone distribution.

## Build from source

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
# Build/provide repak.exe and retoc.exe in ThirdParty/bin; see README.md.
.\.venv\Scripts\python.exe -B Tools/prepare_resources.py --tools-dir ThirdParty/bin
.\.venv\Scripts\python.exe -B Tools/test_review_source.py
.\.venv\Scripts\python.exe -B Tools/build.py --mode standalone --tools-dir ThirdParty/bin
.\.venv\Scripts\python.exe -B Tools/test_review_exe.py --mode standalone
```

README.md lists compiler requirements, tool sources and licenses. The submitted
EXE was compiled using --development and bound to these exact source/resource
hashes. The final tag can build without that flag. Whole-EXE byte-identical
reproducibility is not claimed because compiler paths/timestamps may differ.

## Included changes and checks

See RELEASE_NOTES.md and validation-summary.json. PR9 palette fixes apply during
startup, without per-pile Lua scans. Ribbon paper color defaults to #F6EDBB.
The native atlas ribbon crop is an inspectable PNG in RibbonTemplate; Studio
bundles it as ordinary data, not an embedded archive. Project input images are
validated before use. Tests cover the real compiled stock-mask build, source
and compiled package workflows, two full39-mod isolated game checks and clean
exit. User game files/saves were not modified by these checks.

## Distribution behavior

One top-level EXE, DLLs and CashStudioData/App resources. No startup archive
self-extraction, nested Core ZIP, updater, telemetry, credentials, service or
scheduled task. repak/retoc run for user-directed package builds. Installation
and cleanup target Framework-owned files with backups. Imported Lua data is
parsed as literal data. Source ZIP excludes binaries, user artwork and saves.
No antivirus certification or broad gameplay-suite claim is made.
