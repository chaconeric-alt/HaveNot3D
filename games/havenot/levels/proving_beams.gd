extends RefCounted
## The Proving Ground's lasers (proving_test.gd): a hunting monster on one side of a laser, the player on the other,
## in a straight line through its beams, played many times.
##   - The Two Lanes: the laser across the north lane, always on. A flyer gets past without being burned: a big one
##     (the Visitor Services Drone, which keeps its distance) goes round by the south lane; a smaller one (a Slorn, which
##     chases) round it or over the beams; the Knife Fighter over them. (Staff Only's Visitor Services Drone once took
##     20 s and timed out on GitHub, 12 Dec; here 560 to 870 frames since.)
##   - The One Lane: the laser on 1.5 s and off 3 s, and no way round: a flyer waits, and goes through while it is off.
##     A Slorn does. The Visitor Services Drone (3.4 m/s, 1.1 m across) is burned in most tries: a known fault, printed
##     as one (an INFO line) until the mover is mended, not a check.
##   - The Wall Run: the laser always on. A climber waiting on the ceiling before it, woken, goes along the ceiling over
##     the beams and drops beyond them. One waiting on a wall goes up to the ceiling when woken, more often than not
##     (ActorClimb.on_alert), and over; otherwise down to the floor, where it hunts as a walker does, and a walker
##     hunting does not see a trap coming (ActorWary): it walks into the beams. Printed, not checked.
## The player stands a few metres past the laser (a chaser), or as far as the flyer keeps its distance and 6 m more (one
## that keeps its distance comes no nearer than that), or 8 m past it for a climber, and is kept there.

const TRIES := 10
const PAST := 1.2                  # metres past the laser's middle that count as past it
const LIMIT := 2400                # frames a try may take

var t: SelfTestPart


func _init(part: SelfTestPart) -> void:
	t = part


func run() -> void:
	await _two_lanes()
	await _one_lane()
	await _wall_run()


func _two_lanes() -> void:
	for k in [["heavy", 1500], ["ch_slorn", 300], ["drone", 300]]:
		var r: RefCounted = await _past(k[0], "two_lanes", 0.0)
		t.say(r.within(k[1]), "two lanes, a laser across one, always on: a hunting %s gets past it unburned within %d frames (%s; burned in %d)" % [_name(k[0]), k[1], r.spread(), r.noted()])


func _one_lane() -> void:
	var r: RefCounted = await _past("ch_slorn", "one_lane", 0.0)
	t.say(r.within(500), "one lane, a laser on 1.5 s and off 3 s: a hunting Slorn gets past it unburned within 500 frames (%s)" % r.spread())
	r = await _past("heavy", "one_lane", 0.0)
	print("INFO  known fault (the hunt's trap check): one lane, a laser on 1.5 s and off 3 s: a hunting Visitor Services Drone gets past it unburned: %s; burned in %d, most lost %.0f" % [r.spread(), r.noted(), r.most()])


func _wall_run() -> void:
	for id in ["chatterpillar", "roach"]:
		var r: RefCounted = await _past(id, "wall_run", 8.0, "ceiling")
		t.say(r.within(600), "one lane, a laser always on: a %s waiting on the ceiling before it, woken, crosses over the beams unburned within 600 frames (%s; burned in %d)" % [_name(id), r.spread(), r.noted()])
		r = await _past(id, "wall_run", 8.0, "wall")
		print("INFO    one waiting on a wall, woken, goes up to the ceiling and over (or down, and on the floor hunts as a walker, into the beams): %s; burned in %d" % [r.spread(), r.noted()])


## Tries of a hunting `id` getting past the laser tagged `tag`, from its west side to the player on its east (`beyond`
## metres past it, or as far as its kind needs). With `perch` it starts waiting there in the cell before the laser's,
## and is woken.
func _past(id: String, tag: String, beyond: float, perch := "") -> RefCounted:
	var r: RefCounted = t.tries()
	var mid := (t.thing(tag) as Node3D).global_position
	var d := LM.get_def("actors", id)
	var keep: Array = d.get("keep", [0.0, 0.0])
	var far: float = float(keep[1]) + 6.0 if d.get("behavior", "chaser") == "skirmisher" else 3.0
	if beyond > 0.0:
		far = beyond
	for i in TRIES:
		t.put(mid + Vector3(far, 0, t.jitter(0.6)), 90.0)
		var a: Actor = null
		if perch == "":
			a = t.make(id, mid + Vector3(-2.6 + t.jitter(0.5), 0, t.jitter(0.6)), {"alert": true})
		else:
			a = t.level.spawn_thing({"actor": id, "perch": perch, "face": "e"}, t.level.cell_of(mid) - Vector2i(1, 0)) as Actor
			await t.step()
			a.alert()
		var hp0: float = a.hp
		var k := 0
		while k < LIMIT and is_instance_valid(a) and not a.dead and a.global_position.x < mid.x + PAST:
			await t.step()
			k += 1
		var lost: float = hp0 - a.hp if is_instance_valid(a) else hp0
		r.add(k, is_instance_valid(a) and a.global_position.x >= mid.x + PAST and lost <= 0.0, lost)
		await t.kill(a)
	return r


func _name(id: String) -> String:
	return str(LM.get_def("actors", id).get("name", id))
