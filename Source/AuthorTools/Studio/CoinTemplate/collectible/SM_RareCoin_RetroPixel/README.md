# RetroPixel / collectible

Native asset: `/Game/Art/Objects/CollectibleCoin/SM_RareCoin_RetroPixel.SM_RareCoin_RetroPixel`.

- Edit `front-art.png` and `back-art.png` on a **1024 x 1024** transparent canvas.
- Match the corresponding mask/guide; do not resize the coin within the canvas.
- Both images are viewed from outside: top is +Y. Front is +Z, back is -Z. The composer handles back mirroring.
- The exact silhouette/centre hole is in the masks. Grey artwork is a blank, not a finished coin.
- Native UV atlas: **2048 x 2048**, top-left origin, V down. Face detail occupies roughly a quarter of its width on ordinary models.
- Optional edge/bevel artwork goes in `rim-art.png` using `atlas-rim-mask.png`.
- `atlas-guide.png` includes a 200 px header above the UV canvas; do not use it as a texture. `atlas-wireframe.png` is an exact-size transparent overlay.
- All 4 native LODs were decoded. Composition uses the exact LOD0 triangles. Lower LODs may move UVs slightly, including outside 0..1: final material baking needs seam padding/addressing checks.
- Studio1.18 builds the native monetary coin, colour material, loose-pile renderer and roll artwork from these drawing inputs. Rebuild the complete mod to apply changes.

Independent face UVs: **yes**. Shared face coverage: 0.08%.
