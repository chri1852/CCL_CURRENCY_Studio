# Niagara mesh-array experiment — 57 banknote tags

The exact 57-position prototype improved FPS by 34.2% and reduced mean frame time by 25.5% in this stationary-pile scene.

Local branch `experiment/niagara-mesh-array`, based on 1.19.0 Beta (`106ce2d`).
No main merge, release, or installation into the player game.

16 native piles × 30,000 bills = 480,000 bank states. All 57 authored tags in each pile.
10 copied currencies, 70 authored variants, 7 coins preserved in the fixture; only bill piles measured.
1280×720 DX11, same loaded Slot3 profile/camera/lights/settings; VSync and FPS limit off.
A/B/B/A; 15s visible warmup then 20s per measurement. Construction/warmup excluded.
Wall-frame timing measures whole-game performance, not isolated GPU time.

| Variant | Run FPS | Pooled FPS | Mean frame ms | p95 ms | Peak private commit GiB |
|---|---|---:|---:|---:|---:|
| Installed renderer reserve | 45.17, 45.14 | 45.15 | 22.147 | 26.398 | 20.45 |
| Three renderers / 128 mesh positions | 33.26, 32.10 | 32.68 | 30.603 | 38.299 | 21.48 |
| Three renderers / exact 57 positions | 60.45, 60.77 | 60.61 | 16.500 | 20.482 | 20.35 |

128-position prototype: FPS -27.6%; mean frame time +38.2%.

Control: 171 additional reserved bill renderers, plus its native renderer lists.
Alternative: three bill renderers total; 128 mesh lookup positions, with distinct authored/native materials.
All three native GPU emitters and 7,500 native visual entries/pile retained. No per-bill/pile Lua processing added.
128 lookup positions are a conservative prototype, not a measured optimum. Shared-atlas materials were not implemented.
Cooked meshes are duplicated; this can increase memory and mesh/material draw work even with fewer renderers.
Ordinary-pile collectible appearance follows the existing palette; no new rarity channel is claimed.

All 16 counts and all 57 indices checked before/after each visible interval; screenshots retained for visual review.
All four runs exited cleanly with code 0; no Framework DISABLED startup accepted.
Player installation hashes unchanged. Private commit is committed virtual memory, not physical RAM usage.
Initial invalid-binding, pack-extraction and startup-disabled pilots were retained and excluded.
This stationary-pile experiment does not measure T3 feeding, quest delivery, or prove either reported crash fixed.

Evidence runs: 20261210-031507, 20261210-031853, 20261210-032235, 20261210-032619, 20261210-033016, 20261210-033356.
See NIAGARA-MESH-ARRAY-EXPERIMENT.md for the reproducible method.

Exact 57-position follow-up: FPS +34.2%; mean frame time -25.5% versus installed reserve.
The exact follow-up runs after the A/B/B/A series; it is not part of its reversed ordering.

Representative GPU visual controls: CAD5 at native index14 and VEF100000 at index56, 400 bills each.
Both input palettes and all three array materials per denomination verified; paired screenshots visually match the installed renderer control.
Mean image difference is below 1/255 per RGB channel; images are not byte-identical. This is not exhaustive all-denomination/UV verification.
Visual runs 20261210-034132, 20261210-034211 exited cleanly with code0.
