extends Node
## ActorWary - a flyer or a wall-climber keeps out of a trap that would hurt it (a walker hunting does not see one
## coming; a calm one at home knows where its traps are: ActorDrive). ActorDrive asks it each step, whatever the
## monster is doing (hunting, searching, walking a beat, going to a bait, pottering about).
## Before it moves it looks a little way ahead, the way it means to go, and asks the level's traps (Level.hazard)
## whether its body would be hurt there now, or before it could be through (worked out from its size and speed; on a
## wall or a ceiling a climber allows LEAD). A flyer then rises over the trap, or sinks under it, when the room has the
## height, holding back until it is there; when no height clears it, it goes round: to the side where the nearest clear
## way past it is (a step aside that is open air, that it can get to, and from which the way ahead is clear, looked for
## up to WIDE metres either way), at its own speed, keeping to that side until it is past; with no clear way past on
## either side, it holds back until the trap goes off. (Staff Only's Visitor Services Drone, 12 Dec, took a side each
## tick, the one its strafing leaned to, at what speed it had left, and wandered to and fro in front of a laser for
## 40 s.) A climber on the floor goes round the same way; with no way round, hunting, it goes up the wall beside it and
## over on the ceiling (ActorClimb.climb_now; Eric, 12 Dec: a climber "has the ability to go around / over them, and
## should use it"); otherwise it waits. Its route keeps out of such traps' cells when there is a way round
## (Actor.route). A wandering flyer turns away. A climber holds still on its wall or ceiling until the way is clear (on
## a wall, after a while it turns back), and does not let go over a trap. Inside one already with no clear way out, it
## keeps going: that is the quickest way through. A trap that spares it ("ignore") is no obstacle. Added for "fly" and
## "climb".
class_name ActorWary

const LOOK := 1.2           # metres it looks ahead, past its own radius
const LEAD := 0.8           # seconds: a beam that comes on before a climber would be through counts as on
const STEP := 0.15          # metres between the heights a flyer tries
const TRIES := 20           # heights tried each way: up to 3 m above and below
const GIVE_UP := 4.0        # seconds a climber waits on a wall before it turns back
const DEEPEST := 0.8        # metres a flyer's origin may go under the floor (see _fits)
const WIDE := 6.0           # metres to either side a flyer looks for a way round a trap
const STEP_ASIDE := 0.5     # metres between the steps aside it tries
var a: Actor
var d: Dictionary
var lift := 0.0             # a hunting flyer: how far above the floor under it it is keeping, to clear a trap
var _wait_t := 0.0
var _round := 0.0           # going round a trap: the side it keeps to (+1 or -1, a quarter turn from its way), or 0


func setup(actor: Actor) -> void:
	a = actor
	d = actor.d


## A flyer about to move (ActorDrive): `want` the way it means to go and `speed` how fast, its velocity already eased
## that way. Sets `lift` (the height it keeps over the floor, ActorDrive.hover_vy) and stops it short when it must wait
## or rise first, or turns it aside to go round. It looks the way it means to go, not the way it is moving: a velocity
## coming round from still used to turn each way at the same rate, so it pointed along a diagonal whichever way was
## meant (the drone, 12 Dec, looked that way, found no way round it, and held still).
func fly(want: Vector3, speed: float) -> void:
	var pos := a.global_position
	var hv := Vector3(a.velocity.x, 0, a.velocity.z)
	var meant := Vector3(want.x, 0, want.z)
	if meant.length() < 0.1 and hv.length() < 0.1:
		return
	var reach := LOOK + float(d.get("radius", 0.5))
	var lead := _lead()
	var dir := meant.normalized() if meant.length() >= 0.1 else hv.normalized()
	var ground: float = a.level.floor_y(pos)
	if _way_clear(pos, dir, reach, lead):
		_turned(pos, dir, hv, reach, lead)
		var low := Vector3(pos.x, ground, pos.z)
		if lift != 0.0 and not a.level.hazard(a, low, lead) and _way_clear(low, dir, reach, lead):
			lift = 0.0                          # past it, and its usual height is clear here and ahead: back down
		return
	var dy := _clear_height(pos, dir, reach, lead)
	if not is_nan(dy):
		lift = pos.y + dy - ground
		if absf(dy) > 0.05:
			_hold()                             # up (or down) first, then across
		return
	if _go_round(pos, dir, reach, lead, speed, hv):  # no height clears it: round it, by the side with the nearest way past
		return
	if not a.level.hazard(a, pos, lead):
		_hold()                                 # no way round: wait for it to go off
	# (in it already, or where it will be on before it could be out, with no clear way out: it keeps going, the
	# quickest way through. Held where it stood, a drone that set off through a laser while it was off stopped in its
	# beams when they were about to come back on, and was burned: the Proving Ground, 12 Dec.)


## A climber on its feet about to move (ActorDrive), as fly(): round a trap ahead by the side with the nearest clear
## way past; with none, and hunting (`may_climb`), up the wall beside it to go over on the ceiling; else it waits.
func walk(want: Vector3, speed: float, may_climb: bool) -> void:
	var pos := a.global_position
	var hv := Vector3(a.velocity.x, 0, a.velocity.z)
	var meant := Vector3(want.x, 0, want.z)
	if meant.length() < 0.1 and hv.length() < 0.1:
		return
	var reach := LOOK + float(d.get("radius", 0.5))
	var lead := _lead()
	var dir := meant.normalized() if meant.length() >= 0.1 else hv.normalized()
	if _way_clear(pos, dir, reach, lead):
		_turned(pos, dir, hv, reach, lead)
		return
	if _go_round(pos, dir, reach, lead, speed, hv):
		return
	if may_climb and a.climb != null and a.climb.climb_now():
		_hold()                                 # up the wall, and over
		return
	if not a.level.hazard(a, pos, lead):
		_hold()


## The way it means to go is clear: it is not going round anything now, and if it is still carried toward a trap it has
## turned from, it turns now.
func _turned(pos: Vector3, dir: Vector3, hv: Vector3, reach: float, lead: float) -> void:
	_round = 0.0
	if hv.length() > 0.5 and not _way_clear(pos, hv.normalized(), reach, lead):
		a.velocity.x = dir.x * hv.length()
		a.velocity.z = dir.z * hv.length()


## Round the trap ahead, by the side with the nearest way past (kept to until it is past): forward and aside if that is
## clear, else straight aside, at its own speed. False if neither side has a way.
func _go_round(pos: Vector3, dir: Vector3, reach: float, lead: float, speed: float, hv: Vector3) -> bool:
	if _round == 0.0:
		_round = _side_past(pos, dir, reach, lead)
	if _round == 0.0:
		return false
	for ang in [PI / 4, PI / 2]:
		var side: Vector3 = dir.rotated(Vector3.UP, ang * _round)
		if _open(pos + side * reach) and _way_clear(pos, side, reach, lead):
			a.velocity.x = side.x * maxf(speed, hv.length())
			a.velocity.z = side.z * maxf(speed, hv.length())
			return true
	_round = 0.0                                # that side has closed: it looks again next time
	return false


## Which side (+1 or -1, a quarter turn from `dir`) has the nearest clear way past what is ahead: a step aside, STEP_ASIDE
## at a time up to WIDE, to open air with room for its body, that it can get to and from which the way ahead is clear
## of traps and of what would stop its body (a laser's post: ActorSteer.clear_between). 0 if neither has one.
func _side_past(pos: Vector3, dir: Vector3, reach: float, lead: float) -> float:
	var r: float = d.get("radius", 0.5)
	var best := 0.0
	var nearest := INF
	for sgn in [1.0, -1.0]:
		var side: Vector3 = dir.rotated(Vector3.UP, PI / 2 * sgn)
		var k := STEP_ASIDE
		while k <= WIDE and k < nearest:
			var at := pos + side * k
			if not _open(at + side * r):
				break                               # a wall that way before any way past
			if not a.level.hazard(a, at, lead) and _way_clear(at, dir, reach, lead) \
					and a.move.steer.clear_between(pos, at) and a.move.steer.clear_between(at, at + dir * reach):
				nearest = k
				best = sgn
				break
			k += STEP_ASIDE
	return best


## No trap would hurt it anywhere along `dist` metres that way from `from`, looked at a quarter of a metre on and then
## every half metre (a way that only ends clear of a trap can still cut across its corner).
func _way_clear(from: Vector3, dir: Vector3, dist: float, lead: float) -> bool:
	var at := 0.25
	while at < dist + 0.25:
		if a.level.hazard(a, from + dir * minf(at, dist), lead):
			return false
		at += 0.5
	return true


## How far ahead in time it looks: a trap that will be on within this many seconds counts as on (see _lead).
func lead() -> float:
	return _lead()


## How long it would take to get through a trap from where it first sees it: past the look ahead, its own width and
## the trap's, at its speed. A beam that comes on sooner than that counts as on.
func _lead() -> float:
	var r: float = d.get("radius", 0.5)
	return maxf(0.3, (LOOK + 3.0 * r + 0.6) / maxf(1.0, float(d.get("speed", 4.0))))


## Open air at that spot on its storey: not inside a wall.
func _open(at: Vector3) -> bool:
	var c := a.level.cell_of(at)
	return not a.level.air(c.x, c.y, a.move.storey())["solid"]


## A wandering flyer: would going this way take it into a trap?
func blocked(dir: Vector3) -> bool:
	if dir.length() < 0.01 or a.level.hazard(a, a.global_position):
		return false
	return a.level.hazard(a, a.global_position + dir.normalized() * (LOOK + float(d.get("radius", 0.5))), _lead())


## A climber about to move on its wall or ceiling to `to`: is the way clear? (Already in a trap: yes, on and out.)
func way_clear(to: Vector3) -> bool:
	return a.level.hazard(a, a.global_position) or not a.level.hazard(a, to, LEAD)


## A climber about to let go: would it land in a trap, on its feet on the floor below?
func safe_landing() -> bool:
	var pos := a.global_position
	return not a.level.hazard(a, Vector3(pos.x, a.base_y, pos.z), LEAD, true)


## A climber waiting: counts the wait, and says when it has waited long enough to turn back (then counts again).
func waited_out(dt: float) -> bool:
	_wait_t += dt
	if _wait_t < GIVE_UP:
		return false
	_wait_t = 0.0
	return true


func _hold() -> void:
	a.velocity.x = 0.0
	a.velocity.z = 0.0


## The smallest change of height (up or down, STEP at a time) at which its body would be clear of every trap where it
## is and all the way ahead, and would fit between the floor and the ceiling at both ends; NAN if there is none.
func _clear_height(pos: Vector3, dir: Vector3, dist: float, lead: float) -> float:
	var ahead := pos + dir * dist
	for i in range(1, TRIES + 1):
		for sgn in [1.0, -1.0]:
			var dy: float = sgn * i * STEP
			var at := Vector3(pos.x, pos.y + dy, pos.z)
			if _fits(pos, at.y) and _fits(ahead, at.y) and not a.level.hazard(a, at, lead) and _way_clear(at, dir, dist, lead):
				return dy
	return NAN


## Would its body, with its origin at height y over `at`, be clear of the floor and the ceiling there? Its origin
## also stays less than DEEPEST under the floor, however small the body riding above it: which storey a thing is on is
## told from its origin (a storey's band starts 0.9 below its floor), so a drone that ducked any lower to pass under a
## beam would count as on the storey below.
func _fits(at: Vector3, y: float) -> bool:
	var cap := a.cs.shape as CapsuleShape3D
	var mid: float = a.cs.global_position.y - a.global_position.y + y
	var half: float = cap.height / 2.0 if cap else float(d.get("height", 1.6)) / 2.0
	var c := a.level.cell_of(at)
	var top: float = a.level.ceiling_y(c.x, c.y, a.move.storey())
	var ground: float = a.level.floor_y(Vector3(at.x, a.global_position.y, at.z))
	return mid - half > ground + 0.05 and mid + half < top - 0.1 and y > ground - DEEPEST
