extends Node
## ActorSpotter - an actor whose sight is its side's: a searchlight (def "spots"; the design doc's "4-5 Landing Zone 2
## and Concourse B", section 15: the Eggernaut's lamp over the yard):
##   "spots": {"cone": 14, "reach": 55, "sweep": 70, "turn": 22, "hold": 1.5, "every": 0.5, "at": [0, 3.6, 1.6],
##             "color": [1.0, 0.95, 0.8], "energy": 8, "lamp": 60}
##   cone   half the beam's angle, degrees; reach: how far it lights and sees, metres
##   sweep  degrees either side of the way it faces that the beam swings through, at "turn" degrees a second
##   hold   seconds the player must stand in the beam (in reach, inside the cone, in line of sight from the lamp) before
##          they are spotted: from then, every "every" seconds while the beam holds them, every actor of its side within
##          "tells" metres of it (its reach) that is not off duty knows where they are (the asleep woken, the dormant too;
##          the awake told: ActorAware.told) and the beam follows them
##   at     where the lamp is on it ([x, y, z] in its own frame, its front +z, as every actor faces); color, energy: its light
##   lamp   the lamp's own health: shot out (its own small target, in front of the actor), the beam is gone for good
## Out of the beam the player is not seen by it at all; under a deck or behind a pillar the beam cannot find them. The
## "blind" effect puts the lamp out, as shooting it does, and so does painting it over (a Tagger Gun: Paint). "actor.spotted" goes on the bus each time it starts holding the
## player. Off duty, stood down or dead, its lamp is dark.
class_name ActorSpotter

var a: Actor
var s: Dictionary
var blind := false
var lamp_hp := 0.0
var spotted := false              # it is holding the player in its beam and telling its side
var _pivot: Node3D
var _light: SpotLight3D
var _beam: MeshInstance3D
var _yaw := 0.0                   # degrees off the way it faces that the beam points while it sweeps
var _dir := 1.0
var _held := 0.0
var _tell := 0.0


class Lamp extends StaticBody3D:
	## The searchlight's lamp: shots that hit it hurt the lamp, not the actor.
	var spotter: ActorSpotter

	func hurt(amount: float, _info: Dictionary = {}) -> void:
		spotter.lamp_hit(amount)

	func paint(_spec: Dictionary) -> void:          # (a Tagger Gun's shot: Paint)
		spotter.go_blind()


func setup(actor: Actor) -> void:
	a = actor
	s = a.d["spots"]
	lamp_hp = float(s.get("lamp", 60.0))
	var at: Array = s.get("at", [0, a.d.get("eye", 1.6), 0.6])
	_pivot = Node3D.new()
	_pivot.position = Vector3(float(at[0]), float(at[1]), float(at[2]))
	a.add_child(_pivot)
	_light = SpotLight3D.new()
	_light.light_color = LM.col(s.get("color"), Color(1.0, 0.95, 0.8))
	_light.light_energy = float(s.get("energy", 8.0))
	_light.spot_range = float(s.get("reach", 55.0))
	_light.spot_angle = float(s.get("cone", 14.0))
	_light.shadow_enabled = false
	_pivot.add_child(_light)
	_beam = _make_beam()
	_pivot.add_child(_beam)
	var lamp := Lamp.new()
	lamp.spotter = self
	lamp.collision_layer = 4
	lamp.collision_mask = 0
	var cs := CollisionShape3D.new()
	var sh := SphereShape3D.new()
	sh.radius = 0.55
	cs.shape = sh
	lamp.add_child(cs)
	_pivot.add_child(lamp)
	a.add_collision_exception_with(lamp)


## A faint cone of light along the beam, so it can be seen sweeping from across the yard.
func _make_beam() -> MeshInstance3D:
	var reach := float(s.get("reach", 55.0)) * 0.6
	var cyl := CylinderMesh.new()
	cyl.top_radius = 0.25
	cyl.bottom_radius = reach * tan(deg_to_rad(float(s.get("cone", 14.0))))
	cyl.height = reach
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	var c := LM.col(s.get("color"), Color(1.0, 0.95, 0.8))
	mat.albedo_color = Color(c.r, c.g, c.b, 0.06)
	var m := MeshInstance3D.new()
	m.mesh = cyl
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.rotation_degrees = Vector3(90, 0, 0)          # its axis along the pivot's -z, its narrow end at the lamp
	m.position = Vector3(0, 0, -reach * 0.5)
	return m


func lamp_hit(amount: float) -> void:
	if blind:
		return
	lamp_hp -= amount
	Fx.sparks(a.level, _pivot.global_position, Color(1.0, 0.9, 0.6), 10, 5.0)
	if lamp_hp <= 0.0:
		go_blind()


## Where the lamp is (a target of its own).
func lamp_at() -> Vector3:
	return _pivot.global_position


## The lamp is out for good (shot, or the "blind" effect).
func go_blind() -> void:
	if blind:
		return
	blind = true
	spotted = false
	LM.sound("break", _pivot.global_position)
	Fx.sparks(a.level, _pivot.global_position, Color(1.0, 0.9, 0.6), 24, 7.0)
	Events.emit("actor.blinded", {"key": a.level.key_of(a)})


func _physics_process(dt: float) -> void:
	var dark := blind or a.dead or a.off_duty or a.powered_down
	_light.visible = not dark
	_beam.visible = not dark
	if dark:
		spotted = false
		return
	var pl: Player = Game.player as Player
	if pl != null and is_instance_valid(pl) and not pl.dead and _in_beam(pl):
		_aim_at(pl.global_position + Vector3(0, 1.0, 0), dt)
		_held += dt
		if _held >= float(s.get("hold", 1.5)):
			_hold(pl, dt)
		return
	_held = maxf(0.0, _held - dt)
	spotted = false
	_sweep(dt)


## In reach, inside the cone of where the beam points now, and in line of sight from the lamp.
func _in_beam(pl: Player) -> bool:
	var from := _pivot.global_position
	var to := pl.global_position + Vector3(0, 1.0, 0)
	if from.distance_to(to) > float(s.get("reach", 55.0)):
		return false
	var fwd := -_pivot.global_transform.basis.z
	if rad_to_deg(fwd.angle_to(to - from)) > float(s.get("cone", 14.0)):
		return false
	return a.level.los(from, to)


## Holding them: every so often, its whole side is told where they are.
func _hold(pl: Player, dt: float) -> void:
	if not spotted:
		spotted = true
		_tell = 0.0
		Events.emit("actor.spotted", {"key": a.level.key_of(a)})
	_tell -= dt
	if _tell > 0.0:
		return
	_tell = float(s.get("every", 0.5))
	var side := Factions.of(a)
	var tells := float(s.get("tells", s.get("reach", 55.0)))
	for o in a.level.actors:
		if o == a or not is_instance_valid(o) or o.dead or o.off_duty or Factions.of(o) != side:
			continue
		if o.global_position.distance_to(a.global_position) > tells:
			continue
		if not o.awake:
			o.alert("woken", pl.global_position)
		else:
			o.aware.told(pl.global_position)


## Swinging to and fro across the way it faces, the beam on the floor ahead.
func _sweep(dt: float) -> void:
	var half := float(s.get("sweep", 70.0))
	_yaw += float(s.get("turn", 22.0)) * dt * _dir
	if absf(_yaw) > half:
		_yaw = clampf(_yaw, -half, half)
		_dir = -_dir
	var fwd := a.global_transform.basis.z.rotated(Vector3.UP, deg_to_rad(_yaw))
	var ground := a.global_position + Vector3(fwd.x, 0, fwd.z).normalized() * float(s.get("reach", 55.0)) * 0.45
	_aim_at(ground, dt)


func _aim_at(p: Vector3, dt: float) -> void:
	var from := _pivot.global_position
	if from.distance_to(p) < 0.5:
		return
	var want := Transform3D.IDENTITY.looking_at(p - from, Vector3.UP).basis
	var now := _pivot.global_transform.basis.orthonormalized()
	_pivot.global_transform.basis = now.slerp(want.orthonormalized(), clampf(dt * 4.0, 0.0, 1.0))
