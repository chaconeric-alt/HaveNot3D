extends Node
## ActorWatcher - a watcher over a rhythm floor that fires only at whoever is out of step (a def's or an entry's
## "watches"; the design
## doc's "4-5 Landing Zone 2 and Concourse B", section 15, "the rhythm floor": the Safety Dance's turret):
##   "watches": {"floor": "studio", "damage": 35, "kind": "energy", "color": [r, g, b], "sound": "bolt"}
## Each time its floor (RhythmFloor, by name) finds someone out of step, it turns to them and, if it can see them (the
## bleachers are cover), hits them at once for `damage`: the player, a follower standing still on the floor, a Dancer
## stopped to look at its hands. While its floor is playing it fights nothing else (Actor.target is nothing); stopped
## or gone, it is whatever its side makes it. Its eye painted over (a Tagger Gun: ActorBlind), it watches nothing.
class_name ActorWatcher

var a: Actor
var w: Dictionary
var _floor: RhythmFloor = null


func setup(actor: Actor) -> void:
	a = actor
	w = a.e.get("watches", a.d.get("watches", {}))      # (its entry's own, over its kind's)
	_find.call_deferred()


## Its floor, once the level has made it (things are made in order; it may come after the watcher).
func _find() -> void:
	_floor = a.level.rhythm_floors.get(str(w.get("floor", "")), null) as RhythmFloor
	if _floor != null:
		_floor.missed.connect(_on_missed)


## Watching now: its floor playing, and it able to.
func watching() -> bool:
	return _floor != null and is_instance_valid(_floor) and _floor.playing and not a.dead and not a.off_duty \
		and not a.powered_down and not a.is_blind()      # (painted over by a Tagger Gun, it watches nothing)


func _on_missed(body: Node3D, _why: String) -> void:
	if not watching() or not is_instance_valid(body) or body == a:
		return
	var from := a.eye()
	var to: Vector3 = body.global_position + Vector3(0, 1.0, 0)
	if not a.level.los(from, to):
		return                                       # behind cover: it cannot see them
	var flat := Vector3(to.x - a.global_position.x, 0, to.z - a.global_position.z)
	if flat.length() > 0.1:
		a.rotation.y = atan2(flat.x, flat.z)
	var c := LM.col(w.get("color"), Color(1.0, 0.25, 0.7))
	Fx.tracer(a.level, from, to, c, 0.07, 0.25)
	Fx.flash(a.level, from, c, 3.0, 5.0)
	LM.sound(str(w.get("sound", "bolt")), from)
	body.hurt(float(w.get("damage", 35.0)), {"type": str(w.get("kind", "energy")), "by": a, "from": from})
