"""Prepare/finalize reviewed release metadata for the native coin-sorter update."""
import argparse,hashlib,json,re,shutil
from datetime import datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];CF=ROOT.parents[1]
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
write=lambda p,v:p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--finalize',action='store_true');args=p.parse_args()
proof=read(CF/'Diagnostics/latest-coin-sorter-proof.json')
runtime={f.name:sha(f)for f in(ROOT/'Source/Scripts').glob('*.lua')}
assert proof['result']=='PASS'and proof['random_pile']==500 and proof['clean_exit']and proof['runtime_sha256']==runtime
h=ROOT/'Build/History'/(datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-sorter-release');h.mkdir(parents=True);shutil.copy2(__file__,h/Path(__file__).name)
for name in('README.md','NEXUS_REVIEW.md','RELEASE_NOTES.md','CHANGELOG.md','VALIDATION.md','AGENTS.md','release-provenance.json','validation-summary.json','ui-validation-summary.json','Source/AuthorTools/START-EN.md'):
 dest=h/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,dest)
v=read(ROOT/'release-provenance.json');version='1.18.5-beta'
if not args.finalize:
 notes='''# Currency Studio 1.18.5 Beta — stock coin sorter support

Changes since **1.18.4 Beta**. Framework **0.11.3-alpha**.

- The stock **coin sorter** now supports authored coin currencies. Use its normal currency button to cycle through USD/EUR/JPY/GBP and enabled custom currencies containing coins.
- The currency button and screen show the selected currency's icon. Amounts, denomination labels and slot progress support authored coins.
- **Only empty outlets can change denomination.** An occupied outlet stays assigned until its complete **20-coin roll** is automatically wrapped and ejected. Denominations are never mixed to free an outlet, and partial rolls are not automatically ejected by this extension.
- Currencies with more than four denominations work through the four physical outlets. When all four hold partial rolls, other denominations are returned unchanged through the stock reject outlet. Collect them for another pass as outlets become available.
- Keeps native coin intake, counting, money accounting, paper consumption and roll creation. Routing checks at most four slot heads; no Lua pile-composition scans or virtual money buffers are added.
- Custom selection, contained coins and icons were checked through native object pooling and garbage collection. Existing banknote/T3, coin artwork, relief, wrapper and quest features remain available.

## Upgrade

Extract the complete new Studio folder. Open your existing project or mod package, **rebuild the complete currency mod and install it with the game closed**. Updating the editor alone does not update an already installed mod. Existing currencies and artwork do not need to be recreated. Keep the EXE, DLLs, CashStudioData and Documents together.

## Focused verification

A real stock sorter processed one random pile of **500 UAH coins across seven denominations**. It produced **12 full rolls (240 coins)**, retained **52 coins** in locked outlets and returned **208 coins**. All **500 IDs and 74.22 UAH** were accounted for, with no mixed-denomination or automatically ejected partial rolls. The native input capacity of 300 was retained; the test followed the stock pile's conversion of its last 50 coins into loose actors.

Vanilla USD control, rejection of foreign currency, four locked partial outlets, custom icons, pooling and clean exit passed. Button/screen render targets were visually reviewed. Fresh compiled-package checks are recorded in VALIDATION.md. No full automated game release suite or new full save-file cold-reload test was run.
'''
 (ROOT/'RELEASE_NOTES.md').write_text(notes,encoding='utf-8')
 f=ROOT/'CHANGELOG.md';s=f.read_text(encoding='utf-8');f.write_text('# Currency Studio changelog\n\n'+notes+'\n'+s.removeprefix('# Currency Studio changelog\n\n'),encoding='utf-8')
 f=ROOT/'README.md';s=f.read_text(encoding='utf-8').replace('1.18.4','1.18.5').replace('0.11.2-alpha','0.11.3-alpha')
 start=s.index('## Changes in 1.18.5 Beta');end=s.index('See [RELEASE_NOTES.md]',start)
 s=s[:start]+'''## Changes in 1.18.5 Beta

- Stock coin-sorter support for authored currencies, using its normal currency button.
- Currency icons on the button and screen; authored denomination/count displays.
- Four locked outlets: a denomination changes only after its full 20-coin roll is ejected.
- Other denominations are returned when all outlets are occupied; no automatic partial-roll ejection or denomination mixing.
- Verified with one random 500-coin UAH pile, native USD control, money/ID accounting, icons and pool restoration.

See [Coins](docs/COINS.md) for the four-outlet behavior and artwork controls.

'''+s[end:];f.write_text(s,encoding='utf-8')
 f=ROOT/'AGENTS.md';f.write_text(f.read_text(encoding='utf-8').replace('1.18.4-beta',version),encoding='utf-8')
 f=ROOT/'Source/AuthorTools/START-EN.md';s=f.read_text(encoding='utf-8').replace('1.18.4','1.18.5');s+='\nStock coin sorter: use the normal currency button. Only empty outlets change\ndenomination; occupied outlets emit full20-coin rolls. With four occupied outlets,\nother denominations are returned for a later pass. See COINS.md.\n';f.write_text(s,encoding='utf-8')
 v.update(version=version,runtime_version='0.11.3-alpha',previous_public_release='v1.18.4-beta',release_archive='CurrencyStudio-'+version+'-Standalone.zip',compiled_as_development_snapshot=True)
 v['source_sha256']={f.relative_to(ROOT).as_posix():sha(f)for f in(ROOT/'Source/AuthorTools/Studio').glob('*.py')}
 v['runtime_sha256']={'Source/Scripts/'+n:d for n,d in runtime.items()}
else:
 build=read(ROOT/'Build/latest-standalone.json');export=read(ROOT/'Build/latest-auto-reserve-export.json');coin=read(ROOT/'Build/latest-coin-editor-exe.json');roll=read(ROOT/'Build/latest-coin-roll-artwork-exe.json')
 assert all(r['result']=='PASS'for r in(build,export,coin,roll))
 assert build['version']==export['version']==v['version']==version and export['coin_sorter']
 assert build['sha256']==export['exe_sha256']==coin['exe_sha256']==roll['exe_sha256']
 assert v['source_sha256']==build['source_sha256']and v['runtime_sha256']=={'Source/Scripts/'+n:d for n,d in runtime.items()}
 archive=Path(export['zip']);exe=Path(export['folder'])/'CurrencyStudio.exe';assert sha(archive)==export['zip_sha256']and sha(exe)==build['sha256']
 v.update(release_archive_sha256=sha(archive),release_exe_sha256=sha(exe),app_exe_sha256=sha(exe),release_archive_bytes=archive.stat().st_size,release_exe_bytes=exe.stat().st_size,release_core_sha256=build['core_sha256'])
 f=ROOT/'NEXUS_REVIEW.md';s=f.read_text(encoding='utf-8').replace('1.18.4','1.18.5').replace('Framework0.11.2-alpha','Framework0.11.3-alpha')
 s=re.sub(r'- Archive: .*',f'- Archive: `{archive.name}` ({archive.stat().st_size:,} bytes).',s)
 s=re.sub(r'- ZIP SHA-256: .*',f'- ZIP SHA-256: `{sha(archive)}`.',s);s=re.sub(r'- EXE SHA-256: .*',f'- EXE SHA-256: `{sha(exe)}`.',s)
 start=s.index('## New in 1.18.5');end=s.index('## Changes and behavior',start)
 s=s[:start]+'''## New in 1.18.5

Adds the native coin-sorter adapter in CFMachines.lua: normal currency-button
selection, custom currency icons and four locked denomination outlets. Empty
outlets can be reassigned; only full20-coin rolls are automatically emitted.
Other denominations use the stock reject outlet while all channels are occupied.
Native intake/timers/money/paper/roll functions remain in charge. No pile scans,
virtual money storage, downloads or extra publisher dependencies are introduced.
Only CFMachines.lua differs among15 runtime Lua files from1.18.4; Python behavior
is unchanged apart from the release/runtime version constants.

Focused native random500-coin test balanced12 full rolls,52 coins in outlets and
208 returned, totaling500 coins/74.22 UAH. Native USD, foreign rejection, locked
partial slots, icons, pool restoration, GC and clean exit passed. Actual button/
screen render targets were reviewed. Older material/story/cold-save evidence is
historical and was not rerun wholesale; no new full save-file cold-reload claim.

'''+s[end:];f.write_text(s,encoding='utf-8')
 validation='''# Validation — Currency Studio 1.18.5 Beta

Exact native runtime:15 Lua files; only CFMachines.lua differs from1.18.4. Four
outlets remain locked while nonempty. Automatic native roll emission requires20
coins; an empty outlet is reusable. Other denominations return through native
DiscardCoin when all outlets are occupied. Native input capacity remains300.

Focused private-game random500 UAH (seven denominations, seed1796819346):12 full
rolls=240 coins,52 retained,208 returned; all500 original IDs and7422 minor units
accounted for. No mixed or automatic partial rolls. Native USD21 control and
foreign rejection passed. Seven individual denominations retained four occupied
slots and returned three, without releasing any partial roll. Custom UAH/five
contained coins/icons survived native pooling and GC. Clean game exit0.

The fixture follows the stock pile's automatic conversion of its final50 coins
to loose actors and never re-feeds reject output. An early diagnostic incorrectly
treated Reset as an outlet flush, then omitted these50 from accounting. Corrected
tests inspect live output rolls and all500 IDs. Failed scripts/results are retained
in the maintainer workspace. Production routing examines at most four slot heads;
it does not scan piles or rebuild money in Lua.

Button and screen render targets were exported and visually reviewed. Actual
compiled editor checks exported15 original templates, built native coins/optional
relief, banknote/native-currency fixtures and custom/automatic wrappers with
external Python blocked and source templates hidden. All emitted Lua matched
this release. ZIP CRC/hashes, one main EXE, zero overlay and no nested ZIP passed.

Older coin-material, story-generation and saved-phone cold-reload evidence covers
unchanged implementations; it is historical, not a rerun of all scenarios for
1.18.5. No full automated game release suite or new full save-file cold-reload test
was performed. Independent compiler builds may differ in EXE bytes; no antivirus
certification or Nexus approval guarantee is claimed.
''';(ROOT/'VALIDATION.md').write_text(validation,encoding='utf-8')
 summary=read(ROOT/'validation-summary.json');summary.update(version=version,runtime_version='0.11.3-alpha',source_sha256=build['source_sha256'],runtime_sha256=runtime,release_archive_sha256=sha(archive),release_exe_sha256=sha(exe),coin_sorter_random_pile=500,coin_sorter_full_rolls=12,coin_sorter_remaining=52,coin_sorter_returned=208,coin_sorter_total_minor=7422,coin_sorter_no_partial_rolls=True,coin_sorter_locked_outlets=True,coin_sorter_icons=True,coin_sorter_pool_restore=True,historical_native_quest_evidence=True,full_game_suite=False)
 summary.pop('unchanged_runtime_baseline',None)
 summary['historical_native_evidence_baseline']='v1.18.4-beta'
 summary['runtime_change_from_baseline']=['CFMachines.lua']
 write(ROOT/'validation-summary.json',summary)
 ui=read(ROOT/'ui-validation-summary.json');ui.update(version=version,coin_sorter_currency_button=True,coin_sorter_screen_icon=True,coin_sorter_widget_render_review=True);write(ROOT/'ui-validation-summary.json',ui)
if args.finalize:
 # Keep the review prose readable without altering code, commands or hashes.
 for name in ('NEXUS_REVIEW.md','VALIDATION.md','Source/AuthorTools/START-EN.md'):
  f=ROOT/name;s=f.read_text(encoding='utf-8')
  for old,new in {'full20':'full 20','among15':'among 15','from1.18.4':'from 1.18.4','random500':'random 500','balanced12':'balanced 12','rolls,52':'rolls, 52','and\n208':'and\n208','totaling500':'totaling 500','runtime:15':'runtime: 15','requires20':'requires 20','remains300':'remains 300','designs, seed':'designs, seed','denominations, seed':'denominations, seed','7422':'7,422','all500':'all 500','final50':'final 50','these50':'these 50','exported15':'exported 15','USD21':'USD 21','exit0':'exit 0','Framework0.11.3':'Framework 0.11.3','modules;15':'modules; 15','Application:32':'Application: 32','Currency.\n':'Currency.\n'}.items():s=s.replace(old,new)
  s=re.sub(r'(?<=[,:=])(?=\d+(?: coins| full| retained| returned))',' ',s)
  f.write_text(s,encoding='utf-8')
write(ROOT/'release-provenance.json',v);print('Finalized'if args.finalize else'Prepared',version)
