extends Node
## ActorTreads - tracks that run the way the body goes (Eric, 16 Dec, of the simple Eggbot: "make the 'tank treads'
## appear to move driven by wheels ... When the Eggbot rotates, one tread stops and the other rotates the bot").
## Def: "treads": {"wheels_l": ["wheel_l1", ...], "wheels_r": [...], "belts": ["belt_l", "belt_r"], "gauge": 0.535,
## "wheel": 0.075, "link": 0.0279, "pivot": true}; lengths in the model's own units (its scale makes them metres): the
## distance between the two treads' middles, the hubs' rolling radius, one link of the belt's pattern.
## Every physics tick it measures how far the body went ahead and how far it turned, and from that how far each tread
## ran: ahead, both alike; turning as it goes, the inner one less. Turning on the spot (`pivot`, unless false), the inner
## tread stands and the outer one drives the body round it: the body is moved round the stopped tread as it turns
## (move_and_collide, so never into a wall). Each side's hubs (bones turned about the model's left-right axis; their
## turning is taken out of every clip, as an exporter keys every bone in every clip, so the turn set on them stays) turn
## by that side's distance over `wheel`, and its belt (a mesh of the model, drawn by engine/shaders/tread.gdshader)
## rolls by it over `link`. Draws no random numbers.
class_name ActorTreads

const SHADER := preload("res://engine/shaders/tread.gdshader")
static var _mat: ShaderMaterial = null

var a: Node3D                     # the actor
var sk: Skeleton3D
var _wheels: Array = [[], []]     # per side (left, right): [bone, its axle in its own terms, its rest rotation]
var _belts: Array = [null, null]  # per side: the belt's mesh
var _ran := PackedFloat32Array([0.0, 0.0])      # metres each tread has run
var _gauge := 1.0                 # metres between the treads
var _wheel := 0.15                # the hubs' rolling radius, metres
var _link := 0.05                 # a link of the belt, metres
var _pivot := true
var _pos := Vector3.INF           # where it was last tick, and which way it faced
var _yaw := 0.0
var swung := 0.0                  # metres it has been moved round a stopped tread, in all (the self-test asks)


## Give actor `act` treads on skeleton `sk` (its def's "treads"); null if the skeleton has no such hubs and no belts.
static func attach(act: Node3D, sk: Skeleton3D, spec: Dictionary) -> ActorTreads:
	if sk == null:
		return null
	var t := ActorTreads.new()
	t.a = act
	t.sk = sk
	var s := sk.global_basis.get_scale().x            # metres to a unit of the model
	t._gauge = float(spec.get("gauge", 0.5)) * s
	t._wheel = maxf(0.01, float(spec.get("wheel", 0.08)) * s)
	t._link = maxf(0.005, float(spec.get("link", 0.03)) * s)
	t._pivot = bool(spec.get("pivot", true))
	var found := 0
	for side in 2:
		for nm in spec.get("wheels_l" if side == 0 else "wheels_r", []):
			var b := sk.find_bone(str(nm))
			if b < 0:
				continue
			var axle := (sk.get_bone_global_rest(b).basis.orthonormalized().inverse() * Vector3.RIGHT).normalized()
			t._wheels[side].append([b, axle, sk.get_bone_rest(b).basis.get_rotation_quaternion()])
			found += 1
		var names: Array = spec.get("belts", [])
		var belt := LM.find_node(act, str(names[side])) as MeshInstance3D if names.size() > side else null
		if belt != null:
			belt.material_override = material()
			t._belts[side] = belt
			found += 1
	if found == 0:
		t.free()
		return null
	t._own(act.get("anim") as AnimationPlayer)
	t.name = "Treads"
	sk.add_child(t)
	return t


## The hubs are the engine's: their turning is taken out of every clip (the clips' other keys stay).
func _own(anim: AnimationPlayer) -> void:
	if anim == null:
		return
	var hubs: Array = []
	for side in _wheels:
		for w in side:
			hubs.append(String(sk.get_bone_name(w[0])))
	for nm in anim.get_animation_list():
		var an := anim.get_animation(nm)
		for i in range(an.get_track_count() - 1, -1, -1):
			if an.track_get_type(i) == Animation.TYPE_ROTATION_3D and an.track_get_path(i).get_subname_count() > 0 \
					and hubs.has(String(an.track_get_path(i).get_subname(0))):
				an.remove_track(i)


## The belts' material: one for every tread in the game, each belt's roll its own (an instance uniform).
static func material() -> ShaderMaterial:
	if _mat == null:
		_mat = ShaderMaterial.new()
		_mat.shader = SHADER
	return _mat


## How far a tread has run, in metres (0 the left, 1 the right): the self-test asks.
func ran(side: int) -> float:
	return _ran[side]


func _physics_process(_dt: float) -> void:
	if a == null or not is_instance_valid(a) or a.get("dead"):
		return
	var yaw: float = a.global_rotation.y
	if _pos == Vector3.INF:
		_pos = a.global_position
		_yaw = yaw
		return
	var turn := wrapf(yaw - _yaw, -PI, PI)
	var facing := Basis(Vector3.UP, _yaw)
	var step: Vector3 = a.global_position - _pos
	step.y = 0.0
	var ahead := step.dot(facing.z)
	var half := _gauge * 0.5
	if _pivot and absf(turn) > 0.0005 and step.length() < absf(turn) * half * 0.5:
		_round_tread(turn, facing, ahead)
	else:
		_ran[0] += ahead - turn * half                # the left tread is on its +x, the inside of a turn to the left
		_ran[1] += ahead + turn * half
	_pos = a.global_position
	_yaw = yaw
	for side in 2:
		if _belts[side] != null:
			(_belts[side] as MeshInstance3D).set_instance_shader_parameter("roll", _ran[side] / _link)
		var angle: float = fmod(_ran[side] / _wheel, TAU)
		for w in _wheels[side]:
			sk.set_bone_pose_rotation(w[0], (w[2] as Quaternion) * Quaternion(w[1], angle))


## Turned on the spot: round the inner tread, which stands; the outer one runs the whole way round.
func _round_tread(turn: float, facing: Basis, ahead: float) -> void:
	var inner := 0 if turn > 0.0 else 1               # turning left, the left tread stands
	var off: Vector3 = facing.x * (_gauge * 0.5 * (1.0 if inner == 0 else -1.0))     # from its middle to that tread
	var swing: Vector3 = off - off.rotated(Vector3.UP, turn)
	if a is CharacterBody3D:
		var before: Vector3 = a.global_position
		(a as CharacterBody3D).move_and_collide(swing)
		swung += before.distance_to(a.global_position)
	_ran[inner] += ahead
	_ran[1 - inner] += ahead + absf(turn) * _gauge
