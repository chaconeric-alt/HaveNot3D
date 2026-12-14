extends SelfTestPart
## The Lounge Showroom's own test (it runs instead of the standard parts): furniture sets (a kit's "sets", PropSets;
## SPEC 2.3, 4.5) and the lounge kit. Each set makes every piece its kit's set lists, where the set says, facing as it
## says, known by the set's key and the piece's number; a light hung from the ceiling is at the ceiling; every piece
## wears the placement's scheme, down to the materials on its model; the placement's pictures go to the pieces with
## those places (the media lounge's screens in turn, the island's screen and picture, the panoramic window); the set's
## cells are blocked to path-finding and the wall behind its screen is the plain wall; a round table's chairs stand
## evenly round it; the player can thread between a set's chairs to its table; and the generator, given a lounge,
## puts a set in a room big enough and seats round the walls of one too small, all in one scheme.

const SETS := ["island", "view", "salon", "media", "meeting", "nook"]


func replaces_standard() -> bool:
	return true


func run() -> void:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	await frames(10)
	for tag in SETS:
		_pieces(tag)
	_hung()
	_schemes()
	_pictures()
	_blocked()
	_round()
	await _threaded()
	_furnished()


## The set's level thing (the node at its middle), its def and its key.
func _of(tag: String) -> Array:
	var n := thing(tag)
	var e: Dictionary = {}
	for t in level.ld.data.get("things", []):
		if t is Dictionary and str(t.get("tag", "")) == tag:
			e = t
	return [n, LM.set_def(level.ld.kit_id, str(e.get("set", ""))), level.key_of(n), e]


func _pieces(tag: String) -> void:
	var s := _of(tag)
	var mid: Node3D = s[0]
	var d: Dictionary = s[1]
	var pieces: Array = d.get("pieces", [])
	var ok := mid != null and pieces.size() >= 4
	var bad := ""
	for i in pieces.size():
		var pr := level.thing("%s/%d" % [s[2], i]) as Prop
		var pc: Dictionary = pieces[i]
		var want := PropSets.spot(mid.global_position, mid.rotation.y, pc)
		var yaw := mid.rotation.y + deg_to_rad(float(pc.get("turn", 0.0)))
		var here := pr != null and Vector2(pr.global_position.x - want.x, pr.global_position.z - want.z).length() < 0.05 \
			and absf(angle_difference(pr.rotation.y, yaw)) < 0.01 and str(pr.e.get("prop", "")) == str(pc["prop"])
		if not here:
			bad = str(pc["prop"])
		ok = ok and here
	say(ok, "the %s set (%s): its %d pieces where its kit's set puts them, facing as it says%s" % [tag, s[3].get("set", "?"),
		pieces.size(), "" if bad == "" else " (not %s)" % bad])


## A light hung from the ceiling over a set is at the ceiling; one put in a cell of its own too.
func _hung() -> void:
	var ok := true
	var n := 0
	for tag in SETS:
		var s := _of(tag)
		var pieces: Array = s[1].get("pieces", [])
		for i in pieces.size():
			var pr := level.thing("%s/%d" % [s[2], i]) as Prop
			if pr != null and pr.meta.get("mount", "") == "ceiling":
				var c := level.cell_of(pr.global_position)
				ok = ok and absf(pr.global_position.y - level.ld.ceiling_y(c.x, c.y, 0)) < 0.01 and pr.global_position.y > 3.0
				n += 1
	var alone := thing("hung")
	var c2 := level.cell_of(alone.global_position)
	ok = ok and absf(alone.global_position.y - level.ld.ceiling_y(c2.x, c2.y, 0)) < 0.01
	say(ok and n == SETS.size() - 1, "%d lights hung over the sets (the nook has a lamp), and one on its own, each at the ceiling over it" % n)


## Every piece wears the placement's scheme: its entry says so, and its shells and seats wear the scheme's materials.
func _schemes() -> void:
	var ok := true
	var dressed := 0
	for tag in SETS:
		var s := _of(tag)
		var scheme := str(s[3].get("scheme", ""))
		var pieces: Array = s[1].get("pieces", [])
		for i in pieces.size():
			var pr := level.thing("%s/%d" % [s[2], i]) as Prop
			ok = ok and pr != null and str(pr.e.get("scheme", "")) == scheme
			var want := LM.scheme(level.ld.kit_id, str(pr.e["prop"]), scheme)
			for m in _meshes(pr.inst):
				for k in m.mesh.get_surface_count():
					var own: Material = m.mesh.surface_get_material(k)
					if own != null and want.has(own.resource_name):
						ok = ok and m.get_surface_override_material(k) == want[own.resource_name]
						dressed += 1
	say(ok and dressed > 60, "every piece of every set in its placement's scheme (%d surfaces in the scheme's materials)" % dressed)


func _meshes(n: Node) -> Array:
	var out: Array = []
	if n is MeshInstance3D and (n as MeshInstance3D).mesh != null:
		out.append(n)
	for c in n.get_children():
		out += _meshes(c)
	return out


## The placement's pictures go to the pieces that have those places.
func _pictures() -> void:
	var checks := {"media": ["ln_wall_display", "screen"], "view": ["ln_view_wall", "pano"], "island": ["ln_partition_screen", "art"]}
	var ok := true
	for tag in checks:
		var s := _of(tag)
		var found := false
		var pieces: Array = s[1].get("pieces", [])
		for i in pieces.size():
			var pr := level.thing("%s/%d" % [s[2], i]) as Prop
			if pr != null and str(pr.e["prop"]) == checks[tag][0]:
				found = pr.inst.has_node("Picture_" + str(checks[tag][1]))
		ok = ok and found
	var win := thing("pit_window") as Prop
	ok = ok and win != null and win.inst.has_node("Picture_view")
	say(ok, "the pictures go to the pieces with those places: the media wall's screens, the panoramic window, the island's picture, a window's world")


## A set's cells are blocked to path-finding; the walls behind its screen are the plain wall.
func _blocked() -> void:
	var ok := true
	for tag in ["island", "view", "meeting"]:
		var e: Dictionary = _of(tag)[3]
		var d: Dictionary = _of(tag)[1]
		for q in LevelData.footprint(Vector2i(int(e["at"][0]), int(e["at"][1])), d, e.get("face", "s")):
			ok = ok and level.is_blocked(q)
	var hung := LevelHung.find(level.ld)
	var media: Dictionary = _of("media")[3]
	var walls := PropSets.hung(level.ld, media)
	ok = ok and walls.size() == 2
	for w in walls:
		ok = ok and hung.has(w)
	say(ok, "a set's cells are blocked to path-finding, and the two walls behind the media lounge's screen are plain")


## A round table's chairs ("round") stand evenly round it, each facing it.
func _round() -> void:
	var t := thing("round")
	var key := level.key_of(t)
	var angles: Array = []
	var ok := true
	for k in 3:
		var ch := level.thing("%s/around.%d" % [key, k]) as Node3D
		ok = ok and ch != null
		if ch != null:
			var v := ch.global_position - t.global_position
			angles.append(atan2(v.x, v.z))
			var front := Vector3(sin(ch.rotation.y), 0, cos(ch.rotation.y))
			ok = ok and front.dot(-v.normalized()) > 0.98
	for k in angles.size():
		ok = ok and absf(absf(angle_difference(angles[k], angles[(k + 1) % angles.size()])) - TAU / 3) < 0.02
	say(ok and angles.size() == 3, "a round table's three chairs a third of a turn apart round it, each facing it")


## The player walks in between the salon's pod chairs to its table.
func _threaded() -> void:
	var s := _of("salon")
	var mid: Node3D = s[0]
	var table := PropSets.spot(mid.global_position, mid.rotation.y, {"at": [0, 0.1]})
	var start := PropSets.spot(mid.global_position, mid.rotation.y, {"at": [0, 3.4]})
	pl.global_position = start + Vector3(0, 0.1, 0)
	pl.velocity = Vector3.ZERO
	await frames(5)
	var near := INF
	Input.action_press("move_forward")
	for f in 240:
		look_at(table + Vector3(0, 1.0, 0))
		await frames(1)
		near = minf(near, Vector2(pl.global_position.x - table.x, pl.global_position.z - table.z).length())
		if near < 1.2:
			break
	Input.action_release("move_forward")
	say(near < 1.2, "the player threads between the salon's pod chairs to its table (%.2f m from its middle)" % near)


## The generator's lounges: a set where a room is big enough, seats round the walls with pictures over them and a table
## between where it is not, everything in one scheme.
func _furnished() -> void:
	var pur: Dictionary = LM.defs.get("purposes", {}).get("lounge", {})
	var big := _furnish(pur, 6, 6, 41)
	var small := _furnish(pur, 3, 3, 41)
	var sets := big.filter(func(e: Dictionary) -> bool: return e.has("set"))
	var schemes := {}
	for e in big + small:
		schemes[str(e.get("scheme", ""))] = true
	var over := small.filter(func(e: Dictionary) -> bool: return str(e.get("prop", "")).begins_with("ln_frame"))
	var table := small.filter(func(e: Dictionary) -> bool: return str(e.get("prop", "")) == "ln_table_round")
	say(sets.size() == 1 and small.filter(func(e: Dictionary) -> bool: return e.has("set")).is_empty() and not over.is_empty()
		and table.size() == 1 and schemes.size() <= 2 and not schemes.has(""),
		"a generated lounge: a set in a big room (%s), seats round a small one's walls with %d pictures over them and a table between, one scheme to a room"
		% [sets[0]["set"] if not sets.is_empty() else "none", over.size()])


## A room w by h with one way in, furnished for the purpose from a stream of its own: what was put in it.
func _furnish(pur: Dictionary, w: int, h: int, seed_value: int) -> Array:
	var params: Dictionary = LM.game.get("generator_params", {}).duplicate()
	params["size"] = [1, 1]
	var ctx := GenContext.new(seed_value, params, false)
	ctx.g = []
	for y in h + 2:
		var row: Array = []
		for x in w + 2:
			row.append("." if (x > 0 and x <= w and y > 0 and y <= h) or (x == 1 and y == h + 1) else "#")
		ctx.g.append(row)
	ctx.W = w + 2
	ctx.H = h + 2
	ctx.used = {}
	ctx.things = []
	var cells: Array = []
	for y in range(1, h + 1):
		for x in range(1, w + 1):
			cells.append(Vector2i(x, y))
	preload("res://generators/rooms/furnish.gd").furnish(ctx, 0, cells, pur, level.ld.kit_id, 1.0)
	return ctx.things
