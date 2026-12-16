extends Node
## ActorRider - an actor that rides another: a part of something bigger with its own health and armour (an actor entry's
## "rides"; the design doc's "4-5 Landing Zone 2 and Concourse B", section 15: the Brain Cradle on the Eggernaut's
## crown):
##   "rides": {"tag": "eggernaut", "at": [0, 5.4, -0.3], "bone": "head"}
## Each physics frame it is put where its host is, `at` metres from the host's origin in the host's own frame (its
## front +z, as every actor faces), or from the named bone of its host's skeleton if it has one: it turns and moves with the host, and does
## not walk, fall or fly of its own accord. What its death does to the host is its entry's "on_death" (the effects run
## where it fell: `pacify` the host's tag). Its host dead or gone, it lets go and falls to the floor below (a turret
## falls too: it is the rider that drops it).
class_name ActorRider

var a: Actor
var host: Actor = null
var at := Vector3.ZERO
var _bone := -1
var _skel: Skeleton3D = null
var _rode := false                # it has been on its host (so it falls when the host is gone)
var _fall := 0.0                  # its speed falling, metres a second


func setup(actor: Actor) -> void:
	a = actor
	var r: Dictionary = a.e["rides"]
	var o: Array = r.get("at", [0, 2, 0])
	at = Vector3(float(o[0]), float(o[1]), float(o[2]))
	_find.call_deferred(str(r.get("tag", "")), str(r.get("bone", "")))


func _find(tag: String, bone: String) -> void:
	for n in a.level.things_by_tag.get(tag, []):
		if n is Actor and n != a and is_instance_valid(n):
			host = n
			a.add_collision_exception_with(n)        # (its body sits on the host's: they do not shove each other)
			n.add_collision_exception_with(a)
			break
	if host != null and bone != "":
		_skel = LM.find_type(host.vis, "Skeleton3D") as Skeleton3D
		_bone = _skel.find_bone(bone) if _skel != null else -1


## Riding now: its host is there and alive.
func riding() -> bool:
	return host != null and is_instance_valid(host) and not host.dead


func _physics_process(dt: float) -> void:
	if a.dead:
		return
	if not riding():
		if _rode:
			_drop(dt)
		return
	_rode = true
	var base: Transform3D = host.global_transform
	if _skel != null and _bone >= 0:
		base = _skel.global_transform * _skel.get_bone_global_pose(_bone)
	a.global_position = base * at
	a.global_rotation.y = host.global_rotation.y
	a.velocity = Vector3.ZERO


## Its host gone: down to the floor under it, faster as it falls.
func _drop(dt: float) -> void:
	var fy := a.level.floor_y(a.global_position)
	if a.global_position.y <= fy + 0.01:
		_fall = 0.0
		return
	_fall += 9.8 * dt
	a.global_position.y = maxf(fy, a.global_position.y - _fall * dt)
	a.velocity = Vector3.ZERO
