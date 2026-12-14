"""Shared palette and rules for the item pictures (IC1, Art 2, Dec 13).
RULES every icon follows (so the set reads as one family):
- 16 x 16 grid, one character per pixel, '.' = see-through. Keep a 1-pixel empty margin round the edge (draw inside 14 x 14).
- 1-pixel black outline ('k') round every shape; inner lines only where a part changes (blade/hilt, strap/body).
- Light from the TOP-LEFT: lightest letter on top/left edges, darkest on bottom/right. 3 shades per material, no more.
- Long items (weapons, spear, staff, bow) lie on the diagonal: grip bottom-left, tip top-right, like the game's bag mock.
- Draw the 2-3 shapes that make the thing recognisable, big; no tiny detail that vanishes at 48 px on a phone.
- Rarity is NOT baked in: the slot's border shows it (white/green/blue/pink). Plain, believable materials only.
- Colours: only the letters below."""
PAL = {
 'k':'#0b0a0f',                                   # outline
 'W':'#eceaf2','I':'#a8a6b4','i':'#6e6a7a','j':'#44404e',   # iron/steel: shine, light, mid, dark
 'Y':'#b08858','y':'#7a5a3a','u':'#4a3424',                 # wood
 'L':'#b07a50','l':'#7a5034','d':'#4a301f',                 # leather / hide
 'C':'#ddd5c2','c':'#a39c8a','x':'#6a6458',                 # cloth (undyed)
 'G':'#f0d070','g':'#c9a227','o':'#7a5a1a',                 # gold / brass
 'B':'#e8e0cf','b':'#b9b0a0','n':'#857c6e',                 # bone
 'R':'#d0383a','r':'#8a1e26','q':'#4e0e14',                 # red (dyed cloth, blood)
 'M':'#8aae52','m':'#557040','v':'#2e4226',                 # green (moss, leaves)
 'T':'#b8f4f0','t':'#5ac8c0','z':'#24606a',                 # orb cyan glow
 'P':'#b08aff','p':'#6a4ab0','h':'#2e2050',                 # purple (arcane, gems)
 'E':'#ffd070','e':'#ff8a3a','a':'#a8321a',                 # ember / fire
 'F':'#b4b6bc','f':'#7a7c84','w':'#4a4c54',                 # grey fur / stone
 'S':'#e0a0a0','s':'#a86a66',                               # flesh / pink
 'D':'#2a2630','A':'#5a5466',                                # dark cloth / shadow purple-grey
}
EXAMPLE_SWORD = [
 '................',
 '.............kk.',
 '............kWIk',
 '...........kWIk.',
 '..........kWIk..',
 '.........kWIk...',
 '........kWIk....',
 '...kk..kWIk.....',
 '...kgk.kIik.....',
 '....kgkIik......',
 '.....kgok.......',
 '....kykgok......',
 '...kyuk.kgk.....',
 '..kyuk...kk.....',
 '.kGuk...........',
 '..kk............',
]
