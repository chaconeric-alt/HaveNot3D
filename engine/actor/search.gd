extends RefCounted
## ActorSearch - going to look: the searching activity (ActorActivities). Awake and not in contact (ActorAware: alerted
## by a noise, or searching where it lost them), it goes to the place it was sent to and looks round there; searching,
## it goes on to other places near the last one, until its time is up, and then it gives up (Actor.give_up). Awareness
## says where to look and for how long (place, sent, look_for); this goes and looks. (The monster AI review, 12 Dec,
## recommendation 3: ActorAware used to move the body itself, and reached into six other parts as it gave up.)
## One that keeps to lanes ("keep_to") looks only on them: at the lane cell nearest where it would have gone.
class_name ActorSearch

var a: ActorCore
var spot := Vector3.ZERO           # where it is going now
var _look := 0.0                   # seconds it has looked round where it is
var _search := 0.0                 # seconds of looking left, counted from when it first gets there
var _there := false                # it has got to where it was sent
var _sent := 0                     # the last place it was sent (ActorAware.sent) that it has set off for
var _clock := 0                    # the last time allowance it was given (ActorAware.clock)


func _init(actor: ActorCore) -> void:
	a = actor


## Not hunting: go to the spot and look round it; searching, then on to another spot near the last place; at the end,
## give up.
func tick(dt: float) -> void:
	_take_orders()
	if a.surf != 0 and a.climb:
		a.climb.drop()                               # off the wall to look about
		return
	var flat := Vector3(spot.x - a.global_position.x, 0, spot.z - a.global_position.z)
	if _there:
		_search -= dt                                # the time it gives counts from when it first gets there
	if not a.fixed and flat.length() > ActorAware.NEAR and _look <= 0.0:
		a.move.go(dt, spot, ActorAware.PACE)
		if not a.move.course.has_way() and flat.length() > a.level.C:      # no way there (a gallery only a lift reaches):
			var near: Variant = a.move.way.nearest(spot)                # it goes as near as it can, and looks from there
			if near != null and Vector2(near.x - a.global_position.x, near.z - a.global_position.z).length() > ActorAware.NEAR:
				spot = near
			else:
				_look = 0.01
		return
	_there = true
	_look += dt
	a.move.stand(dt)
	a.move.turn_to(flat.rotated(Vector3.UP, sin(_look * 2.2) * 1.4) if flat.length() > 0.1 else Vector3(sin(_look), 0, cos(_look)), dt, 3.0)
	if _search <= 0.0:
		a.give_up()
	elif _look >= ActorAware.LOOK and a.aware.state == ActorAware.SEARCHING:
		spot = _lanes(_near(a.aware.place))
		_look = 0.0


## Sent somewhere new since it last looked (ActorAware._send), it sets off there afresh; given a new time allowance
## (alerted, or a search begun), it has that long.
func _take_orders() -> void:
	var aw := a.aware
	if aw.sent != _sent:
		_sent = aw.sent
		spot = _lanes(aw.place)
		_look = 0.0
		_there = false
	if aw.clock != _clock:
		_clock = aw.clock
		_search = aw.look_for


## A place a body could stand within ActorAware.SPREAD of `at`, the seed's pick: where it looks next.
func _near(at: Vector3) -> Vector3:
	var nav := a.level.nav_graph
	var p := nav.point_at(at)
	if p < 0:
		return at
	var seen := {p: true}
	var ring: Array = [p]
	var out: Array = []
	for step in 3:
		var next: Array = []
		for q in ring:
			for n in nav.astar.get_point_connections(q):
				if not seen.has(n) and not nav.astar.is_point_disabled(n):
					seen[n] = true
					next.append(n)
					if nav.astar.get_point_position(n).distance_to(at) < ActorAware.SPREAD:
						out.append(n)
		ring = next
	if out.is_empty():
		return at
	return nav.astar.get_point_position(out[a.rng.randi() % out.size()])


## Where it goes to look: there, or the nearest lane cell for one that keeps to lanes (ActorWay.on_lanes).
func _lanes(at: Vector3) -> Vector3:
	return a.move.way.on_lanes(at) if a.move != null and a.e.has("keep_to") else at
