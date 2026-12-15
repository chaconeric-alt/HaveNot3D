extends SelfTestPart
## The Ground Floor's play-test round of 14 Dec (Eric's playtesters; called by robotorium_ground_more.gd):
##   Dispatch: its door no longer opens on rock; it is reached from the North Spoke.
##   The Cooling Plant: a grid of flame jets three deep before the chest (Eric, 15 Dec: the one row was slipped through),
##     firing at random, their fire overlapping, so a run through it costs a lot whenever it is tried; the chest on the
##     Gyro Hall's side of them; the Gyro Hall's door to it shut until the Master Valve, beside that door, is hauled
##     shut, and then the fire out (cooling(), before the valve is turned; the valve's own check is
##     robotorium_ground_more.gd's, and door_after() after it).
##   The Server Hall: the racks behind the security cage will not open; thrown with SECURITY on, the cage switch in the
##     flooded aisle lifts the cage (it stops nothing once it is up) and the hatches behind the player let four roaches
##     out; a rack in there opens.
##   The Returns Cage: its reader takes the Loss Prevention card; nine lockers, all unlocked and their lamps green, each
##     numbered big on its door, the number swinging with it (Eric, 15 Dec); opened, a locker's lamp
##     goes out and what is in it comes out: the boom-box, twelve Receipt Worms, a gas that hurts, a Desktop Defender.


func w(key: String) -> String:
	return Words.text("@rt.ground." + key)


func dispatch() -> void:
	say(level.reach(level.center(Vector2i(19, 11)), level.center(Vector2i(23, 10))) and not door(20, 11).sealed,
		"Dispatch is reached from the North Spoke through its door (it opened on rock: Eric's playtesters, 14 Dec)")


func cooling() -> void:
	var jets: Array = level.things_by_tag.get("plant_jet", [])
	var cells := {}
	for j in jets:
		cells[level.cell_of((j as Node3D).global_position)] = true
	var grid := jets.size() == 9 and cells.size() == 9 and cells.keys().all(func(c: Vector2i) -> bool:
		return c.x >= 23 and c.x <= 25 and c.y >= 23 and c.y <= 25)
	var wide := jets.all(func(j: Trap) -> bool: return j.e.has("random") and (j.job as TrapFlame).reach() > 2.0)
	var seen: Array = []                             # each frame, which jets are burning
	for f in 900:                                    # fifteen seconds
		seen.append(jets.map(func(j: Trap) -> bool: return j.job.on))
		await frames(1)
	var gaps := {}                                   # the first jet's waits between bursts, in frames
	var off_run := -1
	for f in seen.size():
		if seen[f][0]:
			if off_run > 0:
				gaps[off_run] = true
			off_run = 0
		elif off_run >= 0:
			off_run += 1
	var chest: Node3D = thing("plant_chest")
	var west: bool = chest != null and level.cell_of(chest.global_position).x < 23
	var runs := _dashes(jets, seen)
	say(grid and wide and gaps.size() >= 3 and west and runs[0] <= 0.15 and runs[1] >= 40,
		"the Cooling Plant's fire is a grid three deep before its chest, nine jets firing at waits that cannot be timed (the first's %d different waits) and reaching into each other's cells: a run through it at 10 m/s takes %d damage at the median, %.0f%% of runs under 30 (Eric, 15 Dec)" % [gaps.size(), runs[1], runs[0] * 100.0])
	var d := door(21, 24)
	say(d != null and shut(d) and thing("valve").global_position.x < level.center(Vector2i(21, 24)).x,
		"  the Gyro Hall's door to it stays shut, the Master Valve beside it in the Gyro Hall")


## Runs through the fire as it burned (`seen`), from the east side of the plant to the chest's side, at 10 m/s (faster
## than anyone runs), along the middle of a row, the line between two rows and the north wall; one started every
## twentieth of a second. Each jet burns what is within its reach every quarter second, as it does. [the share of runs
## that took under 30, the median damage]
func _dashes(jets: Array, seen: Array) -> Array:
	var from_x := level.center(Vector2i(26, 24)).x
	var to_x := level.center(Vector2i(22, 24)).x
	var mid := level.center(Vector2i(24, 24)).z
	var lanes := [mid, mid - level.C / 2.0, level.center(Vector2i(24, 23)).z - level.C / 2.0 + 0.6]
	var step := 10.0 / 60.0
	var needed := int((from_x - to_x) / step) + 1
	var took: Array = []
	for z in lanes:
		for s in range(0, seen.size() - needed, 3):
			var hit := 0.0
			var next := {}
			for k in needed:
				var at := Vector2(from_x - k * step, z)
				for i in jets.size():
					var j: Trap = jets[i]
					if seen[s + k][i] and s + k >= int(next.get(i, -1)) and \
							at.distance_to(Vector2(j.global_position.x, j.global_position.z)) < (j.job as TrapFlame).reach():
						hit += float(j.e.get("damage", 10.0))
						next[i] = s + k + 15
			took.append(hit)
	took.sort()
	var under := took.filter(func(h: float) -> bool: return h < 30.0).size()
	return [float(under) / maxf(1.0, took.size()), int(took[took.size() / 2]) if not took.is_empty() else 0]


func door_after() -> void:
	var d := door(21, 24)
	var burning := 0
	for f in 60:
		burning += level.things_by_tag.get("plant_jet", []).filter(func(j: Trap) -> bool: return j.job.on).size()
		await frames(1)
	say(d != null and not shut(d) and burning == 0, "  and opens once the valve is shut, and the fire is out (%d jet-frames burning)" % burning)


func cage() -> void:
	var rack: Prop = null
	for r in level.get_children():
		if r is Prop and str(r.e.get("use", {}).get("when", "")) == "rt_cage_up":
			rack = r
			break
	var held := _lying("rt_blade")
	if rack != null:
		pl.global_position = rack.global_position + Vector3(0, 0, 4.2)
		rack.use(pl)
		await frames(20)
	var refused := _lying("rt_blade") == held
	var roaches: Array = level.actors.filter(func(a: Node) -> bool: return is_instance_valid(a) and LM.defs["actors"].find_key(a.d) == "roach")
	var bars: Prop = thing("server_cage") as Prop
	await pick(thing("cage_switch"), w("cage.lift"))
	await frames(200)
	var clear := bars != null and bars.get_children().filter(func(c: Node) -> bool: return c is CollisionShape3D).all(
		func(c: CollisionShape3D) -> bool: return c.disabled)
	var hatches: bool = level.things_by_tag.get("ambush_hatch", []).size() == 2
	var out: int = level.actors.filter(func(a: Node) -> bool:                  # (dead or alive: the Scrubbers are about)
		return is_instance_valid(a) and LM.defs["actors"].find_key(a.d) == "roach" and not roaches.has(a)).size()
	go(Vector2i(22, 18))
	if rack != null:
		pl.global_position = rack.global_position + Vector3(1.4, 0, 0)
		rack.use(pl)
	await frames(30)
	say(rack != null and refused and Game.has_flag("rt_cage_up") and clear and hatches and out >= 4 and _lying("rt_blade") > held,
		"the Server Hall's caged racks refuse until the cage switch, in the live water, lifts the cage (it stops nothing then); %d roaches come out of the hatches behind, and a rack opens" % out)


func returns() -> void:
	await pick(thing("cage_reader"), w("cage.reader"))
	say(Game.has_flag("rt_cage_open"), "the Returns Cage's reader takes the Loss Prevention card")
	var green := 0
	var red := 0
	for n in range(1, 10):
		for t in level.things_by_tag.get("ret_lamp_%d" % n, []):
			if (t as Prop).visible:
				green += 1 if t.e.get("prop", "") == "rt_signal_g" else 0
				red += 1 if t.e.get("prop", "") == "rt_signal_r" else 0
	var numbered := range(1, 10).filter(func(n: int) -> bool:
		var door: Prop = thing("ret_door_%d" % n) as Prop
		var l: Label3D = door.screen_label() if door != null else null
		return l != null and l.text == str(n) and l.get_parent() != door and l.pixel_size * l.font_size > 0.1 \
			and Words.text(door.e.get("use", {}).get("prompt", "")) == "%s %d" % [w("ret.prompt"), n]).size()
	say(green == 9 and red == 0 and numbered == 9,
		"  its nine lockers all unlocked, every lamp green (%d green, %d red), each door's number big on the door itself and its prompt saying it (%d of 9; Eric, 15 Dec)" % [green, red, numbered])
	go(Vector2i(32, 19))
	var one: Prop = thing("ret_door_1") as Prop
	var label: Label3D = one.screen_label()
	var shut_at: Vector3 = label.global_position if label != null else Vector3.ZERO
	one.use(pl)
	await frames(40)
	var swung := label != null and label.global_position.distance_to(shut_at) > 0.1
	say(one.used == 1 and _lying("rt_boombox") == 1 and not (thing("ret_lamp_1") as Prop).visible and swung,
		"  locker 1 opens on the boom-box at once, its lamp out, its number swinging open with the door")
	var worms := kinds("rt_worm").size()
	(thing("ret_door_3") as Prop).use(pl)
	await frames(40)
	var wriggling := kinds("rt_worm").size() - worms
	_hardy()
	var hp0: float = pl.hp
	(thing("ret_door_6") as Prop).use(pl)
	await frames(120)
	var gas := level.get_children().any(func(c: Node) -> bool: return c is Cloud)
	var burned := hp0 - pl.hp
	var defenders := kinds("defender").size()
	go(Vector2i(32, 19))
	(thing("ret_door_7") as Prop).use(pl)
	await frames(30)
	say(wriggling == 12 and gas and burned >= 10.0 and kinds("defender").size() == defenders + 1,
		"  and the dangerous ones: %d Receipt Worms, the air freshener's gas (%.0f in two seconds), a Desktop Defender" % [wriggling, burned])
	go(Vector2i(29, 22))
	await frames(10)


func _lying(id: String) -> int:
	return get_tree().get_nodes_in_group("pickups").filter(func(p: Node) -> bool:
		return is_instance_valid(p) and not p.is_queued_for_deletion() and str(p.d.get("item", "")) == id).size()


func _hardy() -> void:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	pl.armor = 0.0
