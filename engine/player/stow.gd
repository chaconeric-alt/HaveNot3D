extends RefCounted
## PlayerStow - guns between the hands and the pack (Eric, 15 Dec: "There should be a key to place a selected weapon in
## the backpack, leaving the character disarmed. A weapon explicitly put in the backpack takes up inventory space").
## B (`stow`) puts the gun drawn into the pack as its item (PlayerDrop.item_for_weapon), taking that item's bulk, and
## leaves the hands empty; the guns still ready stay on the wheel, and the wheel or 1 to 9 draws one. What its magazine
## held goes back to the ammunition carried (put_away). The inventory screen (I) takes a gun out of the
## pack again while a hand is free: ready and drawn, with only the ammunition carried. A gun's fitting and its pair go
## with it, as they are the gun's (PlayerFittings). Not in a safe place: in the bunker B is decorating.
class_name PlayerStow


## B: the gun drawn into the pack. False (and said why) with the hands empty, a gun with no item to pack, or no room.
static func stow(pl: Player) -> bool:
	if pl.safe():
		return false
	var wid := pl.arms.in_hand()
	if wid == "":
		Game.say(PlayerStow._words("stow_none", "Nothing in hand to put away."), "info")
		return false
	var item := PlayerDrop.item_for_weapon(wid)
	var name := str(LM.get_def("weapons", wid).get("name", wid))
	if item == "":
		Game.say(PlayerStow._words("stow_cannot", "The %s does not go in the pack.") % name, "warn")
		return false
	if not PlayerStow.room_for(pl, item):
		Game.say(PlayerStow._words("stow_full", "No room in the pack for the %s.") % name, "warn")
		LM.sound("denied")
		return false
	PlayerStow.pack(pl, wid, item)
	Game.say(PlayerStow._words("stow_done", "%s: in the pack. Hands empty.") % name, "info")
	return true


## That gun out of the hands and into the pack (its item, once): the room is the caller's to have checked.
static func pack(pl: Player, wid: String, item: String) -> void:
	PlayerStow.put_away(pl.arms, wid)
	Game.haul[item] = int(Game.haul.get(item, 0)) + 1
	LM.sound("pickup")
	Game.changed.emit()


## A gun no longer ready (into the pack, or laid down): what its magazine held goes back to the ammunition carried; the
## hands are left empty if it was the one drawn, and another drawn stays drawn.
static func put_away(arms: PlayerWeapons, wid: String) -> void:
	var i := arms.weapons.find(wid)
	if i < 0:
		return
	var held := arms.in_hand()
	if arms.mags.loaded.has(wid):
		var w := LM.get_def("weapons", wid)
		if w.get("ammo") != null:
			arms.ammo[w["ammo"]] = int(arms.ammo.get(w["ammo"], 0)) + int(arms.mags.loaded[wid]) * int(w.get("per_shot", 1))
		arms.mags.loaded.erase(wid)
	arms.weapons.remove_at(i)
	if held == wid:
		arms.disarm()
	else:
		arms.current = arms.weapons.find(held)
		Game.changed.emit()


## There is room in the pack for that item (its bulk): always, in a game that counts no bulk.
static func room_for(pl: Player, item: String) -> bool:
	return Carrying.used() + Carrying.bulk(item) <= Carrying.capacity(pl.gear)


## The guns in the pack that can be taken out: an item of kind weapon, its gun not already ready.
static func in_pack(pl: Player) -> Array:
	var out: Array = []
	for id in Game.haul:
		var it: Dictionary = LM.defs.get("items", {}).get(str(id), {})
		if str(it.get("kind", "")) == "weapon" and int(Game.haul[id]) > 0 and not pl.weapons.has(str(it.get("weapon", ""))):
			out.append(str(id))
	return out


## Out of the pack, ready and drawn. False (and said why) with every hand full.
static func take_out(pl: Player, item: String) -> bool:
	var wid := str(LM.defs.get("items", {}).get(item, {}).get("weapon", ""))
	if wid == "" or int(Game.haul.get(item, 0)) <= 0 or pl.weapons.has(wid):
		return false
	if pl.weapons.size() >= Carrying.slots(pl.gear):
		Game.say(PlayerStow._words("take_out_full", "Every hand is full: put one in the pack first (B)."), "warn")
		LM.sound("denied")
		return false
	Game.haul[item] = int(Game.haul[item]) - 1
	if int(Game.haul[item]) <= 0:
		Game.haul.erase(item)
	pl.arms.give_weapon(wid, -1, false)
	Game.say(PlayerStow._words("take_out_done", "%s: ready.") % str(LM.get_def("weapons", wid).get("name", wid)), "key")
	LM.sound("pickup")
	return true


## The inventory screen's buttons: take each gun in the pack out (the screen is drawn again after each).
static func buttons(pl: Player, style: HudStyle, again: Callable) -> Array:
	var out: Array = []
	for item in PlayerStow.in_pack(pl):
		var label := PlayerStow._words("take_out_button", "Take out: %s") % str(LM.defs["items"][item].get("name", item))
		out.append(style.button(label, func() -> void:
			PlayerStow.take_out(pl, item)
			again.call()))
	return out


static func _words(key: String, fallback: String) -> String:
	return str(LM.game.get("words", {}).get(key, fallback))
