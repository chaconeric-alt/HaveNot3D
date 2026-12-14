extends RefCounted
## PropSets - furniture laid out together: a kit's "sets" (SPEC 2.3), each a level thing ({"set": id, "at", "face",
## "scheme"}, SPEC 4.5) that makes all its pieces where they stand to one another, so a lounge reads as one: a sofa
## round a table with chairs across it, seats facing a screen on the wall, a lamp at each end of a sofa, a rug under
## them, a light hung from the ceiling over their middle (Eric, 14 Dec: furniture "arranged to work together (versus
## individual pieces sitting isolated)").
##
## A set covers its "cells" ([across, deep], as a model's), from the cell it is put in east and south, and stands in
## their middle, facing its "face". Each piece is a Prop, put "at" [x, z] metres from the middle in the set's own frame
## (z towards its front) and turned "turn" degrees from its facing; a piece hung on a wall (its model's "mount": "wall")
## stands there with its back to the wall's face, and one hung from the ceiling ("mount": "ceiling") at the ceiling's
## height over where it is put. The placement's "scheme" dresses every piece, and its "pictures" go to the pieces whose
## models have places of those names. Each piece is a part of the set (its key and "/<n>"), so one broken is not made
## again. Its cells are blocked to path-finding, unless it says "blocks": false: monsters go round the set as a whole,
## not into the gaps between its chairs.
class_name PropSets

const PASS_ON := ["solid", "lit", "scheme", "pictures", "hp", "use"]      # what a piece of a set may say for itself


## The set's level thing: its pieces, and a plain node where its middle is that stands for the set itself.
static func make(sp: Spawner, e: Dictionary, p: Vector2i, s: int, pos: Vector3) -> Node3D:
	var ld := sp.ld
	var d := LM.set_def(ld.kit_id, str(e["set"]))
	if d.is_empty():
		push_warning("Level %s: no furniture set called '%s'" % [ld.data.get("id"), e["set"]])
		return null
	var mid := Node3D.new()
	sp.level.add_child(mid)
	mid.position = pos + middle_offset(ld, d, e.get("face", "s"))
	mid.rotation.y = ld.face_yaw(e.get("face", "s"))
	var pieces: Array = d.get("pieces", [])
	for i in pieces.size():
		_piece(sp, e, mid, pieces[i], i, s)
	if e.get("blocks", d.get("blocks", true)):
		for q in LevelData.footprint(p, d, e.get("face", "s")):
			sp.level.block(q, true, s)
	return mid


## From the cell a set is put in to its middle: half its size in cells east and south, less the half a cell its own
## middle already is.
static func middle_offset(ld: LevelData, d: Dictionary, face: Variant) -> Vector3:
	var size := LevelData.cells_of(d, face)
	return Vector3((size.x - 1) * ld.C / 2.0, 0, (size.y - 1) * ld.C / 2.0)


## Where a piece stands, from the set's middle and facing.
static func spot(mid: Vector3, yaw: float, pc: Dictionary) -> Vector3:
	var at: Array = pc.get("at", [0, 0])
	return mid + Vector3(float(at[0]), 0, float(at[1])).rotated(Vector3.UP, yaw)


static func _piece(sp: Spawner, e: Dictionary, mid: Node3D, pc: Dictionary, i: int, s: int) -> void:
	var suffix := "/%d" % i
	if sp.part_gone(suffix):
		return                                       # broken on an earlier visit
	var meta := LM.model_meta(sp.ld.kit_id, str(pc.get("prop", "")))
	if meta.is_empty():
		push_warning("Level %s: set '%s' names a model the kit has not got: %s" % [sp.ld.data.get("id"), e["set"], pc.get("prop")])
		return
	var entry := {"prop": pc["prop"], "at": e["at"]}
	for k in PASS_ON:
		if pc.has(k):
			entry[k] = pc[k]
	if e.has("scheme") and not entry.has("scheme"):
		entry["scheme"] = e["scheme"]
	var places: Dictionary = meta.get("pictures", {})
	for place in e.get("pictures", {}):              # the placement's pictures, to the pieces that have those places
		if places.has(place):
			var pics: Dictionary = entry.get("pictures", {}).duplicate()
			pics[place] = e["pictures"][place]
			entry["pictures"] = pics
	var pr := Prop.new()
	sp.level.add_child(pr)
	pr.position = spot(mid.position, mid.rotation.y, pc)
	pr.rotation.y = mid.rotation.y + deg_to_rad(float(pc.get("turn", 0.0)))
	hang(sp.ld, pr, meta, s)
	pr.setup(sp.level, entry, sp.ld.kit_id)
	sp.key_part(pr, suffix)


## A piece hung from the ceiling ("mount": "ceiling": its model's origin where it meets the ceiling) is put at the
## ceiling's height over where it stands, in the room of the storey it is on.
static func hang(ld: LevelData, n: Node3D, meta: Dictionary, s: int) -> void:
	if meta.get("mount", "") == "ceiling":
		var c := ld.cell_of(n.position)
		n.position.y = ld.ceiling_y(c.x, c.y, s)


## The wall faces a set's wall-hung pieces cover (LevelHung: the plain wall behind them, and no window there):
## Vector4i(x, y, storey, side) for each.
static func hung(ld: LevelData, e: Dictionary) -> Array:
	var d := LM.set_def(ld.kit_id, str(e.get("set", "")))
	var out: Array = []
	if d.is_empty():
		return out
	var p := Vector2i(int(e["at"][0]), int(e["at"][1]))
	var s := int(e.get("level", 0))
	var yaw := ld.face_yaw(e.get("face", "s"))
	var mid := ld.center(p) + middle_offset(ld, d, e.get("face", "s"))
	for pc in d.get("pieces", []):
		var meta := LM.model_meta(ld.kit_id, str(pc.get("prop", "")))
		if meta.get("mount", "") != "wall":
			continue
		var at := spot(mid, yaw, pc)
		var back := -Vector3.BACK.rotated(Vector3.UP, yaw + deg_to_rad(float(pc.get("turn", 0.0))))
		var side := _dir(back)
		var along: Vector2i = LevelData.DIRS[(side + 1) % 4]
		var half: float = float(meta.get("solid", [1.0, 1.0, 1.0])[0]) / 2.0
		var c := ld.cell_of(at - back * 0.5)
		for k in range(-2, 3):
			var q: Vector2i = c + along * k
			var off := Vector3(ld.center(q) - at)
			if absf(off.x * along.x + off.z * along.y) < half + ld.C / 2.0 - 0.1:
				out.append(Vector4i(q.x, q.y, s, side))
	return out


## The one of the four directions (LevelData.DIRS) nearest a flat vector.
static func _dir(v: Vector3) -> int:
	var best := 0
	for k in 4:
		var dv: Vector2i = LevelData.DIRS[k]
		if v.x * dv.x + v.z * dv.y > v.x * LevelData.DIRS[best].x + v.z * LevelData.DIRS[best].y:
			best = k
	return best
