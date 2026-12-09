# Native coin drawing templates

15 native shapes (7 ordinary, 8 collectible). Choose a shape in Coins, then
View template / Save. Front/back source canvases:1024 x1024, native atlas/rim:2048
x2048. Keep contours/holes clear; both sides are drawn viewed from outside.
The composer handles the back orientation. Side pictures may be larger and are
fitted to the1024 canvas. Rim images use the square native UV atlas layout.

atlas-contours.png is the exact-size2048 drawing reference: white areas are used,
grey is unused; teal is front, gold back, purple rim/bevel. atlas-wireframe.png is
an exact-size transparent triangle overlay. atlas-guide.png includes an extra200px
heading and is a labelled reference, not an importable texture.

Studio1.18 builds native monetary coins from these templates. RGB artwork is
mapped through the native coin shader with neutral Normal/AOC inputs. Individual
coins, loose native piles and roll ends use the same design. Projection was
verified with readable text in the native left-handed camera (+Z front).
