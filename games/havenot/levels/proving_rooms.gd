extends RefCounted
## The Proving Ground's rooms (proving_test.gd), each played many times:
##   - The Showroom: a hunting walker reaches the player standing just behind furniture, within REACH: behind a shelving
##     run three cells long, in the run's own cell (the walking graph shuts those cells, so its route ends at the run),
##     and behind a desk wide enough to shut its cell. A Nurse Bot (Eric, 5 and 12 Dec: monsters stuck on furniture), a
##     Custodian and a Snorg (fast). Counted too: the times ActorSteer found it stuck.
##   - The Narrow Room: a monster that keeps its distance and shoots (an Alpha Soldier on foot, a Mall Watch Drone in
##     the air), the player at the room's west end. Made too close (3 m), it backs off to its distance; made at the far
##     end, it comes in to it. Then, for 5 s, how much of the time it stays within its distance (a metre's grace).

const TRIES := 8
const REACH := 2.0                 # metres: reached
const LIMIT := 1500                # frames a try may take
const HOLD := 300                  # frames it is watched once at its distance

var t: SelfTestPart


func _init(part: SelfTestPart) -> void:
	t = part


func run() -> void:
	var run_cell := Vector2i(29, 3)
	var desk_cell := Vector2i(27, 5)
	for id in ["nurse_bot", "custodian", "ch_snorg"]:
		var r: RefCounted = await _reaches(id, t.at(run_cell) + Vector3(-1.4, 0, 0), t.at(Vector2i(31, 3)))
		t.say(r.within(600) and r.noted() == 0, "a hunting %s goes round the end of a shelving run to you, just behind it in its cell, within 600 frames and never stuck (%s; stuck in %d)" % [_name(id), r.spread(), r.noted()])
		r = await _reaches(id, t.at(desk_cell) + Vector3(-2.2, 0, 0), t.at(Vector2i(31, 5)))
		t.say(r.within(600) and r.noted() == 0, "a hunting %s goes round a desk to you just behind it within 600 frames and never stuck (%s; stuck in %d)" % [_name(id), r.spread(), r.noted()])
	for id in ["ch_alpha", "rt_watch_drone"]:
		var r: Array = await _keeps(id)
		t.say(r[0].within(1200) and r[1] >= 90.0, "in a narrow room a %s made too close backs off to its distance within 1200 frames (%s) and keeps it (%.0f%% of 5 s)" % [_name(id), r[0].spread(), r[1]])
		t.say(r[2].within(1200) and r[3] >= 90.0, "  made far off, it comes in to its distance within 1200 frames (%s) and keeps it (%.0f%% of 5 s)" % [r[2].spread(), r[3]])


## Tries of a hunting `id` made near `from` (jittered) going to the player at `you`.
func _reaches(id: String, you: Vector3, from: Vector3) -> RefCounted:
	var r: RefCounted = t.tries()
	for i in TRIES:
		t.put(you + Vector3(0, 0, t.jitter(0.4)), -90.0)
		var a: Actor = t.make(id, from + Vector3(t.jitter(0.8), 0, t.jitter(0.8)), {"alert": true})
		var k := 0
		while k < LIMIT and is_instance_valid(a) and not a.dead and t.flat(a.global_position, t.pl.global_position) >= REACH:
			await t.step()
			k += 1
		var stuck: float = a.move.steer.stuck_total if is_instance_valid(a) else 0.0
		r.add(k, k < LIMIT, stuck)
		await t.kill(a)
	return r


## Tries of a skirmisher `id` in the Narrow Room: [made too close: frames to its distance, % of HOLD in it after;
## made far off: the same].
func _keeps(id: String) -> Array:
	var keep: Array = LM.get_def("actors", id).get("keep", [6.0, 12.0])
	var lo := float(keep[0])
	var hi := float(keep[1])
	var you: Vector3 = t.at(Vector2i(25, 8)) + Vector3(-1.0, 0, t.level.C / 2.0)        # the west end, between its two rows
	var out := []
	for start in [3.0, 34.0]:
		var r: RefCounted = t.tries()
		var inside := 0
		for i in TRIES:
			t.put(you + Vector3(0, 0, t.jitter(1.0)), -90.0)
			var a: Actor = t.make(id, you + Vector3(start + t.jitter(1.0), 0, t.jitter(2.0)), {"alert": true})
			var k := 0
			var dist := func() -> float: return t.flat(a.global_position, t.pl.global_position)
			while k < LIMIT and is_instance_valid(a) and not a.dead and (dist.call() < lo if start < lo else dist.call() > hi):
				await t.step()
				k += 1
			r.add(k, k < LIMIT)
			for j in HOLD if k < LIMIT else 0:
				await t.step()
				if is_instance_valid(a) and dist.call() >= lo - 1.0 and dist.call() <= hi + 1.0:
					inside += 1
			await t.kill(a)
		out.append(r)
		out.append(100.0 * inside / float(maxi(1, r.took.size() * HOLD)))
	return out


func _name(id: String) -> String:
	return str(LM.get_def("actors", id).get("name", id))
