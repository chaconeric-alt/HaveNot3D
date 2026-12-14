extends RefCounted
## HomeVault - everything the bunker has kept, as a list to take things from (the weapons plan, step 3; Eric, 13 Dec:
## "the treasure vault / trophy vault in the bunker should have all the existing items found in a list interface, so
## the player can take items with them on their next adventure if they choose to (especially important for items that
## might be useful if given as gifts)"). The trophy case opens it. It lists the salvage brought home (Profile.d
## "salvage"), grouped: curios (worth nothing in credits, with words of their own), trophies, and the rest; each with how
## many are kept, its bulk, and how many will be taken. "Take one" adds one to what goes out in the pack on the next trip
## (Profile.taking), as far as the pack holds it; setting out, it leaves the vault for the pack (Profile.pack_out), and
## what comes home unused goes back in as anything brought home does. Nothing found is paid for twice: credits are paid
## as a thing is picked up, never as it is banked. Long lists come a page at a time. Words: defs/home.json vault_*.
class_name HomeVault

const PAGE := 8                  # things a page offers to take

var home: Home
var page := 0


func _init(h: Home) -> void:
	home = h


## What is kept, in its groups: [[group, [item ids]], ...], groups in order (curios, trophies, salvage), empty ones left
## out; within a group, in the order the game's items are written.
func groups() -> Array:
	var out := {"curios": [], "trophies": [], "salvage": []}
	for id in LM.defs.get("items", {}):
		if Profile.count(id) > 0:
			out[HomeVault.group_of(id)].append(id)
	var list: Array = []
	for g in ["curios", "trophies", "salvage"]:
		if not out[g].is_empty():
			list.append([g, out[g]])
	return list


## Which group a thing kept goes in.
static func group_of(id: String) -> String:
	var it := LM.get_def("items", id)
	if it.get("trophy", false):
		return "trophies"
	return "curios" if int(it.get("value", 0)) <= 0 else "salvage"


## The bulk of what will be taken, and the most the pack holds (with what will be worn).
func bulk_taken() -> int:
	var n := 0
	var tk := Profile.taking()
	for id in tk:
		n += Carrying.bulk(id) * int(tk[id])
	return n


func room() -> int:
	return Carrying.capacity(Profile.worn()) - bulk_taken()


## One more of it to take on the next trip. False if none more is kept or the pack would not hold it (said).
func take_one(id: String) -> bool:
	var tk := Profile.taking()
	if int(tk.get(id, 0)) >= Profile.count(id):
		return false
	if Carrying.bulk(id) > room():
		Game.say(home.word("vault_full"), "warn")
		LM.sound("denied")
		return false
	Profile.set_taking(id, int(tk.get(id, 0)) + 1)
	return true


## The panel: the list, grouped, and a page of "take one" lines; "put it all back" while anything is chosen.
func show() -> void:
	var lines: Array = []
	var ids: Array = []
	for g in groups():
		lines.append(home.word("vault_group_" + str(g[0])))
		for id in g[1]:
			lines.append(_line(id))
			ids.append(id)
	var pages := maxi(1, int(ceil(ids.size() / float(PAGE))))
	page = clampi(page, 0, pages - 1)
	var opts: Array = []
	for id in ids.slice(page * PAGE, page * PAGE + PAGE):
		if int(Profile.taking().get(id, 0)) < Profile.count(id):
			opts.append({"label": home.word("vault_take") % [_name(id), Carrying.bulk(id)], "do": _took.bind(id)})
	if pages > 1:
		opts.append({"label": home.word("vault_more") % [page + 1, pages], "do": _turn})
	if not Profile.taking().is_empty():
		opts.append({"label": home.word("vault_put_back"), "do": _put_back})
	var cap := Carrying.capacity(Profile.worn())
	var text: String = home.word("vault_text") % ["\n".join(lines) if not lines.is_empty() else home.word("list_none"),
		_taking_words(), bulk_taken(), cap if cap < Carrying.NO_LIMIT else 0]
	home.say_panel("vault", text, opts)


## "2 × Employee of the Century   (bulk 3; taking 1)".
func _line(id: String) -> String:
	var n := int(Profile.taking().get(id, 0))
	return home.word("vault_line") % [Profile.count(id), _name(id), Carrying.bulk(id)] + (home.word("vault_taking") % n if n > 0 else "")


func _taking_words() -> String:
	var bits: Array = []
	var tk := Profile.taking()
	for id in tk:
		bits.append(home.word("list_item") % [int(tk[id]), _name(id)])
	return ", ".join(bits) if not bits.is_empty() else home.word("list_none")


func _took(id: String) -> void:
	take_one(id)
	show()


func _turn() -> void:
	page += 1
	if page * PAGE >= _all().size():
		page = 0
	show()


func _put_back() -> void:
	Profile.load_of().erase("take")
	Profile.save()
	show()


func _all() -> Array:
	var ids: Array = []
	for g in groups():
		ids.append_array(g[1])
	return ids


func _name(id: String) -> String:
	return str(LM.get_def("items", id).get("name", id))
