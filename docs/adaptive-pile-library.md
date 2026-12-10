# Adaptive pile library — unreleased main implementation

Startup selects complete cooked Niagara systems independently for bills and
coins: 4,8,12,...128. The highest native palette index determines capacity;
native currencies and other installed currency packs count too. Authoring still
allows64 enabled banknote identities and64 coin designs per package.

Currency registration and quest hooks remain early. Graphics wait for three
equal startup palette observations, bounded to20 attempts. Selection is cached;
the original component archetypes are updated once, along with existing matching
components. Newly spawned and deserialized actors inherit the selected asset.
There is no pile-content enumeration, per-pile selection or denomination loop
during gameplay. Arbitrarily late currency registration after this startup
window is not supported. Native slow-spawn burst FX remains unchanged.

Bill piles use two MeshIndex renderers, Shape and Noise. Insides has no
connected renderer; all three native emitter simulations remain. Pack/dryer and coin variants retain
their renderer-per-design layouts; coins are not a MeshIndex optimization.
System renderer/emitter arrays must not be transplanted between systems: a
retained failed experiment crashed while loading a scene. Select the whole
cooked system and keep its compiled bindings together. Newly named assets use
Kismet blocking soft-path loading; UE4SS registry loading missed these names.

The editor includes one universal prebuilt container. Each package copies it
from the clean core, independent of its selected denominations. Old exact-size
coin and experimental bill overrides/config files are removed during builds.
The Build page describes startup sizing and no longer forecasts FPS from the
project count. Historical benchmark data is labeled as such.

Focused validation: complete4..128 libraries in all four families,256 hashed
system input files, Lua parsing, rounding and128/129 boundaries; projects of
different sizes copy the same native library. Private native smoke with the
installed NewBanknotes/NewDenoms assets selected bills61→64 and coins31→32.
CAD5 andVEF100000 material checks pass on actual selected pile components.
A60-coin UAH pile survives serialization/restoration with the selected32 system;
all14 authored coin renderers have their intended materials. Pack/dryer choose64.
Each family logs selection exactly once; clean menu return and exit0.
The compiled standalone editor builds a two-note package with the same library.
retoc rebuild order can change archive hashes: all389 uncompressed payload
chunks were compared and match the tested container. Those initial checks
predate removal of the interior renderer. The current two-renderer build was
subsequently measured at93.0FPS in the full-mod sixteen-pile scene; see
[method, validation and limits](NIAGARA-TWO-RENDERER-RESULTS.md). No T3 throughput
or quest-crash fix is claimed.

Build: use `python Tools/build.py --mode standalone --development --tools-dir
<repak-retoc-folder>`. Inputs are checked in under AdaptivePileTemplate; the
research baker needs retained local diagnostics and is not needed to rebuild.
Focused check: `python Tools/check-adaptive-pile-source.py` with Lua5.4 on PATH
as `lua`. The immutable public release provenance is intentionally unchanged.

Experimental install preserves10 currencies,70 banknote variants/57 tags,
7coins,248 images/maps and all quest definitions. Full package/rollback ZIPs
are local artifacts, excluded from Git. Merged from experiment/niagara-mesh-array
into main after the user's gameplay check and a second player's informal report
of fewer visible stalls. These are subjective play observations, separate from
the synthetic benchmark. Public releases and their provenance remain unchanged.

## Corrected adaptive donor regression

The startup library refactor incorrectly selected its donor through hooked
GetDesiredBillMaterial(USD10). Reskinning USD10 returned a MID; a MID created from
that MID had a null parent and drew the checkerboard despite valid texture
parameters. Use immutable MI_MoneyBill_EUR20 directly and assert parent validity.
All57 authored materials now pass. Full installed Lua/native mod set (39enabled)
and actualSlot3 copy were used for the native check; rendered USD10reskin, CAD5
andVEF100000 piles show their artwork, clean exit0. No runtime palette/per-pile
algorithm changes. The public release baseline/provenance remain unchanged.
