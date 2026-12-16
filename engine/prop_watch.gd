extends Node
## PropWatch - a prop that watches (a security camera; Port Liberty's camera clusters). Its placement's "watch":
## {"range": 14, "cone": 80, "eye": 2.4, "every": 0.4, "again": 8, "do": [effects], "when", "unless"}. Every "every"
## seconds it looks: is the player within "range" metres, inside its "cone" (degrees across, about the way the prop
## faces), and in a clear line from its "eye" (metres above the prop's foot; LevelPerception)? From not seeing to
## seeing is a sighting: its "do" runs once, at the prop, and no other sighting counts for "again" seconds.
## It looks only while it works: the systems its placement "needs" are right and it is not "broken"; its "do" runs only
## while its "when" flag is set and "unless" not (a camera that sees everyone but minds only the unregistered). A camera
## with no "watch" is scenery and costs nothing. Its model's "status" material shows which it is: dark (not working),
## green (watching), red (it sees you). `sightings` counts them (the self-test). A Tagger Gun's paint landing near its
## eye (Paint) blinds it for good: it looks no more, its lamp dark; the level's memory keeps it painted.
## SPEC.md 4.5.
class_name PropWatch

const OFF := Color(0.06, 0.06, 0.07)
const IDLE := Color(0.15, 1.6, 0.35)
const SEEN := Color(2.2, 0.15, 0.1)

var prop: Prop
var spec: Dictionary = {}
var sightings := 0
var seeing := false
var _wait := 0.0
var _quiet := 0.0
var _lamp: StandardMaterial3D
var painted := false              # its eye painted over (Paint): blind for good


## Give a prop placed with "watch" its watching; nothing for any other.
static func attach(p: Prop) -> void:
	if not (p.e.get("watch") is Dictionary) or p.e.get("broken", false):
		return
	var w := PropWatch.new()
	w.name = "Watch"
	w.prop = p
	w.spec = p.e["watch"]
	p.add_child(w)
	w.add_to_group("cameras")
	w._dress()


## The status lamp: every surface of the model wearing a material named "status" wears this one instead.
func _dress() -> void:
	_lamp = StandardMaterial3D.new()
	_lamp.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_lamp.albedo_color = OFF
	_dress_node(prop.inst)
	_wait = float(spec.get("every", 0.4)) * 0.5


func _dress_node(n: Node) -> void:
	if n is MeshInstance3D and n.mesh != null:
		for s in n.mesh.get_surface_count():
			var m: Material = n.mesh.surface_get_material(s)
			if m != null and m.resource_name == "status":
				n.set_surface_override_material(s, _lamp)
	for c in n.get_children():
		_dress_node(c)


## Does it work now: the systems it needs?
func working() -> bool:
	var needs: Variant = prop.e.get("needs")
	return not painted and not (needs is Dictionary and not prop.level.systems.ok(needs))


## Painted over (Paint): blind for good.
func paint() -> void:
	if painted:
		return
	painted = true
	seeing = false
	_lamp.albedo_color = OFF
	Events.emit("camera.blinded", {"key": str(prop.get_meta("key", "")), "tag": prop.tag})


## Where it looks from: its eye, out from the wall it hangs on.
func eye_at() -> Vector3:
	return prop.global_position + Vector3(0, float(spec.get("eye", 2.4)), 0) + prop.global_transform.basis.z * 0.5


func remember() -> Dictionary:
	return {"painted": true} if painted else {}


func recall(r: Dictionary) -> void:
	if r.get("painted", false):
		painted = true


## Does a sighting count now: its "when" flag set, its "unless" not?
func minding() -> bool:
	if spec.has("when") and not Game.has_flag(spec["when"]):
		return false
	return not (spec.has("unless") and Game.has_flag(spec["unless"]))


func _physics_process(dt: float) -> void:
	_quiet -= dt
	_wait -= dt
	if _wait > 0.0:
		return
	_wait = float(spec.get("every", 0.4))
	var on := working()
	var sees := on and looks()
	_lamp.albedo_color = OFF if not on else (SEEN if sees else IDLE)
	if sees and not seeing and _quiet <= 0.0 and minding():
		sightings += 1
		_quiet = float(spec.get("again", 8.0))
		Events.emit("camera.saw", {"key": str(prop.get_meta("key", "")), "tag": prop.tag})
		Game.run_effects(spec.get("do", []), {"at": prop.global_position, "prop": prop})
	seeing = sees


## Is the player in its range, inside its cone and in a clear line from its eye?
func looks() -> bool:
	var pl: Node3D = Game.player
	if pl == null or not is_instance_valid(pl) or pl.get("dead"):
		return false
	var ahead := prop.global_transform.basis.z
	var eye := eye_at()
	var to := pl.global_position + Vector3(0, 1.0, 0) - eye
	if to.length() > float(spec.get("range", 14.0)):
		return false
	var flat := Vector3(to.x, 0, to.z)
	if flat.length() > 0.5 and rad_to_deg(Vector3(ahead.x, 0, ahead.z).angle_to(flat)) > float(spec.get("cone", 80.0)) / 2.0:
		return false
	return prop.level.perception.sees(eye, pl)
