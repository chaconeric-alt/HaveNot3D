extends SkeletonModifier3D
## ActorSpine - a long body that goes the way its front went (Eric, 12 Dec: the Chatterpillar, "slithering like a
## snake"). A clip can wave a body but turns all of it with the actor, so a long tail swings round when its head turns.
## This turns each bone of the def's "spine" (its chain from the front back) toward the way the actor was heading when
## it stood where that bone is now, so the tail follows the head round a corner, up a wall, along a ceiling. The actor's
## recent path is kept a place every STEP metres; standing still for `settle` seconds the body straightens behind it.
## Def: "spine": {"bones": ["body1", ...], "most": 100 (degrees a bone may lie off the actor's heading), "settle": 2.0}.
## A skeleton modifier: it turns the bones after the clips have posed them, every frame. Draws no random numbers.
class_name ActorSpine

const STEP := 0.15                # metres between the places it remembers
const EASE := 10.0                # how fast a bone comes round to where it should lie (per second)

var a: Node3D                     # the actor
var _bones: Array = []            # [bone index, parent bone index, metres behind the actor's middle]
var _trail: Array = []            # [position, heading]: where it was, newest first
var _bend := PackedFloat32Array() # how far each bone lies off the heading now (radians)
var _most := 1.75
var _settle := 2.0
var _still := 0.0


## Give actor `act` (its def's "spine") a spine on skeleton `sk`; null if the skeleton has none of the bones.
static func attach(act: Node3D, sk: Skeleton3D, spec: Dictionary) -> ActorSpine:
	if sk == null:
		return null
	var sp := ActorSpine.new()
	sp.a = act
	sp._most = deg_to_rad(float(spec.get("most", 100.0)))
	sp._settle = float(spec.get("settle", 2.0))
	var names: Array = spec.get("bones", [])
	var first := sk.find_bone(str(names[0])) if not names.is_empty() else -1
	if first < 0:
		sp.free()
		return null
	var s := sk.global_basis.get_scale().x            # the model's scale, metres to a unit of the skeleton
	var fwd := (sk.global_basis.inverse() * act.global_basis.z).normalized()
	var start := sk.get_bone_global_rest(sk.get_bone_parent(first)).origin if sk.get_bone_parent(first) >= 0 else Vector3.ZERO
	var behind := maxf(0.0, -start.dot(fwd)) * s     # how far the chain begins behind the actor's middle
	var prev := start
	for nm in names:
		var i := sk.find_bone(str(nm))
		if i < 0:
			continue
		var at := sk.get_bone_global_rest(i).origin
		behind += prev.distance_to(at) * s
		prev = at
		sp._bones.append([i, sk.get_bone_parent(i), behind])
	sp._bend.resize(sp._bones.size())
	sp.name = "Spine"
	sk.add_child(sp)
	return sp


## How far bone k lies off the actor's heading now, in degrees (the self-test asks).
func bend(k: int) -> float:
	return rad_to_deg(_bend[k]) if k < _bend.size() else 0.0


func bones() -> int:
	return _bones.size()


func _process_modification_with_delta(delta: float) -> void:
	if a == null or not is_instance_valid(a):
		return
	var fwd: Vector3 = a.global_basis.z.normalized()
	var up: Vector3 = a.global_basis.y.normalized()
	_remember(fwd, delta)
	var sk := get_skeleton()
	var axis := (sk.global_basis.inverse() * up).normalized()
	var rots: Array = []                              # the parents' turns as the clips left them, before any change
	for b in _bones:
		rots.append(sk.get_bone_global_pose(b[1]).basis.get_rotation_quaternion() if b[1] >= 0 else Quaternion())
	var before := 0.0
	for k in _bones.size():
		var want := _off(_bones[k][2], fwd, up)
		_bend[k] = lerpf(_bend[k], want, minf(1.0, EASE * delta))
		var d := _bend[k] - before
		before = _bend[k]
		if absf(d) < 0.0005:
			continue
		var g: Quaternion = rots[k]
		var turn := g.inverse() * Quaternion(axis, d) * g
		sk.set_bone_pose_rotation(_bones[k][0], turn * sk.get_bone_pose_rotation(_bones[k][0]))


## Where it has been: a place every STEP metres; standing still long enough, forgotten, so the body straightens.
func _remember(fwd: Vector3, delta: float) -> void:
	var here: Vector3 = a.global_position
	if _trail.is_empty() or here.distance_to(_trail[0][0]) >= STEP:
		_trail.push_front([here, fwd])
		_still = 0.0
		var need := (float(_bones[-1][2]) if not _bones.is_empty() else 0.0) / STEP + 3.0
		while _trail.size() > need:
			_trail.pop_back()
	else:
		_still += delta
		if _still > _settle:
			_trail = [[here, fwd]]


## The angle (radians, about `up`) from the heading now to the heading it had where it was `back` metres behind.
func _off(back: float, fwd: Vector3, up: Vector3) -> float:
	var walked := 0.0
	var prev: Vector3 = a.global_position
	var then := fwd
	for p in _trail:
		walked += prev.distance_to(p[0])
		prev = p[0]
		then = p[1]
		if walked >= back:
			break
	var flat := (then - up * then.dot(up)).normalized()
	if flat == Vector3.ZERO:
		return 0.0
	return clampf(atan2(up.dot(fwd.cross(flat)), fwd.dot(flat)), -_most, _most)
