# Quest editor

In **Quests**, enable a currency's story chain and set its length. The first
chapter uses an entry level; later chapters unlock after the previous one, with
optional manual level overrides. Select a chapter in Generated chapters.

- **Add/Edit Darknet client** sets a name and optional PNG portrait. **Use for
  random quests** applies this client to generated money jobs for the currency;
  it also works when the story chain is disabled. **Use game client** clears it.
- **Quest title** and **Apply title** set a title; blank restores the generated
  title. **Crypto/Reputation reward** accept whole values, including zero; blank
  uses the generated reward.
- The Amount/Denomination table supports automatic amounts, any/random notes or
  a specific denomination. Multiple banknote rows each need a denomination and
  an amount divisible by it. Pack/block requirements must also be divisible by
  100/1000 bills. Each denomination appears once; multi-row total is at most
  350,000. Automatic banknote amounts remain5,000–350,000 with ascending chain
  bands; coin chapters remain200–2,000. Coin chapters use one any/specific coin
  requirement. Hand-entered single banknote amounts can override automatic bands.
- **Add/Edit phone chat** opens a conversation tree. Start with a client message;
  add messages or a player choice and replies. Expand each reply to add a nested
  branch. After the branch the conversation resumes below the choice; **End chat**
  stops that route. Save chat, or Remove chat to return to standard behavior.

Accepting a story quest starts its chart in the native phone Messenger with its
client. This does not replace the phone application or require another mod.
Incoming shipments still use the native generator, with required genuine money
plus5–15% and optional contamination/extras. Multiple goals use native objectives;
clean mixed return containers can satisfy their corresponding denomination rules.

Save project copies portrait references into portable project assets. Builds
include resized portraits and generated native chat resources. ZIP imports retain
packaged portraits; rebuilding refreshes all runtime modules together.

Keep released pack IDs and series stable. Existing saved quests retain their
identities and progress; authoring different requirements/rewards does not replace
an active quest. New phone chats start on acceptance. A saved pending chat and an
unaccepted offer survive reload; missing shipment generators are repaired before
acceptance. Always rebuild/install your complete currency package with the game
closed to receive the new runtime.

## Focused checks

After resource preparation run `Tools/test_currency_series.py`, then
`Tools/test_quest_authoring.py`. After compiling run
`Tools/test_quest_authoring_exe.py`. Fixtures are generated; results/screenshots
stay under ignored Build. The tests cover settings/Lua serialization, portraits,
requirements, coin titles/chats, dialogs, save/reopen and old ZIP module refresh.
Compiled checks block external Python and compare all emitted Lua files.

Private native smoke checks additionally cover five delivery variants, clients,
portrait, an actual generated random job, phone reply branching, active objective
progress and pending-chat/coin-offer cold reload. They are focused checks, not a
full game/stress suite or an exhaustive play-through of every conversation route.
