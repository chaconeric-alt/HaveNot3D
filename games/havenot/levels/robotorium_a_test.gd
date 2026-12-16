extends SelfTestPart
## The Robotorium's Concourse A (Eric, 10 Dec: "This is great! Let's build it!"; the area spec in the design doc,
## tools/levels/robotorium_a.py), checked and played by script. It runs instead of the standard parts (the containers
## part would use the A shutter and be carried off to Landing Zone 1), then the standard parts that fit.
##   Its shape: three storeys; the sixteen shops in their states, the far end of the East Arcade the least looted; every
##     open cell of every shop walkable from its door; nothing that lives or lies there stands inside a fixture.
##   Eric's playtest (11 Dec): the shops' names under the ceiling, the wall pieces on their walls, the bolts on flat
##     walls, no doorway onto the side of a ramp, the directory's plan and its lists.
##   Its two Chatterpillars (Eric, 12 Dec: "Put a couple on Concourse A"): one in the empty unit, A3, one in the Print
##     Farm by its console, each where it can move and asleep till something wakes it. The mall's three showcase
##     windows (robotorium_showcases.gd, Eric, 12 Dec): set into the walls, their cards lined up, the fountain's sign.
##   Its back of house: the north corridor bricked across behind A3 and A3's back fallen into the Compactor Room; the
##     west rim's floor fallen in; a way from Receiving to the Switchboard that never sets foot in an arcade or the court
##     (over the Catwalk), and from the west rim to the east under the court (the Undercroft).
##   Played (robotorium_a_play.gd): the safe rooms' bolts; the Staff Badge both ways; the Insult Factory tripping, then
##     stopped and the fire shutter rising; the warranty calls logged and cancelled; Leadership's manager; the feed cut;
##     the Display Shelter opened; the memory cores on the reader and the Counting Room's safe.
##   The playtest round (robotorium_a_round2.gd; Eric's playtesters, 14 Dec): the demo pods and floor vents that open
##     behind the player, the first back doors locked from the shop side, the windows onto the Wasteland and its view,
##     the Shuttle Pad on the open sky and its gusts, the look down into Area X.
##   The third round (robotorium_a_refuge_test.gd; Eric's playtesters, 15 Dec): the back rooms' locks, a refuge
##     played (a Monoid gives up at the locked doors and goes home), the Composer's feed and its halt; the cart's words.
##   The rubble across the East Arcade (robotorium_a_rubble_test.gd): its crags climbed a terrace at a time, what comes
##     out of it, a Custodian over its slope, the maker at its foot.
##   The machines and the creatures at war (robotorium_a_war.gd; Eric, 15 Dec): a Monoid and a roach go for each other.
##   The standard parts that fit (with the draw distances and the occluders, the culling part); then the way out: the A
##     shutter to Landing Zone 1, and back in through its inner shutter; then off the pad's edge, the fall that kills.

const STATE := {"a1": "ransacked", "a2": "spared", "a3": "ruined", "a4": "ruined", "a5": "ransacked", "a6": "touched",
	"a7": "ruined", "a8": "spared", "a9": "touched", "a10": "spared", "a11": "ransacked", "a12": "touched",
	"a13": "touched", "a14": "ruined", "a15": "touched", "a16": "spared"}
const ARCADE_ROWS := [14, 15, 16, 17]


func replaces_standard() -> bool:
	return true


func run() -> void:
	await frames(20)
	_storeys()
	await runner.part("signs_clear").run()           # no sign cut by what hangs on its wall
	_shops()
	_nothing_inside()
	_bricked()
	_over_and_under()
	_playtest_notes()
	_chatterpillars()
	await load("res://games/havenot/levels/robotorium_showcases.gd").new(runner, 3).run()
	var round2 = load("res://games/havenot/levels/robotorium_a_round2.gd").new(runner)      # (untyped: it has fall())
	await round2.early()                             # the playtest round (14 Dec): fights from behind, while all sleep
	var round3 = load("res://games/havenot/levels/robotorium_a_refuge_test.gd").new(self)
	await round3.run()                               # the third (15 Dec): the refuges, the Composer's feed
	await load("res://games/havenot/levels/robotorium_a_rubble_test.gd").new(self).run()      # and its rubble, climbed
	await load("res://games/havenot/levels/robotorium_a_war.gd").new(self).run()      # and its machines and creatures at war
	await load("res://games/havenot/levels/robotorium_a_play.gd").new(runner).run()
	await round3.after_play()                        # (the feed halted with the Factory)
	await round2.run()                               # and the back doors, the outside, Area X
	if Game.hud.in_panel():
		Game.hud.close_panel()
	Game.hud.begin_play()
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	go(Vector2i(6, 5))                               # in the west service corridor: walls and a ceiling in reach
	look_at(level.center(Vector2i(11, 5)))
	await frames(5)
	var away := _travel_props()
	for n in away:                                   # (the standard containers part uses everything usable)
		n.remove_from_group("usable")
	for p in ["shadows", "movement", "reach", "pictures", "containers", "culling"]:     # (not "identify": it looks for walls
		# from the arrival, in the middle of a 112 m hall with shop windows down both sides)
		await runner.part(p).run()
	for n in away:
		if is_instance_valid(n):
			n.add_to_group("usable")
	await _out_and_back()
	await round2.fall()                              # (last: it ends the run)


const FACES := {"n": Vector2(0, -1), "s": Vector2(0, 1), "e": Vector2(1, 0), "w": Vector2(-1, 0)}


func _props(tag: String) -> Array:
	return level.things_by_tag.get(tag, []).filter(func(n: Node) -> bool: return n is Prop and is_instance_valid(n))


func _wrecked(p: Prop) -> bool:
	var m := str(p.e["prop"])
	return m.ends_with("_looted") or m.ends_with("_smashed") or m.ends_with("_fallen") or m.ends_with("_wrecked") \
		or p.e.has("tip") or p.e.get("broken", false)


func _storeys() -> void:
	var floors: Array = level.data.get("floors", []).map(func(f: Dictionary) -> int: return int(f.get("level", 0)))
	var up := level.path(level.center(Vector2i(11, 5)), level.center(Vector2i(20, 5), level.H))
	var down := level.path(level.center(Vector2i(25, 30)), level.center(Vector2i(36, 29), -level.H))
	say(floors.has(1) and floors.has(-1) and not up.is_empty() and not down.is_empty(),
		"three storeys: the Catwalk up the west stair, the Undercroft down from the west rim (%s)" % [floors])


## Each shop in its state (the spared untouched, the rest wrecked, the worse the more), and walkable from its door.
func _shops() -> void:
	var rank := {"spared": 0, "touched": 1, "ransacked": 2, "ruined": 3}
	var wrong: Array = []
	var far := 0.0
	var near := 0.0
	for key in STATE:
		var ps: Array = _props(key)
		var hit := ps.filter(_wrecked).size()
		var mess: int = _props(key + "_wreck").size()
		var wrecked := hit + mess > 0
		if wrecked != (STATE[key] != "spared"):
			wrong.append("%s %s: %d wrecked, %d debris" % [key, STATE[key], hit, mess])
		var x: int = int(level.data.get("tags", {}).get(key + "_door", [[0, 0]])[0][0])
		if x < 30:
			near += rank[STATE[key]]
		else:
			far += rank[STATE[key]]
	say(wrong.is_empty() and far < near, "the sixteen shops in their states, the East Arcade the less looted (%.0f to the West's %.0f; wrong: %s)" % [far, near, wrong])
	var shut: Array = []
	for key in STATE:
		var cells: Array = level.data.get("tags", {}).get(key + "_cells", [])
		var door: Array = level.data.get("tags", {}).get(key + "_door", [])[0]
		var from := level.center(Vector2i(door[0], door[1]))
		for c in cells:
			var p := Vector2i(c[0], c[1])
			if not level.is_blocked(p) and level.path(from, level.center(p)).is_empty():
				shut.append("%s %s" % [key, p])
	say(shut.is_empty(), "every open cell of every shop can be walked to from its door (not %s)" % [shut])


## No monster or pickup the level put stands inside a fixture that fills its cell.
func _nothing_inside() -> void:
	var inside: Array = []
	for t in level.data.get("things", []):
		if not (t.has("item") or (t.has("actor") and not t.has("station"))) or int(t.get("level", 0)) != 0:
			continue
		var p := Vector2i(t["at"][0], t["at"][1])
		if level.is_blocked(p) and level.doors.get(p) == null:
			inside.append("%s at %s" % [t.get("item", t.get("actor", "")), p])
	say(inside.is_empty(), "nothing that lives or lies in Concourse A stands inside a fixture (%s)" % [inside])


const LAIRS := {"chatterpillar_a3": Rect2i(15, 7, 4, 6), "chatterpillar_farm": Rect2i(58, 1, 4, 3)}


func _chatterpillars() -> void:
	var wrong: Array = []
	for tag in LAIRS:
		var them: Array = level.things_by_tag.get(tag, []).filter(func(n: Node) -> bool: return n is Actor)
		var a: Actor = them[0] if them.size() == 1 else null
		var c := level.cell_of(a.global_position) if a != null else Vector2i(-1, -1)
		if a == null or str(a.e.get("actor", "")) != "chatterpillar" or not (LAIRS[tag] as Rect2i).has_point(c) \
				or level.is_blocked(c) or a.aware.state_name() != "unaware":
			wrong.append("%s at %s" % [tag, c])
	say(wrong.is_empty(), "a Chatterpillar lurks in A3 and another in the Print Farm, free to move and not yet roused (not %s)" % [wrong])


func _bricked() -> void:
	var brick: bool = not level.open_s(14, 5, 0)
	var a3: bool = level.open_s(17, 6, 0) and not level.path(level.center(Vector2i(17, 9)), level.center(Vector2i(17, 3))).is_empty()
	var rim: bool = not (level.open_s(18, 30, 0) or level.open_s(19, 30, 0) or level.open_s(20, 30, 0))
	say(brick and a3 and rim, "the north corridor bricked across behind A3, A3's back fallen into the Compactor Room, the west rim's floor fallen in")


## The back of house reaches nearly everywhere: Receiving to the Switchboard without the arcades or the court; the west
## rim to the east under the court.
func _over_and_under() -> void:
	var avoid: Array = []
	for y in range(7, 31):
		for x in range(1, 71):
			if (y in ARCADE_ROWS) or (x >= 30 and x <= 41):
				avoid.append([Vector2i(x, y), 0])
	var north := level.path(level.center(Vector2i(2, 3)), level.center(Vector2i(66, 3)), avoid)
	var court: Array = avoid.filter(func(a: Array) -> bool: return a[0].x >= 30 and a[0].x <= 41)
	var south := level.path(level.center(Vector2i(25, 30)), level.center(Vector2i(46, 30)), court)
	say(not north.is_empty() and not south.is_empty(),
		"Receiving to the Switchboard by the back of house and the Catwalk alone, and the west rim to the east by the Undercroft")


## Eric's playtest (11 Dec): each shop's name shows under the ceiling where it hangs (the north row's on the face of the
## Eye in the Sky's slab, not inside it); the pieces meant for a wall stand against one; every bolt's lever hangs on the
## flattest wall its room's style has (the hex panels swallowed one); no doorway opens onto the side of a ramp (A9's
## back door did); the directory shows its plan and each wing's shops a line apiece. And (12 Dec) both directories turn
## their lit faces to the way in from Landing Zone 1.
func _playtest_notes() -> void:
	var hidden: Array = []
	var names := 0
	var shop_names: Array = STATE.keys().filter(func(k: String) -> bool: return k != "a3").map(
		func(k: String) -> String: return Words.text("@rt.a.shop." + k))
	for n in level.get_children():
		if n is SignBoard and (n as SignBoard).e.get("over", false) and (n as SignBoard).words in shop_names:
			var b := n as SignBoard
			var q := level.cell_of(b.global_position)
			names += 1
			if b.global_position.y + 0.25 > level.ceiling_y(q.x, q.y, 0) or not level.is_open(q.x, q.y):
				hidden.append(b.words)
	say(names == 15 and hidden.is_empty(), "every shop's name over its door hangs under the ceiling where it is (%d; hidden: %s)" % [names, hidden])
	_names_on_bands(shop_names)
	var hung := LevelHung.find(level.ld)
	var loose: Array = []
	for tag in ["cage_shelf", "snack_bar", "photo_booth", "dressing_mirror"]:
		for p in _props(tag):
			var c := Vector2i((p as Prop).e["at"][0], (p as Prop).e["at"][1])
			if not range(4).any(func(d: int) -> bool: return hung.has(Vector4i(c.x, c.y, 0, d))):
				loose.append(tag)
	say(loose.is_empty(), "the shelves, the photo booth and the mirror stand against their walls (not %s)" % [loose])
	var deep: Array = []
	for p in _props("bolt_panel"):
		var e: Dictionary = (p as Prop).e
		var c := Vector2i(e["at"][0], e["at"][1])
		var s := int(e.get("level", 0))
		var st: Dictionary = level.kit["styles"][str(level.air(c.x, c.y, s)["style"])]
		var flat := _relief(LevelHung.plain_wall(st)) <= _flattest(st) + 0.01
		if not (flat and hung.has(Vector4i(c.x, c.y, s, level.ld.wall_side(c, str(e.get("face", "")), s)))):
			deep.append("%s %.2f m" % [c, _relief(LevelHung.plain_wall(st))])
	say(deep.is_empty() and _props("bolt_panel").size() == 4, "the safe rooms' bolts hang on their rooms' flattest walls (not %s)" % [deep])
	say(_side_on_ramps().is_empty(), "no doorway opens onto the side of a ramp (%s)" % [_side_on_ramps()])
	var plans: Array = []
	var lists := 0
	for p in _props("directory"):
		var use: Dictionary = (p as Prop).e.get("use", {})
		var file := str(use.get("picture", {}).get("file", ""))
		if file != "" and ResourceLoader.exists("res://games/havenot/" + file):
			plans.append(file)
		for o in use.get("options", []):
			lists += 1 if Words.text(o.get("result", "")).split("\n").size() >= 4 else 0
	say(plans.size() == 2 and plans[0] != plans[1] and lists == 6, "both directories show the plan with their own YOU ARE HERE, and each wing's shops a line apiece (%s, %d lists)" % [plans, lists])
	var way_in: Dictionary = level.arrival("lz1")
	var backs: Array = []
	for p in _props("directory"):
		var at := Vector2((p as Prop).e["at"][0], (p as Prop).e["at"][1])
		var face: Vector2 = FACES.get(str((p as Prop).e.get("face", "")), Vector2.ZERO)
		if way_in.is_empty() or face.dot(Vector2(way_in["cell"]) - at) <= 0.0:
			backs.append(at)
	say(backs.is_empty(), "both directories show their lit faces to a player walking in from Landing Zone 1 (backs: %s)" % [backs])


## Eric's playtest (12 Dec): CUSTODIAL SUPPLY CO. wrapped at a cell's width and CO. ran off its band. Every shop's name
## runs along its fascia on one line, inside the band's room (SPEC 4.8 `room`); and words given too little room hang
## under it on a board of their own, at their full size, on two rods.
func _names_on_bands(shop_names: Array) -> void:
	var off: Array = []
	for n in level.get_children():
		if n is SignBoard and (n as SignBoard).words in shop_names:
			var b := n as SignBoard
			var room: Array = b.e.get("room", [0, 0])
			var px := LevelSigns.measure(b.label)
			if b.label.text.contains("\n") or px.x > float(room[0]) or px.y > float(room[1]):
				off.append("%s (%.1f x %.2f m)" % [b.words, px.x, px.y])
	say(off.is_empty(), "every shop's name runs along its fascia on one line, inside the band (not %s)" % [off])
	var q := Vector2i(4, 13)                                      # Custodial Supply's doorway
	var e := {"sign": "A NAME FAR TOO LONG FOR SO SHORT A BAND", "face": "s", "size": 84, "y": 3.38, "color": [1, 1, 1],
		"painted": true, "over": true, "out": 0.48, "room": [3.0, 0.48]}
	var board := LevelSigns.make(level, level.ld, e, q) as SignBoard
	var rods := board.get_children().filter(func(c: Node) -> bool: return c is MeshInstance3D \
		and (c as MeshInstance3D).mesh is BoxMesh and ((c as MeshInstance3D).mesh as BoxMesh).size.y > 0.1 \
		and ((c as MeshInstance3D).mesh as BoxMesh).size.x < 0.05)
	var hangs := board.label.font_size == 84 and board.position.y - level.center(q).y < 3.38 - 0.24 and rods.size() == 2
	say(hangs, "a name with too little room on its band hangs under it on a board, at its full size, on two rods (%d, %.2f m, %d rods)" % [board.label.font_size, board.position.y - level.center(q).y, rods.size()])
	board.queue_free()


## How far a wall tile's face stands out and in where a lever hangs on it (the middle of the tile, from knee to head
## height): its hex panels or screens, or next to nothing on a plain wall.
func _relief(tile: String) -> float:
	var m := LM.tile_mesh(level.kit_id, tile)
	if not (m is ArrayMesh):
		return 99.0
	var lo := 99.0
	var hi := -99.0
	for i in (m as ArrayMesh).get_surface_count():
		for v in (m as ArrayMesh).surface_get_arrays(i)[Mesh.ARRAY_VERTEX]:
			if absf(v.x) < 1.0 and v.y > 0.8 and v.y < 2.4:
				lo = minf(lo, v.z)
				hi = maxf(hi, v.z)
	return hi - lo if hi >= lo else 99.0


func _flattest(st: Dictionary) -> float:
	var best := 99.0
	for it in st.get("wall", []):
		best = minf(best, _relief(it[0] if it is Array else str(it)))
	return best


## Door cells on storey 0 with a ramp beside them running across the way through.
func _side_on_ramps() -> Array:
	var bad: Array = []
	for y in level.h:
		for x in level.w:
			if level.cell(x, y)["door"] == "":
				continue
			for d in 4:
				var n: Vector2i = Vector2i(x, y) + LevelData.DIRS[d]
				var r: Dictionary = level.air(n.x, n.y, 0).get("ramp", {})
				if not r.is_empty() and LevelData.DIR_NAMES.get(r.get("dir", "n"), 0) % 2 != d % 2:
					bad.append(Vector2i(x, y))
	return bad


func _travel_props() -> Array:
	var out: Array = []
	for n in get_tree().get_nodes_in_group("usable"):
		if n is Prop and str(n.e.get("use", {})).contains("\"travel\""):
			out.append(n)
	return out


## Out through the A shutter to Landing Zone 1, arriving inside its bay; back in through the inner shutter, arriving at
## Concourse A's west end.
func _out_and_back() -> void:
	if Game.hud.in_panel():
		Game.hud.close_panel()
	Game.hud.begin_play()
	var sh := thing("a_shutter") as Prop
	pl.global_position = sh.global_position + sh.global_transform.basis.z * 1.6
	sh.use(pl)
	await frames(5)
	await arrived()
	await frames(5)
	var lz1: bool = main.level_id() == "robotorium_lz1"
	var at: Vector2i = main.level.cell_of(main.player.global_position) if lz1 else Vector2i(-1, -1)
	level = main.level
	pl = main.player
	var inner := thing("into_a") as Prop
	if inner != null:
		pl.global_position = inner.global_position + inner.global_transform.basis.z * 1.6
		inner.use(pl)
	await frames(5)
	await arrived()
	await frames(5)
	level = main.level
	pl = main.player
	var back: Vector2i = level.cell_of(pl.global_position) if main.level_id() == "robotorium_a" else Vector2i(-1, -1)
	say(lz1 and at == Vector2i(33, 9) and back == Vector2i(2, 16),
		"the A shutter leads out to Landing Zone 1's bay (%s), its inner shutter back to Concourse A's west end (%s)" % [at, back])
