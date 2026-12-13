extends RefCounted
## The Proving Ground's flyers off the hunt (proving_test.gd): a laser always on, in the way of a flyer that is not
## hunting, played many times. The review (12 Dec, finding 1) found that only the hunt asks ActorWary about traps:
## walking a beat, searching and going to a bait go by ActorLocomotion.go and follow, which do not, so a flyer doing
## those may fly into the beams. Since then its route keeps out of a trap's cells when there is a way round.
##   - The Beat: one lane, no way round. The Side Lane: two lanes, the laser across the north one.
##   - Walking a beat from the west end to the east, through the laser's cell; searching for the player, last seen
##     east of the laser; drawn to a bait east of it. The player is away and sees nothing (but the search).
## Each: whether it got past, and how much it was burned. A Visitor Services Drone (big, slow) and a Knife Fighter
## (small: it can go over the beams). In two lanes it goes round by the other: a check. In one it flies into the beams
## every time: a known fault, printed as one (an INFO line) until the mover is mended (recommendation 1), not a check.

const TRIES := 6
const LIMIT := 1800                # frames a try may take
const PAST := 1.2                  # metres past the laser's middle that count as past it

var t: SelfTestPart


func _init(part: SelfTestPart) -> void:
	t = part


func run() -> void:
	for id in ["heavy", "drone"]:
		for how in ["beat", "search", "bait"]:
			var r: RefCounted = await _tries(id, how, "side_lane", 10)
			t.say(r.within(1500), "two lanes, a laser across one, always on: a %s %s past it unburned within 1500 frames (%s; burned in %d)" % [_name(id), _doing(how), r.spread(), r.noted()])
	for id in ["heavy", "drone"]:
		for how in ["beat", "search", "bait"]:
			var r: RefCounted = await _tries(id, how, "beat", 8)
			print("INFO  known fault (only the hunt checks for traps): one lane, a laser always on: a %s %s past it unburned: %s; burned in %d, most lost %.0f" % [_name(id), _doing(how), r.spread(), r.noted(), r.most()])


func _doing(how: String) -> String:
	return {"beat": "walking its beat gets", "search": "searching for you gets", "bait": "going to a bait gets"}[how]


## Tries of flyer `id` doing `how` from the west of the laser tagged `tag` (in row `y`) to the east of it.
func _tries(id: String, how: String, tag: String, y: int) -> RefCounted:
	var r: RefCounted = t.tries()
	var mid := (t.thing(tag) as Node3D).global_position
	var east := Vector2i(16, y)
	for i in TRIES:
		var from: Vector3 = t.at(Vector2i(3, y)) + Vector3(t.jitter(1.0), 0, t.jitter(0.6))
		var more := {}
		if how == "beat":
			more = {"patrol": {"route": [[3, y], [east.x, y]], "pause": 0.5}}
		t.away()
		var a: Actor = t.make(id, from, more)
		var hp0: float = a.hp
		var bait: Node3D = null
		if how == "search":
			await _lose(a, t.at(east))
		elif how == "bait":
			bait = t.level.spawn_thing({"item": "cookies"}, east)
			Bait.lure(t.level, bait, {"for": [id], "reach": 60.0, "secs": 30.0})
		var k := 0
		while k < LIMIT and is_instance_valid(a) and not a.dead and a.global_position.x < mid.x + PAST:
			await t.step()
			k += 1
		var lost: float = hp0 - a.hp if is_instance_valid(a) else hp0
		r.add(k, k < LIMIT and lost <= 0.0, lost)
		await t.kill(a)
		if is_instance_valid(bait):
			bait.queue_free()
	return r


## It is told where the player is, at `where`, and loses them at once: it searches there.
func _lose(a: Actor, where: Vector3) -> void:
	t.put(where, 90.0)
	a.alert()
	for k in 10:
		await t.step()
	t.away()
	a.senses.reset()


func _name(id: String) -> String:
	return str(LM.get_def("actors", id).get("name", id))
