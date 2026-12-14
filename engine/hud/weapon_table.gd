extends RefCounted
## WeaponTable - weapons' stat cards side by side (WeaponStats), the first the one the others are compared with: each
## number the others have better than it green, worse red (Eric, 13 Dec: "so a player can make comparisons between
## weapons"; Borderlands' cards). Drawn on the weapons screen (HudScreens.weapons: from the inventory, I, and from the
## bunker's rack).
class_name WeaponTable

const BETTER := Color(0.55, 0.95, 0.55)
const WORSE := Color(1.0, 0.5, 0.45)
const PLAIN := Color(0.92, 0.92, 0.9)
const LABEL := Color(0.7, 0.75, 0.78)


## The table for those weapons (ids), the first compared with: what the player holds of each ammunition and wears, and
## each gun as it is (`as_is`: id -> its def with a box magazine or as a pair; PlayerFittings).
static func make(style: HudStyle, ids: Array, ammo: Dictionary, gear: Array, as_is: Dictionary = {}) -> GridContainer:
	var g := GridContainer.new()
	g.columns = ids.size() + 1
	g.add_theme_constant_override("h_separation", 28)
	g.add_theme_constant_override("v_separation", 4)
	var cards: Array = ids.map(func(id: Variant) -> Array: return WeaponStats.rows(str(id), ammo, gear, as_is.get(id, {})))
	g.add_child(style.label("", 18, LABEL))
	for id in ids:
		g.add_child(style.label(str(LM.get_def("weapons", str(id)).get("name", id)), 20, style.accent))
	if cards.is_empty():
		return g
	for r in (cards[0] as Array).size():
		g.add_child(style.label(WeaponStats.label(str(cards[0][r]["key"])), 16, LABEL))
		for c in ids.size():
			var row: Dictionary = cards[c][r]
			var b := WeaponStats.better(row, cards[0][r]) if c > 0 else 0
			g.add_child(style.label(str(row["text"]), 16, BETTER if b > 0 else (WORSE if b < 0 else PLAIN)))
	return g
