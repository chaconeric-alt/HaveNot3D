extends RefCounted
## PlayerHandsFull - a gun found with every hand full (Eric, 15 Dec: "If they do have 4 weapons ready they should get a
## screen with the option to: Select the new weapon and place the existing one in the backpack (if there is space);
## Drop the existing weapon and replace it with the new one; Place the new one in the backpack if there is space").
## A panel on the pickup (the world waits while it is open). "The existing one" is the gun drawn: the new one takes its
## place on the wheel and is drawn. A choice that needs room in the pack is offered only while there is room; Esc (every
## panel's "Step away") leaves the gun lying there, not offered again until the player has stepped off it (Pickup). Its
## words are the game's (`full_*`).
class_name PlayerHandsFull


## The panel for pickup `p`: a gun not carried, every hand full.
static func offer(pl: Player, p: Pickup) -> void:
	var new_item := str(p.d.get("item", ""))
	var new_name := str(p.d.get("name", new_item))
	var old_w := pl.arms.in_hand()
	var old_item := PlayerDrop.item_for_weapon(old_w) if old_w != "" else ""
	var old_name := str(LM.get_def("weapons", old_w).get("name", old_w))
	var opts: Array = []
	if old_item != "" and PlayerStow.room_for(pl, old_item):
		opts.append({"label": PlayerHandsFull._w("full_swap_pack", "Take the %s; put your %s in the pack") % [new_name, old_name],
			"do": PlayerHandsFull.swap.bind(pl, p, "pack"), "close": true})
	if old_item != "":
		opts.append({"label": PlayerHandsFull._w("full_swap_drop", "Drop your %s; take the %s") % [old_name, new_name],
			"do": PlayerHandsFull.swap.bind(pl, p, "drop"), "close": true})
	if PlayerStow.room_for(pl, new_item):
		opts.append({"label": PlayerHandsFull._w("full_to_pack", "Put the %s in the pack") % new_name,
			"do": p.take_into_pack, "close": true})
	var text := PlayerHandsFull._w("full_text", "Every hand is full. Pack: %d of %d.") % [Carrying.used(), Carrying.capacity(pl.gear)]
	if old_w != "":
		text += "\n" + PlayerHandsFull._w("full_in_hand", "In hand: %s.") % old_name
	Game.hud.open_panel(p, {"kicker": PlayerHandsFull._w("full_kicker", "FOUND"), "title": new_name.to_upper(), "text": text,
		"options": opts})


## The gun drawn put in the pack ("pack") or laid down in front ("drop"), and the new one taken in its place, drawn.
static func swap(pl: Player, p: Pickup, how: String) -> void:
	var old_w := pl.arms.in_hand()
	var at := pl.weapons.find(old_w)
	var old_item := PlayerDrop.item_for_weapon(old_w)
	if old_w == "" or old_item == "" or not is_instance_valid(p):
		return
	if how == "pack":
		PlayerStow.pack(pl, old_w, old_item)
	elif not PlayerDrop.drop(pl, {"id": old_item, "weapon": old_w, "from": "hand",
			"name": str(LM.get_def("weapons", old_w).get("name", old_w))}):
		return
	p.take_in_hand(at)


static func _w(key: String, fallback: String) -> String:
	return str(LM.game.get("words", {}).get(key, fallback))
