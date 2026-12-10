# Adaptive pile rendering

The shared library supports independent startup palettes of4–128 positions for
bills and coins, rounded up to a multiple of4. Register currencies during startup.
Loose banknote piles use two renderers. To upgrade an older mod, open the complete
package/project, rebuild and install with the game closed. See RELEASE_NOTES.md.

# Currency Studio 1.20.0 Beta

Create/import a project or open an existing package. For coins, select a native
shape and Front/Back/Rim pictures; optional Height Front/Back adds relief.
Under Coins → Roll wrappers (optional), choose a perfect-roll wrapper for the
selected denomination and/or a common same-currency mixed-roll wrapper. Preview,
zoom/save, native 512 × 512 drawing templates and a blank canvas are included.
Leave empty or Clear to use automatic wrappers. See COINS.md for the UV layout.

Review Package contents, build the complete mod, then install with the game closed.
Keep stable currency IDs and chapter numbers. Do not overlay partial framework
containers. Keep the complete application folder together. Project/settings/temp
files stay in CashStudioData beside the EXE. No Python is needed to run this build.

Stock coin sorter: use the normal currency button. Only empty outlets change
denomination; occupied outlets emit full 20-coin rolls. With four occupied outlets,
other denominations are returned for a later pass. See COINS.md.

Compatibility: rebuild your complete currency package for this runtime update.
Do not combine different packs with the same currency ID. Existing UAH1992 and
More Currencies UAH collide; disable one. New series may use a unique code such
as UAH92. Saved money/quests are not automatically migrated when codes change.

Optional Series separates new sets with the same code (UAH + 1992 => UAH_1992).
Set it before publishing. Empty Series/imported packs preserve existing identities.
No automatic saved-money or quest migration is performed. See CURRENCY-SERIES.md.

Quests: add a Darknet client/portrait, optionally use it for random money jobs.
Select a chapter to edit title, rewards, denomination amounts and phone chat.
Replies can branch; End chat stops a route. See QUEST-EDITOR.md.
