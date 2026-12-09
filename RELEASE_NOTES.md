# Currency Studio 1.19.0 Beta — quest editor

Changes since **1.18.7 Beta**. Framework **0.12.0-alpha**.

- Custom Darknet client names and optional PNG portraits for each currency's story chain.
- Optionally use that client for random money jobs in the currency, even with its story chain disabled.
- Author phone conversations: client/player messages, selectable replies, nested branches and End chat. Accepting a story quest starts its conversation in the native Messenger.
- Set chapter titles, crypto/reputation rewards and multiple specific banknote amount requirements. Automatic generation and previous chapter unlocks remain available.
- Preserve custom titles and conversations for coin chapters. Keep quest/client controls accessible without duplicate overlapping switches.
- Refresh all 17 runtime Lua files together when rebuilding older packages; portable projects and imported client portraits are supported.

## Upgrade

Extract the standalone ZIP into a fresh folder, keeping all accompanying files.
Open your complete installed package/project in Studio, rebuild it and install the
complete output with the game closed. Existing saved quest IDs/progress are kept;
new requirements/rewards generally apply to newly created quests. A chat starts
when its quest is accepted. Do not rename released pack IDs/currency series.

Focused source/editor, compiled EXE and native smoke tests passed, including five
delivery variants, selected clients, phone reply branching and cold reload of
active progress, an available coin offer and a pending chat. No full game/stress
suite or complete play-through of every possible authored conversation was run.

See docs/QUEST-EDITOR.md, README.md and NEXUS_REVIEW.md for use/build/review details.
