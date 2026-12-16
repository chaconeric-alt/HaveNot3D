extends RefCounted
## LevelTurns - how many may attack the player at once (Eric's playtesters, 15 Dec: in Concourse A, once everything woke
## "there's far too many to fight and the end comes pretty quickly"; Eric chose to limit how many attack at once). The
## game's "turns" ({"melee": 3, "ranged": 3, "hold": 3.0, "rest": 1.0, "ring": 4.5}) gives the turns there are: so many
## close in (a blow, a pounce, a grapple, a charge, a latch, a burst) and so many shoot (a shot, a beam) at a time. A
## monster ready to attack the player takes a free turn of that kind (ActorAttacks, as it chooses an attack) and keeps
## it `hold` seconds; then it gives it up, and while others are waiting it may not take one again for `rest` seconds, so
## the turns go round. Refused, it waits its turn: one that would close in keeps `ring` metres off, going round the
## player (ActorLocomotion.hunt, `go_round`), and one that would shoot holds its fire. A turn is given up at once by one
## that dies, sleeps, or turns on something else. Monsters fighting each other take no turns. A game without "turns"
## has no limit. The clock is the run's (Game.stats "time"), so a run plays the same every time.
class_name LevelTurns

const SHOOTS := ["ranged", "beam"]  # the attacks that shoot; every other kind closes in
const WAIT_FOR := 0.5               # seconds a refusal counts as waiting: it asked again within that, or has given up

var limits: Dictionary = {}         # "melee" / "ranged" -> turns at a time; empty, no limit
var hold := 3.0
var rest := 1.0
var ring := 4.5
var given := 0                      # turns given in this level (the self-test reads it)
var refused := 0                    # and refused
var _held: Dictionary = {}          # "<actor id>:<group>" -> {"a": the actor, "group", "until"}
var _rests: Dictionary = {}         # actor id -> the time it may take a turn again while others wait
var _waits: Dictionary = {}         # actor id -> {"t": when it was last refused, "group"}


func _init(cfg: Dictionary) -> void:
	for g in ["melee", "ranged"]:
		if cfg.has(g):
			limits[g] = int(cfg[g])
	hold = float(cfg.get("hold", hold))
	rest = float(cfg.get("rest", rest))
	ring = float(cfg.get("ring", ring))


## May actor `a` begin an attack of this kind on the player now? It takes (or keeps) a turn; refused, it waits.
func may(a: ActorCore, kind: String) -> bool:
	var group := LevelTurns.group_of(kind)
	if not limits.has(group):
		return true
	var now := _now()
	_tidy(now)
	var id := a.get_instance_id()
	var key := "%d:%s" % [id, group]
	if _held.has(key):
		return true
	var resting := now < float(_rests.get(id, -1.0)) and _others_wait(id, group, now)
	if not resting and holding(group) < int(limits[group]):
		_held[key] = {"a": a, "group": group, "until": now + hold}
		_waits.erase(id)
		given += 1
		return true
	_waits[id] = {"t": now, "group": group}
	refused += 1
	return false


## The attack's kind as a turn: "ranged" for one that shoots, else "melee".
static func group_of(kind: String) -> String:
	return "ranged" if SHOOTS.has(kind) else "melee"


## How many turns of that group are held now.
func holding(group: String) -> int:
	var n := 0
	for k in _held:
		if _held[k]["group"] == group:
			n += 1
	return n


## Is `a` waiting for a turn to close in (refused within the last WAIT_FOR seconds)? It keeps its distance meanwhile.
func waiting(a: ActorCore) -> bool:
	if limits.is_empty():
		return false
	var w: Variant = _waits.get(a.get_instance_id())
	return w is Dictionary and w["group"] == "melee" and _now() - float(w["t"]) < WAIT_FOR


## Which way one waiting goes: round the player, its own way round (by its key), and out to `ring` if it is nearer.
## `to`: from it to the player, on the floor.
func go_round(a: ActorCore, to: Vector3, dist: float) -> Vector3:
	var at := to.normalized() if to.length() > 0.01 else Vector3.FORWARD
	var side := Vector3(-at.z, 0, at.x) * (1.0 if hash(str(a.get_meta("key", a.name))) % 2 == 0 else -1.0)
	return (side - at * clampf((ring - dist) / ring, 0.0, 1.0) * 2.0).normalized()


## Turns run out, and those whose holders are gone, asleep or after something else are given up.
func _tidy(now: float) -> void:
	for k in _held.keys():
		var h: Dictionary = _held[k]
		var a: Variant = h["a"]
		var gone: bool = not is_instance_valid(a) or (a as ActorCore).dead or (a as ActorCore).target() != Game.player
		if gone or now >= float(h["until"]):
			_held.erase(k)
			if not gone:
				_rests[(a as ActorCore).get_instance_id()] = now + rest


func _others_wait(id: int, group: String, now: float) -> bool:
	for w in _waits:
		if w != id and _waits[w]["group"] == group and now - float(_waits[w]["t"]) < WAIT_FOR:
			return true
	return false


func _now() -> float:
	return float(Game.stats.get("time", 0.0)) if Game.stats is Dictionary else 0.0
