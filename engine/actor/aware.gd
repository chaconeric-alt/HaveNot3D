extends Node
## ActorAware - what an actor knows of whom it is after, and what it does when it is not sure (SPEC.md 5.24; the
## awareness review, 25 Nov: "some monsters should know everything and follow relentlessly; others should lose sight
## or move to the last place they saw the player and hunt from there"). Every actor has one. Four states:
##   unaware    asleep: idle, wandering, on its beat, lounging. It knows nothing of you.
##   alerted    it heard something: it goes to look where the noise told of, looks round, and if it finds nothing goes
##              back to what it was doing.
##   hunting    in contact: it has seen you, been hurt, or been told where you are (a spawn, an alarm, a station letting
##              it out, a neighbour waking it) within the last GRACE seconds. Only now does it know where you are.
##   searching  it has lost you: it goes to the last place it knew you were and looks round there, then at places near
##              it, for `search` seconds (its beat's `give_up`, if it walks one), then gives up: back to its post or its
##              beat, asleep, and for WARY seconds it sees all round.
## A kind whose def says "relentless": true knows where you are from the moment it wakes and follows you anywhere, as
## every monster did before this.
## It only knows (the monster AI review, 12 Dec, recommendation 3): where to look and for how long (place, sent, clock,
## look_for) is for the searching activity to act on (ActorSearch); waking the body (a station, a lounger, a wall, the
## startle) is ActorCore.alert's; giving up (its attack dropped, back to its beat) is Actor.give_up's.
class_name ActorAware

enum { UNAWARE, ALERTED, HUNTING, SEARCHING }
const NAMES := ["unaware", "alerted", "hunting", "searching"]
const GRACE := 2.5               # seconds a contact lasts after it last saw them (or was hurt, or told)
const LOOK := 3.0                # seconds it looks round each place it goes to
const SEARCH := 10.0             # seconds a search lasts, if the def says nothing
const WARY := 20.0               # seconds after giving up that it sees all round
const NEAR := 1.6                # metres: it is there (ActorSearch)
const PACE := 0.7                # of its speed, going to look (ActorSearch)
const SPREAD := 8.0              # metres round the last place that a search looks (ActorSearch)
const CHASE := 4.0               # in the GRACE after losing sight, it follows them as far as CHASE + RUN m/s from where it
const RUN := 8.0                 # last saw them: round a corner, not up a lift or through a wall
const HURT := 6.0                # seconds it counts as hurt lately
const CALL := 25.0               # metres a call carries, if the def says nothing ("call")
const CALL_GAP := 6.0            # seconds between one actor's calls

var a: Actor
var awake := false:              # the one place its being awake is kept (ActorCore.awake reads and sets it): put to sleep,
	set(v):                      # it knows nothing at once (it used to say so only at its next look, and a monster put
		awake = v                # off duty or powered down while hunting went on counting as aware for good)
		if not v:
			_state = UNAWARE
var state: int:                  # what it knows: unaware whenever it is asleep or off duty, whatever it knew before
	get:
		return UNAWARE if not awake or (a != null and a.off_duty) else _state
	set(v):
		_state = v
var _state := UNAWARE
var place := Vector3.ZERO        # where it last knew them to be (hunting), or where it was told to look
var sent := 0                    # times it has been sent somewhere to look (ActorSearch sets off afresh each time)
var clock := 0                   # times it has been given a time to look for (look_for): alerted, or a search begun
var look_for := 0.0              # how long it looks, from when it first gets there (ActorSearch)
var relentless := false
var _since := 100.0              # seconds since the last contact
var _wary := 0.0
var _seen := Vector3.ZERO        # where they were at the last contact
var _gone := 0.0                 # seconds with nothing to go after
var _hurt := 100.0               # seconds since it was last hurt
var _called := 100.0             # seconds since it last called
var _eyes := false               # its contact is its own: it has seen them or been hurt by them since it last lost them


func setup(actor: Actor) -> void:
	a = actor
	relentless = bool(a.d.get("relentless", false))


func state_name() -> String:
	return NAMES[state]


## It knows where they are now: in contact, or a relentless kind awake.
func hunting() -> bool:
	return state == HUNTING


## Lately given up: it sees all round, not only ahead.
func wary() -> bool:
	return _wary > 0.0


## Hurt within the last HURT seconds: one that cannot reach its target, nor shoot back, gets out of its sight
## (ActorWay).
func hurt_lately() -> bool:
	return _hurt < HURT


## It has woken (ActorCore.alert) and noticed what woke it: its contact its own (it saw them, or was hurt by them), it
## calls the others of its side (_call).
func woke() -> void:
	if _eyes:
		_call(place, false)


## What it knows on waking.
func noticed(how: String, at: Variant) -> void:
	_wary = 0.0
	if (how == "heard" or how == "pain") and not relentless:
		_send(ALERTED, at if at is Vector3 else a.global_position)
		return
	_since = 0.0
	state = HUNTING
	_eyes = how == "saw" or how == "hurt"
	var t := a.target()
	place = at if at is Vector3 else (t.global_position if t != null and is_instance_valid(t) else a.global_position)
	_seen = place


## It sees them (ActorSenses.look): contact. Its own, fresh (it was told, or had lost them): it calls.
func saw(at: Vector3) -> void:
	var fresh := not _eyes or state != HUNTING
	_since = 0.0
	place = at
	_seen = at
	state = HUNTING
	_eyes = true
	if fresh:
		_call(at)


## It was hurt by them: contact, as if it had seen them.
func hurt() -> void:
	_hurt = 0.0
	if a.awake:
		var fresh := not _eyes or state != HUNTING
		_since = 0.0
		state = HUNTING
		_eyes = true
		var t := a.target()
		if t != null and is_instance_valid(t):
			_seen = t.global_position
			if fresh:
				_call(_seen)


## Word from one of its own (a call: ActorSenses.hear): awake and not hunting, it knows where they are now, and hunts.
func told(about: Vector3) -> void:
	if state == HUNTING:
		return
	_since = 0.0
	place = about
	_seen = about
	state = HUNTING
	_eyes = false


## It calls the others of its faction (the awareness review's step 6, calls between monsters): a noise
## as loud as its `call` (25 m; 0, it never calls), telling where the player is, and its alert sound (unless it has just
## made it, waking). At most once in CALL_GAP seconds. One killed by the blow that woke it makes none: a kill in one
## blow stays quiet.
func _call(about: Vector3, cue := true) -> void:
	var loud: float = a.d.get("call", CALL)
	if loud <= 0.0 or _called < CALL_GAP or a.hp <= 0.0:
		return
	_called = 0.0
	if cue:
		LM.sound(a.d.get("sounds", {}).get("alert", ""), a.global_position)
	a.level.perception.noise(a.eye(), loud, "call", a, about)


## Awake and not in contact, it heard something more: it goes to look there instead.
func heard(about: Vector3) -> void:
	if state == ALERTED or state == SEARCHING:
		_send(state, about)


## Sent to look at `at` (ActorSearch sets off there afresh); alerted, for LOOK seconds.
func _send(to: int, at: Vector3) -> void:
	state = to
	_eyes = false
	place = at
	sent += 1
	if to == ALERTED:
		_look_for(LOOK)


## How long it looks this time, from when it first gets there.
func _look_for(secs: float) -> void:
	look_for = secs
	clock += 1


## Every tick while it is awake (ActorCore): in contact, it knows where they are; losing them, it starts to search.
func tick(dt: float, target: Node3D) -> void:
	_wary = maxf(0.0, _wary - dt)
	_hurt += dt
	_called += dt
	_gone = 0.0
	if not awake or a.off_duty:
		_state = UNAWARE                         # off duty, what it saw while showing its attacks is not knowing
		return
	_since += dt
	if relentless or _since < GRACE:
		if target != null and is_instance_valid(target) and (relentless or target.global_position.distance_to(_seen) <= CHASE + RUN * _since):
			place = target.global_position           # just out of sight: it follows where they went, as far as they could run
		state = HUNTING
	elif state == HUNTING:
		_send(SEARCHING, place)
		_look_for(float(a.patrol.give_up) if a.patrol else float(a.d.get("search", SEARCH)))
		LM.sound(a.d.get("sounds", {}).get("alert", ""), a.global_position, -8.0, 0.8)      # a lower, questioning cue
	elif state == UNAWARE:                      # woken some other way (hurt, angered): as if told where they are
		noticed("told", null)


## Nothing to go after (what it fought is dead, or gone): a patroller goes back to its beat after its `give_up`. True
## when it is time to give up (Actor.give_up).
func no_target(dt: float) -> bool:
	if not a.awake or a.patrol == null:
		_gone = 0.0
		return false
	_gone += dt
	if _gone >= float(a.patrol.give_up):
		_gone = 0.0
		return true
	return false


## It gives up (Actor.give_up, which puts it to sleep): it is warier for a while.
func forget() -> void:
	_eyes = false
	_wary = WARY
	_since = 100.0
