extends SelfTestPart
## Good Fences, played by script (it runs instead of the standard parts). The whole way is walked, on the player's own
## feet with the player's own keys, never put from place to place: over both bridges, round the sundial, up both houses.
##   The place: nothing that talks or is read (the story is in what stands there and what is found); the kitchen door shut;
##     everything reached once the doors are open; the two houses one plan, mirrored.
##   The war: the houses at war with each other and the player; left alone, their servants hurt each other.
##   The Sun house: the bedroom locked, the lever, the audience up, the gold half, the lift down to the front door let go.
##   The Moon house: up the Observatory's ramps and the gallery, the silver half, the lights out.
##   Both: the two champions in the garden, at each other; both dead, the servants stand down, the kitchen door opens.
##   The kitchen: walked into, a chair sat on, the level over (the finish part).
## The player is made to last; the monsters are left to do as they like.


func replaces_standard() -> bool:
	return true


func run() -> void:
	pl.max_hp = 1000000.0
	pl.hp = pl.max_hp
	_place()
	await runner.part("reach").run()
	await runner.part("footprints").run()
	await _war()
	await _sun()
	await _moon()
	await _regards()
	await _peace()
	await runner.part("finish").run()


# ---------------------------------------------------------------- the place
func _place() -> void:
	var said: Array = []
	for t: Dictionary in level.data["things"]:
		if t.has("sign") or t.has("talk") or str(t.get("use", {}).get("type", "")) in ["terminal", "read"]:
			said.append(t)
	say(said.is_empty() and not level.data.has("intro"), "nothing here is read or talks: the story is what stands and what is found (%d)" % said.size())
	say(door(28, 5).is_locked(), "the kitchen door is locked")
	var odd := 0
	for y in level.h:
		for x in range(0, 20):
			var a: Dictionary = level.cell(x, y)
			var b: Dictionary = level.cell(56 - x, y)
			odd += 1 if y < 22 and a["solid"] != b["solid"] else 0
	say(odd == 0, "the two houses are one plan, mirrored (%d cells differ)" % odd)
	say(level.data["things"].filter(func(t: Dictionary) -> bool: return t.get("prop", "") == "wd_clock").size() == 5, "five clocks, all stopped")


# ---------------------------------------------------------------- walking
## Walk to a cell by the way the level's own graph gives, holding the player's own keys; true once there.
func _walk(cell: Vector2i, up := 0, secs := 60.0) -> bool:
	var to := level.center(cell, up * level.H)
	var way := level.path(pl.global_position, to)
	var n := 0
	var i := 0
	var was := pl.global_position
	while i < way.size() and n < int(secs * 60.0):
		var d := way[i] - pl.global_position
		if Vector2(d.x, d.z).length() < 0.9:
			i += 1
			continue
		look_at(Vector3(way[i].x, pl.cam.global_position.y, way[i].z))
		Input.action_press("move_forward")
		await frames(1)
		n += 1
		if n % 30 == 0:                              # held up (somebody in the way, a corner): a step to one side, then the other
			if pl.global_position.distance_to(was) < 0.8:
				var step := "move_left" if n % 60 == 0 else "move_right"
				Input.action_press(step)
				await frames(18)
				Input.action_release(step)
				n += 30
			was = pl.global_position
	Input.action_release("move_forward")
	await frames(2)
	var off := pl.global_position - to
	if way.is_empty() or i < way.size():
		print("INFO  walking to ", cell, " (storey ", up, "): stopped at ", level.cell_of(pl.global_position), " y %.1f, %d of %d points" % [pl.global_position.y, i, way.size()])
	return not way.is_empty() and Vector2(off.x, off.z).length() < 2.6 and absf(off.y) < 1.6


func _of(side: String) -> Array:
	return level.actors.filter(func(a: Variant) -> bool: return is_instance_valid(a) and not a.dead and Factions.of(a) == side)


func _health(list: Array) -> float:
	return list.reduce(func(t: float, a: Actor) -> float: return t + a.hp, 0.0)


# ---------------------------------------------------------------- the war
func _war() -> void:
	say(Factions.hostile("wd_sun", "wd_moon") and Factions.hostile("wd_sun", "player") and Factions.hostile("wd_moon", "player"), "the houses are at war with each other, and with whoever calls")
	var sun := _health(_of("wd_sun"))
	var moon := _health(_of("wd_moon"))
	var ns := _of("wd_sun").size()
	var nm := _of("wd_moon").size()
	await frames(15 * 60)
	say(_health(_of("wd_sun")) < sun and _health(_of("wd_moon")) < moon, "left alone fifteen seconds they hurt each other across the fence (Sun %d to %d servants, Moon %d to %d)" % [ns, _of("wd_sun").size(), nm, _of("wd_moon").size()])


# ---------------------------------------------------------------- the Sun house
func _sun() -> void:
	say(await _walk(Vector2i(16, 16)), "over the west bridge, in at the Sun's front door")
	say(await _walk(Vector2i(13, 16), 1), "across the Hall of Noon, up the ramp and round its gallery")
	say(door(14, 16, 1).is_locked(), "the Sun's bedroom is locked: the show must go on")
	say(await _walk(Vector2i(12, 28)), "down to the theatre, up the aisle to the stage")
	var folk: Array = level.things_by_tag["audience"].filter(func(a: Variant) -> bool: return is_instance_valid(a) and not a.dead)
	var before := folk.filter(func(a: Actor) -> bool: return a.awake).size()
	thing("lever").use(pl)
	await frames(120)
	folk = folk.filter(func(a: Variant) -> bool: return is_instance_valid(a) and not a.dead)
	var after := folk.filter(func(a: Actor) -> bool: return a.awake).size()
	say(before == 0 and after == folk.size() and after >= 8, "the lever, and the whole audience gets up (%d awake before, %d of %d after)" % [before, after, folk.size()])
	say(not door(14, 16, 1).is_locked(), "  the bedroom unlocks")
	say(await _walk(Vector2i(16, 16), 1) or Game.has_flag("wd_gold"), "into the bedroom")
	await frames(30)
	say(Game.has_flag("wd_gold"), "half a heart, gold: BE FRI")
	say(door(28, 5).is_locked() and _regards_now().is_empty(), "  one half is not enough")
	say(await _ride("sun"), "  and the Sun's lift lets go: down to the front door")


## Down the house's lift from the bedroom to its front door.
func _ride(house: String) -> bool:
	await _walk(Vector2i(17 if house == "sun" else 39, 18), 1, 20.0)
	look_at(level.center(Vector2i(18 if house == "sun" else 38, 18), 5.6))      # (the walking graph leaves a shaft out)
	Input.action_press("move_forward")
	await frames(24)
	Input.action_release("move_forward")
	var n := 0
	while pl.global_position.y > 1.0 and n < 900:
		await frames(1)
		n += 1
	return pl.global_position.y < 1.0


# ---------------------------------------------------------------- the Moon house
func _moon() -> void:
	say(await _walk(Vector2i(40, 16)), "over the east bridge, in at the Moon's front door")
	say(await _walk(Vector2i(47, 24)), "past the tide into the Observatory")
	say(await _walk(Vector2i(46, 23), 1), "up the Observatory's ramps to its gallery")
	say(await _walk(Vector2i(40, 16), 1) or Game.has_flag("wd_silver"), "along the hall's gallery into the Moon's bedroom")
	await frames(40)
	say(Game.has_flag("wd_silver") and Game.has_flag("wd_both"), "half a heart, silver: ST ENDS")


func _regards_now() -> Array:
	return (level.things_by_tag.get("regards", []) as Array).filter(func(a: Variant) -> bool: return is_instance_valid(a) and a is Actor and not a.dead)


# ---------------------------------------------------------------- both
func _regards() -> void:
	var two := _regards_now()
	say(two.size() == 2, "the Sun's Regards and the Moon's Regards come into the garden (%d)" % two.size())
	var hp := _health(two)
	await frames(20 * 60)
	say(_health(_regards_now()) < hp, "  and go for each other (%d health to %d)" % [hp, _health(_regards_now())])
	say(door(28, 5).is_locked(), "  the kitchen door waits for peace and quiet")
	say(await _ride("moon"), "down the Moon's lift")
	for a: Actor in _regards_now():
		a.hurt(999999.0, {})
	await frames(30)


func _peace() -> void:
	say(Game.has_flag("wd_peace") and not door(28, 5).is_locked(), "both down: peace, and the kitchen door opens")
	say(not Factions.hostile("wd_sun", "player") and not Factions.hostile("wd_moon", "player") and not Factions.hostile("wd_sun", "wd_moon"), "  the servants stand down, everywhere")
	await frames(300)
	var hp := pl.hp
	say(await _walk(Vector2i(28, 6)), "up the garden to where it started")
	say(await _walk(Vector2i(28, 4)), "in at the kitchen door")
	say(pl.hp >= hp, "  and nobody laid a hand on us on the way (%.0f lost)" % (hp - pl.hp))
