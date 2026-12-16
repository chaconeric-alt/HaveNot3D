extends SelfTestPart
## The Escort's own test (it runs instead of the standard parts): followers (ActorFollow; SPEC.md 5.20).
##   Gathering: the three escorts come to places of their own in a ring behind the player, and the player walks
##     through them.
##   Through doors: sent to the Far Room, through a door, round the corridor's turn and through another, they follow.
##   Waiting: told to wait (E, its panel), one stays while the others follow; everyone waits; everyone follows again.
##   Fighting: a roach let loose near the player, they go for it and kill it; a monster beyond their leash they leave
##     alone, until the player comes near it.
##   Friendly fire: the player's shot and blast do one no harm, and it does not turn on the player.
##   Recruiting: the "follow" effect makes the Muster's fourth robot a follower, and "stop" a follower no more.
##   Their enemies: a roach that finds them waiting, the player far off, fights them: they are the player's.
##   Left behind: to the Yard and back, none goes along; back, they are where they were left, and come to the player.

const MUSTER := Vector2i(4, 4)
const FAR := Vector2i(12, 11)


func replaces_standard() -> bool:
	return true


func run() -> void:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	await frames(20)
	await _gathering()
	await _through_doors()
	await _waiting()
	await _fighting()
	await _leash()
	_friendly_fire()
	await _recruiting()
	await _their_enemies()
	await _left_behind()


func _escort() -> Array:
	return (level.things_by_tag.get("escort", []) as Array).filter(func(a: Variant) -> bool:
		return is_instance_valid(a) and a is Actor and not a.dead)


func _flat(a: Node3D, b: Node3D) -> float:
	return Vector2(a.global_position.x - b.global_position.x, a.global_position.z - b.global_position.z).length()


func _near(list: Array, r: float) -> int:
	return list.filter(func(a: Actor) -> bool: return _flat(a, pl) <= r).size()


## Frames until `ok` holds (at most `limit`); -1 if it never did.
func _until(ok: Callable, limit: int) -> int:
	for i in limit:
		if ok.call():
			return i
		await frames(1)
	return -1


# ---------------------------------------------------------------- gathering
func _gathering() -> void:
	go(MUSTER)
	var esc := _escort()
	var came := await _until(func() -> bool: return _near(esc, 6.0) == 3, 900)
	await frames(90)
	var back := pl.global_transform.basis.z
	var behind := esc.filter(func(a: Actor) -> bool: return (a.global_position - pl.global_position).dot(back) > 0.5).size()
	var apart := true
	for i in esc.size():
		for j in range(i + 1, esc.size()):
			apart = apart and _flat(esc[i], esc[j]) > 1.0
	var through := esc.all(func(a: Actor) -> bool: return pl.get_collision_exceptions().has(a))
	say(esc.size() == 3 and came >= 0 and behind == 3 and apart and through,
		"the three escorts gather behind the player, each in a place of its own (%d frames), and the player walks through them" % came)


# ---------------------------------------------------------------- through doors
func _through_doors() -> void:
	go(FAR)
	var esc := _escort()
	var came := await _until(func() -> bool: return _near(esc, 7.0) == 3, 2400)
	say(came >= 0, "sent to the Far Room, they follow through a door, round the corridor's turn and through another (%.1f s)" % (came / 60.0))


# ---------------------------------------------------------------- waiting
func _waiting() -> void:
	var esc := _escort()
	var one: Actor = esc[0]
	var told := await pick(one, ActorFollow.word("follow_wait", "Wait here"))
	await frames(5)
	var spot := one.global_position
	go(MUSTER)
	var others := esc.slice(1)
	var came := await _until(func() -> bool: return _near(others, 7.0) == 2, 2400)
	await frames(60)
	say(told and not one.follower.following and one.global_position.distance_to(spot) < 1.5 and came >= 0,
		"told to wait (E), one stays in the Far Room while the other two follow the player back to the Muster")
	var all_wait := await pick(others[0], ActorFollow.word("follow_all_wait", "Everyone: wait here"))
	await frames(5)
	var spots := esc.map(func(a: Actor) -> Vector3: return a.global_position)
	go(Vector2i(7, 2))
	await frames(300)
	var still := true
	for i in esc.size():
		still = still and not esc[i].follower.following and esc[i].global_position.distance_to(spots[i]) < 1.5
	say(all_wait and still, "  \"Everyone: wait here\": none of them moves when the player does")
	var all_come := await pick(others[1], ActorFollow.word("follow_all_come", "Everyone: follow me"))
	go(MUSTER)
	came = await _until(func() -> bool: return _near(esc, 7.0) == 3, 2400)
	say(all_come and came >= 0 and esc.all(func(a: Actor) -> bool: return a.follower.following),
		"  \"Everyone: follow me\": all three come, the one left in the Far Room too (%.1f s)" % (came / 60.0))


# ---------------------------------------------------------------- fighting, and the leash
func _fighting() -> void:
	go(FAR)
	var esc := _escort()
	await _until(func() -> bool: return _near(esc, 7.0) == 3, 2400)
	var r := level.spawn_thing({"actor": "roach", "alert": true}, Vector2i(8, 12)) as Actor
	var dead := await _until(func() -> bool: return not is_instance_valid(r) or r.dead, 900)
	say(dead >= 0, "a roach let loose near the player: the followers go for it and kill it (%.1f s)" % (dead / 60.0))


func _leash() -> void:
	var far: Actor = thing("far")
	var esc := _escort()
	await frames(300)
	var left := far != null and not far.dead and esc.all(func(a: Actor) -> bool: return a.target() != far and _flat(a, pl) < 8.0)
	say(left, "a monster beyond their leash (%.0f m off) they leave alone, and stay by the player" % _flat(far, pl))
	go(Vector2i(19, 12))
	var dead := await _until(func() -> bool: return far.dead, 1200)
	say(dead >= 0, "  the player near it, they take it on (%.1f s)" % (dead / 60.0))


# ---------------------------------------------------------------- friendly fire
func _friendly_fire() -> void:
	var one: Actor = _escort()[0]
	var hp0 := one.hp
	one.hurt(50.0, {"type": "bullet", "by": pl, "from": pl.global_position})
	Fx.explode(level, one.global_position + Vector3(0, 0.5, 0), 3.0, 80.0, Color(1, 0.6, 0.2), pl, false)
	say(one.hp == hp0 and one.target() != pl and not one.foes.at_war_with_player(),
		"the player's shot and blast do a follower no harm, and it does not turn on the player")


# ---------------------------------------------------------------- recruiting
func _recruiting() -> void:
	var rec: Actor = thing("recruit")
	var was := rec.follower == null
	Game.run_effects([{"type": "follow", "tag": "recruit", "keep": 3.0, "leash": 14}])
	var came := await _until(func() -> bool: return _flat(rec, pl) < 8.0, 2400)
	say(was and rec.follower != null and rec.follower.following and came >= 0,
		"the follow effect recruits the Muster's fourth robot, and it comes to the player (%.1f s)" % (came / 60.0))
	Game.run_effects([{"type": "follow", "tag": "recruit", "to": "stop"}])
	await frames(5)
	say(rec.follower == null and not pl.get_collision_exceptions().has(rec), "  and \"stop\" makes it a follower no more")


# ---------------------------------------------------------------- their enemies fight them
func _their_enemies() -> void:
	go(MUSTER)
	var esc := _escort()
	await _until(func() -> bool: return _near(esc, 7.0) == 3, 2400)
	ActorFollow.everyone(level, false)               # they wait in the Muster ...
	go(Vector2i(20, 13))                             # ... the player far off, out of sight
	await frames(30)
	var r := level.spawn_thing({"actor": "roach", "alert": true}, Vector2i(7, 2)) as Actor
	var went := await _until(func() -> bool: return not is_instance_valid(r) or r.dead or esc.has(r.target()), 600)
	var dead := await _until(func() -> bool: return not is_instance_valid(r) or r.dead, 900)
	say(went >= 0 and dead >= 0, "a roach that finds them waiting, the player far off, goes for them, and they kill it")
	ActorFollow.everyone(level, true)


# ---------------------------------------------------------------- left behind
func _left_behind() -> void:
	go(FAR)
	var esc := _escort()
	await _until(func() -> bool: return _near(esc, 7.0) == 3, 2400)
	await frames(60)
	main.travel("yard")
	await _arrive("yard")
	var none := level.actors.all(func(a: Actor) -> bool: return a.follower == null)
	say(main.level_id() == "yard" and none, "to the Yard: the followers stay behind")
	main.travel("escort")
	await _arrive("escort")
	esc = _escort()
	var where := esc.filter(func(a: Actor) -> bool: return level.cell_of(a.global_position).y >= 9).size()
	say(esc.size() == 3 and where == 3 and esc.all(func(a: Actor) -> bool: return a.follower != null and a.follower.following),
		"back again: the three are in the Far Room where they were left, still following")
	var came := await _until(func() -> bool: return _near(esc, 7.0) == 3, 2400)
	say(came >= 0, "  and they come to find the player at the Muster (%.1f s)" % (came / 60.0))


func _arrive(to: String) -> void:
	var n := 0
	while (main.level_id() != to or main.travelling()) and n < 900:
		await frames(1)
		n += 1
	await frames(5)
	level = main.level
	pl = main.player
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
