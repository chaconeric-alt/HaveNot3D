extends RefCounted
## ActorSteer - keeping a monster on foot moving round what stands in its way (Eric, 5 Dec: monsters stuck on a dead
## body or a desk when the player is just the other side of it). The walking graph has a point a cell, in its middle,
## and knows only furniture that fills a cell, not a body, a crate or a chair standing in one; and a hunter close to its
## target that sees it over something low walks straight at it. So:
##  - it looks ahead at knee height as it goes (three rays: its middle and both sides; a big body more, between them)
##    and, with something in the way, turns the least it must to pass it, keeping to the side it picked for a while
##    so it does not dither;
##  - it charges straight at its target only when the walk there is clear as well as the sight (walk_clear);
##  - it notices when it is not getting anywhere: it takes its route again at once and goes round by one side for a
##    moment, the other side if that fails too;
##  - it keeps AVOID metres from anything it "avoids" (a Wet Floor sign set down), as from furniture;
##  - a route from or to the free part of a cell that furniture shuts (a gondola 1.1 m deep in a 4 m cell) leaves or
##    reaches it by an open cell next to it that it can walk to straight, not through what shuts it (mend_route; Eric,
##    12 Dec: monsters going back and forth behind a shelving run, never round its end).
## Flyers, climbers and things on the ceiling go their own ways (ActorWary, ActorClimb).
class_name ActorSteer

const MASK := 1 | Level.GLASS     # walls, floors, furniture, doors, glass: not other bodies, not the player
const KNEE := 0.3                 # metres over its feet the rays look
const LOOK := 0.9                 # metres beyond its radius it looks ahead
const TURNS := [30.0, 60.0, 90.0, 120.0]       # degrees it tries turning, each side, least first
const EVERY := 3                  # physics frames between looks
const KEEP_SIDE := 1.2            # seconds it keeps to the side it turned to
const WINDOW := 0.6               # seconds over which it measures how far it got
const SLOW := 0.3                 # got less than this share of the way it meant to: stuck
const DETOUR := 0.9               # seconds it goes round by a side after getting stuck (longer each time in a row)
const CLEAR_CACHE := 0.25         # seconds a walk_clear answer is good for
const AVOID := 1.2                # metres it keeps from a thing it "avoids" (a Wet Floor sign set down)
const BIG := 0.6                  # a radius over this: a big body, more rays across it (_across)
const SPACING := 0.3              # metres at most between a big body's rays

var a: Actor
var stuck_count := 0              # stuck this many times in a row
var stuck_total := 0              # stuck this many times in all (the self-test and --trace ask)
var _turn := 0.0
var _side := 0
var _side_t := 0.0
var _frame := 0
var _from := Vector3.ZERO
var _win := 0.0
var _expect := 0.0
var _detour_t := 0.0
var _clear_at := Vector3.INF
var _clear := false
var _clear_t := 0.0
var _avoid: Array = []            # where the things it avoids stand, at its last look
var _phase := -1                  # which of every EVERY frames it looks on: from its own seed, not its object's id (an
                                  # id moves whenever anything else is made first, and a run with it would not repeat
                                  # across a change that only made one more object per actor)


func _init(actor: Actor) -> void:
	a = actor


## Does it walk (and so steer)? Not a flyer, not on a wall or a ceiling.
func walker() -> bool:
	return not a.move.fly and a.surf == 0 and a.d.get("mount", "") != "ceiling"


## Going round after getting stuck: it does not charge straight at its target meanwhile.
func detouring() -> bool:
	return _detour_t > 0.0


## The way it wants to go, turned round whatever is in the way. Looks every EVERY frames, staggered across actors by
## their own seeds.
func steer(want: Vector3, dt: float) -> Vector3:
	_side_t -= dt
	_detour_t -= dt
	_clear_t -= dt
	if want.length() < 0.01 or not walker():
		_turn = 0.0
		return want
	if _phase < 0:                                   # its own place in the cycle, from its key's seed (as ActorPace's)
		_phase = int(absi(a.rng.seed) % EVERY)
	_frame += 1
	if (_frame + _phase) % EVERY == 0:
		_avoid = a.avoided().map(func(n: Node3D) -> Vector3: return n.global_position) if a.d.has("avoids") else []
		_turn = _choose(Vector3(want.x, 0, want.z).normalized())
	if _turn == 0.0:
		return want
	return want.rotated(Vector3.UP, deg_to_rad(_turn))


## How many degrees to turn from `dir`: 0 if the way is clear (and it is not going round after getting stuck).
func _choose(dir: Vector3) -> float:
	var reach := _radius() + LOOK
	if _detour_t > 0.0:                              # stuck lately: round by its side, the other if that side is shut
		for s in [_side, -_side]:
			if _free(dir.rotated(Vector3.UP, deg_to_rad(75.0 * s)), reach) >= reach:
				return 75.0 * s
	if _free(dir, reach) >= reach:
		return 0.0
	var side := _side if _side_t > 0.0 and _side != 0 else _pick_side(dir, reach)
	for t in TURNS:
		for s in [side, -side]:
			if _free(dir.rotated(Vector3.UP, deg_to_rad(t * s)), reach) >= reach:
				_side = s
				_side_t = KEEP_SIDE
				return t * s
	return 0.0                                       # hemmed in: it presses on, and the stuck check takes over


## Which side to go round by: the one with more room at 45 degrees; the same room, its own dice say.
func _pick_side(dir: Vector3, reach: float) -> int:
	var l := _free(dir.rotated(Vector3.UP, deg_to_rad(45.0)), reach * 1.6)
	var r := _free(dir.rotated(Vector3.UP, deg_to_rad(-45.0)), reach * 1.6)
	if absf(l - r) > 0.05:
		return 1 if l > r else -1
	return 1 if a.rng.randf() < 0.5 else -1


## How far it could go that way (up to `reach`) before its middle or either side meets something, at knee height:
## from where it stands, or from `origin`.
func _free(dir: Vector3, reach: float, origin := Vector3.INF) -> float:
	var base := a.global_position if origin == Vector3.INF else origin
	var from := base + Vector3(0, KNEE, 0)
	var best := reach
	for off in _across(dir):
		best = minf(best, _ray(from + off, dir, reach))
	for p in _avoid:                                 # a thing it avoids is a ring AVOID metres round to keep out of
		var rel: Vector3 = p - base
		rel.y = 0.0
		var t := rel.dot(dir)
		var across := (rel - dir * t).length()
		if t > 0.0 and across < AVOID:
			best = minf(best, maxf(0.0, t - sqrt(AVOID * AVOID - across * across)))
	return best


## A big body stuck short of where its route goes on, with no one in its way: the cell it was going into is too narrow
## for it (Eric, 15 Dec: a Custodian at a gap between two shelving units that the smaller robots slip through), and it
## and anything as big go round it from now on (Level.too_narrow, Actor.route), where there is a way round.
func _squeezed() -> void:
	var here := a.global_position
	var course: ActorCourse = a.move.course
	if course == null or course.points.size() < 2:
		return
	var ahead := course.points[1]
	var flat := Vector3(ahead.x - here.x, 0, ahead.z - here.z)
	if flat.length() < 0.2:
		return
	var room := _radius() + 1.5
	var who := a.target()
	if (who != null and who.global_position.distance_to(here) < room) or (Game.player != null and Game.player.global_position.distance_to(here) < room) \
			or a.level.actors.any(func(o: Node) -> bool: return o != a and is_instance_valid(o) and not o.dead \
				and (o as Node3D).global_position.distance_to(here) < room):
		return                                       # (held up by another body, or the one it is after: not by the room)
	var mine := a.level.cell_of(here)
	var c := a.level.cell_of(here + flat.normalized() * (_radius() + 0.6))
	if c == mine:
		c = a.level.cell_of(ahead)
	if c != mine and (who == null or c != a.level.cell_of(who.global_position)):
		a.level.too_narrow(c, a.level.floor_of(here), _radius())


## Where across its body it looks from, going `dir`: its middle and both sides (0.9 of its radius out); a big body (a
## radius over BIG) more between them, a ray every SPACING metres at most, so a post thinner than the gap between two
## rays is not missed (Eric, 15 Dec: a Custodian, two metres across, walked into an aisle marker's post between them).
func _across(dir: Vector3) -> Array:
	var side := dir.cross(Vector3.UP).normalized() * _radius() * 0.9
	var n := 1 if _radius() <= BIG else ceili(side.length() / SPACING)
	var out := [Vector3.ZERO]
	for k in range(1, n + 1):
		out.append(side * float(k) / n)
		out.append(-side * float(k) / n)
	return out


## How far a ray goes before something it would walk into: a floor, ramp or step it walks up does not count, nor a
## door (it opens for a hunter coming).
func _ray(from: Vector3, dir: Vector3, reach: float) -> float:
	var q := PhysicsRayQueryParameters3D.create(from, from + dir * reach, MASK, [a.get_rid()])
	var hit := a.get_world_3d().direct_space_state.intersect_ray(q)
	if hit.is_empty() or (hit["normal"] as Vector3).y > 0.6:
		return reach
	var c: Object = hit["collider"]
	if c is Node and ((c as Node).get_parent() is Door or c is Door):
		return reach
	return from.distance_to(hit["position"])


func _radius() -> float:
	return float(a.d.get("radius", 0.5))


## Could it walk straight to `to` (its target) without meeting anything, its middle and both sides at knee height? It
## stops short by `short` metres (its target's own body, and its reach). The answer is kept a moment.
func walk_clear(to: Vector3, short := 0.6) -> bool:
	if not walker():
		return true
	if _clear_t > 0.0 and _clear_at.distance_to(to) < 0.5:
		return _clear
	var flat := Vector3(to.x - a.global_position.x, 0, to.z - a.global_position.z)
	var reach := maxf(0.0, flat.length() - short)
	_clear = reach < 0.05 or _free(flat.normalized(), reach) >= reach
	_clear_at = to
	_clear_t = CLEAR_CACHE
	return _clear


## Could it walk straight from `from` to `to`, its middle and both sides at knee height? (Not kept.)
func clear_between(from: Vector3, to: Vector3) -> bool:
	var flat := Vector3(to.x - from.x, 0, to.z - from.z)
	return flat.length() < 0.05 or _free(flat.normalized(), flat.length(), Vector3(from.x, maxf(from.y, to.y), from.z)) >= flat.length()


## A route (`route`, from the walking graph) mended at an end in a cell that furniture shuts but does not fill: the
## graph lets that end in and goes out of it any way, through the furniture too. From such a cell it leaves by the
## open cell next to it that it can walk to straight and that makes the way shortest; to one, it arrives by the open
## cell next to it from which `to` can be walked to straight (both, in the same shut cell on either side of what
## shuts it: the player just behind a shelving run, in its cell). As it was, if there is no such cell.
func mend_route(from: Vector3, to: Vector3, route: PackedVector3Array, avoid: Array) -> PackedVector3Array:
	if not walker():
		return route
	var nav: LevelNav = a.level.nav_graph
	var s := nav.point_at(from)
	var e := nav.point_at(to)
	var shut_s := s >= 0 and nav.astar.is_point_disabled(s)
	var shut_e := e >= 0 and nav.astar.is_point_disabled(e)
	if not shut_s and not shut_e:
		return route
	if s == e and clear_between(from, to):          # the same shut cell, nothing between: as it was
		return route
	if route.size() < 2 and s != e:                 # no way there at all
		return route
	var best := route                               # (through what shuts it: any way round is better)
	var best_len := INF
	var starts: Array = _ways_out(nav, s, from, true) if shut_s else [from]
	for p0 in starts:
		var r := _to(nav, p0, to, e, shut_e, avoid)
		if r.size() < 2:
			continue
		var whole := PackedVector3Array([from]) + r if shut_s else r
		if _length(whole) < best_len:
			best = whole
			best_len = _length(whole)
	return best


## The open cells next to nav point `id` (a shut one) that `at` can be walked to from straight (`out`: from `at` to
## them; else from them to `at`): their middles.
func _ways_out(nav: LevelNav, id: int, at: Vector3, out: bool) -> Array:
	var ways: Array = []
	for n in nav.astar.get_point_connections(id):
		if nav.astar.is_point_disabled(n):
			continue
		var c := nav.astar.get_point_position(n)
		if absf(c.y - at.y) < 0.8 and (clear_between(at, c) if out else clear_between(c, at)):
			ways.append(c)
	return ways


## The route from `from` to `to`, arriving (when `to` is in a shut cell, nav point `e`) by its shortest way in.
func _to(nav: LevelNav, from: Vector3, to: Vector3, e: int, shut_e: bool, avoid: Array) -> PackedVector3Array:
	if not shut_e:
		return a.level.path(from, to, avoid)
	var best := PackedVector3Array()
	var best_len := INF
	for c in _ways_out(nav, e, to, false):
		var r: PackedVector3Array = a.level.path(from, c, avoid)
		if r.size() < 1:
			continue
		r.append(to)
		if _length(r) < best_len:
			best = r
			best_len = _length(r)
	return best if best.size() > 1 else a.level.path(from, to, avoid)


static func _length(r: PackedVector3Array) -> float:
	var n := 0.0
	for i in range(1, r.size()):
		n += r[i - 1].distance_to(r[i])
	return n


## Forget the last walk_clear answer (a different place is asked about next).
func clear_cache() -> void:
	_clear_t = 0.0


## Each tick it moves: how far it got against how far it meant to (`meant`, metres a second; 0 when it means to
## stand). Not getting anywhere for WINDOW seconds, it is stuck: its route is taken again at once (a.move.reroute), and
## it goes round by a side for DETOUR seconds, longer and by the other side each time in a row.
func track(dt: float, meant: float) -> void:
	if meant < 0.3 or not walker():
		_win = 0.0
		_expect = 0.0
		return
	if _win == 0.0:
		_from = a.global_position
	_win += dt
	_expect += meant * dt
	if _win < WINDOW:
		return
	var moved := Vector2(a.global_position.x - _from.x, a.global_position.z - _from.z).length()
	if moved < _expect * SLOW:
		stuck_count += 1
		stuck_total += 1
		if _side == 0:
			_side = 1 if a.rng.randf() < 0.5 else -1
		elif stuck_count > 1:
			_side = -_side
		_side_t = KEEP_SIDE
		_detour_t = DETOUR * minf(float(stuck_count), 3.0)
		_clear_t = 0.0
		if _radius() > BIG:
			_squeezed()
		a.move.reroute()
	else:
		stuck_count = 0
	_win = 0.0
	_expect = 0.0
