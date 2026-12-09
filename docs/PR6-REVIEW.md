# PR #6 integration review

Reviewed head `b0d3d637e42b5dbbb62a684043451998b93cf7a5` against1.18.7 in an
intermediate merge branch before main. The PR adds optional custom Darknet client
profiles/portraits, their use for random money quests, native phone conversations
with reply branches, chapter titles/rewards and multiple denomination objectives.
It bundles/refreshes the runtime as a complete module set. No dependency on another
currency mod is introduced; native generation and validation still perform the work.

## Integration corrections

- Coin chapters returned before the common title/chat handling, silently losing
  authored titles and conversations. Common chapter decoration now covers both.
- Incoming client controls duplicated the existing currency checkbox in the same
  grid cell and put an oversized single row in a narrow pane. The duplicate was
  removed, series labels retained, client controls placed on a second row and
  title/chat buttons separated.
- The existing compiled coin regression check assumed15Lua files. It now checks
  the exact current set; this release has17Lua files and36Python modules.

## Verification

Generated fixtures cover client/portrait settings, Lua reserved-word serialization,
coin/banknote titles/chats, rewards, multiple exact denomination requirements,
portable project paths, real dialog save controls and project save/reopen. ZIP
import/rebuild retains portraits and restores both new modules when absent in the
input. Actual compiled CLI runs passed with external Python blocked, including a
random-client-only package with its story chain disabled and exact emitted Lua.
Series, native-currency/collectible and coin/relief/wrapper regressions passed.

Three focused private native clean-menu/exit0 runs with NewCurrencyCore1.3.6 passed:
five shipment variants, required quantities plus5–15% genuine value, pure/wrong and
clean mixed-container objective validation, clients/portrait, an actual generated
random job and native phone reply/nested branch. Cold reload retained an active
quest's two objectives and partial100/0progress, restored its client and pending
reply, and repaired an empty coin offer immediately before acceptance. The prior
private save was restored; the actual installed game files were unchanged.

No full game/stress suite or exhaustive route play-through is claimed. Failed
probes remain in diagnostic history: one assumed incoming money was already clean,
one used the wrong asset loader, and an optional reflection experiment crashed
by treating a non-object property as an object property. Those probe issues were
corrected without production runtime changes. A disk-pressure staging attempt was
rerun after deduplicating byte-identical archived test payloads; files were retained.

## Upgrade behavior

Rebuild/install the complete currency package to receive the new runtime. Keep
released pack/series IDs stable. Saved active requirements/progress are retained;
new authored rewards/requirements generally apply to newly created quests. Phone
conversations start on acceptance. Source, build and artifact verification details
are in README.md, NEXUS_REVIEW.md and VALIDATION.md.
