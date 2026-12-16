extends Node
## ActorCatcher - it catches a shot passing close in front of it, with its mind, and sends it back at whoever fired it
## (def "catches"; the design doc's "4-5 Landing Zone 2 and Concourse B", section 15: Class 1 Eggbots catch rockets and
## grenades):
##   "catches": {"reach": 3.5, "cooldown": 6.0, "kinds": ["explosive"], "color": [1.0, 0.85, 0.4]}
## A projectile of one of those kinds of hurt (or any, with no "kinds") fired by something it is at war with, within
## "reach" metres of its eyes and in front of it, while it is awake and not off duty: the shot stops, turns, and flies
## back at the shooter as its own, at the speed it came; then it cannot catch another for "cooldown" seconds. Asked by
## each player's or enemy's shot as it flies (Projectile), through the group "catchers".
class_name ActorCatcher

var a: Actor
var c: Dictionary
var _wait := 0.0


func setup(actor: Actor) -> void:
	a = actor
	c = a.d["catches"]
	add_to_group("catchers")


func _physics_process(dt: float) -> void:
	_wait = maxf(0.0, _wait - dt)


## Does it catch `p` now? If so it has turned it round, and true.
func catch(p: Projectile) -> bool:
	if _wait > 0.0 or a.dead or a.off_duty or not a.awake or p.by == a or p.caught:
		return false
	var shooter: Node3D = p.by as Node3D
	if shooter == null or not is_instance_valid(shooter) or not Factions.hostile(Factions.of(a), Factions.of(shooter)):
		return false
	var kinds: Array = c.get("kinds", [])
	if not kinds.is_empty() and not DamageTypes.among(str(p.d.get("kind", "energy")), kinds):
		return false
	var eye := a.eye()
	if p.global_position.distance_to(eye) > float(c.get("reach", 3.5)):
		return false
	if a.global_transform.basis.z.dot((p.global_position - a.global_position).normalized()) < 0.2:
		return false                                 # behind it: it never saw it coming
	_wait = float(c.get("cooldown", 6.0))
	var back := (shooter.global_position + Vector3(0, 1.1, 0) - p.global_position).normalized()
	p.turn_back(a, back)
	var col := LM.col(c.get("color"), Color(1.0, 0.85, 0.4))
	Fx.sparks(a.level, p.global_position, col, 16, 5.0)
	Fx.flash(a.level, p.global_position, col, 3.0, 5.0)
	LM.sound("clang", p.global_position)
	Events.emit("shot.caught", {"key": a.level.key_of(a)})
	return true
