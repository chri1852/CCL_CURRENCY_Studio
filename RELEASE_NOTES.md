# Currency Studio 1.18.4 Beta — custom coin roll wrappers

Changes since **1.18.3 Beta**. Framework **0.11.2-alpha**.

- Add a custom **perfect-roll wrapper for each coin denomination** and a shared **mixed-roll wrapper for the currency** under Coins → Roll wrappers (optional).
- Live previews with click-to-zoom and saving. View/save a **512 × 512 native UV drawing guide** with the paper band, seam and folded regions marked, or a clean blank canvas.
- Square images are resized automatically; transparency is placed on white paper. Coin ends keep their coin artwork. The common wrapper applies to mixed denominations of one currency.
- Empty fields or **Clear** retain the existing automatic wrapper. Existing packages continue to use automatic generation until artwork is assigned.
- Project saving, portable paths, folder/ZIP import and rebuilding preserve the original custom wrapper pictures. Clearing removes obsolete wrapper source files from the newly built package.
- Native monetary accounting, 20-coin rolls and all 15 Lua runtime files are unchanged from 1.18.3.

## Upgrade

Extract the complete new Studio folder and keep CurrencyStudio.exe, DLLs, CashStudioData and Documents together. Open your existing project or package, assign optional wrapper pictures, then rebuild and install the complete mod with the game closed. Updating Studio alone does not change installed artwork. The public distribution contains an empty core, without personal currencies or pictures.

## Focused verification

Checked per-denomination and shared wrappers, automatic fallback, native UV guide, square/alpha handling, previews, currency/coin switching, portable saving, import/rebuild and Clear cleanup. The actual compiled EXE exported guide/blank templates and built matching wrapper resources with external Python blocked. Existing 15-shape, optional-height and banknote compiled regressions passed.

A focused private-game run verified custom perfect, custom mixed and automatic rolls, their actual material textures, 20-coin contents and restoration from the native pool; screenshots were reviewed and the game exited cleanly. The unchanged runtime retains the 1.18.3 native coin/story and saved-phone evidence. A full automated game release suite was not run. See VALIDATION.md and NEXUS_REVIEW.md for scope, build steps and artifact hashes.
