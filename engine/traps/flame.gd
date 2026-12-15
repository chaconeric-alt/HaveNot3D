extends TrapKind
## The flame jet: a grille in the floor (the kit model trap_vent) that roars up a pillar of fire for "on" seconds
## (1.5) of every "period" (4). For the last 0.6 s before it fires a pilot flame flickers in it: the warning. The fire
## burns within "reach" m of it (1.4), up to 3.5 m high ("damage", 10, fire, every quarter second). With "from":
## "ceiling" the grille is in the ceiling over the cell and the fire roars down it, burning the same column. With
## "random": [low, high] it keeps no cycle: after each burst it waits a time drawn between low and high seconds (from a
## stream of its own, so the same in every run) and fires again, the pilot still warning when it can; a grid of them
## side by side, their reach overlapping, cannot be timed (the Robotorium's Cooling Plant; Eric, 15 Dec).
class_name TrapFlame

const PILOT := 0.6
const REACH := 1.4

var _fire: CPUParticles3D
var _start := 0.0                   # "random": when its next (or this) burst starts, seconds on its clock
var _until := 0.0                   # ... and when that burst ends
var _dice: RandomNumberGenerator


func build(kit_id: String) -> void:
	var down: bool = str(e.get("from", "floor")) == "ceiling"
	var grille := LM.spawn_model(kit_id, "trap_vent")
	trap.add_child(grille)
	var top := 0.0
	if down:                                         # its grille turned over in the ceiling over the cell
		var c: Vector2i = trap.cell_pos
		top = trap.level.ceiling_y(c.x, c.y, trap.storey) - trap.global_position.y if trap.is_inside_tree() else trap.level.H
		grille.rotation.x = PI
		grille.position.y = top
	trap.light.light_color = Color(1.0, 0.5, 0.12)
	trap.light.position.y = top - 1.2 if down else 1.2
	_fire = CPUParticles3D.new()
	_fire.amount = 60
	_fire.lifetime = 0.55
	_fire.direction = Vector3.DOWN if down else Vector3.UP
	_fire.spread = 10.0
	_fire.initial_velocity_min = 5.0
	_fire.initial_velocity_max = 8.0
	_fire.gravity = Vector3(0, -2.0 if down else 2.0, 0)
	_fire.scale_amount_min = 1.5
	_fire.scale_amount_max = 4.0
	_fire.color_ramp = _ramp()
	var glow := _widen(_fire)
	var q := QuadMesh.new()
	q.size = Vector2(0.3, 0.3)
	var m := Fx.glow_mat(Color(1.0, 0.55, 0.15), glow)
	m.vertex_color_use_as_albedo = true
	q.material = m
	_fire.mesh = q
	_fire.emitting = false
	_fire.position.y = top - 0.1 if down else 0.1
	trap.add_child(_fire)


## A jet that burns further than the plain pillar shows it: the fire rises from a square as wide as its reach (so what
## is seen burning is what burns), thinner and dimmer for its size, so a row of them is a sheet of fire with what is
## behind it still to be seen through it (Eric, 15 Dec: the chest in sight but out of reach).
func _widen(p: CPUParticles3D) -> float:
	var r := reach()
	if r <= REACH:
		return 3.0
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	p.emission_box_extents = Vector3(r * 0.7, 0.05, r * 0.7)
	p.amount = int(60.0 * r / REACH)
	p.scale_amount_max = 3.0
	return 3.0 * REACH / r * 0.6


static func _ramp() -> Gradient:
	var g := Gradient.new()
	g.set_color(0, Color(1.0, 0.95, 0.6))
	g.set_color(1, Color(0.8, 0.15, 0.02, 0.0))
	return g


## How far from its grille the fire burns, across the floor.
func reach() -> float:
	return float(e.get("reach", REACH))


func off() -> void:
	on = false
	_fire.emitting = false


## Seconds into its cycle: firing from 0 for "on" seconds.
func _phase() -> float:
	return fmod(trap.t, float(e.get("period", 4.0)))


## Seconds until it next fires (0 while it is firing).
func _to_next() -> float:
	if e.has("random"):
		return maxf(0.0, _start - trap.t)
	return float(e.get("period", 4.0)) - _phase()


func _firing(lead: float) -> bool:
	if e.has("random"):
		return (trap.t >= _start and trap.t < _until) or (trap.t < _start and _start - trap.t <= lead)
	var ph := _phase()
	return ph < float(e.get("on", 1.5)) or float(e.get("period", 4.0)) - ph <= lead


## "random": a burst over, the next one after a wait drawn from its own stream (named for its cell, so the same jet
## always draws the same waits).
func _roll() -> void:
	if not e.has("random"):
		return
	if _dice == null:
		var c: Vector2i = trap.cell_pos
		_dice = trap.level.dice("flame %s %d,%d,%d" % [str(e.get("from", "floor")), c.x, c.y, trap.storey])
	var gap: Array = e["random"]
	while trap.t >= _until:
		_start = _until + _dice.randf_range(float(gap[0]), float(gap[1]))
		_until = _start + float(e.get("on", 1.5))


func tick(_dt: float, pl: Node3D, who: Array) -> void:
	_roll()
	var was := on
	on = _firing(0.0)
	_fire.emitting = on
	var pilot := not on and _to_next() <= PILOT
	trap.light.light_energy = 2.5 if on else (0.6 + 0.4 * sin(trap.t * 40.0) if pilot else 0.05)
	if on and not was and trap.near(pl):
		LM.sound("charge", trap.global_position, -4.0)
	if not on:
		return
	var r := reach()
	for v in who:
		var rel: Vector3 = v.global_position - trap.global_position
		if Vector2(rel.x, rel.z).length() < r and trap.span(v, v.global_position).x + 0.05 < 3.5 and trap.due(v, 0.25):
			v.hurt(e.get("damage", 10.0), {"type": "fire", "from": trap.global_position})


func danger(_who: Node3D, rel: Vector3, sp: Vector2, room: float, lead: float) -> bool:
	return _firing(lead) and Vector2(rel.x, rel.z).length() < reach() + room and sp.x < 3.55
