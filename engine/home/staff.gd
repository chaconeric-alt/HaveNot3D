extends RefCounted
## HomeStaff - robots freed out in the world who come to work in the bunker (Port Liberty's capability 9, "Bunker
## staff": "freed robots join the Bunker with a service"). The `recruit` effect ({"id": "pl_doctor_happy"}) sets the
## world flag "world:staff:<id>"; the bunker's `staff` (games/<game>/defs/home.json) says, for each id, the actor that
## comes, where it stands (`at`, a cell; `face`) and what it offers (`talk`, an off-duty conversation: its options are
## the service, a pharmacy's doses, a send-off before the next expedition). Each whose flag is up stands at its place
## when the bunker is entered. The robot's own panels out in the world read the same flag, so they change too. The
## bunker takes at most its `staff_most` (HaveNot: 32, Eric, 14 Dec) and they cost nothing to keep.
## The `dose` effect ({"item": id, "count": 1}) gives doses: carried (PlayerDoses), at home into the bunker's store,
## and dropped at the player's feet when there is no room. SPEC.md 5.10.
class_name HomeStaff

var home: Home
var here: Array = []              # the staff standing in the bunker now


func _init(h: Home) -> void:
	home = h


static func register(fx: EffectRegistry) -> void:
	fx.register("recruit", HomeStaff._fx_recruit)
	fx.register("dose", HomeStaff._fx_dose)


## The flag that says they work here.
static func flag(id: String) -> String:
	return "world:staff:%s" % id


static func hired(id: String) -> bool:
	return State.has_flag(HomeStaff.flag(id))


## Every recruit the bunker has, standing at their places.
func place() -> void:
	for n in here:
		if is_instance_valid(n):
			n.queue_free()
	here.clear()
	var staff: Dictionary = home.cfg.get("staff", {})
	for id in staff:
		var s: Dictionary = staff[id]
		if not HomeStaff.hired(str(id)):
			continue
		var at: Array = s.get("at", [])
		if at.size() < 2:
			continue
		var c := Vector2i(int(at[0]), int(at[1]))
		var e := {"actor": str(s.get("actor", id)), "at": [c.x, c.y], "face": str(s.get("face", "s")), "still": true,
			"off_duty": true, "tag": "staff_%s" % id}
		if s.has("talk"):
			e["talk"] = s["talk"]
		var n: Node = home.level.spawn_thing(e, c)
		if n != null:
			here.append(n)


## How many the bunker has taken on.
static func count() -> int:
	return State.flags_for("world:").keys().filter(func(f: Variant) -> bool: return str(f).begins_with("world:staff:")).size()


## The most the bunker takes: its `staff_most` (every bunker of the game's, the first that says).
static func most() -> int:
	for h in LM.defs.get("home", {}).values():
		if (h as Dictionary).has("staff_most"):
			return int(h["staff_most"])
	return 32


static func _fx_recruit(ef: Dictionary, _ctx: Dictionary) -> void:
	var id := str(ef.get("id", ""))
	if id == "" or HomeStaff.hired(id):
		return
	if HomeStaff.count() >= HomeStaff.most():
		Game.say(str(LM.game.get("words", {}).get("staff_full", "The bunker has no room for more staff.")), "warn")
		return
	Game.set_flag(HomeStaff.flag(id))
	if ef.has("say"):
		Game.say(str(ef["say"]), "good")


static func _fx_dose(ef: Dictionary, _ctx: Dictionary) -> void:
	var pl := Game.player
	var item := str(ef.get("item", ""))
	if pl == null or item == "":
		return
	for i in int(ef.get("count", 1)):
		if pl.safe():                                # at home: into the store, out with the next expedition
			PlayerDoses.store().append(item)
			Profile.save()
		elif not pl.doses.add(item):
			Game.run_effects([{"type": "drop", "items": [item]}])
	Game.changed.emit()
