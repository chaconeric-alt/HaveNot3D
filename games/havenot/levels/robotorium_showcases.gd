extends SelfTestPart
## The mall's showcase windows (Eric, 12 Dec: his pictures of window displays "not associated with a specific store",
## made into windows that look deep, like SVELTE's, in the walls in place of their plain mannequin displays),
## checked by script in a level that has them (called by robotorium_lz1_test.gd and robotorium_a_test.gd, each with how
## many it has):
##   Each is set into a wall, open floor in front of it: the wall piece is the wall's face there (LevelHung.FACE: no
##     tile is laid over it), and the rock behind it, where its display is, occludes nothing.
##   Each case shows every card of its picture (heads 8, helix 6, fountain 8, and the fountain's glyph sign), every card
##     but the back wall cut out along its outline; the cards stand behind the glass, the back wall furthest.
##   Seen from where it is made to be seen from (6 m out, at eye height) every card lies within the back wall's
##     outline and is drawn at the back wall's scale: each made bigger by as much as it stands further back.
##   The fountain's glyph sign is over its window, on the side it is seen from.

const EYE_D := 6.0                     # (kits_robotorium_vitrine.py: EYE_D, EYE)
const EYE := 1.62
const CARDS := {"heads": 8, "helix": 6, "fountain": 8}

var expected := 0


func _init(r: SelfTest, how_many: int) -> void:
	super(r)
	expected = how_many


func run() -> void:
	var cases: Array = level.things_by_tag.get("showcase", []).filter(func(n: Node) -> bool: return n is Prop)
	var names: Array = cases.map(func(p: Prop) -> String: return str(p.e["prop"]).trim_prefix("rt_showcase_"))
	say(cases.size() == expected and names.all(func(n: String) -> bool: return CARDS.has(n)), "the level has its %d showcase windows (%s)" % [expected, names])
	var bad := {"wall": [], "cards": [], "order": [], "lined": []}
	var faced := LevelOccluders.faced(level.ld)
	for p in cases:
		var n := str((p as Prop).e["prop"]).trim_prefix("rt_showcase_")
		if not _set_in(p, faced):
			bad["wall"].append(n)
		if not _cards(p, n):
			bad["cards"].append(n)
		if not _order(p):
			bad["order"].append(n)
		if not _lined_up(p):
			bad["lined"].append(n)
	say(bad["wall"].is_empty(), "  each is set into a wall, open floor in front: it is the wall's face there, no tile over it, and the rock behind it occludes nothing (not %s)" % [bad["wall"]])
	say(bad["cards"].is_empty(), "  each shows every card of its picture, all but the back wall cut out along their outlines (not %s)" % [bad["cards"]])
	say(bad["order"].is_empty(), "  the cards stand behind the glass, the back wall furthest (not %s)" % [bad["order"]])
	say(bad["lined"].is_empty(), "  seen from 6 m out at eye height every card lies within the back wall, drawn at its scale (not %s)" % [bad["lined"]])
	_sign(cases)


func _pics(p: Prop) -> Dictionary:
	var out := {}
	for c in p.inst.get_children():
		if str(c.name).begins_with("Picture_"):
			out[str(c.name).trim_prefix("Picture_")] = c
	return out


## How far behind the glass a thing stands (the case faces out along its +Z).
func _depth(p: Prop, q: Node3D) -> float:
	return (p.global_position - q.global_position).dot(p.global_transform.basis.z)


func _set_in(p: Prop, faced: Dictionary) -> bool:
	var out := p.global_transform.basis.z
	var front := level.cell_of(p.global_position + out * 1.0)
	var rock := level.cell_of(p.global_position - out * 1.0)
	var d := LevelData.DIRS.find(rock - front)
	return d >= 0 and level.is_open(front.x, front.y) and not level.is_blocked(front) and not level.is_open(rock.x, rock.y) \
		and str(level.ld.hung.get(Vector4i(front.x, front.y, 0, d), "")) == LevelHung.FACE and faced.has(Vector3i(rock.x, rock.y, 0))


func _cards(p: Prop, n: String) -> bool:
	var pics := _pics(p)
	var cut := 0
	for k in pics:
		if k == "sign":
			continue
		var m := (pics[k] as MeshInstance3D).get_surface_override_material(0) as BaseMaterial3D
		if (m.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR) == (k != "back"):
			cut += 1
	var sign := 1 if n == "fountain" else 0
	return pics.size() == CARDS[n] + sign and cut == CARDS[n] and pics.has("back") and pics.has("sign") == (sign == 1)


func _order(p: Prop) -> bool:
	var pics := _pics(p)
	var back := _depth(p, pics["back"])
	for k in pics:
		var d := _depth(p, pics[k])
		if k != "back" and k != "sign" and (d < 0.2 or d >= back):
			return false
	return true


## Where a point, seen from the eye, falls on the back wall: in the back card's own metres from its middle.
func _on_back(eye: Vector3, at: Vector3, back: MeshInstance3D) -> Vector2:
	var nrm := back.global_transform.basis.z
	var t := (back.global_position - eye).dot(nrm) / (at - eye).dot(nrm)
	var hit := back.global_transform.affine_inverse() * (eye + (at - eye) * t)
	return Vector2(hit.x, hit.y)


## The back wall's metres per pixel of its picture.
func _scale(q: MeshInstance3D) -> float:
	var tex := ((q.get_surface_override_material(0) as BaseMaterial3D).albedo_texture)
	return (q.mesh as QuadMesh).size.x / float(tex.get_width())


func _lined_up(p: Prop) -> bool:
	var pics := _pics(p)
	var back := pics["back"] as MeshInstance3D
	var half := (back.mesh as QuadMesh).size / 2.0
	var per_px := _scale(back)
	var eye := p.global_position + p.global_transform.basis.z * EYE_D + Vector3.UP * EYE
	for k in pics:
		if k == "back" or k == "sign":
			continue
		var q := pics[k] as MeshInstance3D
		var s: Vector2 = (q.mesh as QuadMesh).size / 2.0
		var a := _on_back(eye, q.global_transform * Vector3(-s.x, -s.y, 0), back)
		var b := _on_back(eye, q.global_transform * Vector3(s.x, s.y, 0), back)
		var tex := ((q.get_surface_override_material(0) as BaseMaterial3D).albedo_texture)
		var drawn := absf(b.x - a.x) / float(tex.get_width())
		for c in [a, b]:
			if absf(c.x) > half.x + 0.01 or absf(c.y) > half.y + 0.01:
				return false
		if absf(drawn / per_px - 1.0) > 0.01:
			return false
	return true


func _sign(cases: Array) -> void:
	var ok := true
	var n := 0
	for p in cases:
		var pics := _pics(p)
		if not pics.has("sign"):
			continue
		n += 1
		var s := pics["sign"] as Node3D
		var back := pics["back"] as MeshInstance3D
		var top := back.global_position.y + (back.mesh as QuadMesh).size.y / 2.0
		ok = ok and _depth(p, s) < -0.1 and s.global_position.y > 2.4 and s.global_position.y < top + 1.0
	say(ok and n == cases.filter(func(p: Prop) -> bool: return str(p.e["prop"]) == "rt_showcase_fountain").size(), "  the fountain's glyph sign is lit over its window, on the side it is seen from (%d)" % n)
