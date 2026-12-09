# Coins — Currency Studio1.18.4 Beta

## Optional roll wrappers

Open **Coins**, select a denomination and scroll to **Roll wrappers (optional)**.

- **Perfect roll · selected denomination** uses the picture for that one coin value.
- **Mixed roll · this currency** is shared by all same-currency mixed rolls.
- **Browse** loads your square picture; **Clear** restores automatic generation.
  Automatic perfect wrappers show currency+value; automatic mixed wrappers show
  the currency. A mixed-currency roll retains the game's native wrapper.
- Both fields have live previews. Click a preview to open the zoom/save viewer.
- **Template** opens the saveable native512×512 UV guide. **View blank drawing
  canvas** opens a clean white512×512 PNG for drawing. Use the guide beside it.

Recommended image: **512×512 px,1:1**. Other square sizes are resized. Transparency
is composited onto white paper. The main visible side uses approximately rows
**37–352**; left/right image edges meet around the roll. Keep important text
inside the inset rectangle. The other regions are folds/ends; guide labels should
be removed before importing the artwork. Decorative coin ends still use their
Front/Back coin pictures. All coin values use the same roll-paper template.

Custom source pictures travel with Save project and package import/rebuilding.
The empty field uses automatic artwork. Rebuild/reinstall the complete package
to apply new pictures; no manual Lua editing is needed. Existing projects without
wrapper fields retain automatic generation. The native runtime is unchanged.

**Package contents** lists coins alongside banknotes when opening an installed
package, unpacked folder or ZIP. Each coin has its own Include checkbox and
Front/Back preview. Excluded designs are removed from the generated package;
the input package and its source pictures are preserved.

In **Quests**, currencies containing coins can also use **Coin collection**.
Choose **200–2,000 currency units** in steps of100, or Automatic amount. Required
denomination can be any included coin, a specific coin, or a randomized choice.
These are monetary goals, not coin-count goals. Shipments use the native game
generator, with genuine value covering the goal plus5–15%. Required return and
incoming containers are independent. Bill-only clean/dry/counterfeit validation
rules are not attached to coin quests because the stock rules reject all coins.

Bill story shipments for currencies containing coins include4–16 incidental
coins. The ordinary random cash generator keeps its stock chance of adding coin
filler; authored-currency filler is a small handful, separate from the main coin
order. The native random coin activity also receives currency-wide and specific
coin-denomination routes. Only included authored designs enter these routes.

Rebuild and reinstall the complete package to update its scripts, catalogue and
story plans. Keep currency IDs and chapter numbers stable to retain progression.
Unaccepted saved phone offers retain their shipment generators; invalid saved
shipment references are rebuilt before acceptance. Active/completed quests are
never issued a second shipment by that repair.

1. Create/select a currency, open **Coins**, and click **+ Coin**.
2. Enter its value, choose a shape, and load **Front** and **Back** pictures.
   Optional **Rim** artwork uses the shape's native edge template.
3. To add relief, load a grayscale **Height Front** image directly below Front,
   and/or **Height Back** below Back.1024×1024 is recommended, using the same
   alignment/canvas as the matching colour picture. White/light areas are raised;
   dark areas are recessed. A height image is optional for each side. Empty=flat.
4. **Generate heights from pictures**, above the pictures, estimates both height
   images from Front/Back. Review the grayscale results, replace them manually or
   Clear either one. Reflections/colours/shadows can cause false relief: it is a
   brightness approximation, not a measured scan or AI reconstruction.
5. **Relief strength / preview** adjusts strength, smoothing and whether light
   areas are raised/recessed. It shows Front/Back lighting previews. No input-type
   selector, atlas preparation, normal-map choice or technical format is required.
6. **Save project** copies all source pictures and height images into portable
   project assets. **Build** makes the required UV atlas and normal map itself,
   then creates the complete game package/folder and optional ZIP. Install through
   Studio with the game closed. Rebuild/reinstall the whole package after changes.

Generated heights are saved as ordinary grayscale images. A manually drawn image
can use midgray for the coin surface, lighter gray for raised digits/ornaments
and darker gray for recesses. PNG/TIFF grayscale supported;16bit heights currently
reduce to8bit for normal generation. Larger/nonsquare images are fitted without
stretching. Keep the same crop as Front/Back. Zoom by clicking any picture.

With both height fields empty a new coin keeps the flat artwork material.
The program generates game normals offline; there is no per-coin relief work in
Lua. Native geometry, bevels, thickness, collision and monetary behavior stay
unchanged; height changes lighting rather than displacing vertices.

Older projects and imported packages with finished normal/height atlases still
build and preserve those maps. The editor labels them Existing relief. Adding
separate height pictures replaces that saved relief; Clear removes the selected
height input. The earlier atlas/normal selector is no longer part of the UI.

The same coin material works on individual coins, both native pile emitters and
roll ends. Perfect rolls have denomination/currency labels; mixed denominations
within a currency share a common wrapper. Native rolls still hold20coins.
Monetary identity and composition/save processing stay native. Native coin
artwork can be replaced in USD/EUR/GBP/JPY without adding a duplicate currency.

Coins can coexist with banknotes, or form a coin-only currency. Up to64 authored
coin designs per package independently of64 banknote slots; exact pile reserve
selected once at build time. Ctrl+F6 previews authored coins in a loaded game.
T3 stays a banknote counter. Coin story quests support currency/denomination
requirements with amounts of 200–2,000; the native generator creates the money.
Rare shape names select geometry, not new collectible behavior. All15 native
shape guides/masks are available through View template / Save and included in
CashStudioData/App/CoinTemplate. Field/rim sizes and holes follow the chosen mesh.

UAH1992 test set: separate Front/Back and Height Front/Back pictures for1/2/5/10/
25/50kopecks plus a portable test project. Updated project uses the simple height
fields. Full UV atlases are retained as reference outputs; no need to upload them.
It is a coin-only test project, not the user's entire installed currency package.

## Stock coin sorter (1.18.5)

Use the normal currency button to select a native or authored coin currency.
The button and screen use the selected currency icon. There are four physical
outlets: an occupied outlet stays locked to its denomination until its full
20-coin roll is wrapped and ejected automatically. Only empty outlets can take
another denomination. This extension never mixes denominations or automatically
ejects partial rolls to free an outlet.

When all four outlets contain partial rolls, coins of other denominations return
through the native reject outlet unchanged. Collect them and feed them again as
outlets become available. The native input capacity remains 300 coins. Currencies
with more than four denominations are supported within this physical limit.
Intake, timers, monetary accounting, paper consumption and roll creation remain
native; Lua examines at most four outlet heads, without scanning coin piles.

Rebuild and reinstall your complete package with the game closed to update its
runtime. Installing the new editor alone does not patch an existing game mod.
