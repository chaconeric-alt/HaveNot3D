extends Node
## ActorTurned - an actor of another side for a while (a Qualia Cartridge burst over a Class 1 squad: SPEC.md 5.17,
## Burst). Added the first time it is turned, as its afflictions are. While it lasts, Factions.of gives its new side
## (ActorCore.side_now), and its foes are chosen by that side's wars; when the time is up it goes back, unless it was
## turned for good ("keep"). Turned for good, the level's memory keeps its side (Actor.remember); turned for a while, it
## is its own side again on the next visit.
class_name ActorTurned

var a: Actor
var left := 0.0
var forever := false


## Turn `actor` to side `to` for `secs` seconds (for good with `keep`); `quiet`: no sparks and no news (as the level is
## built again, the side it was turned to for good laid back: Actor.recall).
static func turn(actor: Actor, to: String, secs: float, keep: bool, quiet := false) -> void:
	if to == "" or actor.dead:
		return
	var t: ActorTurned = actor.get_node_or_null("Turned") as ActorTurned
	if t == null:
		t = ActorTurned.new()
		t.name = "Turned"
		t.a = actor
		actor.add_child(t)
	t.left = maxf(t.left, secs)
	t.forever = t.forever or keep
	actor.side_now = to
	ActorFoes.ensure(actor)
	if actor.foes:
		actor.foes.set_side(Factions.of(actor))
	if quiet:
		return
	Fx.sparks(actor.level, actor.eye(), Color(1.0, 0.85, 0.5), 12, 4.0)
	Events.emit("actor.turned", {"key": actor.level.key_of(actor), "to": to, "keep": t.forever})


func _process(dt: float) -> void:
	if forever or a.dead:
		return
	left -= dt
	if left > 0.0:
		return
	a.side_now = ""
	if a.foes:
		a.foes.set_side(Factions.of(a))
	queue_free()
