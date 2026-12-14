extends RefCounted
## What the bunker's test asks of its staff (HomeStaff; Port Liberty's capability 9, "Bunker staff"; Eric, 14 Dec: up
## to 32 recruits, at no cost):
##   - a robot recruited out in the world (the recruit effect: a world flag) stands at its place in the bunker, off duty,
##     with its conversation; one not recruited is not there;
##   - a pharmacy's doses are bought out of the banked credits, into the bunker's store, and go out with the next
##     expedition (PlayerDoses.out);
##   - a send-off given at home waits on the character for the next expedition (Conditions.send_off), and does not
##     count down at home;
##   - no more are taken on than the bunker's staff_most.
## The bunker's first staff entry and its second are used, whatever they are. The flags, the credits, the store and the
## send-off are put back as they were.

var t: SelfTestPart
var hm: Home


func _init(part: SelfTestPart) -> void:
	t = part
	hm = t.level.home


func run() -> void:
	var staff: Dictionary = hm.cfg.get("staff", {})
	if staff.size() < 2:
		t.say(true, "INFO the bunker has fewer than two staff places: nothing to check")
		return
	var ids: Array = staff.keys()
	var was_credits := int(Profile.d["credits"])
	var was_store: Array = PlayerDoses.store().duplicate()
	var was_flags: Dictionary = State.flags_for("world:").duplicate()
	await _placed(ids)
	await _services(staff, ids)
	_most(ids)
	Profile.d["credits"] = was_credits
	Game.credits = was_credits
	Profile.d["doses"] = was_store
	State.flags_for("world:").clear()
	State.flags_for("world:").merge(was_flags)
	Conditions.send_off().clear()
	hm.staff.place()


## Recruited, it is there at its place; not recruited, not.
func _placed(ids: Array) -> void:
	Game.run_effects([{"type": "recruit", "id": ids[0]}])
	hm.staff.place()
	await t.frames(10)
	var first: Node = t.thing("staff_%s" % ids[0])
	var second: Node = t.thing("staff_%s" % ids[1])
	var there := first is Actor and (first as Actor).off_duty and not (first as Actor).dead
	t.say(there and second == null and HomeStaff.hired(str(ids[0])),
		"a robot recruited out in the world stands in the bunker, off duty, with its conversation (%s); one not recruited does not" % ids[0])


## Each service: a dose bought goes into the store out of the banked credits and out with the next expedition; a
## send-off waits for the next expedition and does not count down at home.
func _services(staff: Dictionary, ids: Array) -> void:
	Game.run_effects([{"type": "recruit", "id": ids[1]}])
	hm.staff.place()
	await t.frames(10)
	var buy: Dictionary = {}
	var send: Dictionary = {}
	var seller := ""
	for id in ids.slice(0, 2):
		for o in staff[id].get("talk", {}).get("options", []):
			for e in o.get("effects", []):
				if e.get("type", "") == "dose" and buy.is_empty():
					buy = o
					seller = str(id)
				if e.get("type", "") == "afflict" and send.is_empty():
					send = o
	Profile.d["doses"] = []
	Profile.d["credits"] = 500
	Game.credits = 500
	var cost := int(buy.get("cost", 0))
	await _talk("staff_%s" % seller, str(buy.get("label", "")))
	var stored := PlayerDoses.store().size() == 1 and int(Profile.d["credits"]) == 500 - cost
	var out := PlayerDoses.out([], true)
	t.say(not buy.is_empty() and stored and out.size() == 1 and PlayerDoses.store().is_empty(),
		"a staff pharmacy's dose is bought out of the banked credits (%d cr), into the store, and goes out with the next expedition" % cost)
	Conditions.send_off().clear()
	Game.run_effects(send.get("effects", []))
	var waiting := not Conditions.send_off().is_empty() and (t.pl.afflictions == null or Conditions.carried(t.pl).is_empty())
	await t.frames(60)
	var kind: String = Conditions.send_off().keys()[0] if waiting else ""
	t.say(not send.is_empty() and waiting and is_equal_approx(float(Conditions.send_off().get(kind, 0.0)), float(Conditions.def(kind).get("secs", 30.0))),
		"a staff send-off given at home waits on the character for the next expedition (%s), and does not count down" % kind)


## Talk to a robot of the staff and take the option.
func _talk(tag: String, label: String) -> bool:
	var n: Node3D = t.thing(tag)
	if n == null:
		return false
	t.pl.global_position = n.global_position + n.global_transform.basis.z * 2.2 + Vector3(0, 0.05, 0)
	t.look_at(n.global_position + Vector3(0, 1.4, 0))
	await t.frames(30)
	var ok: bool = await t.pick(n, label)
	if Game.hud.in_panel():
		Game.hud.close_panel()
	return ok


## No more than the bunker's staff_most are taken on.
func _most(ids: Array) -> void:
	var flags: Dictionary = State.flags_for("world:")
	var n := HomeStaff.count()
	for i in range(HomeStaff.most() - n):
		flags["world:staff:st_test_%d" % i] = true
	Game.run_effects([{"type": "recruit", "id": "st_test_more"}])
	t.say(HomeStaff.count() == HomeStaff.most() and not HomeStaff.hired("st_test_more"),
		"the bunker takes no more staff than its most (%d)" % HomeStaff.most())
