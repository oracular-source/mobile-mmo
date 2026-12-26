class_name HelpWords
extends RefCounted
## The Help page (index.html paneHelp), with things where they stand in the Godot version. [first words (white), the rest].

const LINES := [
	["Move:", "drag anywhere to steer. Settings > Movement also has Tap to walk and Hold to walk."],
	["Fight:", "tap an enemy to target it. Your 8 spells sit in the grid at the bottom right; the top-left one is your main attack. Back and Next above the grid switch targets."],
	["Pick next and Auto", "(tap the sword at the bottom right): Pick next selects the next monster fighting you when your target dies (tap again for Pick + hit, which also attacks it; again for off); Auto keeps casting your main attack so your thumb is free to move."],
	"Spells with a cast time need you to stand still. A spell tapped while another is casting is queued (gold ring and a Next chip).",
	["Rest:", "no potions. Health and mana come back fast out of combat, faster with Sit (left side). Pet classes also get Attack and Back off there."],
	"Higher-level enemies resist more and shake off roots, snares and stuns sooner. Pulled too many? Run back to the guards.",
	["The Seeing Stone", "under your frame shows your quest. It flashes when there's something to turn in; tap it any time for quests, orbs and dust."],
	["Your frame", "(top left) opens gear, bags and the journal. Loot goes straight to your bags."],
	["Chat log", "(tap the sword at the bottom right) shows the full chat history. Menu (the three lines beside it) has your spells, bags, map, quests, group and settings."],
	["Spells on your bar:", "Menu > Spells. Tap a spell, then tap a slot (or drag it across)."],
	["Where to go:", "the crossroads (levels 1–3), the rat tunnel under the sinkhole, then the Sunken Graveyard to the west and its crypt."],
]
# On a computer these stand elsewhere: line number -> what it says there.
const ON_PC := {
	0: ["Move:", "W A S D or the arrow keys, or drag with the mouse. Settings > Movement also has Tap to walk and Hold to walk."],
	1: ["Fight:", "tap an enemy to target it, or press Tab. Your 8 spells are along the bottom, on keys 1 to 8; the first is your main attack. Point at one to see what it does."],
	2: ["Pick next and Auto", "(the sword left of your spells): Pick next selects the next monster fighting you when your target dies (tap again for Pick + hit, which also attacks it; again for off); Auto keeps casting your main attack."],
	4: ["Rest:", "no potions. Health and mana come back fast out of combat, faster with Sit (Z). Pet classes also get Attack and Back off beside it."],
	7: ["Your frame", "(top left, or B) opens gear, bags and the journal. Loot goes straight to your bags. Right-click gear to wear it."],
	8: ["Chat log", "(the sword left of your spells) shows the full chat history. Menu (the three lines by the minimap) has your spells, bags, map, quests, group and settings."],
}


static func lines() -> Array:
	var out := LINES.duplicate()
	if Pc.on:
		for i: int in ON_PC:
			out[i] = ON_PC[i]
	return out
