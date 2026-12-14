extends SelfTestPart
## Nothing walks into what blocks (Eric, 13 Dec: a mall rat on the Robotorium's Ground Floor went back and forth between
## the caved-in drop-off and a wall: the rubble is one cell wide and three long, but blocked only the cell it was put
## at, so the walking graph sent monsters to a cell inside it). Every prop that blocks the way (a placement's `blocks`,
## or a solid at least 1.4 m wide) must shut, for walking, every open cell whose middle its solid box covers: where it
## does not, a monster's route ends inside it.

const INSET := 0.3               # metres in from the box's sides a cell's middle must be to count as inside it


func run() -> void:
	var missed: Array = []
	var n := 0
	for p in level.get_children():
		if not p is Prop:
			continue
		var meta := LM.model_meta(p.e.get("kit", level.kit_id), str(p.e.get("prop", "")))
		if not p.e.get("blocks", meta.has("solid") and float(meta["solid"][0]) >= 1.4) or not meta.has("solid") or not p.e.get("solid", true):
			continue
		n += 1
		var box := _solid(p)
		if box.size == Vector3.ZERO:
			continue
		var storey := level.floor_of(p.global_position)
		for cell in _cells_under(box):
			var mid := level.center(cell, storey * level.H)
			if level.open_s(cell.x, cell.y, storey) and not level.is_blocked(cell, storey) and _inside(box, mid):
				missed.append("%s at %s: %s" % [str(p.e.get("prop", "?")), level.cell_of(p.global_position), cell])
	say(missed.is_empty(), "every prop that blocks the way shuts every cell it stands on (%d props%s)" % [n,
		"" if missed.is_empty() else "; open inside: " + ", ".join(missed.slice(0, 4))])


## Its solid box, in the level's space, from its collision shapes.
func _solid(p: Node3D) -> AABB:
	var box := AABB()
	var first := true
	for c in p.find_children("*", "CollisionShape3D", true, false):
		var cs := c as CollisionShape3D
		if not cs.shape is BoxShape3D:
			continue
		var b := cs.global_transform * AABB(-(cs.shape as BoxShape3D).size / 2.0, (cs.shape as BoxShape3D).size)
		box = b if first else box.merge(b)
		first = false
	return box


func _cells_under(box: AABB) -> Array:
	var a := level.cell_of(box.position)
	var b := level.cell_of(box.end)
	var out: Array = []
	for y in range(mini(a.y, b.y), maxi(a.y, b.y) + 1):
		for x in range(mini(a.x, b.x), maxi(a.x, b.x) + 1):
			out.append(Vector2i(x, y))
	return out


func _inside(box: AABB, at: Vector3) -> bool:
	return at.x > box.position.x + INSET and at.x < box.end.x - INSET and at.z > box.position.z + INSET and at.z < box.end.z - INSET
