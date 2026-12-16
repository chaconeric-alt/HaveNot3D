extends RefCounted
## PlayerDrop - laying things down to clear space (Eric's playtesters, 14 Dec: "Players should be allowed to drop items
## from their backpack ... Same with weapons if they choose to"). From the inventory screen (I), one at a time: a weapon
## in hand (not the last: something to fight with is kept; its loaded rounds go back to the pack first, as a gun checked
## at Port Liberty's does), gear worn or in the pack, a treasure (its worth goes out of the run's credits with it, as it
## came in with it), a weapon or a fitting in the pack. Keys, passes, quest things, doses and med packs are not laid
## down. It lies on the floor a metre in front, at rest, a thing made in play (the level's memory keeps it), and is
## taken up again as anything lying there is. SPEC.md 5.17.
class_name PlayerDrop

const AHEAD := 1.0                 # metres in front of the player it is laid down
const KINDS := ["treasure", "gear", "weapon", "fitting"]      # what of the pack can be laid down


## What can be laid down now: [{"id": item id, "from": "hand" | "worn" | "pack", "name": its name}], in hand first.
static func droppable(pl: Player) -> Array:
	var out: Array = []
	if pl.weapons.size() > 1:
		for w in pl.weapons:
			var it := PlayerDrop.item_for_weapon(str(w))
			if it != "":
				out.append({"id": it, "weapon": str(w), "from": "hand", "name": str(LM.get_def("weapons", str(w)).get("name", w))})
	for g in pl.gear:
		out.append({"id": str(g), "from": "worn", "name": PlayerDrop._name(str(g))})
	for id in Game.haul:
		var d: Dictionary = LM.defs.get("items", {}).get(str(id), {})
		if int(Game.haul[id]) > 0 and KINDS.has(str(d.get("kind", "treasure"))):
			out.append({"id": str(id), "from": "pack", "name": PlayerDrop._name(str(id))})
	return out


## The item that is this weapon lying about: the item of that id, else the first whose "weapon" it is; "" for none.
static func item_for_weapon(w: String) -> String:
	var items: Dictionary = LM.defs.get("items", {})
	if items.has(w) and str(items[w].get("weapon", "")) == w:
		return w
	for id in items:
		if str(items[id].get("weapon", "")) == w:
			return str(id)
	return ""


## Lay one down; false (and said why) when there is no room in front.
static func drop(pl: Player, what: Dictionary) -> bool:
	var lv: Level = pl.level
	var fwd := -pl.cam.global_transform.basis.z
	fwd.y = 0.0
	fwd = fwd.normalized() if fwd.length() > 0.01 else Vector3(0, 0, -1)
	var at := pl.global_position + fwd * AHEAD
	var c := lv.cell_of(at)
	if not lv.los(pl.global_position + Vector3(0, 0.5, 0), at + Vector3(0, 0.5, 0)) or not lv.is_open(c.x, c.y, lv.floor_of(at)) \
			or lv.ld.drops.is_drop(c.x, c.y, lv.floor_of(at)):      # (not over the edge of open sky)
		at = pl.global_position                      # no room ahead: at their feet
		c = lv.cell_of(at)
	at.y = lv.floor_y(at)
	match str(what.get("from", "")):
		"hand":
			if pl.weapons.size() <= 1:
				Game.say(PlayerDrop._words("drop_last", "You keep your last weapon."), "info")
				return false
			PlayerStow.put_away(pl.arms, str(what["weapon"]))     # its loaded rounds back into the ammunition carried
			if pl.arms.in_hand() == "":               # the one drawn laid down: the first still ready is drawn
				pl.arms.equip(0)
		"worn":
			pl.gear.erase(str(what["id"]))
			var d: Dictionary = LM.defs["items"].get(str(what["id"]), {})
			if d.get("armor") is Dictionary:             # the armour comes off with it
				pl.armor = minf(pl.armor, 0.0)
		_:
			var id := str(what["id"])
			var d2: Dictionary = LM.defs["items"].get(id, {})
			Game.haul[id] = int(Game.haul.get(id, 0)) - 1
			if int(Game.haul[id]) <= 0:
				Game.haul.erase(id)
			if str(d2.get("kind", "treasure")) == "treasure":
				Game.add_credits(-int(d2.get("value", 10)))
	var n := lv.spawn_thing({"item": str(what["id"]), "rest": true, "dropped": true}, c)
	if n != null:
		n.global_position = at
	Game.say(PlayerDrop._words("drop_done", "%s: laid down.") % str(what.get("name", what["id"])), "info")
	Events.emit("item.dropped", {"item": str(what["id"]), "from": str(what.get("from", "")),
		"at": [snappedf(at.x, 0.01), snappedf(at.z, 0.01)]})
	Game.changed.emit()
	return true


## The inventory screen's buttons: lay each thing down, one at a time (the screen is drawn again after each).
static func buttons(pl: Player, style: HudStyle, again: Callable) -> Array:
	var out: Array = []
	for what in PlayerDrop.droppable(pl):
		var label := PlayerDrop._words("drop_button", "Lay down: %s") % str(what["name"])
		out.append(style.button(label, func() -> void:
			PlayerDrop.drop(pl, what)
			again.call()))
	return out


static func _name(id: String) -> String:
	return str(LM.defs.get("items", {}).get(id, {}).get("name", id))


static func _words(key: String, fallback: String) -> String:
	return str(LM.game.get("words", {}).get(key, fallback))
