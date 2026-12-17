extends Node
## ParkErrand - what the actors one "park" effect sent do when they get there, together (its `face`, `clip`, `then`,
## `say` and `wait`: SPEC 4.10). Each, there, turns to the nearest thing with the tag `face`; when every one of them is
## there (or dead), they play `clip` at once, one of them says `say`, and the effects `then` run (an effect's own `delay`
## times it to the clip: the switch's key turned as the hand turns it). Landing Zone 2's Monoids, bribed, split up to
## the two key switches and turn both keys within the second (Eric, 16 Dec: "they should split up, move to the two keys
## and go through an animation that makes it clear they're turning the keys"). One that has not got there in `wait`
## seconds (90) is put there.
## Made by LevelEffects.park as a child of the level; gone when it is done, or when there is nobody left to do it.
class_name ParkErrand

var level: Level
var ef: Dictionary
var who: Array = []              # the actors sent
var _wait := 90.0
var _t := -1.0                   # seconds since they began, or -1 while they are still on their way
var _len := 0.0                  # how long the longest of their clips is


static func wanted(effect: Dictionary) -> bool:
	return effect.has("face") or effect.has("clip") or effect.has("then")


func _init(lv: Level, effect: Dictionary, actors: Array) -> void:
	level = lv
	ef = effect
	who = actors
	name = "ParkErrand"
	_wait = float(ef.get("wait", 90.0))
	for a in who:
		var t := _thing_near(a.od.post) if a.od else null
		if t == null:
			continue
		a.od.face_at = t.global_position
		if ef.has("stand"):                          # in front of it (a thing's front is its +z), not in the cell's middle
			var f: Vector3 = t.global_position + t.global_transform.basis.z.normalized() * float(ef["stand"])
			a.od.post = Vector3(f.x, a.od.post.y, f.z)


## The thing of the tag (or tags) `face` nearest to where an actor was sent: what it turns to (its own key switch).
func _thing_near(at: Vector3) -> Node3D:
	var best: Node3D = null
	var tags: Array = ef["face"] if ef.get("face") is Array else [ef.get("face", "")]
	for tg in tags:
		for t in level.things_by_tag.get(str(tg), []):
			if t is Node3D and is_instance_valid(t) and (best == null or _flat((t as Node3D).global_position, at) < _flat(best.global_position, at)):
				best = t
	return best


func _physics_process(dt: float) -> void:
	who = who.filter(func(a: Variant) -> bool: return is_instance_valid(a) and not (a as Actor).dead and (a as Actor).od != null)
	if who.is_empty():
		queue_free()
		return
	if _t < 0.0:
		_wait -= dt
		if not _all_there():
			return
		_begin()
	_t += dt
	if _t >= _len:
		queue_free()


## Every one at its post, or it has waited long enough and those still walking are put there.
func _all_there() -> bool:
	var there := true
	for a in who:
		if not (a.od.at_post() and _flat(a.global_position, a.od.post) < 1.6):
			there = false
	if there or _wait > 0.0:
		return there
	for a in who:
		if not a.od.at_post() or _flat(a.global_position, a.od.post) >= 1.6:
			a.global_position = Vector3(a.od.post.x, a.global_position.y, a.od.post.z)
			a.od.arrived()
	return true


func _begin() -> void:
	_t = 0.0
	for a in who:
		_len = maxf(_len, a.od.perform(str(ef.get("clip", ""))) if ef.has("clip") else 0.0)
	if ef.has("say"):
		var s: Actor = who[0]
		s.speak(Words.text(ef["say"]), LM.col(s.d.get("bark_color"), Color(1.0, 0.4, 0.3)), 2.6)
	Game.run_effects(ef.get("then", []))


static func _flat(p: Vector3, q: Vector3) -> float:
	return Vector2(p.x - q.x, p.z - q.z).length()
