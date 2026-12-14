extends RefCounted
## FurnishSets - a furnished room's furniture sets and colours (generators/rooms/furnish.gd calls it): a purpose's
## "sets" put in before anything else, each a block of cells (a kit's set, PropSets: a lounge's sofa round its table,
## seats facing a screen), and its "schemes", one picked for the room and worn by everything in it, so a room's seats,
## pillows, wall panels and rug are one colour scheme (Eric, 14 Dec). And the pictures a piece "pick"s: one each from
## its lists, none twice in a room while there are others (no two windows onto the same world: FurnishPut.pictures).
##   "sets": ["ln_conversation", {"set": ["ln_conversation", "ln_meeting"], "count": [0, 1], "pick": {...}}, ...]
## Each item is a set's id, or a dictionary: "set", the id or a list to try in turn (the first that fits: a big set,
## else a small one); "count", how many (n or [least, most], as a piece's); "pictures" and "pick", pictures for its
## pieces (a display's screens).
## A set goes where all its cells are free (the room's, not kept clear, nothing on them): one that says "against"
## "front" (or "back") with that row of its cells along a wall, as near the middle of the room as it can (a view
## centred on its wall), one that does not out on the floor, off the walls, anywhere it fits (Eric: "not necessarily
## the middle"). An item's "either" lists sets to try in an order drawn, so lounges differ. A room none fits is
## furnished by the purpose's "small" instead. It must not cut off any part of the room, and the cells round it are kept clear,
## a walkway all round it. Its cells are its own from then on (the pruning that keeps a room walkable counts them).

const Put := preload("res://generators/rooms/furnish_put.gd")
const DIRS := GenContext.DIRS
const NAMES := GenContext.NAMES


## The scheme a room's things wear: one of the purpose's "schemes", or "" (and nothing drawn) if it has none.
static func scheme_for(ctx: GenContext, pur: Dictionary) -> String:
	var list: Array = pur.get("schemes", [])
	return "" if list.is_empty() else str(list[ctx.rng.randi() % list.size()])


## The purpose's sets, each put in where one fits. Whether any went in (a room too small for them has none).
static func place(ctx: GenContext, fp: Dictionary, cells: Array, pur: Dictionary, amount: float) -> bool:
	fp["fixed"] = fp.get("fixed", {})
	fp["sets"] = []
	for item in pur.get("sets", []):
		var sc: Dictionary = item if item is Dictionary else {"set": item}
		var cnt: Variant = sc.get("count", 1)
		var n := Put.how_many(ctx, {"count": cnt}, cells.size(), amount)
		if int(cnt[0] if cnt is Array else cnt) >= 1:
			n = maxi(n, 1)                           # a room's set is what it is for: a sparse room still has one
		for k in n:
			for id in _order(ctx, sc):
				if _put(ctx, fp, cells, str(id), sc):
					break
	return not fp["sets"].is_empty()


## The sets to try for an item, in turn: its "set" (one, or a list in order), or its "either" in an order drawn.
static func _order(ctx: GenContext, sc: Dictionary) -> Array:
	if not sc.has("either"):
		return sc["set"] if sc["set"] is Array else [sc["set"]]
	var ids: Array = (sc["either"] as Array).duplicate()
	for i in range(ids.size() - 1, 0, -1):
		var j := ctx.rng.randi() % (i + 1)
		var t: Variant = ids[i]
		ids[i] = ids[j]
		ids[j] = t
	return ids


## A room too small for its purpose's sets is furnished by its "small" instead (Eric, 14 Dec: in a small room "the
## seats, sofas, and artwork against the walls, the table in the middle"): the purpose with those keys over its own.
static func small(pur: Dictionary) -> Dictionary:
	var out := pur.duplicate()
	for k in pur["small"]:
		out[k] = pur["small"][k]
	out.erase("small")
	out.erase("sets")
	return out


static func _put(ctx: GenContext, fp: Dictionary, cells: Array, id: String, sc: Dictionary) -> bool:
	var d := LM.set_def(str(fp["kit"]), id)
	if d.is_empty():
		return false
	var against := str(d.get("against", ""))
	var f0 := ctx.rng.randi() % 4
	var best := Vector2i(-1, -1)
	var best_f := -1
	for k in 4:                                      # its facing drawn first; the others if it fits no other way
		var f := (f0 + k) % 4
		var spots: Array = cells.filter(func(c: Vector2i) -> bool:
			return _fits(ctx, fp, LevelData.footprint(c, d, NAMES[f]), f, against))
		if spots.is_empty():
			continue
		best_f = f
		if against == "":                            # out in the open: anywhere it fits, not always the middle
			best = spots[ctx.rng.randi() % spots.size()]
		else:                                        # against a wall: as near the middle of it as it fits
			best = _nearest(spots, d, NAMES[f], fp["sum"])
		break
	if best_f < 0:
		return false
	var e := {"at": [best.x, best.y], "set": id, "face": NAMES[best_f]}
	if sc.has("pictures"):                           # the same for every one: a display's screens, in turn
		e["pictures"] = sc["pictures"]
	if sc.has("pick"):
		e["pictures"] = Put.pictures(ctx, fp, sc["pick"])
	var foot := LevelData.footprint(best, d, NAMES[best_f])
	for q in foot:
		fp["taken_here"][q] = true
		fp["fixed"][q] = true
	for q in foot:                                   # a walkway all round it
		for dv in DIRS:
			if fp["inside"].has(q + dv) and not fp["fixed"].has(q + dv):
				fp["keep"][q + dv] = true
	fp["sets"].append([foot, e])
	return true


## Of the cells a set could be put in, the one that puts its middle nearest `sum` (the room's middle).
static func _nearest(spots: Array, d: Dictionary, face: String, sum: Vector2) -> Vector2i:
	var best: Vector2i = spots[0]
	var near := INF
	for c in spots:
		var mid := Vector2.ZERO
		var foot := LevelData.footprint(c, d, face)
		for q in foot:
			mid += Vector2(q)
		var far := (mid / foot.size()).distance_to(sum)
		if far < near - 0.01:
			best = c
			near = far
	return best


## Its cells are all free; the row "against" says is along a wall and the rest are off the walls; and nothing is cut off.
static func _fits(ctx: GenContext, fp: Dictionary, foot: Array, f: int, against: String) -> bool:
	var own := {}
	for q in foot:
		if not Put.is_free(ctx, fp, q):
			return false
		own[q] = true
	var wall_side := f if against == "front" else ((f + 2) % 4 if against == "back" else -1)
	for q in foot:
		for d in 4:
			var n: Vector2i = q + DIRS[d]
			if own.has(n):
				continue
			if d == wall_side:
				if ctx.g[n.y][n.x] != "#":                # its back or front row needs solid wall, not a way in
					return false
			elif not fp["inside"].has(n) or fp["taken_here"].has(n):
				return false
	var blocked: Dictionary = fp["taken_here"].duplicate()
	for q in foot:
		blocked[q] = true
	return not Put.cut_off(fp, blocked)


## The sets as level things, and their cells marked used, with the room's scheme on everything placed in it.
static func finish(ctx: GenContext, fp: Dictionary, scheme: String, placed: Array) -> void:
	for st in fp.get("sets", []):
		for q in st[0]:
			ctx.used[q] = true
		if scheme != "":
			st[1]["scheme"] = scheme
		ctx.things.append(st[1])
	if scheme != "":
		for pc in placed:
			pc[1]["scheme"] = scheme
