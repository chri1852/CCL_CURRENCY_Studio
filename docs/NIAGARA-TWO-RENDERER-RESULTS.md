# Two bill renderers —1.20 Beta

Keep Shape and Noise as the two connected MeshIndex renderers. Remove the
Insides emitter's RendererProperties reference in all32 bill templates,
4,8,...128 mesh positions. Its native simulation still exists. This removes
the interior drawing pass; it does not remove one third of total game work.
Startup independently selects bill/coin capacities from the full registered
palette, with no per-pile Lua selection or content processing.

The unused renderer export stays inert in the asset to preserve native indices.
There is no runtime bIsEnabled switch or visibility-filter substitute. Preserve
every unchanged export's original bytes, especially custom serialized system
and script data; only the owning Insides emitter is reserialized. A naive full
roundtrip made all piles invisible. Runtime bIsEnabled attempts crashed. These
failed investigations remain local and are excluded from the release/source tree.

CFMeshArray requires two renderer references and one renderer-free Insides
emitter. Its immutable material parent fix remains intact. Pack/dryer and coin
rendering are unchanged. All library hashes were updated for the checked inputs.
The normal resource builder consumes these checked-in assets directly; rebuilding
does not require diagnostic data or the historical three-renderer research baker.

## Focused checks already performed

Full installed Lua/native mod configuration:39 enabled mods,10 authored currencies,
70 banknote variants/57 tags,7 coins. Native selected capacity61->64.
The USD10 reskin, CAD5 and VEF100000 control piles retained their authored artwork
after native serialization/restoration. Actual GPU screenshots were reviewed;
two renderer references and zero interior renderer references verified, exit0.
Player installation, original save and real graphics settings preserved.

## Uncapped benchmark,10December2026

Only the current64-position/two-renderer build was measured, with ALL installed
mods and native PAKs.16 native piles x30000 bills =480000 bills; every pile has
all57 authored tags,7500 native visual entries. Counts/palette verified before
and after the visible sample. Same retained grid, camera, lights and seed.

1280x720 DX11,FOV45.15s visible warmup,20s measurement,1860 frame intervals.
Independent log timestamps confirm20.002 seconds. Preparation, native
serialization/restoration and screenshot work are excluded from the sample.

| Measurement | Result |
|---|---:|
| Average FPS |93.04|
| Mean frame time |10.748ms|
| p95 frame time |11.140ms|
| p99 frame time |21.829ms|
| Hidden-pile control FPS |361.0|
| Peak process private commit |7.39GiB|

The earlier59.44FPS run was capped by saved graphics FrameRateLimit=60.
The uncapped repeat changes only the isolated profile. Native graphics limit0,
VSyncfalse, t.MaxFPS0 and r.VSync0 were verified at baseline and both sample
boundaries. Real settings were verified unchanged. Historical three-renderer
results near60FPS were not remeasured uncapped; no precise2vs3 improvement is
claimed. This is one stationary-pile run, not a T3 feeding or broad stability test.

Preparation uses the same native generation calls in short per-denomination
steps, with no such processing during measurements. Native character tick
otherwise rewrites the camera height, so only the isolated stationary pawn and
camera tick are disabled; native PlayerView uses an absolute transform. Actual
CameraManager position/rotation/FOV are checked before generation and at both
sample boundaries. All mod scripts remain enabled. Final screenshot shows all16
piles; clean menu/exit0. No user save, screenshot, artwork or binary container
is published in this source commit.

Build with the existing development instructions. Merged from
experiment/niagara-mesh-array into main after the user confirmed that bill piles
felt substantially lighter during gameplay. A second player independently
reported fewer visible stalls; no synthetic test was performed by that player.
These subjective observations do not establish a precise performance percentage.
Included in1.20 Beta. Its exact EXE/ZIP/source hashes are in NEXUS_REVIEW.md and
release-provenance.json. Earlier published artifacts/tags are unchanged.
