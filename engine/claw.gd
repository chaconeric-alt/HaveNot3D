extends RefCounted
## ClawCabinet - a claw machine (Port Liberty's prize arcade, the design doc "Port Liberty: level spec", capability 11):
## a prop whose `use` is a panel with "panel": "claw" holds real goods ("holds") behind its glass, caged (Pickup.caged:
## not taken by touch or by E). Its model says where they can be: "claw_grid" [columns, rows] laid over "claw_box"
## [x0, z0, x1, z1] in its own space (its "slots" sit on the grid's cells), and where a prize comes out, "hatch" [x, y, z].
##   the "claw" effect ({"at": [column, row]}, from the claw panel's drop: PanelClaw) closes the claw there, over the
##     good nearest it: the grip comes from how far off the claw is (in cells) against what the good allows (its item's
##     "grip": 1 for a box, less for a round or heavy thing, 0 for one no claw can lift), so the same aim always does the
##     same. A good gripped goes to the hatch, uncaged, and is marked won on the cabinet (it is there on the next visit,
##     until it is taken; taken, it is gone for good by its key, as any held thing).
##   the "release" effect opens the cabinet's hatch (repaired, or a key): every good still caged comes out.
## The last drop's outcome is kept (ClawCabinet.last: {"won", "name", "near"}) for the panel to show.
class_name ClawCabinet

const REACH := 0.5               # cells the claw may be off a good with a grip of 1 and still lift it
const NEAR := 1.25               # within this many cells, it touches the good and slips

static var last: Dictionary = {}


static func register(reg: EffectRegistry) -> void:
	reg.register("claw", ClawCabinet.fx_claw)
	reg.register("release", ClawCabinet.fx_release)


## Is this level entry a claw machine (its use is a claw panel)?
static func is_claw(e: Dictionary) -> bool:
	var u: Variant = e.get("use", {})
	return u is Dictionary and str((u as Dictionary).get("panel", "")) == "claw"


static func grid(pr: Prop) -> Vector2i:
	var g: Array = pr.meta.get("claw_grid", [6, 4])
	return Vector2i(int(g[0]), int(g[1]))


## The goods still behind its glass.
static func goods(pr: Prop) -> Array:
	var key := Game.interaction.key_of(pr) + "/holds."
	var out: Array = []
	for n in pr.level.get_children():
		if n is Pickup and not n.is_queued_for_deletion() and n.caged() and str(n.get_meta("key", "")).begins_with(key):
			out.append(n)
	return out


## Where a good is on the grid, in cells (a slot's middle is a whole number and a half off: 0.5 is the first cell).
static func cell_of(pr: Prop, pk: Node3D) -> Vector2:
	var box: Array = pr.meta.get("claw_box", [-0.5, -0.3, 0.5, 0.3])
	var g := grid(pr)
	var local: Vector3 = pr.transform.affine_inverse() * pk.position
	var u := (local.x - float(box[0])) / maxf(0.01, float(box[2]) - float(box[0]))
	var v := (local.z - float(box[1])) / maxf(0.01, float(box[3]) - float(box[1]))
	return Vector2(u * g.x, v * g.y)


## The good nearest the claw over cell `at`, and how many cells off it is: [Pickup or null, distance].
static func nearest(pr: Prop, at: Vector2i) -> Array:
	var claw := Vector2(at) + Vector2(0.5, 0.5)
	var best: Node3D = null
	var bd := INF
	for pk in goods(pr):
		var d := claw.distance_to(cell_of(pr, pk))
		if d < bd:
			bd = d
			best = pk
	return [best, bd]


## How many cells off the claw may be and still lift this good.
static func reach(pk: Node) -> float:
	return REACH * clampf(float(pk.d.get("grip", 1.0)), 0.0, 1.0)


## {"at": [column, row]}: the claw closes over that cell of the cabinet that ran it.
static func fx_claw(ef: Dictionary, ctx: Dictionary) -> void:
	last = {"won": false, "name": "", "near": false}
	var pr: Variant = ctx.get("prop")
	if not (pr is Prop) or not is_instance_valid(pr):
		return
	var a: Array = ef.get("at", [0, 0])
	var got: Array = nearest(pr, Vector2i(int(a[0]), int(a[1])))
	var pk: Node3D = got[0]
	if pk == null:
		return
	last["name"] = str(pk.d.get("name", ""))
	if float(got[1]) <= reach(pk) + 0.001:
		release(pr, pk, 0)
		last["won"] = true
		LM.sound("pickup")
	elif float(got[1]) <= NEAR:
		last["near"] = true


## {"type": "release"}: every good still caged in the cabinet that ran it, out through its hatch.
static func fx_release(_ef: Dictionary, ctx: Dictionary) -> void:
	var pr: Variant = ctx.get("prop")
	if not (pr is Prop) or not is_instance_valid(pr):
		return
	var i := 0
	for pk in goods(pr):
		release(pr, pk, i)
		i += 1


## A good out of its cabinet: at the hatch (side by side, if several), uncaged, and marked won on the cabinet so the
## next visit makes it there.
static func release(pr: Prop, pk: Node3D, i: int) -> void:
	Game.interaction.set_mark(pr, "won" + str(pk.get_meta("key", "")).get_slice("/holds", 1))
	pk.position = hatch_at(pr, i)
	pk.uncage()


## Where the i-th good out of its hatch lies, in the level.
static func hatch_at(pr: Prop, i: int) -> Vector3:
	var h: Vector3 = LM.vec(pr.meta.get("hatch", [0.0, 0.0, 0.9]))
	h.x += (float(i % 3) - 1.0) * 0.35
	return pr.transform * h


## Was the held good with this suffix (".2") of the thing with this key won on an earlier visit (the level's memory)?
static func won_key(key: String, suffix: String) -> bool:
	return key != "" and (State.memory()["marks"] as Dictionary).get(key, {}).has("won" + suffix)
