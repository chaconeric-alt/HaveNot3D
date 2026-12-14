extends RefCounted
## TrimDeco - a trim's "pattern": "deco" (SPEC 4.1): Port Liberty's painted lines and circles (the brief: "angular
## coloured line/circle overlays with corner, T-junction, end-cap and plain variants"). Along every wall of the room a
## stripe runs at one of two heights, three cells at each; where it changes it climbs or drops in a sharp diagonal
## across the middle of the cell; now and then a painted disc sits behind it. It stops at doorways and openings as the
## bands do, and ends where the wall ends. The stripe's heights, its thickness and the discs' size are the trim's
## ("low", "high", "line", "disc"); the same cells always get the same pattern. Flat paint (or glowing, the trim's
## "glow"), batched one draw for the stripes and one for the discs of each colour; no collision, no shadows.
class_name TrimDeco

const LOW := 0.95               # the stripe's two heights over the floor, metres
const HIGH := 2.15
const LINE := 0.14              # its thickness
const DISC := 0.62              # a disc's radius
const RUN := 3                  # cells at one height before it changes
const STRIPE_DEPTH := 0.13           # out from the wall's face, past its panels' relief (a kit's walls stand up to 0.1 proud)
const DISC_DEPTH := 0.1

var ld: LevelData
var by: Dictionary = {}         # colour and glow -> [colour, glow, stripes, discs]


func _init(data: LevelData) -> void:
	ld = data


## The pattern on side d of the cell at p (storey f), in the trim's colour: a stripe, maybe a disc.
func add(t: Dictionary, col: Color, glow: float, c: Dictionary, p: Vector2i, f: int, d: int) -> void:
	var key := "%s|%s" % [col.to_html(), glow]
	if not by.has(key):
		by[key] = [col, glow, [], []]
	var hz := Vector3(LevelData.DIRS[d].x, 0, LevelData.DIRS[d].y)
	var along := Vector3(absf(hz.z), 0, absf(hz.x))
	var normal := Vector3(absf(hz.x), 0, absf(hz.z))
	var u: int = p.x if hz.z != 0.0 else p.y
	var face := ld.C / 2.0 - (0.15 if c["edges"].get(d, "") != "" else 0.0)
	var base := ld.center(p, f * ld.H) + hz * face
	var h0 := _height(t, u)
	var h1 := _height(t, u + 1)
	var line := float(t.get("line", LINE))
	var q := ld.C / 4.0
	if is_equal_approx(h0, h1):
		by[key][2].append(_stripe(base, hz, along, normal, Vector2(-2.0 * q, h0), Vector2(2.0 * q, h0), line))
		if _disc_here(u, d, f):
			var r := float(t.get("disc", DISC))
			var at := base - hz * (DISC_DEPTH / 2.0) + Vector3.UP * h0
			by[key][3].append(_disc(at, along, normal, r))
	else:                                        # a stub, the climb (or drop) across the middle, a stub
		by[key][2].append(_stripe(base, hz, along, normal, Vector2(-2.0 * q, h0), Vector2(-q, h0), line))
		by[key][2].append(_stripe(base, hz, along, normal, Vector2(-q, h0), Vector2(q, h1), line))
		by[key][2].append(_stripe(base, hz, along, normal, Vector2(q, h1), Vector2(2.0 * q, h1), line))


## The batches, as children of `holder`.
func build(holder: Node3D) -> void:
	for k in by:
		var mat := _paint(by[k][0], by[k][1])
		if not by[k][2].is_empty():
			holder.add_child(_cloud(BoxMesh.new(), by[k][2], mat, "TrimDeco"))
		if not by[k][3].is_empty():
			var cyl := CylinderMesh.new()
			cyl.top_radius = 0.5
			cyl.bottom_radius = 0.5
			cyl.height = 1.0
			cyl.radial_segments = 24
			cyl.rings = 1
			holder.add_child(_cloud(cyl, by[k][3], mat, "TrimDisc"))


## The height of the stripe at run position u: three cells low, three high.
func _height(t: Dictionary, u: int) -> float:
	var low := float(t.get("low", LOW))
	var high := float(t.get("high", HIGH))
	return low if posmod(floori(u / float(RUN)), 2) == 0 else high


## A disc on the middle cell of a run, on about one run in three.
func _disc_here(u: int, d: int, f: int) -> bool:
	return posmod(u, RUN) == 1 and posmod(floori(u / float(RUN)) * 7 + d * 3 + f * 5, 3) == 0


## A piece of stripe from a to b (along the wall, height), standing just out from the face.
func _stripe(base: Vector3, hz: Vector3, along: Vector3, normal: Vector3, a: Vector2, b: Vector2, line: float) -> Transform3D:
	var run := along * (b.x - a.x) + Vector3.UP * (b.y - a.y)
	var across := (Vector3.UP * (b.x - a.x) - along * (b.y - a.y)).normalized() * line
	var basis := TrimDeco._right_handed(Basis(run, across, normal * STRIPE_DEPTH))
	var mid := base - hz * (STRIPE_DEPTH / 2.0) + along * ((a.x + b.x) / 2.0) + Vector3.UP * ((a.y + b.y) / 2.0)
	return Transform3D(basis, mid)


## A disc of radius r flat on the face: a cylinder lying along the wall's normal.
func _disc(at: Vector3, along: Vector3, normal: Vector3, r: float) -> Transform3D:
	return Transform3D(TrimDeco._right_handed(Basis(along * 2.0 * r, normal * DISC_DEPTH, Vector3.UP * 2.0 * r)), at)


## A basis turned the right way round, so its faces are not culled inside out.
static func _right_handed(b: Basis) -> Basis:
	if b.determinant() < 0.0:
		b.z = -b.z
	return b


static func _paint(col: Color, glow: float) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = col
	mat.roughness = 0.75
	if glow > 0.0:
		mat.emission_enabled = true
		mat.emission = col
		mat.emission_energy_multiplier = glow
	return mat


static func _cloud(mesh: Mesh, lst: Array, mat: Material, nm: String) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = lst.size()
	for i in lst.size():
		mm.set_instance_transform(i, lst[i])
	var mi := MultiMeshInstance3D.new()
	mi.multimesh = mm
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.name = nm
	return mi
