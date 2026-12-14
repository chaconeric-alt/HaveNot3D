extends Node
## ActorDrain - a monster that drains a machine dark by clinging to it (Port Liberty's Neon Leech, capability 8 of "Port
## Liberty: level spec": "latched on a prop, it turns that prop off"). Its def's "drains": {"reach": 2.5}; its level
## entry's "on": the tag of the things it feeds on. While it is alive and within reach of one of them (across the floor:
## a leech on the ceiling over a machine feeds on its cable, as one on the wall beside it does), every thing with
## that tag is off (set_working, else set_enabled: a prop goes dark, a door stays as it is) and the level flag
## "drained:<tag>" is up, which a panel option's `unless` reads to refuse. Dead, or drawn off after the player, it lets
## them go: they work again, as far as the level's systems let them. SPEC.md 3.3.
class_name ActorDrain

const EVERY := 0.5                # seconds between looks

var a: Actor
var tag := ""
var on := false                   # draining now
var _look := 0.0


func setup(actor: Actor) -> void:
	a = actor
	tag = str(a.e.get("on", ""))


## The level flag up while it drains.
func flag() -> String:
	return "drained:%s" % tag


func _physics_process(dt: float) -> void:
	_look -= dt
	if _look > 0.0 or tag == "":
		return
	_look = EVERY
	var now := not a.dead and _near()
	if now != on:
		_drain(now)


func _exit_tree() -> void:
	if on:
		_drain(false)


func _near() -> bool:
	var reach := float(a.d.get("drains", {}).get("reach", 2.5)) if a.d.get("drains") is Dictionary else 2.5
	for n in a.level.things_by_tag.get(tag, []):
		if not is_instance_valid(n):
			continue
		var d: Vector3 = (n as Node3D).global_position - a.global_position
		if Vector2(d.x, d.z).length() <= reach and absf(d.y) < a.level.H:
			return true
	return false


func _drain(now: bool) -> void:
	on = now
	if now:
		Game.set_flag(flag())
	else:
		State.flags_for(flag()).erase(flag())
	for n in a.level.things_by_tag.get(tag, []):
		if not is_instance_valid(n):
			continue
		var needs: Variant = n.get("e").get("needs") if "e" in n and n.get("e") is Dictionary else null
		var works := not now and (not needs is Dictionary or a.level.systems.ok(needs))
		if n.has_method("set_working"):
			n.set_working(works)
		elif n.has_method("set_enabled"):
			n.set_enabled(works)
