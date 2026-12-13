extends SelfTestPart
## The Proving Ground's own test (it runs instead of the standard parts): how monsters get about, each situation played
## many times with a monster made fresh for each try and killed after, and measured as a spread (ProvingTries: the
## fastest, the middle and the slowest try, and the failures). The monster AI review (12 Dec, recommendation 0) asked
## for it so that a change to how monsters move can be measured against what they did before, on situations of their
## own, rather than on whichever monster the fights of another level left alive.
##   proving_beams.gd     flyers past a laser in two lanes and in one, a climber along a corridor with one
##   proving_rooms.gd     walkers round furniture to the player, a monster that keeps its distance in a narrow room
##   proving_finds.gd     a searcher losing the player at a corner, a thief taking a thing home
##   proving_off_hunt.gd  flyers walking a beat, searching and lured, with a laser on the way
## Each try starts a little differently (where the monster and the player stand, from the level's "proving" stream),
## and each monster draws from its own stream, keyed by the order it was made in, so a run is the same every time.

const Beams := preload("res://games/havenot/levels/proving_beams.gd")
const Rooms := preload("res://games/havenot/levels/proving_rooms.gd")
const Finds := preload("res://games/havenot/levels/proving_finds.gd")
const OffHunt := preload("res://games/havenot/levels/proving_off_hunt.gd")
const Tries := preload("res://games/havenot/levels/proving_tries.gd")

var _hold := Vector3.INF           # where the player is kept while a try runs (INF: not kept)
var _yaw := 0.0


func replaces_standard() -> bool:
	return true


func run() -> void:
	pl.max_hp = 1000000.0
	pl.hp = pl.max_hp
	await frames(20)
	await Beams.new(self).run()
	await Rooms.new(self).run()
	await Finds.new(self).run()
	await OffHunt.new(self).run()


# ------------------------------------------------------------------ what the parts use
## A new spread to fill.
func tries() -> RefCounted:
	return Tries.new()


## A number from -r to r, from the level's own stream for the test: where this try's monster and player stand.
func jitter(r: float) -> float:
	return level.dice("proving").randf_range(-r, r)


## The middle of cell c, on the floor of storey 0.
func at(c: Vector2i) -> Vector3:
	return level.center(c, 0)


## Make actor `id` standing at `pos` (on the floor of its cell), with more of an entry (`alert`, `patrol` ...).
func make(id: String, pos: Vector3, more := {}) -> Actor:
	var e := {"actor": id}
	e.merge(more)
	var a := level.spawn_thing(e, level.cell_of(pos)) as Actor
	if a != null:
		a.global_position = Vector3(pos.x, a.global_position.y, pos.z)
		a.velocity = Vector3.ZERO
	return a


## Kill `a` and take its body away, and any other body: none lies in the next try's way, and none gets up again (an
## Alpha Soldier rises 3 s after it is shot dead: sixteen of them once stood in the Narrow Room's far end, in the way of
## the next monster to back off there).
func kill(a: Actor) -> void:
	if is_instance_valid(a) and not a.dead:
		a.hurt(a.hp * 10.0 + 10000.0, {"type": "physical"})
	await frames(20)
	if is_instance_valid(a):
		a.queue_free()
	for r in level.actors:
		if is_instance_valid(r) and r.dead:
			r.queue_free()
	await frames(2)
	pl.hp = pl.max_hp


## The player at `pos`, looking along `yaw` (degrees: 0 north, -90 east), kept there by step() until moved again.
func put(pos: Vector3, yaw := 0.0) -> void:
	_hold = pos + Vector3(0, 0.05, 0)
	_yaw = yaw
	_keep()


## The player taken out of the way: in the Showroom's north-east corner, walled off from every other situation.
func away() -> void:
	put(at(Vector2i(33, 1)) + Vector3(1.2, 0, -1.2), 180.0)


## One frame of a try: the player kept where they were put, and whole.
func step() -> void:
	await frames(1)
	_keep()


func _keep() -> void:
	if _hold != Vector3.INF:
		pl.global_position = _hold
		pl.velocity = Vector3.ZERO
		pl.rotation.y = deg_to_rad(_yaw)
	pl.hp = pl.max_hp


## How far apart on the ground.
static func flat(a: Vector3, b: Vector3) -> float:
	return Vector2(a.x - b.x, a.z - b.z).length()
