extends SelfTestPart
## The Ground Floor's play-test round of 14 Dec (Eric's playtesters; called by robotorium_ground_more.gd):
##   Dispatch: its door no longer opens on rock; it is reached from the North Spoke.
##   The Cooling Plant: steam jets in the floor and in the ceiling over them, never both firing at once and the gap
##     between them half a second; the chest on the Gyro Hall's side of them; the Gyro Hall's door to it shut until the
##     Master Valve, now beside that door, is hauled shut (cooling(), before the valve is turned; the valve's own check
##     is robotorium_ground_more.gd's, and door_after() after it).
##   The Server Hall: the racks behind the security cage will not open; thrown with SECURITY on, the cage switch in the
##     flooded aisle lifts the cage (it stops nothing once it is up) and the hatches behind the player let four roaches
##     out; a rack in there opens.
##   The Returns Cage: its reader takes the Loss Prevention card; nine lockers, six lamps green and three red; a red one
##     will not open until the console releases it for the restocking fee, its lamp then green; opened, a locker's lamp
##     goes out and what is in it comes out: the boom-box, twelve Receipt Worms, a gas that hurts, a Desktop Defender.


func w(key: String) -> String:
	return Words.text("@rt.ground." + key)


func dispatch() -> void:
	say(level.reach(level.center(Vector2i(19, 11)), level.center(Vector2i(23, 10))) and not door(20, 11).sealed,
		"Dispatch is reached from the North Spoke through its door (it opened on rock: Eric's playtesters, 14 Dec)")


func cooling() -> void:
	var floor_j: Array = level.things_by_tag.get("floor_jet", [])
	var ceil_j: Array = level.things_by_tag.get("ceiling_jet", [])
	var both := 0
	var gap := 0
	var on_n := 0
	for f in 300:                                    # five seconds, a whole cycle
		for i in floor_j.size():
			var a: bool = (floor_j[i] as Trap).job.on
			var b: bool = (ceil_j[i] as Trap).job.on if i < ceil_j.size() else false
			both += 1 if a and b else 0
			gap += 0 if a or b else 1
			on_n += 1 if b else 0
		await frames(1)
	var hung: bool = not ceil_j.is_empty() and ceil_j.all(func(t: Trap) -> bool: return t.e.get("from", "") == "ceiling")
	var chest: Node3D = thing("plant_chest")
	var west: bool = chest != null and level.cell_of(chest.global_position).x < 24
	say(floor_j.size() == 3 and ceil_j.size() == 3 and hung and both == 0 and on_n > 300 and gap < 3 * 300 / 4 and west,
		"the Cooling Plant's jets fire from the floor and from the ceiling in turn, never together (%d frames both, %d of %d neither), its chest on the Gyro Hall's side" % [both, gap, 3 * 300])
	var d := door(21, 24)
	say(d != null and shut(d) and thing("valve").global_position.x < level.center(Vector2i(21, 24)).x,
		"  the Gyro Hall's door to it stays shut, the Master Valve beside it in the Gyro Hall")


func door_after() -> void:
	var d := door(21, 24)
	await frames(30)
	say(d != null and not shut(d), "  and opens once the valve is shut")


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
	say(green == 6 and red == 3, "  its nine lockers: %d lamps green, %d red" % [green, red])
	Points.add(40, true)
	go(Vector2i(32, 19))
	var one: Prop = thing("ret_door_1") as Prop
	one.use(pl)
	await frames(30)
	var shut_tight := one.used == 0 and _lying("rt_boombox") == 0
	await pick(thing("returns_console"), w("ret.release_1"))
	var lamp_green: bool = (thing("ret_green_1") as Prop).visible and not (thing("ret_lamp_1") as Prop).visible
	go(Vector2i(32, 19))
	one.use(pl)
	await frames(40)
	say(shut_tight and lamp_green and one.used == 1 and _lying("rt_boombox") == 1 and not (thing("ret_green_1") as Prop).visible,
		"  a red one stays shut until the console releases it for the restocking fee; its lamp green, then out as it opens on the boom-box")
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
	await pick(thing("returns_console"), w("ret.release_7"))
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
