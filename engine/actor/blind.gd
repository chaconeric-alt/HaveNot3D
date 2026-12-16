extends Node
## ActorBlind - a robot whose eye is painted over (Paint: a Tagger Gun's shot). Added the first time it is painted, as
## its afflictions are. While it lasts its senses see nothing (ActorSenses: no sight, so no ranged attack; it can still
## hear, and swing at what it bumps into), and a watcher over a rhythm floor no longer watches. A robot that moves wipes
## it off after the paint's `secs`; one that never moves (a turret) keeps it for its `fixed` seconds, 0 for good, and
## the level's memory keeps that (Actor.remember: "blind"). A blot of the paint sits over its eye.
## "actor.blinded" ({"key", "by": "paint", "secs"}) goes on the bus.
class_name ActorBlind

var a: Actor
var left := 0.0                   # seconds of it left; INF for good
var _blot: MeshInstance3D = null


## Paint over `actor`'s eye with a paint def (`secs`, `fixed`, `color`); `quiet`: no news (laid back by the memory).
static func blind(actor: Actor, spec: Dictionary, quiet := false) -> void:
	if actor.dead:
		return
	var secs := float(spec.get("fixed", 0.0)) if actor.fixed else float(spec.get("secs", 12.0))
	var b := actor.get_node_or_null("Blind") as ActorBlind
	if b == null:
		b = ActorBlind.new()
		b.name = "Blind"
		b.a = actor
		actor.add_child(b)
		b._make_blot(LM.col(spec.get("color"), Color(1.0, 0.25, 0.85)))
	b.left = INF if secs <= 0.0 else maxf(b.left, secs)
	actor.senses.reset()
	if not quiet:
		Events.emit("actor.blinded", {"key": actor.level.key_of(actor), "by": "paint", "secs": secs})


func forever() -> bool:
	return left == INF


## A flattened blob of the paint over its eye, riding with it.
func _make_blot(c: Color) -> void:
	var sm := SphereMesh.new()
	sm.radius = clampf(float(a.d.get("radius", 0.5)) * 0.45, 0.12, 0.4)
	sm.height = sm.radius * 1.2
	sm.radial_segments = 10
	sm.rings = 5
	var mat := StandardMaterial3D.new()
	mat.albedo_color = c
	mat.emission_enabled = true
	mat.emission = c * 0.4
	sm.material = mat
	_blot = MeshInstance3D.new()
	_blot.mesh = sm
	_blot.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	a.add_child(_blot)
	_blot.global_position = a.eye() + a.global_transform.basis.z * sm.radius * 0.6


func _process(dt: float) -> void:
	if left == INF:
		return
	left -= dt
	if left <= 0.0:
		if _blot != null:
			_blot.queue_free()
		queue_free()
