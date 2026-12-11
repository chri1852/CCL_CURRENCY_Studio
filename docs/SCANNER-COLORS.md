# Scanner icon colors

Set Scanner band color and Scanner background color on a banknote or coin.
Choose a color, enter #RRGGBB, or Clear to use the game default.

The native scanner aggregates regular and collectible banknotes by denomination.
Their scanner colors are shared: editing either version updates both. With older
conflicting data, the regular setting wins per field and a collectible setting
fills only missing fields. Coin colors remain separate from banknote colors.

Colors survive project save/load, package rebuilding and imports. Invalid values
are rejected during preflight, before any output is staged. Mixed bill/coin tags
are displayed as separate rows; the list is grouped by currency, bills then coins,
with denominations descending. This does not change money values or pile visuals.

Focused source check after preparing resources:
`python -B Tools/test_scanner_colors.py`. The test uses generated artwork and
Tk controls; it never installs a game mod or modifies a save.
