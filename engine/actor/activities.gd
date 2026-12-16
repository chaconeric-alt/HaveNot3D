extends RefCounted
## ActorActivities - what a monster does each time it thinks: the first activity in its written order that takes the
## tick (the monster AI review, 12 Dec, recommendation 2). The order was the order of the calls, in five functions in
## four files (ActorCore._physics_process, _decide and _hunt, ActorLocomotion.idle_tick, and the lure's, the thief's
## and the hail's holds()); it is the same order, written down once, in _init. Each activity is a small function that
## says whether it applies now, and if it does, does its tick's work and takes the tick (true). The steps (body, whom,
## know, shout) go on whatever comes after them and never take the tick. What ran is `doing` (--trace shows it); what
## is running is `now` (a route belongs to the activity that asked for it: ActorCourse).
## A new activity is a function here and a place in the order.
class_name ActorActivities

## The names of the order, for `doing` and the trace (the same order as _init's).
const NAMES := ["dead", "body", "falling", "powered down", "whom", "off duty", "no target", "know", "lured", "stealing", "hailing",
	"following", "aloof", "lounging", "patrolling", "homing", "still", "dancing", "wandering", "stunned", "searching", "shout", "attacking",
	"climbing", "to the walls", "hunting"]

## The activities in which nothing goes on that a tick's time matters to: far off, it may think every few ticks
## (ActorPace.calm). Not a bait, a theft, a hail, keeping its distance, a fight, a search, the walls.
const CALM := ["powered down", "off duty", "no target", "lounging", "patrolling", "homing", "still", "dancing", "wandering"]
const HOME_FAR := 6.0              # metres from where it was put: farther, one with "home" walks back (_homing) ...
const HOME_NEAR := 1.5             # ... until it is this near
const HOME_PACE := 0.6             # of its speed

var a: ActorCore
var doing := -1                    # what took its last tick: an index into the order (NAMES), -1 before it has thought
var now := -1                      # what is running (between ticks, what took the last)
var dt := 0.0                      # what it knows this tick (whom, know), for the activities after
var pl: Node3D = null
var to := Vector3.ZERO
var flat := Vector3.ZERO
var dist := 0.0
var search: ActorSearch            # going to look (_searching)
var homing := false                # on its way back to where it was put (_homing)
var _order: Array[Callable] = []
var _idle: Array[Callable] = []    # the not-awake ones, aloof to wandering: also what it does with nobody to fight


func _init(actor: ActorCore) -> void:
	a = actor
	search = ActorSearch.new(actor)
	_idle.assign([_following, _aloof, _lounging, _patrolling, _homing, _still, _dancing, _wandering])
	_order.assign([
		_dead,           # dead: its remains fall and are laid out (ActorRemains)
		_body,           # (step) what goes on whatever it does: wading, lights, burning skin, flying height, face, swimming
		_falling,        # off a wall or the ceiling, falling: it falls before anything else (ActorClimb.fall_tick)
		_powered_down,   # the systems it needs are gone: it does nothing, for good
		_whom,           # (step) whom it is after: the player, or what ActorFoes picks
		_off_duty,       # off duty: its own doings (ActorOffDuty), unless it is showing its attacks on a Target
		_no_target,      # nobody to fight: about its business (its beat, pottering: as below) or standing
		_know,           # (step) it looks and listens (ActorSenses, ActorAware), its attacks cool; what state it is in
		_lured,          # a bait: to it, and it feeds (ActorLure)
		_stealing,       # something lying about to steal, or home with it (ActorSteal)
		_hailing,        # it walks up and speaks before it fights (ActorHail)
	] + _idle + [        # not awake: following the player, keeping its distance, lounging, its beat, home, standing,
	                     # dancing, pottering about
		_stunned,        # startled, or picking itself up
		_searching,      # awake, not in contact: to where it heard or lost them, and it looks round (ActorSearch)
		_shout,          # (step) hunting: it barks and aims
		_attacking,      # an attack under way, or one just begun, has the tick (ActorAttacks)
		_climbing,       # on a wall or a ceiling, falling off one, or heading for one (ActorClimb)
		_to_the_walls,   # on the floor and a way off, it may make for a wall instead
		_hunting,        # after its target: the way ActorWay says, moved by ActorDrive
	])


## Each tick it thinks: the first in the order that takes the tick.
func think(step: float) -> void:
	dt = step
	for i in _order.size():
		now = i
		if _order[i].call():
			doing = i
			return


## What took its last tick, by name.
func doing_name() -> String:
	return NAMES[doing] if doing >= 0 else "-"


## Is what it is doing one with nothing going on (CALM)? Before it has thought, yes.
func calm() -> bool:
	return doing < 0 or CALM.has(NAMES[doing])


# ------------------------------------------------------------------ before it looks
func _dead() -> bool:
	if not a.dead:
		return false
	a.state = ActorCore.State.DEAD
	a.remains.dead_tick(dt)
	return true


func _body() -> bool:
	a.body_tick(dt)
	return false


## Knocked off, or letting go, it falls and turns upright as it does, whatever else is going on: stunned or searching
## where it hung, it stayed in the air (the garden's creeper, 14 Dec), and a climber still upside down when it reached
## the floor went through it (the self-test's drill).
func _falling() -> bool:
	if a.surf != 3 or a.climb == null:
		return false
	a.state = ActorCore.State.CLIMBING
	a.climb.fall_tick(dt, flat)
	return true


func _powered_down() -> bool:
	if not a.powered_down:
		return false
	a.state = ActorCore.State.DORMANT
	return true


func _whom() -> bool:
	pl = a.target()
	return false


## Off duty, it goes about its own doings; showing its attacks, it fights its Target, and goes on down the order.
func _off_duty() -> bool:
	if not a.off_duty:
		return false
	pl = a.od.tick(dt, pl)
	if pl != null:
		return false
	if not a.od.drilling():
		a.state = ActorCore.State.OFF_DUTY
	return true


## Nobody to fight (the player gone, its foes dead): its beat or pottering about if it has foes or a beat, and an attack
## on what has gone is over; else it stands.
func _no_target() -> bool:
	if pl != null and is_instance_valid(pl) and not pl.dead:
		return false
	a.state = ActorCore.State.IDLE
	if a.aware.no_target(dt):
		a.give_up()
	if a.foes or a.patrol:
		if a.attacks:
			a.attacks.drop_attack()
		for act in _idle:
			if act.call():
				break
	else:
		a.play("idle")
	return true


func _know() -> bool:
	to = pl.global_position - a.global_position
	flat = Vector3(to.x, 0, to.z)
	dist = flat.length()
	a.senses.look(dt, pl, flat, dist)
	a.aware.tick(dt, pl)
	if a.attacks:
		a.attacks.cool(dt)
	a.state = a.decide()
	return false


# ------------------------------------------------------------------ what comes first, awake or not
func _lured() -> bool:
	return a.lured != null and a.lured.holds(dt)


func _stealing() -> bool:
	return a.steal != null and a.steal.holds(dt)


func _hailing() -> bool:
	return a.hail != null and a.hail.holds(dt, pl, flat, dist)


# ------------------------------------------------------------------ not awake (and with nobody to fight)
## Not awake: its state from _know (dormant or idle). With nobody to fight, these are what it does whatever it knows.
func _sleepy() -> bool:
	return a.state == ActorCore.State.DORMANT or a.state == ActorCore.State.IDLE


## A follower with nobody to fight (or not yet awake to one): to its place behind the player, or where it was told to
## wait (ActorFollow).
func _following() -> bool:
	if not _sleepy() or a.follower == null:
		return false
	a.follower.tick(dt)
	return true


func _aloof() -> bool:
	return _sleepy() and a.aloof != null and a.aloof.holds(dt)


func _lounging() -> bool:
	if not _sleepy() or a.lounge == null or not a.lounge.active():
		return false
	a.lounge.tick(dt)
	return true


func _patrolling() -> bool:
	if not _sleepy() or a.patrol == null:
		return false
	a.patrol.tick(dt)
	return true


## Not awake, far from where the level put it, with "home" in its entry (given up on a search: Actor.give_up): it walks
## back there and then does what it did before (Eric, 15 Dec: the Court's monsters, tired of waiting at a door locked
## against them, go back to guard the Composer). Not one in a station, fixed, or on a wall; a beat has its own way back.
func _homing() -> bool:
	if not _sleepy() or not a.e.get("home", false) or a.fixed or a.dock != null or a.surf != 0 or a.patrol != null:
		homing = false
		return false
	var left := Vector3(a.home.x - a.global_position.x, 0, a.home.z - a.global_position.z).length()
	if left > HOME_FAR:
		homing = true
	elif left < HOME_NEAR:
		homing = false
	if not homing:
		return false
	a.move.go(dt, a.home, HOME_PACE)
	return true


func _still() -> bool:
	if not _sleepy() or not (a.fixed or a.surf != 0 or a.d.get("still", false) or a.e.get("still", false)):
		return false
	a.play("idle")
	return true


func _dancing() -> bool:
	if not _sleepy() or not a.d.has("dance"):
		return false
	a.move.dance_tick(dt)
	return true


func _wandering() -> bool:
	if not _sleepy():
		return false
	a.move.wander_tick(dt)
	return true


# ------------------------------------------------------------------ awake
func _stunned() -> bool:
	if a.state != ActorCore.State.STUNNED:
		return false
	a.move.stunned_tick(dt)
	return true


func _searching() -> bool:
	if a.off_duty or a.aware.hunting() or a.attacking():
		return false
	search.tick(dt)
	return true


func _shout() -> bool:
	if a.looks:
		a.looks.bark(dt)
	if a.aim:
		a.aim.tick(dt, pl)
	return false


## An attack in progress, or one just begun, has the whole tick; one under way that lets it move marks it attacking and
## lets it go on.
func _attacking() -> bool:
	if a.attacks == null:
		return false
	if not a.attacks.tick(dt, pl, to, flat, dist):
		a.state = ActorCore.State.ATTACKING
		return true
	if a.attacks.busy():
		a.state = ActorCore.State.ATTACKING
	return false


func _climbing() -> bool:
	if a.surf == 0:
		return false
	a.state = ActorCore.State.CLIMBING
	a.climb.tick(dt, pl, flat, dist)
	return true


func _to_the_walls() -> bool:
	if a.climb == null or not a.climb.consider(dt, dist):
		return false
	a.state = ActorCore.State.CLIMBING
	return true


func _hunting() -> bool:
	a.move.hunt(dt, pl, flat, dist)
	return true
