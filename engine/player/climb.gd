extends RefCounted
## PlayerClimb - pulling up onto a ledge (Eric's playtesters, 15 Dec: Concourse A's rubble mountain "could be climbed
## over (a new game mechanic?)"; Eric: "Jump at a ledge about chest-high and the player pulls up onto it"). Jump pressed
## on the floor with a ledge in front, or jump held in the air with one within reach: the body rises (UP of the time)
## and goes over onto it, in TIME seconds, the camera jolting with the effort; nothing else moves it meanwhile.
## A ledge: something solid in front (the level, or furniture), within REACH of the body's edge, from the knees up; on
## it a top flat enough to stand on, LOW to HIGH above the feet, and room for the body there (PlayerUnstick.fits).
## Lower than LOW is a step (walked up); higher than HIGH (AIR_HIGH from the air), a wall. Not glass or a railing (the
## glass layer). SPEC 5.6.
class_name PlayerClimb

const LOW := 0.55                  # metres above the feet: the lowest top it climbs onto
const HIGH := 1.7                  # and the highest, from the floor: chest-high and a little over
const AIR_HIGH := 1.2              # in the air (a jump's top is 1.3 m): so nothing much over 2.5 m is climbed
const REACH := 0.7                 # metres past the body's edge it reaches for one
const BODY := 0.4                  # the body's radius
const INTO := 0.45                 # how far past the edge onto the top it stands
const TIME := 0.45                 # seconds the climb takes
const UP := 0.6                    # of which, rising; the rest, over

var pl: Player
var climbs := 0                    # how many climbs it has made
var _t := -1.0
var _from := Vector3.ZERO
var _up := Vector3.ZERO
var _to := Vector3.ZERO


func _init(player: Player) -> void:
	pl = player


func climbing() -> bool:
	return _t >= 0.0


## One frame: true while it is climbing, the body placed by the climb, not walked.
func step(dt: float) -> bool:
	if _t < 0.0:
		return false
	_t += dt
	var k := clampf(_t / TIME, 0.0, 1.0)
	if k < UP:
		pl.global_position = _from.lerp(_up, 1.0 - pow(1.0 - k / UP, 2.0))
	else:
		pl.global_position = _up.lerp(_to, smoothstep(0.0, 1.0, (k - UP) / (1.0 - UP)))
	pl.velocity = Vector3.ZERO
	if k >= 1.0:
		_t = -1.0
	return true


## Climb what is in front, if it is a ledge: true if the climb has begun.
func grab() -> bool:
	var top := ledge(HIGH if pl.is_on_floor() else AIR_HIGH)
	if top == Vector3.INF:
		return false
	_from = pl.global_position
	_to = top + Vector3(0, 0.03, 0)
	_up = Vector3(_from.x, _to.y + 0.1, _from.z)
	if not pl.unstick.fits(_up):                     # no room to rise straight up: rise along the way over instead
		_up = Vector3((_from.x + _to.x) / 2, _to.y + 0.1, (_from.z + _to.z) / 2)
	_t = 0.0
	climbs += 1
	pl.shake(0.07)
	LM.sound("climb", null, -6.0, pl.rng.randf_range(0.9, 1.1))
	return true


## Where the body would stand on the ledge in front, no higher than `high` over the feet (on its top, INTO past its
## edge), or Vector3.INF if there is none.
func ledge(high := HIGH) -> Vector3:
	var fwd := -pl.global_transform.basis.z
	fwd.y = 0.0
	if fwd.length() < 0.01:
		return Vector3.INF
	fwd = fwd.normalized()
	var feet := pl.global_position
	var space := pl.get_world_3d().direct_space_state
	var edge: Dictionary = {}
	for h in [LOW + 0.05, 1.0, 1.6]:                 # something solid in front, from the knees up
		var a := feet + Vector3(0, h, 0)
		var q := PhysicsRayQueryParameters3D.create(a, a + fwd * (BODY + REACH), 1)
		q.exclude = [pl.get_rid()]
		edge = space.intersect_ray(q)
		if not edge.is_empty():
			break
	if edge.is_empty():
		return Vector3.INF
	var at: Vector3 = edge["position"] + fwd * INTO
	var q2 := PhysicsRayQueryParameters3D.create(Vector3(at.x, feet.y + high + 0.4, at.z), Vector3(at.x, feet.y + LOW - 0.1, at.z), 1)
	q2.exclude = [pl.get_rid()]
	var top := space.intersect_ray(q2)              # (begun inside a wall taller than that, it meets nothing: no ledge)
	if top.is_empty() or (top["normal"] as Vector3).y < 0.7:
		return Vector3.INF
	var y: float = (top["position"] as Vector3).y
	if y - feet.y < LOW or y - feet.y > high:
		return Vector3.INF
	var stand := Vector3(at.x, y, at.z)
	return stand if pl.unstick.fits(stand + Vector3(0, 0.03, 0)) else Vector3.INF
