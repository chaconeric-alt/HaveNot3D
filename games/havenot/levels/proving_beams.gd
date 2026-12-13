extends RefCounted
## The Proving Ground's lasers (proving_test.gd): a hunting monster on one side of a laser, the player on the other,
## in a straight line through its beams, played many times.
##   - The Two Lanes: the laser across the north lane, always on. A flyer gets past without being burned: a big one
##     (the Visitor Services Drone, which keeps its distance) goes round by the south lane; a smaller one (a Slorn, which
##     chases) round it or over the beams; the Knife Fighter over them. (Staff Only's Visitor Services Drone once took
##     20 s and timed out on GitHub, 12 Dec; here 560 to 870 frames since.)
##   - The One Lane: the laser on 1.5 s and off 3 s, and no way round: a flyer waits, and goes through while it is off.
##     (The Visitor Services Drone, 3.4 m/s and 1.1 m across, was burned in 9 tries of 10 until it went on through a
##     beam about to come back on rather than stop in it, and stopped attacking while it crossed: 12 Dec.)
##   - The Wall Run: the laser always on. A climber waiting on the ceiling before it, woken, goes along the ceiling over
##     the beams and drops beyond them; one waiting on a wall goes up to the ceiling and over, or down, and on its feet
##     up the wall again before the beams; one hunting on the floor goes up the wall beside it and over (ActorWary.walk,
##     ActorClimb.climb_now; Eric, 12 Dec: a climber "has the ability to go around / over them, and should use it").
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
	t.say(r.within(1500), "  a hunting Visitor Services Drone too, within 1500 frames (%s; burned in %d)" % [r.spread(), r.noted()])


func _wall_run() -> void:
	for id in ["chatterpillar", "roach"]:
		var r: RefCounted = await _past(id, "wall_run", 8.0, "ceiling")
		t.say(r.within(600), "one lane, a laser always on: a %s waiting on the ceiling before it, woken, crosses over the beams unburned within 600 frames (%s; burned in %d)" % [_name(id), r.spread(), r.noted()])
		r = await _past(id, "wall_run", 8.0, "wall")
		t.say(r.within(600), "  one waiting on a wall before it, woken, within 600 frames (%s; burned in %d)" % [r.spread(), r.noted()])
		r = await _past(id, "wall_run", 8.0, "floor")
		t.say(r.within(600), "  one hunting on the floor goes up the wall before it and over, within 600 frames (%s; burned in %d)" % [r.spread(), r.noted()])


## Tries of a hunting `id` getting past the laser tagged `tag`, from its west side to the player on its east (`beyond`
## metres past it, or as far as its kind needs). With `perch` ("ceiling", "wall") it starts waiting there in the cell
## before the laser's, and is woken; "floor", it starts hunting 3.5 m short of the laser.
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
		if perch == "" or perch == "floor":
			a = t.make(id, mid + Vector3((-2.6 if perch == "" else -3.5) + t.jitter(0.5), 0, t.jitter(0.6)), {"alert": true})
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
