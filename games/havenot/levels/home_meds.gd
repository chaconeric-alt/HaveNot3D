extends RefCounted
## What the bunker's test asks of med packs (PlayerMeds; Profile.med_store, out_meds, bank_meds; HomeHealing.buy_pack;
## Eric's testers, 13 Dec: "portable healing packages with a key to use them for in-combat healing"):
##   - the medical station sells them at its price (40 cr for 40), into the store, three at most (what can be carried);
##   - setting out takes them; home alive, those not used come back;
##   - H heals 40 over a second, not at once; not when whole; with none left, it says so; never in the bunker (safe);
##   - a Health Pak walked into at full health is kept as a pack while there is room, and left lying when there is not;
##   - a med pouch carries three more.
## The credits, the store, the gear and the player's health and packs are put back as they were.

var t: SelfTestPart
var hm: Home


func _init(part: SelfTestPart) -> void:
	t = part
	hm = t.level.home


func run() -> void:
	var was_credits := int(Profile.d["credits"])
	var was_store: Array = Profile.med_store().duplicate()
	var was_gear: Array = Profile.d.get("gear", []).duplicate()
	var was_load: Dictionary = Profile.load_of().duplicate(true)
	var was_packs: Array = t.pl.meds.packs.duplicate()
	var was_hp: float = t.pl.hp
	_buying()
	_out_and_home()
	await _using()
	await _found()
	_pouch()
	Profile.d["credits"] = was_credits
	Profile.d["meds"] = was_store
	Profile.d["gear"] = was_gear
	Profile.record()["load"] = was_load
	Game.credits = was_credits
	t.pl.meds.packs = was_packs
	t.pl.hp = was_hp


func _buying() -> void:
	Profile.d["meds"] = []
	Profile.d["credits"] = 130
	var h: HomeHealing = hm.healing
	var three := h.buy_pack() and h.buy_pack() and h.buy_pack()
	t.say(three and Profile.med_store() == [40, 40, 40] and int(Profile.d["credits"]) == 10 and not h.buy_pack(),
		"the medical station sells med packs of 40 for 40 cr, three at most: what can be carried (%s, %d cr left)" % [Profile.med_store(), int(Profile.d["credits"])])
	Profile.d["meds"] = [40]
	t.say(not h.buy_pack() and Profile.med_store() == [40], "  with 10 cr, not another")


func _out_and_home() -> void:
	Profile.d["meds"] = [40, 40]
	var looked := Profile.out_meds([], false)
	var took := Profile.out_meds([], true)
	t.say(looked == [40, 40] and took == [40, 40] and Profile.med_store().is_empty(), "  setting out takes the two in store (%s; %d left)" % [took, Profile.med_store().size()])
	Profile.bank_meds([40])
	t.say(Profile.med_store() == [40], "  and home alive, the one not used comes back (%s)" % [Profile.med_store()])


func _using() -> void:
	var m: PlayerMeds = t.pl.meds
	m.packs = [40]
	t.pl.hp = 30.0
	t.say(t.pl.safe() and not m.use() and m.packs.size() == 1, "in the bunker H does nothing: its bed and station heal")
	t.pl.cfg["safe"] = false                       # the rest as in a level
	t.pl.hp = t.pl.max_hp
	t.say(not m.use() and m.packs.size() == 1, "H does nothing when you are whole")
	t.pl.hp = 30.0
	var used := m.use()
	await t.frames(2)
	var early: float = t.pl.hp
	await t.frames(70)
	t.say(used and early < 40.0 and absf(t.pl.hp - 70.0) < 0.01 and m.packs.is_empty(),
		"  hurt (30), it heals 40 over a second, not at once (%.0f after two frames, %.0f after a second)" % [early, t.pl.hp])
	t.say(not m.use(), "  with none left, nothing")
	t.pl.cfg["safe"] = true


func _found() -> void:
	var m: PlayerMeds = t.pl.meds
	m.packs = []
	t.pl.hp = t.pl.max_hp
	var first := await _walk_into("health")
	t.say(not is_instance_valid(first) and m.packs == [30], "a Health Pak walked into at full health is kept as a med pack (%s)" % [m.packs])
	m.packs = [40, 40, 40]
	var second := await _walk_into("health")
	t.say(is_instance_valid(second) and not second.is_queued_for_deletion() and m.packs.size() == 3, "  with three carried, it is left lying")
	m.packs = []                                   # room again: it is taken, so the bunker does not keep it lying there
	await t.frames(5)


func _pouch() -> void:
	Profile.d["gear"].append("med_pouch")
	Profile.wear("med_pouch")
	t.say(Carrying.med_packs(Profile.worn()) == 6 and hm.healing.pack_room() == 6 - Profile.med_store().size(),
		"a med pouch worn carries three more: 6 (room for %d in the store)" % hm.healing.pack_room())
	Profile.take_off("med_pouch")


## Lay one at the player's feet and let them walk into it. What was laid (freed if taken).
func _walk_into(item: String) -> Node3D:
	var n: Node3D = t.level.spawn_thing({"item": item}, t.level.cell_of(t.pl.global_position))
	n.global_position = t.pl.global_position + Vector3(0, 0.4, 0)
	await t.frames(40)                             # a pickup made is not taken for half a second
	return n
