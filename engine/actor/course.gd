extends RefCounted
## ActorCourse - the route a monster is following, whatever it is doing: one per monster (ActorLocomotion.course; the
## monster AI review, 12 Dec, its last finding). Routes were kept in three places (the hunt's `path`, going somewhere's
## `roam`, and ActorWay's own when there was no way to its target), with one timer for asking again shared by all of
## them at three rates (0.45 s hunting, 0.7 s going somewhere, 0.4 s on a ceiling), and two distances at which a point
## counted as reached (1.0 m, 0.9). Now one:
##   - a route belongs to the activity that asked for it (ActorActivities.now): another activity sees no way, and asks
##     for its own, so a hunt's route is not walked as a stroll when the monster goes off duty;
##   - to(): toward a place, asked for again (Actor.route) when its `every` is up, when it has no way, when the place is
##     now in another cell than where its route leads (a target on the move, the next point of a beat), or at once when
##     the monster has got stuck (stale: ActorSteer.track);
##   - take(): follow a route asked for elsewhere (the hunt's look for a way to its target; a stroll off duty);
##   - a walker's route is straightened where it can be: while the point after next can be walked to straight, the next
##     is dropped (at most two), so it goes past a cell's middle, where furniture stands, not through it. (It was only
##     the hunt's, and a flyer's too, which could cut a corner its route kept round a trap's cell by.)
##   - next(): the way to its next point, dropping the one it has reached.
class_name ActorCourse

const REACHED := 1.0               # metres from a point that count as there
const STOREY := 2.0                # metres up or down that put a place on another floor than where the route leads

var a: Actor
var points := PackedVector3Array()
var dest := Vector3.INF            # where it leads (INF: nowhere)
var _by := -2                      # the activity that asked for it (ActorActivities.now)
var _t := 0.0                      # seconds until to() asks again


func _init(actor: Actor) -> void:
	a = actor


## Toward `goal`, its route asked for every `every` seconds (from `from`: its own place, or for a climber on a ceiling
## the floor under it). True if there is a way.
func to(dt: float, goal: Vector3, every: float, from := Vector3.INF) -> bool:
	_t -= dt
	if _t <= 0.0 or not leads_to(goal):
		_t = every
		take(a.route(a.global_position if from == Vector3.INF else from, goal), goal)
	return has_way()


## Follow `route` (to `goal`; its last point if not given), straightened.
func take(route: PackedVector3Array, goal := Vector3.INF) -> void:
	points = _straighten(route)
	dest = goal if goal != Vector3.INF else (route[route.size() - 1] if route.size() > 0 else Vector3.INF)
	_by = _running()


## Has the activity running a way to go?
func has_way() -> bool:
	return points.size() > 1 and _by == _running()


## Does its way lead to `goal`: to the same cell, on the same floor?
func leads_to(goal: Vector3) -> bool:
	return has_way() and a.level.cell_of(goal) == a.level.cell_of(dest) and absf(goal.y - dest.y) < STOREY


func clear() -> void:
	points = PackedVector3Array()
	dest = Vector3.INF


## Ask for the route again next time (it has got stuck: ActorSteer.track).
func stale() -> void:
	_t = 0.0


## The way (level, a unit vector) to its next point, dropping the next one if it has reached it; zero with no way.
func next() -> Vector3:
	if points.size() < 2:
		return Vector3.ZERO
	var p := points[1]
	if _near(p) and points.size() > 2:
		points.remove_at(1)
		p = points[1]
	return Vector3(p.x - a.global_position.x, 0, p.z - a.global_position.z).normalized()


## At the end of it: its last point reached.
func arrived() -> bool:
	return points.size() == 2 and _near(points[1])


func _near(p: Vector3) -> bool:
	return Vector2(p.x - a.global_position.x, p.z - a.global_position.z).length() < REACHED


func _running() -> int:
	return a.acts.now if a.acts != null else -1


## A walker's route straightened where it can be: while the point after next is on the same floor and walking straight
## to it is clear, the next one is dropped (at most two).
func _straighten(route: PackedVector3Array) -> PackedVector3Array:
	var st: ActorSteer = a.move.steer
	if st == null or not st.walker():
		return route
	for i in 2:
		if route.size() < 3 or absf(route[2].y - route[1].y) > 0.5 or absf(route[2].y - a.global_position.y) > 0.8:
			break
		st.clear_cache()
		if not st.walk_clear(route[2], 0.0):
			break
		route.remove_at(1)
	st.clear_cache()
	return route
