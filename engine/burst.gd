extends RefCounted
## Burst - a thrown thing that goes off where it lands (an item's "burst"; the design doc's "4-5 Landing Zone 2 and
## Concourse B", section 15: the sleep cartridges and Qualia Cartridges thrown into a crowd of robots):
##   "burst": {"radius": 5.0, "robots": true, "for": [actor ids], "sleep": 15, "turn": {"to": "virtuous", "secs": 20,
##             "keep": 0.25}, "say": "@words key of a list", "color": [r, g, b], "sound": "zap"}
##   radius  metres round where it lands, on that floor, that it reaches
##   robots  true: only robots (a def's "robot"); "for": only those kinds; neither: every actor
##   sleep   seconds each one it reaches stands dazed, doing nothing (ActorCore.daze)
##   turn    each one it reaches is of side "to" for "secs" seconds (its foes chosen by that side's wars), and keeps it for
##           good at the chance "keep", drawn from the level's "burst" stream (ActorTurned)
##   say     what each says as it goes off (one line of the list)
## Off-duty and dead ones are passed over. It is used up: nothing lies where it landed. Thrown as a bait is (Toss,
## PlayerTools: G, or the inventory screen). "burst.landed" goes on the bus. SPEC.md 5.17.
class_name Burst


## It goes off at `at`: what it does to each actor in reach. How many it reached.
static func go(lv: Level, at: Vector3, item_id: String, b: Dictionary) -> int:
	var c := LM.col(b.get("color"), Color(0.7, 0.9, 1.0))
	Fx.flash(lv, at + Vector3(0, 0.6, 0), c, 6.0, float(b.get("radius", 5.0)), 0.5)
	Fx.sparks(lv, at + Vector3(0, 0.4, 0), c, 24, 7.0)
	LM.sound(str(b.get("sound", "zap")), at)
	var said: Variant = Words.fill(b.get("say", []))
	var lines: Array = said if said is Array else ([said] if str(said) != "" else [])
	var n := 0
	for a in lv.actors:
		if not Burst._reaches(lv, a, at, b):
			continue
		n += 1
		if b.has("sleep"):
			a.daze(float(b["sleep"]))
		if b.get("turn") is Dictionary:
			var t: Dictionary = b["turn"]
			var keep: bool = lv.dice("burst").randf() < float(t.get("keep", 0.0))
			ActorTurned.turn(a, str(t.get("to", "")), float(t.get("secs", 20.0)), keep)
		if not lines.is_empty():
			a.speak(str(lines[lv.dice("burst").randi() % lines.size()]), c)
	Events.emit("burst.landed", {"item": item_id, "reached": n, "at": [snappedf(at.x, 0.01), snappedf(at.z, 0.01)]})
	return n


static func _reaches(lv: Level, a: Variant, at: Vector3, b: Dictionary) -> bool:
	if not (a is Actor) or not is_instance_valid(a) or a.dead or a.off_duty:
		return false
	if b.get("robots", false) and not a.d.get("robot", false):
		return false
	if b.has("for") and not (b["for"] as Array).has(str(a.e.get("actor", ""))):
		return false
	if lv.floor_of(a.global_position) != lv.floor_of(at):
		return false
	return a.global_position.distance_to(at) <= float(b.get("radius", 5.0))
