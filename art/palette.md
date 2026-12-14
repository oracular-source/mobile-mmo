# Palette

Dark 2D pixel art. Keep new art inside this palette so hand-made and generated sprites match. Add a color only when a new material truly needs it, and record it here.

| Key | Hex | Use |
| --- | --- | --- |
| k | #0b0a0f | Outline (every sprite has a black outline) |
| n | #3f6b3a | Druid robe |
| N | #2a4a28 | Druid robe shadow, hood |
| o | #6e4a2a | Wood, staff, leather |
| s | #d9a77c | Skin |
| y | #c9a227 | Gold trim |
| m | #7dffa6 | Nature magic glow |
| M | #e6ffee | Glow highlight |
| z | #6f8a5a | Undead skin |
| Z | #4d6640 | Undead skin shadow |
| r | #4a3b33 | Rags |
| e | #ff3b30 | Monster eyes |
| a | #6b6470 | Rat fur |
| A | #8d8692 | Rat fur highlight |
| c | #3b4a6b | Beetle shell |
| C | #6a82b0 | Beetle shell highlight |
| w | #cfc8b2 | Bone |

Death soul (owner picked take B "echo of you", Nov 29; `SOUL_PAL` in `js/data/sprites.js`). One colour for everyone, no black
outline: the deep blue is its edge.

| Key | Hex | Use |
| --- | --- | --- |
| d | #34568c | Soul edge (deep blue, in place of the black outline) |
| b | #6ea0de | Soul mid |
| l | #b0d8ff | Soul light |
| w | #f0faff | Soul core |

Environment: grass #242c20, road #4a3e32, water #16242e, stone wall #3a3343, mortar #15131a, tree canopy #223020 / #3a4d33, gravestone #6b6470.
UI: health #b3302f, mana #3b6fd1, XP #c9a227, target ring #ffcc33.

Malrec finale (v0.303, `MFIN_FX` in `js/data/malrec_finale_fx.js`). Demon souls reuse Malrec's reds (#3a0e0c edge, #5a1418,
#8a1e24, #ff5a2a core, #2c1420 smoke) plus each boss's own tint colours. The watching eye adds:

| Key | Hex | Use |
| --- | --- | --- |
| f | #3a1418 | Eye flesh rim, nerve strands |
| F | #5a2228 | Eye flesh lit |
| w / W | #b8ae90 / #d8d0b4 | Eye white (dirty) / lit |
| s | #7e7262 | Eye white shade |
| i / o | #c8301c / #5a1010 | Iris / its dark ring |
| N | #6a2a2e | Nerve strand lit |
| lid | #4a1a1e | Eyelid when it blinks |
| shape | #14060a | The dark shape a soul wraps into |

## App icon extras (Dec 13, Oren's Eye icon R3b)
- `#d8a090` dirty pink: the bloodshot rim of Malrec's eye on the icon
- `#7a1a1c` dark vein red: the 2 px vein roots on the icon's eye
