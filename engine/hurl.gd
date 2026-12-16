extends Node
## Hurl - a loose piece of furniture lifted by a monster's mind and thrown (an attack of type "hurl", ActorMoves; the
## design doc's "4-5 Landing Zone 2 and Concourse B", section 15: the Class 1 Eggbots' telekinesis):
##   {"type": "hurl", "range": 18, "reach": 8, "windup": 0.8, "speed": 16, "damage": 20, "knock": 6, "cooldown": 5,
##    "lift": [model ids]}
## The nearest loose prop within "reach" metres of it, on its floor, that has a clear line to the target: one that does
## not block its cell, is not hung on a wall, has no use, health or hiding, and is no bigger than a chair or a crate
## (its box at most 2.2 m across and 1.6 m tall), or any of "lift" (model ids). It rises, glowing, for "windup"
## seconds, then flies at the target at "speed" metres a second; within a metre of the target it hits it ("damage",
## "knock"), and drops where it struck. Into a wall it drops there. It lies where it fell (the level does not remember
## where for another visit). With nothing to lift, the attack is spent and nothing happens.
class_name Hurl

const BIG := 2.2
const TALL := 1.6
const RISE := 1.6

var level: Level
var by: Actor
var prop: Prop
var target: Node3D
var at: Dictionary
var _t := 0.0
var _from := Vector3.ZERO
var _vel := Vector3.ZERO
var _flying := false


## Start one for `a` at `tgt`; false if there is nothing to lift.
static func start(a: Actor, attack: Dictionary, tgt: Node3D) -> bool:
	var p := Hurl.pick(a, attack, tgt)
	if p == null:
		return false
	var h := Hurl.new()
	h.level = a.level
	h.by = a
	h.prop = p
	h.target = tgt
	h.at = attack
	h._from = p.global_position
	p.set_meta("hurled", true)
	a.level.add_child(h)
	LM.sound("charge", p.global_position)
	return true


## The loose prop it would lift, or null.
static func pick(a: Actor, attack: Dictionary, tgt: Node3D) -> Prop:
	var reach := float(attack.get("reach", 8.0))
	var lift: Array = attack.get("lift", [])
	var best: Prop = null
	var best_d := reach
	var floor_n := a.level.floor_of(a.global_position)
	for n in a.level.get_children():
		if not (n is Prop) or n.has_meta("hurled") or not n.visible or a.level.floor_of(n.global_position) != floor_n:
			continue
		var dd: float = n.global_position.distance_to(a.global_position)
		if dd > best_d or not (lift.has(str(n.e.get("prop", ""))) or Hurl.loose(n)):
			continue
		if not a.level.los(n.global_position + Vector3(0, RISE, 0), tgt.global_position + Vector3(0, 1.0, 0)):
			continue
		best = n
		best_d = dd
	return best


## Small, free-standing and of no other use: a chair, a crate, a planter.
static func loose(p: Prop) -> bool:
	var e: Dictionary = p.e
	if e.get("loose") is bool:
		return bool(e["loose"])
	if e.has("use") or e.has("hp") or e.get("blocks", false) or e.get("hidden", false) or p.meta.get("mount", "") != "":
		return false
	var s: Array = p.meta.get("solid", [])
	return s.size() == 3 and float(s[0]) <= BIG and float(s[2]) <= BIG and float(s[1]) <= TALL


func _physics_process(dt: float) -> void:
	if not is_instance_valid(prop):
		queue_free()
		return
	_t += dt
	var windup := float(at.get("windup", 0.8))
	if not _flying:
		var k := clampf(_t / windup, 0.0, 1.0)
		prop.global_position = _from + Vector3(0, RISE * k + sin(_t * 18.0) * 0.04, 0)
		if _t >= windup:
			_throw()
		return
	var to := prop.global_position + _vel * dt
	if is_instance_valid(target) and to.distance_to(target.global_position + Vector3(0, 1.0, 0)) < 1.1:
		target.hurt(float(at.get("damage", 20.0)), {"type": "physical", "from": prop.global_position,
			"by": by if is_instance_valid(by) else null, "knock": float(at.get("knock", 6.0)), "point": to})
		_drop(to)
		return
	var q := PhysicsRayQueryParameters3D.create(prop.global_position, to, 1 | Level.GLASS)
	q.exclude = [prop.get_rid()]
	var hit := prop.get_world_3d().direct_space_state.intersect_ray(q)
	if not hit.is_empty() or _t > windup + 3.0:
		_drop((hit["position"] - _vel.normalized() * 0.6) if not hit.is_empty() else to)
		return
	prop.global_position = to
	prop.rotate_y(dt * 4.0)


func _throw() -> void:
	_flying = true
	var aim: Vector3 = (target.global_position + Vector3(0, 1.0, 0)) if is_instance_valid(target) else prop.global_position
	_vel = (aim - prop.global_position).normalized() * float(at.get("speed", 16.0))
	LM.sound("swing", prop.global_position)


func _drop(p: Vector3) -> void:
	Fx.sparks(level, p, Color(0.8, 0.8, 0.7), 10, 4.0)
	LM.sound("break", p, -4.0)
	prop.global_position = Vector3(p.x, level.floor_y(p), p.z)
	prop.remove_meta("hurled")
	queue_free()
