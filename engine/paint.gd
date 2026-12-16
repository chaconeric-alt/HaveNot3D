extends RefCounted
## Paint - what a tagger's shot leaves where it lands, and the eyes it paints over (the Robotorium design, Concourse A's
## Coolant Sticks & Tagger Guns: "a tool that paints over a camera's or turret's eye"; the Safety Dance: "blind the
## turret with a Tagger Gun"). A projectile whose def has "paint":
##   "paint": {"color": [1.0, 0.25, 0.85], "secs": 12, "fixed": 0}
## leaves a splat where it lands (the newest MAX_SPLATS kept), and paints whatever it hits that has an eye to paint:
##   a robot (Actor.paint, ActorBlind): it sees nothing for `secs` seconds; one that never moves (a turret, a watcher
##     over a rhythm floor) for `fixed` seconds, 0 for good
##   a searchlight's lamp (ActorSpotter): out for good
##   a watching camera (PropWatch) whose eye it lands near: blind for good
## A living thing wipes its eyes: the splat, and nothing else. The shot does no harm of its own unless its def says so.
class_name Paint

const MAX_SPLATS := 48
const NEAR_EYE := 1.2             # metres from a camera's eye that a splat paints it over


## The shot landed at `pos`, on `col` (or nothing), facing `normal`.
static func hit(lv: Level, col: Object, pos: Vector3, normal: Vector3, spec: Dictionary) -> void:
	var c := LM.col(spec.get("color"), Color(1.0, 0.25, 0.85))
	Paint.splat(lv, pos, normal, c)
	if col != null and is_instance_valid(col) and col.has_method("paint"):
		col.paint(spec)
	for w in lv.get_tree().get_nodes_in_group("cameras"):
		if is_instance_valid(w) and (w as PropWatch).eye_at().distance_to(pos) <= NEAR_EYE:
			(w as PropWatch).paint()


## A flat blot of paint on the surface at `pos`.
static func splat(lv: Level, pos: Vector3, normal: Vector3, c: Color) -> void:
	var cm := CylinderMesh.new()
	var r := randf_range(0.14, 0.24)              # (only how it looks: the global stream is fine)
	cm.top_radius = r
	cm.bottom_radius = r
	cm.height = 0.008
	cm.radial_segments = 10
	cm.rings = 1
	var mat := StandardMaterial3D.new()
	mat.albedo_color = c
	mat.emission_enabled = true
	mat.emission = c * 0.35
	mat.roughness = 0.35
	cm.material = mat
	var mi := MeshInstance3D.new()
	mi.mesh = cm
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	lv.add_child(mi)
	var n := normal.normalized() if normal.length() > 0.01 else Vector3.UP
	var side := Vector3.RIGHT if absf(n.dot(Vector3.RIGHT)) < 0.9 else Vector3.FORWARD
	var x := side.cross(n).normalized()
	mi.global_transform = Transform3D(Basis(x, n, x.cross(n)), pos + n * 0.012)
	mi.add_to_group("paint_splats")
	var all := lv.get_tree().get_nodes_in_group("paint_splats")
	if all.size() > MAX_SPLATS:
		all[0].queue_free()
