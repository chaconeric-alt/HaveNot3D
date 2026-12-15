extends RefCounted
## What the Listening Post's test asks of a monster going round furniture (Eric, 5 Dec: monsters stuck on a dead body
## or a desk when the player stands just behind it; ActorSteer, SPEC 5.4). A hunting Nurse Bot must go round, not into,
## the thing between it and the player, and reach them:
##   - a dead body lying across the way, the player just the other side of it, in plain sight over it (`_body`);
##   - a desk wide enough to shut its cell in the walking graph, the player just behind it (`_desk`);
##   - a dead body on the middle of a cell its route goes through, far down the hall (`_on_route`);
##   - a shelving run three cells long (Eric, 12 Dec: monsters going back and forth behind furniture, never far enough
##     to get round it): the player in the free part of a run's cell, just behind it, and the Nurse Bot two cells off
##     the other side; then the Nurse Bot in the free part of a run's cell on its side and the player beyond. The
##     walking graph shuts those cells and let the route go straight out of (or into) one through the shelving; it must
##     go round the run's end and reach the player, without getting stuck on the way (`_run_end`);
##   - an aisle marker's post just off the line between a hunting Custodian (two metres across) and the player, where it
##     stood between the big body's rays as they were (Eric, 15 Dec: a Custodian held up by an aisle marker): it must
##     go round it, not into it (`_post`).
## Each thing and monster is made where it is needed and taken away after.

const REACH := 2.0                    # the Nurse Bot's

var t: SelfTestPart


func _init(part: SelfTestPart) -> void:
	t = part


func run() -> void:
	await _body()
	await _desk()
	await _on_route()
	await _run_end()
	await _post()


func _body() -> void:
	var c := Vector2i(5, 6)
	var body: Node3D = t.level.spawn_thing({"prop": "aw_fallen_alpha", "face": "n"}, c)
	_put(c, Vector3(-2.3, 0, 0))
	var m := _make(Vector2i(7, 6))
	var r: Array = await _reaches(m, 6.0)
	t.say(r[0] < REACH, "a hunting Nurse Bot goes round a dead body lying between it and you, and reaches you (%.1f m, %.1f s)" % r)
	await _done(m, body)


func _desk() -> void:
	var c := Vector2i(5, 6)
	var desk: Node3D = t.level.spawn_thing({"prop": "ex_desk", "face": "e"}, c)
	_put(c, Vector3(-2.2, 0, 0))
	var m := _make(Vector2i(7, 6))
	var r: Array = await _reaches(m, 6.0)
	t.say(desk != null and r[0] < REACH, "a hunting Nurse Bot goes round a desk with you just behind it, and reaches you (%.1f m, %.1f s)" % r)
	await _done(m, desk)
	t.level.block(c, false)           # a desk that wide shut its cell


func _on_route() -> void:
	var body: Node3D = t.level.spawn_thing({"prop": "aw_fallen_alpha", "face": "n"}, Vector2i(5, 5))
	_put(Vector2i(1, 5), Vector3.ZERO)
	var m := _make(Vector2i(9, 5))    # (10, 5) is under the ramp
	var r: Array = await _reaches(m, 14.0)
	t.say(r[0] < REACH, "a hunting Nurse Bot coming down the hall goes round a dead body on its route and reaches you (%.1f m, %.1f s; stuck %d times)" % [
		r[0], r[1], m.move.steer.stuck_total])
	await _done(m, body)


func _run_end() -> void:
	var cells := [Vector2i(5, 5), Vector2i(5, 6), Vector2i(5, 7)]
	var run: Array = cells.map(func(c: Vector2i) -> Node3D: return t.level.spawn_thing({"prop": "rt_shop_gondola", "face": "e"}, c))
	_put(Vector2i(5, 6), Vector3(-1.4, 0, 0))                     # in the run's cell, just behind it
	var m := _make(Vector2i(7, 6))
	var r: Array = await _reaches(m, 10.0)
	t.say(r[0] < REACH and m.move.steer.stuck_total == 0, "a hunting Nurse Bot goes round the end of a shelving run to you, just behind it in its cell (%.1f m, %.1f s; stuck %d times)" % [
		r[0], r[1], m.move.steer.stuck_total])
	await _done(m, null)
	_put(Vector2i(4, 6), Vector3(1.0, 0, 0))                      # beyond the run
	m = _make(Vector2i(5, 6))
	m.global_position += Vector3(1.4, 0, 0)                      # in the run's cell, on its own side
	r = await _reaches(m, 10.0)
	t.say(r[0] < REACH and m.move.steer.stuck_total == 0, "a hunting Nurse Bot beside a shelving run in its cell goes round its end to you, beyond it (%.1f m, %.1f s; stuck %d times)" % [
		r[0], r[1], m.move.steer.stuck_total])
	await _done(m, null)
	for g in run:
		if g != null:
			g.queue_free()
	for c in cells:
		t.level.block(c, false)
	await t.frames(5)


func _post() -> void:
	var post: Node3D = t.level.spawn_thing({"prop": "rt_shop_marker", "face": "n", "offset": [0, 0, 0.5]}, Vector2i(6, 6))
	_put(Vector2i(4, 6), Vector3.ZERO)
	var m := t.level.spawn_thing({"actor": "custodian"}, Vector2i(8, 6)) as Actor
	var r: Array = await _reaches(m, 10.0, 2.8)
	var clean := post != null and m != null and m.move.steer.stuck_total == 0
	t.say(r[0] < 2.8 and clean, "a hunting Custodian goes round an aisle marker's post just off its line to you, not into it (%.1f m, %.1f s; stuck %d times)" % [
		r[0], r[1], m.move.steer.stuck_total if m != null else -1])
	await _done(m, post)


## Alerted, how near does `m` get to the player within `limit` seconds: [nearest metres, seconds taken].
func _reaches(m: Actor, limit: float, near := REACH) -> Array:
	await t.frames(2)
	m.alert()
	var best := INF
	var n := 0
	while n < int(limit * 60):
		await t.frames(6)
		n += 6
		if not is_instance_valid(m) or m.dead:
			break
		best = minf(best, Vector2(m.global_position.x - t.pl.global_position.x, m.global_position.z - t.pl.global_position.z).length())
		if best < near:
			break
	return [best, n / 60.0]


func _make(cell: Vector2i) -> Actor:
	return t.level.spawn_thing({"actor": "nurse_bot"}, cell) as Actor


## The player in cell c on the ground storey, moved by `off` (metres), standing still, looking east.
func _put(c: Vector2i, off: Vector3) -> void:
	t.pl.global_position = t.level.center(c, 0) + off + Vector3(0, 0.05, 0)
	t.pl.velocity = Vector3.ZERO
	t.pl.rotation.y = deg_to_rad(90.0)


func _done(m: Actor, thing: Node3D) -> void:
	if is_instance_valid(m) and not m.dead:
		m.hurt(m.hp * 10.0 + 10000.0, {"type": "physical"})
	if thing != null:
		thing.queue_free()
	await t.frames(20)
	t.pl.hp = t.pl.max_hp
