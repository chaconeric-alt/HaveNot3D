extends RefCounted
## The Proving Ground's searching and stealing (proving_test.gd), each played many times:
##   - The Corner: a hunting monster in the long arm's west end, the player in sight near its east end; the player goes
##     round the corner, to the far end of the short arm, out of its sight. It goes on to where it last saw them (within
##     NEAR), and searches; then it either looks round the corner and finds them again, or gives up and sleeps, or is
##     still searching when the watch ends. Which of those, and how often, is printed, not checked: a search looks
##     within ActorAware.SPREAD of the last place, and the player is further off than that. A Custodian and a Nurse Bot
##     (on foot), a Knife Fighter (it flies).
##   - The Nest: a Mall Rat; a crystal lying about 4 m from it (3.3 to 4.9 m: within its reach, 6 m), its nest across
##     the room, the player away. It takes the crystal home and leaves it by its nest.

const TRIES := 8
const NEAR := 4.0                  # metres from where it last saw the player that count as there
const LIMIT := 1200                # frames a try may take
const AFTER := 1800                # frames watched once it is there

var t: SelfTestPart


func _init(part: SelfTestPart) -> void:
	t = part


func run() -> void:
	for id in ["custodian", "nurse_bot", "drone"]:
		var r: Array = await _corner(id)
		t.say(r[0].within(600), "a %s that loses you round a corner goes on to where it last saw you within 600 frames (%s)" % [_name(id), r[0].spread()])
		print("INFO    then, in %d tries: finds you round the corner in %d, gives up in %d, still searching after 30 s in %d" % [TRIES, r[1], r[2], TRIES - r[1] - r[2]])
	var nest: RefCounted = await _nest()
	t.say(nest.within(450), "a Mall Rat takes a crystal lying about 4 m off home to its nest within 450 frames (%s)" % nest.spread())


## [frames to where it last saw them; tries it found them again; tries it gave up].
func _corner(id: String) -> Array:
	var reach: RefCounted = t.tries()
	var found := 0
	var gave := 0
	for i in TRIES:
		var seen: Vector3 = t.at(Vector2i(8, 13)) + Vector3(t.jitter(1.0), 0, t.level.C / 2.0 + t.jitter(1.0))
		t.put(seen, 90.0)
		var a: Actor = t.make(id, t.at(Vector2i(2, 13)) + Vector3(t.jitter(1.0), 0, t.level.C / 2.0 + t.jitter(1.0)), {"alert": true})
		for k in 30:
			await t.step()
		t.put(t.at(Vector2i(10, 19)) + Vector3(t.jitter(1.0), 0, 1.2), 0.0)     # round the corner, at the short arm's end
		var k := 0
		while k < LIMIT and is_instance_valid(a) and t.flat(a.global_position, seen) > NEAR:
			await t.step()
			k += 1
		reach.add(k, k < LIMIT)
		var how := ""
		for j in AFTER:
			await t.step()
			if a.aware.hunting() and a.senses.see:
				how = "found"
			elif not a.awake:
				how = "gave up"
			if how != "":
				break
		found += 1 if how == "found" else 0
		gave += 1 if how == "gave up" else 0
		await t.kill(a)
	return [reach, found, gave]


## Tries of a Mall Rat taking a crystal home.
func _nest() -> RefCounted:
	var r: RefCounted = t.tries()
	var home := t.thing("rat_nest").global_position
	t.away()
	for i in TRIES:
		var from: Vector3 = t.at(Vector2i(14, 14)) + Vector3(t.jitter(1.0), 0, t.jitter(1.0))
		var a: Actor = t.make("rt_rat", from)
		var lies: Vector3 = a.global_position + Vector3(3.6 + t.jitter(0.6), 0, 2.0 + t.jitter(0.6))     # within its reach
		var item := t.level.spawn_thing({"item": "crystal"}, t.level.cell_of(lies))
		item.global_position = Vector3(lies.x, item.global_position.y, lies.z)
		var k := 0
		var left: Node3D = null
		while k < LIMIT and left == null:
			await t.step()
			k += 1
			left = _by(home)
		r.add(k, left != null)
		await t.kill(a)
		for p in t.get_tree().get_nodes_in_group("pickups"):
			if p is Pickup and (t.flat(p.global_position, home) < 6.0 or p == item):
				p.queue_free()
		await t.frames(2)
	return r


## A crystal lying by the nest, if there is one.
func _by(home: Vector3) -> Node3D:
	for p in t.get_tree().get_nodes_in_group("pickups"):
		if p is Pickup and is_instance_valid(p) and str(p.d.get("item", "")) == "crystal" and t.flat(p.global_position, home) < ActorSteal.HOME + 1.0:
			return p
	return null


func _name(id: String) -> String:
	return str(LM.get_def("actors", id).get("name", id))
