extends RefCounted
## The guns ready and the pack (Eric, 15 Dec: up to four ready on the mouse wheel, taking no room; a key to put the gun
## drawn in the backpack, where it takes room; a gun found with every hand full asks what to do), for the carrying part
## (carrying_test.gd), with the game's limits on:
##   - four hands (the game's carrying `slots`); a gun found with a hand free is taken and drawn;
##   - a gun found with every hand full opens a screen of three choices: the new one into the pack; the gun drawn into
##     the pack and the new one in its place on the wheel, drawn; the gun drawn laid down ahead and the new one in its
##     place; or, stepped away from (Esc), left lying, not asked again until the player has stepped off it and come back;
##   - B (PlayerStow) puts the gun drawn in the pack, its bulk counted, and leaves the hands empty, nothing drawn; not
##     with the pack full; the mouse wheel draws a ready gun again;
##   - a gun in the pack is taken out, ready and drawn, with no ammunition of its own, while a hand is free, and not with
##     every hand full; the inventory screen has its button.
## Done on a quiet floor, and the player put back. Ends with three guns ready and one in the pack, for the laying down
## that follows (carrying_test's).
class_name CarryingWeapons

var t: SelfTestPart
var pl: Player
var guns: Array = []               # weapon items that are a place's finds (a tier), not the game's own kit


func _init(part: SelfTestPart) -> void:
	t = part
	pl = part.pl
	var items: Dictionary = LM.defs.get("items", {})
	for id in items:
		if str(items[id].get("kind", "")) == "weapon" and int(items[id].get("tier", 0)) > 0:
			guns.append(str(id))


func run() -> void:
	if guns.size() < 8:
		t.say(false, "eight guns to find, for the hands and the pack (%d)" % guns.size())
		return
	var was := pl.global_position
	var spot := t.quiet_spot()
	if spot != Vector3.INF:
		pl.global_position = spot
		pl.rotation.y = 0.0
		await t.frames(3)
	pl.gear = []
	Game.haul.clear()
	await _free_hand()                               # (the order keeps room in a pack of 12 for each step)
	await _full_to_pack()
	await _stow()
	await _take_out()
	await _full_swap("pack", guns[5])
	await _full_swap("drop", guns[6])
	await _full_leave()
	Game.haul.erase(guns[4])                         # for the laying down: one gun in the pack (guns[3]) and three
	PlayerStow.put_away(pl.arms, pl.arms.in_hand())  # ready, so laying one of each down and taking both back up
	pl.equip(0)                                      # fills the hands without asking
	pl.global_position = was
	await t.frames(3)


## Four hands, three full: a gun found is taken into the fourth and drawn.
func _free_hand() -> void:
	pl.arms.weapons = [_w(0), _w(1), _w(2)]
	pl.equip(0)
	var n := _drop(guns[3])
	await t.frames(40)
	t.say(Carrying.slots(pl.gear) == 4 and not is_instance_valid(n) and pl.weapons == [_w(0), _w(1), _w(2), _w(3)] and pl.arms.in_hand() == _w(3),
		"four hands (%d): a gun found with one free (%s) is taken and drawn" % [Carrying.slots(pl.gear), _name(guns[3])])


## Every hand full: the screen asks, with four choices; the new one into the pack leaves the hands as they were.
func _full_to_pack() -> void:
	var n := _drop(guns[4])
	await t.frames(40)
	var asked: bool = Game.hud.in_panel() and Game.interaction.spec.get("options", []).size() == 3 and is_instance_valid(n)
	await Game.interaction.choose(_pick("full_to_pack"))
	await t.frames(3)
	t.say(asked and not Game.hud.in_panel() and not is_instance_valid(n) and int(Game.haul.get(guns[4], 0)) == 1 and pl.weapons.size() == 4
		and not pl.weapons.has(_w(4)) and pl.arms.in_hand() == _w(3),
		"every hand full, a gun found (%s) asks, with three choices; put in the pack, the hands stay as they were (pack %d of %d)" % [
			_name(guns[4]), Carrying.used(), Carrying.capacity(pl.gear)])


## The gun drawn into the pack, or laid down ahead ("drop"); the new one takes its place on the wheel, drawn.
func _full_swap(how: String, item: String) -> void:
	var old := pl.arms.in_hand()
	var old_item := PlayerDrop.item_for_weapon(old)
	var at := pl.weapons.find(old)
	var packed := int(Game.haul.get(old_item, 0))
	var n := _drop(item)
	await t.frames(40)
	var asked: bool = Game.hud.in_panel()
	await Game.interaction.choose(_pick("full_swap_pack" if how == "pack" else "full_swap_drop"))
	await t.frames(3)
	var wid := str(LM.defs["items"][item]["weapon"])
	var lying: Array = t.get_tree().get_nodes_in_group("pickups").filter(func(p: Node) -> bool:
		return is_instance_valid(p) and not p.is_queued_for_deletion() and p.d.get("dropped", false) and str(p.d.get("item", "")) == old_item)
	var went := int(Game.haul.get(old_item, 0)) == packed + 1 if how == "pack" else (lying.size() == 1 and int(Game.haul.get(old_item, 0)) == packed)
	t.say(asked and went and not is_instance_valid(n) and pl.weapons.size() == 4 and not pl.weapons.has(old) and pl.weapons.find(wid) == at
		and pl.arms.in_hand() == wid,
		"  or the %s drawn %s, and the %s in its place on the wheel (%d), drawn" % [
			_name(old_item), "goes into the pack" if how == "pack" else "is laid down ahead", _name(item), at + 1])
	for p in lying:
		p.queue_free()
	await t.frames(2)


## Stepped away from (Esc): the screen closes and the gun stays; not asked again while the player stands there, asked
## again once they have stepped off it and come back.
func _full_leave() -> void:
	var n := _drop(guns[7])
	await t.frames(40)
	Game.hud.close_panel()                           # Esc: every panel's "Step away"
	await t.frames(20)
	var left: bool = is_instance_valid(n) and not Game.hud.in_panel()
	var here := pl.global_position
	pl.global_position = here + Vector3(2.9, 0.05, 0)
	await t.frames(20)
	pl.global_position = here + Vector3(0, 0.05, 0)
	await t.frames(20)
	var again: bool = Game.hud.in_panel()
	if again:
		Game.hud.close_panel()
	t.say(left and again and is_instance_valid(n) and pl.weapons.size() == 4,
		"  stepped away from (Esc), it stays there and is not asked about again until the player steps off it and back")
	if is_instance_valid(n):
		n.queue_free()
	await t.frames(2)


## B: refused with the pack full; else the gun drawn goes in the pack (its bulk) and the hands are empty; the wheel
## draws a ready gun again.
func _stow() -> void:
	var held := pl.arms.in_hand()
	var item := PlayerDrop.item_for_weapon(held)
	var haul_was: Dictionary = Game.haul.duplicate()
	var filler := _treasure()
	Game.haul[filler] = ceili(float(Carrying.capacity(pl.gear)) / maxf(1.0, Carrying.bulk(filler)))
	var refused := not PlayerStow.stow(pl) and pl.arms.in_hand() == held
	Game.haul.erase(filler)
	var used := Carrying.used()
	var stowed := PlayerStow.stow(pl)
	var empty := pl.arms.in_hand() == "" and pl.weapon().is_empty() and pl.weapons.size() == 3 and not pl.weapons.has(held) \
		and int(Game.haul.get(item, 0)) == int(haul_was.get(item, 0)) + 1 and Carrying.used() == used + Carrying.bulk(item)
	var wheel := InputEventMouseButton.new()
	wheel.button_index = MOUSE_BUTTON_WHEEL_UP
	wheel.pressed = true
	Input.parse_input_event(wheel)
	await t.frames(3)
	t.say(refused and stowed and empty and pl.arms.in_hand() == pl.weapons[0],
		"B: with the pack full it stays in hand; else the %s goes in the pack (bulk %d) and the hands are empty; the wheel draws the %s" % [
			_name(item), Carrying.bulk(item), str(LM.get_def("weapons", pl.arms.in_hand()).get("name", ""))])


## Out of the pack: ready and drawn, no ammunition with it (the rounds held, carried and loaded, the same); with every
## hand full, refused; the inventory screen's button.
func _take_out() -> void:
	var item: String = guns[4]
	var ammo_was: Dictionary = pl.arms.rounds_held()
	Game.hud.show_inventory()
	await t.frames(2)
	var button := _on_screen(Game.hud.menu_fit(), str(LM.game.get("words", {}).get("take_out_button", "Take out: %s")) % _name(item))
	Game.hud.begin_play()
	await t.frames(2)
	var out := PlayerStow.take_out(pl, item)
	var ready := out and pl.arms.in_hand() == _w(4) and pl.weapons.size() == 4 and not Game.haul.has(item) and pl.arms.rounds_held() == ammo_was
	var refused := not PlayerStow.take_out(pl, guns[3]) and int(Game.haul.get(guns[3], 0)) == 1
	t.say(button and ready and refused,
		"  taken out of the pack (%s): ready and drawn, no ammunition with it; with every hand full, refused; the inventory has its button" % _name(item))


## The open screen's choice in those words (the game's, as far as their first blank); -1 if it is not offered.
func _pick(key: String) -> int:
	var head := str(LM.game.get("words", {}).get(key, key)).get_slice("%", 0)
	var opts: Array = Game.interaction.spec.get("options", []) if Game.hud.in_panel() else []
	for i in opts.size():
		if str(opts[i].get("label", "")).begins_with(head):
			return i
	return -1


func _w(i: int) -> String:
	return str(LM.defs["items"][guns[i]]["weapon"])


func _name(item: String) -> String:
	return str(LM.defs["items"][item].get("name", item))


func _treasure() -> String:
	var items: Dictionary = LM.defs.get("items", {})
	for id in items:
		if str(items[id].get("kind", "")) == "treasure" and int(items[id].get("bulk", 0)) > 0:
			return str(id)
	return ""


## One at the player's feet.
func _drop(item: String) -> Node3D:
	var n: Node3D = t.level.spawn_thing({"item": item, "level": t.storey(pl.global_position)}, t.level.cell_of(pl.global_position))
	n.global_position = pl.global_position + Vector3(0, 0.4, 0)
	return n


## Some label or button on the screen says that.
func _on_screen(root: Node, words: String) -> bool:
	if root == null:
		return false
	var todo: Array = [root]
	while not todo.is_empty():
		var c: Node = todo.pop_back()
		if (c is Label and (c as Label).text.contains(words)) or (c is Button and (c as Button).text.contains(words)):
			return true
		todo.append_array(c.get_children())
	return false
