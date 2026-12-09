"""Prepare source-review metadata for the verified coin release; no compilation.

The artifact was compiled/tested as a development snapshot. Bind those exact
bytes to the source release without claiming an independent reproducible EXE.
"""
import argparse,hashlib,json,shutil
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];CF=ROOT.parents[1]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
write=lambda p,v:p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
p=argparse.ArgumentParser();p.add_argument('--finalize',action='store_true');a=p.parse_args()
build=read(ROOT/'Build/latest-standalone.json');export=read(ROOT/'Build/latest-auto-reserve-export.json');native=read(CF/'Diagnostics/latest-coin-integration-native.json');source=read(CF/'Diagnostics/latest-coin-quests-source.json');exe=read(CF/'Diagnostics/latest-coin-quests-exe.json');coin=read(ROOT/'Build/latest-coin-editor-exe.json')
assert all(r['result']=='PASS'for r in(build,export,native,source,exe,coin))
assert build['version']==export['version']=='1.18.3-beta'and native['coin_quests']
assert build['sha256']==export['exe_sha256']==exe['exe_sha256']==coin['exe_sha256']
assert build['source_sha256']=={f.relative_to(ROOT).as_posix():sha(f)for f in(ROOT/'Source/AuthorTools/Studio').glob('*.py')}
assert native['runtime_sha256']=={f.name:sha(f)for f in(ROOT/'Source/Scripts').glob('*.lua')}
h=ROOT/'Build/History'/(datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-coin-release');h.mkdir(parents=True);shutil.copy2(__file__,h/Path(__file__).name)
for name in('README.md','RELEASE_NOTES.md','NEXUS_REVIEW.md','VALIDATION.md','AGENTS.md','release-provenance.json','validation-summary.json','ui-validation-summary.json','CHANGELOG.md','Source/AuthorTools/START-EN.md'):
 t=h/name;t.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,t)
version=build['version'];v=read(ROOT/'release-provenance.json')
if not a.finalize:
 notes='''# Currency Studio 1.18.3 Beta

Changes since the previous public release **1.17.0 Beta**. Framework **0.11.2-alpha**.

- Added monetary **coin authoring**: choose one of15 native shapes and supply Front, Back and optional Rim pictures. Values support two decimal places. Existing native coin denominations retain their identity.
- Includes original UV drawing templates, contour masks and examples that can be viewed and saved from the editor.
- Authored pictures work on individual coins, native loose-coin piles and20-coin rolls. Pure and same-currency mixed rolls have labels and decorated ends. Coin-only currencies are supported.
- Optional grayscale **Height Front / Height Back** pictures add lighting relief; a missing side stays flat. Studio packs the native UV/normal maps automatically. **Generate heights from pictures** estimates grayscale relief from the artwork; it is an approximation, not measured geometry.
- **Package contents** now lists coins from ZIPs and installed/unpacked folders, with independent Include checkboxes and Front/Back previews. Excluded designs are removed only from the newly built package.
- **Coin collection** story quests request **200–2,000 currency units** in100-unit steps. Choose the amount and any included coin or a specific coin denomination manually, or randomize them. The game generates the shipment; genuine money covers the goal plus5–15%.
- Currencies with coins add4–16 incidental coins to banknote story shipments. Ordinary random cash jobs retain native coin-filler probability with a small authored-coin filler. Native random coin activities include authored currency and denomination routes.
- Coin goals use coin-compatible rules: native bill-only clean/dry/counterfeit rules no longer prevent their acceptance. Incoming and required return containers remain separate choices.
- Retained repair of unaccepted phone offers after saving/reloading. Focused cold-load tests accepted three saved offers and verified real monetary contents, including the first offer.
- Keeps banknote artwork/UV editing, ribbons, stock-currency additions without duplicate T3 entries, collection frames and custom shared frame layouts. Banknote/coin reserves are baked once during the build, up to64 authored identities each; no per-pile Lua composition selection is added.

## Upgrade

Extract the complete new Studio folder and keep CurrencyStudio.exe, DLLs, CashStudioData and Documents together. Open your project, installed mod or existing package; review the content checkboxes, then **rebuild and install the whole mod with the game closed**. Replacing the editor alone does not update existing game packages. Keep currency IDs and chapter numbers stable to retain progression. The public Studio release contains an empty core and no personal currency packs or images.

## Focused verification

Checked15 coin forms,450-coin native pile,20-coin pure/mixed rolls, values/materials, pool restoration and cold reload; both private game runs exited with code0. Coin story deliveries at200 and2,000, a pinned denomination, native objective validation, random cash filler, configured random coin routes and the native currency picker passed. Three saved phone offers were accepted after a full restart and contained sufficient money. A complete randomly generated coin mission was not played through to completion; no full automated release suite was run.

Source/UI checks cover checkbox filtering, folder/ZIP imports, coin-only rebuilding, manual coin goals,80 deterministic plan seeds and image previews. The actual compiled EXE built15 forms, story plans, a filtered one-coin package and banknote regression fixtures with external Python blocked/source templates hidden. See VALIDATION.md and NEXUS_REVIEW.md for scope, build instructions and hashes.
'''
 (ROOT/'RELEASE_NOTES.md').write_text(notes,encoding='utf-8')
 old=(ROOT/'CHANGELOG.md').read_text(encoding='utf-8');(ROOT/'CHANGELOG.md').write_text('# Currency Studio changelog\n\n'+notes+'\n'+old.removeprefix('# Currency Studio changelog\n\n'),encoding='utf-8')
 s=(ROOT/'README.md').read_text(encoding='utf-8');s=s[s.index('# Currency Studio\n'):].replace('1.17.0','1.18.3').replace('0.10.0-alpha','0.11.2-alpha')
 start=s.index('## Changes in 1.18.3 Beta');end=s.index('See [RELEASE_NOTES.md]',start)
 s=s[:start]+'''## Changes in 1.18.3 Beta

- Coin authoring with15 native shapes, Front/Back/Rim pictures and optional per-side grayscale height images.
- Saveable UV templates; native coin materials, piles and labelled rolls; fractional monetary values.
- Coins in Package contents with individual checkboxes and previews, including installed-folder imports.
- Coin story quests for200–2,000, any/specific coin denomination, native shipments and small coin filler in cash jobs.
- Focused saved-phone-offer cold-reload/acceptance checks; existing banknote and frame workflows retained.

See [Coins](docs/COINS.md) for artwork and quest controls.

'''+s[end:]
 s=s.replace('- Creates currencies, denominations, normal/UV banknote atlases and ribbon settings.','- Creates currencies, denominations, normal/UV banknote atlases and ribbon settings.\n- Adds monetary coins, optional Front/Back relief, native shapes, piles and rolls; drawing templates are included.')
 s=s.replace('3. Add denominations and Front/Back/UV Front/UV Back images','3. For coins, open **Coins**, choose a shape and Front/Back/Rim pictures; optional\n   Height Front/Back adds relief. For banknotes, add denominations and Front/Back/UV Front/UV Back images')
 s=s.replace('Run `Tools/test_review_source.py`','Run `Tools/test_review_source.py`')
 (ROOT/'README.md').write_text(s,encoding='utf-8')
 f=ROOT/'AGENTS.md';f.write_text(f.read_text(encoding='utf-8').replace('1.17.0-beta',version),encoding='utf-8')
 f=ROOT/'Source/AuthorTools/START-EN.md';f.write_text('''# Currency Studio1.18.3 Beta

See COINS.md for coin artwork, templates, optional heights and200–2,000 coin quests.
Open your existing package/project, review Package contents, rebuild the complete
mod and install with the game closed. Keep stable currency IDs/chapter numbers.
Do not copy a partial update over old framework containers.

'''+f.read_text(encoding='utf-8'),encoding='utf-8')
 v.update(version=version,runtime_version='0.11.2-alpha',previous_public_release='v1.17.0-beta',release_archive='CurrencyStudio-'+version+'-Standalone.zip',compiled_as_development_snapshot=True)
 v['source_sha256']=build['source_sha256'];v['runtime_sha256']={'Source/Scripts/'+k:d for k,d in native['runtime_sha256'].items()}
 for name in('CoinTemplate','CoinPileTemplate','CoinRollTemplate'):
  for f in(ROOT/'Source/AuthorTools/Studio'/name).rglob('*'):
   if f.is_file():v['resource_inputs'][f.relative_to(ROOT).as_posix()]=sha(f)
else:
 assert v['version']==version
 archive=Path(export['zip']);main=Path(export['folder'])/'CurrencyStudio.exe'
 assert sha(archive)==export['zip_sha256']and sha(main)==build['sha256']
 v.update(release_archive_sha256=sha(archive),release_exe_sha256=sha(main),app_exe_sha256=sha(main),release_archive_bytes=archive.stat().st_size,release_exe_bytes=main.stat().st_size,release_core_sha256=build['core_sha256'])
 (ROOT/'NEXUS_REVIEW.md').write_text(f'''# Nexus Mods source review — {version}

Creator: **Crazy Metal with Codex/GPT**.

- Source: https://github.com/ekibanu4/CCL_CURRENCY_Studio/tree/v{version}
- Build instructions: [README.md](README.md).
- Changes: [RELEASE_NOTES.md](RELEASE_NOTES.md).
- Archive: `{archive.name}` ({archive.stat().st_size:,} bytes).
- ZIP SHA-256: `{sha(archive)}`.
- EXE SHA-256: `{sha(main)}`.
- Application:30 Python modules compiled with Nuitka;15 Lua runtime files; Framework0.11.2-alpha.

## Build the reviewed code

```powershell
py -3.12 -m venv .venv
.\\.venv\\Scripts\\python.exe -m pip install -r requirements-build.txt
# Build/provide repak and retoc in ThirdParty/bin as described in README.md.
.\\.venv\\Scripts\\python.exe -B Tools/prepare_resources.py --tools-dir ThirdParty/bin
.\\.venv\\Scripts\\python.exe -B Tools/test_review_source.py
.\\.venv\\Scripts\\python.exe -B Tools/test_coin_editor.py
.\\.venv\\Scripts\\python.exe -B Tools/test_coin_relief.py
.\\.venv\\Scripts\\python.exe -B Tools/build.py --tools-dir ThirdParty/bin --mode standalone
.\\.venv\\Scripts\\python.exe -B Tools/test_coin_editor_exe.py
```

The submitted artifact was compiled as a development snapshot, then verified and
bound to this exact source/resource tree. No byte-identical independent compiler
rebuild is claimed. Output: Build/standalone/CurrencyStudio and its complete folder.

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
''',encoding='utf-8')
 summary=dict(result='PASS',version=version,validation_date='2026-12-09',source_modules=30,runtime_files=15,coin_shapes=15,coin_pile_count=450,coin_rolls=[20,20],coin_story_amounts=[200,2000],saved_phone_offer_acceptance=True,coin_story_cold_reload=True,native_random_cash_coin_filler=True,random_coin_routes_and_currency_picker=True,random_coin_full_completion=False,compiled_coin_filter_and_stories=True,source_sha256=build['source_sha256'],runtime_sha256=native['runtime_sha256'],release_archive_sha256=sha(archive),release_exe_sha256=sha(main),full_game_suite=False,antivirus_certification=False)
 write(ROOT/'validation-summary.json',summary)
 write(ROOT/'ui-validation-summary.json',dict(result='PASS',version=version,coin_preview=True,package_checkboxes=True,separate_face_heights=True,quest_manual_amount_and_denomination=True,callback_errors=[]))
 (ROOT/'VALIDATION.md').write_text('''# Validation — Currency Studio1.18.3 Beta

Focused source/UI checks:15 coin forms and original UV templates, Front/Back/Rim,
holes, optional grayscale face heights, flat missing sides, preview/zoom, portable
project paths and editor switching. Package contents lists coins from ZIP/folder,
filters images safely, and rebuilds coin-only packages. Manual monetary coin goals
and denominations passed;80 plan seeds were reproducible. No Tk callback errors.

Native private-game checks covered15 forms, fractional values,450-coin pile,
20-coin pure/mixed rolls, materials, pool restoration and cold reload. Story money
at200 and2,000 had5–15% genuine surplus and respected the coin denomination. Native
objective validation passed. Ordinary native cash generation contained authored
coin filler.16 native coin activity routes and the coin currency picker passed;
a complete random coin mission was not played through to completion.

Saved-phone regression: save three offers, exit completely, restart, accept all
three through native StartQuest (including the first cash offer), then inspect
native-generated deliveries. All contained money; no empty-container result.
Both private runs returned to the menu and exited with code0. User saves were
not used or edited. No full automated game release suite was run.

Exploratory direct Lua TMap calls and direct activity generation proved unsafe
in this UE4SS build. Failed probes are retained in the maintainer workspace. The
final code uses the established native Blueprint pipeline with native-owned maps.
Bill-only clean/dry/counterfeit rules explicitly reject coins, so coin objectives
use coin-specific requirements plus their return container instead.

Actual EXE checks blocked external Python, hid source resources, exported all15
templates, built optional relief and a banknote regression, then built coin story
plans and an imported package retaining one coin. Runtime bytes and plan output
matched source; ZIP hashes/CRC, one main EXE, zero overlay and no nested ZIP passed.
Independent compiler builds may produce different EXE bytes. No antivirus
certification is claimed. Hashes identify the submitted package, not a safety score.
''',encoding='utf-8')
write(ROOT/'release-provenance.json',v);print('Finalized'if a.finalize else'Prepared',version)
