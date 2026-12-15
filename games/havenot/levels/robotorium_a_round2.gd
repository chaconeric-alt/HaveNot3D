extends SelfTestPart
## Concourse A's playtest round (Eric's playtesters, 14 Dec), checked and played by script (robotorium_a_test.gd calls
## early() before robotorium_a_play.gd, run() after it, and fall() at its very end, since a fall ends the run):
##   The first leg quiet (robotorium_a_first_leg.gd): walked through, nothing wakes; a shot, and all of it does.
##   Fights from behind, past the Court: four demo pods, shut, a robot asleep in each; walked past, nothing comes out;
##     a few cells on that wave's pods open and their robots come out hunting, and the next wave's stay shut. A floor
##     vent, walked past, opens behind and lets out what was under it.
##   The first back doors: A1's, A5's and A6's locked from the shop side; the push bar on the back of house's side
##     opens each. What back-trackers find: the unopened delivery, the Hotbox's case with its coolant and a gun.
##   The windows: each rim window and each bay of the Overlook's glass is its wall's face, the rock behind it no
##     occluder; the view's cards are all there and unfogged, cut out but for the sky's; the level has its sky.
##   The Shuttle Pad: a deck under the sky ringed by open sky, its door the Staff Badge's; under the open sky no floor,
##     no slab, no way to walk; a Monoid put over the edge falls and dies of it; a gust pushes a player standing on the
##     deck, and does nothing to one indoors.
##   Area X: the Well under the kitchen's and the office's glass, its hall two storeys down, its things seen and never
##     reached; the column of light seen from the kitchen's window.
##   fall(): the player walks off the pad's edge, falls, and dies of it; the end says so.

const PAD := Rect2i(33, 32, 6, 5)


## First, before the Insult Factory is stopped (robotorium_a_play.gd): its klaxon wakes everything asleep, the pods'
## robots too.
func early() -> void:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	await load("res://games/havenot/levels/robotorium_a_first_leg.gd").new(self).run()
	await _vent()
	await _pods()


func run() -> void:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	await _back_doors()
	await _finds()
	_windows()
	_view()
	await _pad()
	await _gust()
	_area_x()


func _alive(tag: String) -> Array:
	return level.things_by_tag.get(tag, []).filter(func(n: Node) -> bool: return n is Actor and is_instance_valid(n) and not (n as Actor).dead)


func _calm(list: Array) -> void:
	for a in list:
		if a is Actor and is_instance_valid(a):
			(a as Actor).stand_down()


## (What the script let out is put down: it would wander into the checks after.)
func _kill(list: Array) -> void:
	for a in list:
		if a is Actor and is_instance_valid(a) and not (a as Actor).dead:
			(a as Actor).hurt(1.0e9, {"type": "test"})


func _vent() -> void:
	var vent := thing("floor_vent_3") as Prop
	go(Vector2i(49, 15))
	await frames(20)
	var shut_before: bool = not vent.remember().get("open", false) and _alive("floor_vent_3_out").is_empty()
	go(Vector2i(51, 15))
	await frames(75)
	var out := _alive("floor_vent_3_out")
	var near: bool = out.all(func(a: Actor) -> bool: return a.global_position.distance_to(vent.global_position) < 4.5)
	say(shut_before and vent.remember().get("open", false) and out.size() == 3 and near,
		"past the Court, a floor vent walked past opens behind the player and three roaches come up out of it (%s)" % [[shut_before, vent.remember().get("open", false), out.size(), near,
		out.map(func(a: Actor) -> float: return snappedf(a.global_position.distance_to(vent.global_position), 0.1))]])
	_kill(out)


func _pods() -> void:
	var pods: Array = level.get_children().filter(func(n: Node) -> bool: return n is Station and str((n as Station).e.get("prop", "")) == "rt_demo_pod" \
		and str((n as Station).e.get("tag", "")).begins_with("pods_e"))      # (the first leg's opened to its shot)
	var shut: bool = pods.all(func(s: Station) -> bool: return s.open_amount() < 0.1 and s.bot != null and not s.bot.awake)
	var first: Array = _alive("pods_e1")
	go(Vector2i(55, 15))                             # past the first eastern wave's pods, short of its line
	await frames(60)
	var still: bool = first.all(func(a: Actor) -> bool: return not a.awake)
	go(Vector2i(56, 15))
	await frames(120)
	var woke: bool = first.size() == 2 and first.all(func(a: Actor) -> bool: return a.awake and a.dock == null)
	var opened: bool = pods.filter(func(s: Station) -> bool: return str(s.e.get("tag", "")) == "pods_e1").all(func(s: Station) -> bool: return s.open_amount() > 0.9)
	var next_shut: bool = _alive("pods_e2").all(func(a: Actor) -> bool: return not a.awake)
	var behind: bool = first.all(func(a: Actor) -> bool: return a.global_position.x < pl.global_position.x)
	say(pods.size() == 4 and shut and still and woke and opened and next_shut and behind,
		"past the Court, four demo pods shut on sleeping robots; walked past, nothing; a few cells on, the first two open behind the player and their robots come out, the next two still shut (%s)" % [
		[pods.size(), shut, still, woke, opened, next_shut, behind]])
	_kill(first)


func _back_doors() -> void:
	var ok := 0
	for spec in [[Vector2i(6, 6), Vector2i(6, 7), Vector2i(6, 5), "rt_a_back_a1"], [Vector2i(3, 25), Vector2i(3, 24), Vector2i(3, 26), "rt_a_back_a5"],
			[Vector2i(9, 25), Vector2i(9, 24), Vector2i(9, 26), "rt_a_back_a6"]]:
		var d := door(spec[0].x, spec[0].y)
		go(spec[1])                                  # the shop side: locked
		await frames(30)
		var locked: bool = d != null and d.is_locked()
		go(spec[2])                                  # the back of house's side: the push bar
		await frames(10)
		if locked and not d.is_locked() and Game.has_flag(spec[3]):
			ok += 1
	_calm(level.things_by_tag.get("hotbox_sleepers", []))      # (they saw the player come through the Hotbox)
	say(ok == 3, "A1's, A5's and A6's back doors are locked from the shop side, and each one's push bar opens it from the back of house (%d of 3)" % ok)


func _finds() -> void:
	var crate := thing("unopened") as Prop
	crate.use(pl)                                    # (from where the player is: Receiving's rats are left asleep)
	await frames(30)
	if Game.hud.in_panel():
		Game.hud.close_panel()
	Game.hud.begin_play()
	var delivery := level.get_children().filter(func(n: Node) -> bool: return n is Pickup and str((n as Pickup).d.get("item", "")) == "rt_a_unopened").size()
	var case := thing("hotbox_case") as Node3D
	var held: Array = level.get_children().filter(func(n: Node) -> bool: return n is Pickup and (n as Node3D).global_position.distance_to(case.global_position) < 2.0)
	var items: Array = held.map(func(n: Pickup) -> String: return str(n.d.get("item", "")))
	var gun: bool = items.any(func(i: String) -> bool: return str(LM.get_def("items", i).get("kind", "")) == "weapon")
	say(delivery == 1 and items.has("rt_a_vintage_coolant") and gun,
		"behind them, for whoever comes back: Receiving's unopened delivery, and the Hotbox's case with its vintage coolant and a gun (%s)" % [items])


func _windows() -> void:
	var faced := LevelOccluders.faced(level.ld)
	var bad: Array = []
	var n := 0
	for p in level.get_children():
		if not (p is Prop) or not str((p as Prop).e.get("prop", "")) in ["rt_outer_window", "rt_overlook_glass", "rt_overlook_glass_up"]:
			continue
		n += 1
		var at: Array = (p as Prop).e["at"]
		var s := int((p as Prop).e.get("level", 0))
		if str(level.ld.hung.get(Vector4i(int(at[0]), int(at[1]), s, 2), "")) != LevelHung.FACE or not faced.has(Vector3i(int(at[0]), int(at[1]) + 1, s)):
			bad.append(at)
	say(n == 12 + 11 + 24 and bad.is_empty(), "twelve windows in the rim's back rooms and the Overlook's glass, three storeys of it: each is its wall's face, the rock behind it hides nothing (%d, not %s)" % [n, bad])


func _view() -> void:
	var view := thing("wasteland") as Prop
	var cards: Array = view.inst.get_children().filter(func(c: Node) -> bool: return str(c.name).begins_with("Picture_"))
	var unfogged: bool = cards.all(func(c: MeshInstance3D) -> bool: return (c.get_surface_override_material(0) as BaseMaterial3D).disable_fog)
	var cut_right: bool = cards.all(func(c: MeshInstance3D) -> bool:
		var nm := str(c.name).trim_prefix("Picture_")
		var cut: bool = (c.get_surface_override_material(0) as BaseMaterial3D).transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		return cut == (nm.begins_with("peaks") or nm.begins_with("mesas") or nm.begins_with("spires") or nm == "flank"))
	var envs: Array = level.find_children("*", "WorldEnvironment", false, false)
	var sky: bool = not envs.is_empty() and (envs[0] as WorldEnvironment).environment.background_mode == Environment.BG_SKY
	var deepest := INF
	for c in cards:
		deepest = minf(deepest, (c as Node3D).global_position.y)
	say(cards.size() == 29 and unfogged and cut_right and sky and deepest < -150.0,
		"the Wasteland: 29 painted cards round the plate, none fogged, cut out but for the sky's, the desert 160 m down, and a sky over it all (%s)" % [[cards.size(), unfogged, cut_right, sky, deepest]])


func _pad() -> void:
	var ld := level.ld
	var deck := 0
	for y in range(PAD.position.y, PAD.end.y):
		for x in range(PAD.position.x, PAD.end.x):
			if ld.cell(x, y).get("sky", false):
				deck += 1
	var ring := true
	for y in range(PAD.position.y, PAD.end.y + 2):
		for x in [PAD.position.x - 1, PAD.end.x]:
			ring = ring and ld.drops.is_drop(x, y)
	var start := level.center(level.start_cell, level.start_level * level.H)
	var edge := Vector2i(PAD.position.x - 1, PAD.position.y + 2)
	var at := level.center(edge, 1.0)
	var q := PhysicsRayQueryParameters3D.create(at, Vector3(at.x, ld.drops.kill_y() - 1.0, at.z), 1)
	var nothing: bool = level.get_world_3d().direct_space_state.intersect_ray(q).is_empty()
	var walk_deck: bool = level.reach(start, level.center(Vector2i(PAD.position.x + 1, PAD.position.y + 3)))
	var nearest := level.nav_graph.point_at(level.center(edge))      # the nearest point to stand on is not out there
	var walk_air: bool = nearest >= 0 and level.cell_of(level.nav_graph.astar.get_point_position(nearest)) == edge
	var pd := door(35, 31)
	var badge: bool = pd != null and str(ld.cell(35, 31)["entry"].get("flag", "")) == "rt_staff_badge"      # (the door forgets it, opened)
	say(deck == 30 and ring and nothing and walk_deck and not walk_air and badge,
		"the Shuttle Pad: thirty cells of deck under the sky, open sky round it with nothing under it down past where a fall kills, the deck walked to and the sky not, its door the Staff Badge's (%s)" % [
		[deck, ring, nothing, walk_deck, walk_air, badge]])
	_kill(_alive("pad_guard"))
	var bot := level.spawn_thing({"actor": "monoid", "alert": true}, edge) as Actor       # (a walker, awake and on the
	await frames(240)                                     # move: a roach climbs the plate's face as often as not, and a
	#                                                       thing standing still is not asked whether it stands on anything)
	say(bot != null and bot.dead, "a Monoid put out over the edge falls, and dies of it (%s at %.1f m)" % [
		bot != null and bot.dead, bot.global_position.y if bot != null else 0.0])
	if bot != null:
		bot.queue_free()                             # (lying 160 m short of the desert, out of anyone's reach)


func _gust() -> void:
	var fire := func() -> void: Game.run_effects([{"type": "gust", "dirs": ["e"], "speed": 3.4, "secs": 0.8, "lead": 0.0}])
	go(Vector2i(PAD.position.x + 1, PAD.position.y + 3))
	await frames(30)
	var x0 := pl.global_position.x
	fire.call()
	await frames(40)
	var blown := pl.global_position.x - x0
	go(Vector2i(35, 28))                             # indoors, on the Overlook
	await frames(30)
	var x1 := pl.global_position.x
	fire.call()
	await frames(40)
	var still := absf(pl.global_position.x - x1)
	say(blown > 1.0 and still < 0.05, "a gust pushes the player standing out on the deck (%.1f m east), and not indoors (%.2f m)" % [blown, still])


func _area_x() -> void:
	var ld := level.ld
	var well: bool = ld.open_s(35, 3, 0) and ld.open_s(36, 3, -2) and not ld.open_s(35, 3, 1)
	var glass: bool = ld.cell(34, 2)["edges"].get(1, "") == "window" and ld.cell(37, 3)["edges"].get(3, "") == "window"
	var seen: Array = []
	for tag in ["x_core", "x_figure", "x_walker", "x_cables"]:
		seen += level.things_by_tag.get(tag, [])
	var deep: bool = seen.size() == 14 and seen.all(func(n: Node3D) -> bool: return n.global_position.y < -7.0 and (n as Prop).e.get("beyond", false))
	var core := thing("x_core") as Node3D
	var eye := level.center(Vector2i(34, 2), 1.6) + Vector3(1.85, 0, 0)
	var sight: bool = level.los_to(eye, core.global_position + Vector3(0, 4.0, 0), core)
	say(well and glass and deep and sight,
		"Area X: the Well drops from the kitchen's and the office's glass two storeys into its hall, fourteen things down there seen and never reached, and the column of light in sight from the kitchen (%s)" % [
		[well, glass, deep, sight]])


## The very last: walked off the pad's west edge, the player falls and dies of it, and the end says so.
func fall() -> void:
	if Game.hud.in_panel():
		Game.hud.close_panel()
	Game.hud.begin_play()
	var ended: Array = []
	var seen := func(info: Dictionary) -> void: ended.append(info)
	Game.ended.connect(seen)
	go(Vector2i(PAD.position.x, PAD.position.y + 2))
	await frames(10)
	pl.global_position += Vector3(-2.6, 0.0, 0.0)    # a step off the edge
	await frames(150)
	Game.ended.disconnect(seen)
	var how: String = str(ended[0].get("by", {}).get("type", "")) if not ended.is_empty() else ""
	say(pl.dead and how == "plunge" and str(ended[0].get("text", "")).contains("edge"),
		"stepped off the pad's edge, the player falls 160 m short of the desert and dies of it, and the end says so (%s, %s)" % [pl.dead, how])
