extends RefCounted
## Concourse A's mountain of rubble (robotorium_a_rubble.py; Eric's playtesters, 15 Dec), checked by
## robotorium_a_test.gd:
##   - its crags shut their cells to walking, its slope leaves its own open;
##   - climbed (PlayerClimb): from the crags' western foot, jump at each terrace in turn and the player is pulled up
##     onto it, to the top, 3.3 m up; the heap against the back wall is too high to climb, and a jump at it is a jump;
##   - stirred as the player comes to its foot: roaches, worms and a Chatterpillar out of the crevices at its feet;
##   - a Custodian (which cannot shoot) after the player on the far side comes over the slope, rising onto it;
##     then, those gone, the maker at its foot puts out another while the player is near.

const FOOT := Vector2(232.1, 60.5)     # metres: the crags' western foot (their first ledge at x 233)
const EAST := Vector2i(62, 16)

var t: SelfTestPart
var pl: Player


func _init(test: SelfTestPart) -> void:
	t = test
	pl = test.pl


func run() -> void:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	_cells()
	await _climb()
	await _stirred()
	await _over()
	await _trickle()
	_hole()


func _cells() -> void:
	var crags := true
	var slope := true
	for x in range(58, 61):
		for y in [14, 15]:
			crags = crags and t.level.is_blocked(Vector2i(x, y), 0)
		for y in [16, 17]:
			slope = slope and not t.level.is_blocked(Vector2i(x, y), 0)
	t.say(crags and slope, "the rubble's crags shut their cells to walking (%s), its slope leaves its own open (%s)" % [crags, slope])


## Up the crags' three terraces from the west, walked up to each and a jump; then a jump at the heap against the back wall.
func _climb() -> void:
	pl.global_position = Vector3(FOOT.x, 0.05, FOOT.y)
	pl.velocity = Vector3.ZERO
	pl.rotation.y = deg_to_rad(270.0)                # facing east, at the first ledge
	await t.frames(10)
	var heights: Array = []
	var before: int = pl.movement.climb.climbs
	for k in 3:                                      # walked up to each, as a player goes up a heap
		Input.action_press("move_forward")
		await t.frames(20)
		Input.action_release("move_forward")
		Input.action_press("jump")
		await t.frames(2)
		Input.action_release("jump")
		await t.frames(45)
		heights.append(snappedf(pl.global_position.y, 0.01))
	var climbed: int = pl.movement.climb.climbs - before
	pl.rotation.y = 0.0                              # facing north: the heap against the back wall, 2.7 m higher
	pl.global_position.z = 58.4
	await t.frames(10)
	var at_wall: int = pl.movement.climb.climbs
	Input.action_press("jump")
	await t.frames(2)
	Input.action_release("jump")
	await t.frames(60)
	var no_climb: bool = pl.movement.climb.climbs == at_wall and absf(pl.global_position.y - heights[-1]) < 0.3
	t.say(climbed == 3 and absf(heights[0] - 1.13) < 0.1 and absf(heights[1] - 2.23) < 0.1 and absf(heights[2] - 3.33) < 0.1 and no_climb,
		"jumping at each of the rubble's three terraces in turn, the player climbs onto it (%d climbs, up to %s m); a jump at the heap against the back wall is a jump (%s)" % [
			climbed, heights, no_climb])


## Come to its western foot, it stirs: what comes out of the crevices.
func _stirred() -> void:
	t.go(Vector2i(57, 16))
	await t.frames(240)
	var out: Array = t.level.things_by_tag.get("rubble_out", []).filter(func(n: Node) -> bool: return n is Actor)
	var kinds := {}
	var near := true
	for a in out:
		kinds[str((a as Actor).e.get("actor", ""))] = true
		var c: Vector2i = t.level.cell_of((a as Actor).home)
		near = near and c.x in [56, 57, 61, 62]           # (at a crevice, or the free cell beside it)
	t.say(Game.has_flag("rt_a_rubble_stirs") and out.size() == 6 and kinds.size() == 3 and near,
		"come to its foot, the heap stirs: %d out of the crevices at its feet (%s)" % [out.size(), kinds.keys()])
	_kill(out)
	await t.frames(20)


## A Custodian on the near side comes after the player on the far side, over the slope (the maker at the heap's foot
## stopped meanwhile, and what it made gone, and the creatures about the heap from the fights before, so the Custodian
## has no bug to fight first: after a fight it searches where its foe fell, and would not be after the player).
func _over() -> void:
	var mk: Maker = t.thing("rubble_maker") as Maker
	if mk != null:                                   # the creatures it puts out would be the Custodian's first fight
		mk.set_enabled(false)                        # (robots and bugs at war, Eric, 15 Dec): none while it crosses
		_kill(mk.made)
	_kill(t.level.actors.filter(func(o: Node) -> bool:
		return o is Actor and Factions.hostile("robots", Factions.of(o)) and (o as Actor).global_position.distance_to(Vector3(236, 0, 66)) < 30.0))
	t.go(EAST)
	await t.frames(5)
	var m := t.level.spawn_thing({"actor": "custodian"}, Vector2i(55, 16)) as Actor
	await t.frames(3)
	m.alert()
	var top := 0.0
	var best := INF
	var n := 0
	while n < 40 * 60 and best > 3.5:
		await t.frames(6)
		n += 6
		if not is_instance_valid(m) or m.dead:
			break
		top = maxf(top, m.global_position.y)
		best = minf(best, Vector2(m.global_position.x - pl.global_position.x, m.global_position.z - pl.global_position.z).length())
	t.say(best <= 3.5 and top > 2.0, "a Custodian after the player on the far side comes over the rubble's slope (up to %.1f m on it; %.1f m from them, at %.0f s)" % [
		top, best, n / 60.0])
	_kill([m])
	if mk != null:
		mk.set_enabled(true)
	await t.frames(20)


## Near the heap, the maker at its foot puts out another (its list: roaches and worms).
func _trickle() -> void:
	var mk: Maker = t.thing("rubble_maker") as Maker
	var was: int = mk.count if mk != null else -1
	t.go(Vector2i(56, 16))
	var n := 0
	while n < 30 * 60 and mk != null and mk.count == was:
		await t.frames(30)
		n += 30
	var more: int = mk.count - was if mk != null else 0
	t.say(mk != null and more >= 1 and mk.alive() <= 3, "near the heap, the maker at its foot puts out another (%d in %.0f s, %d alive)" % [
		more, n / 60.0, mk.alive() if mk != null else -1])
	if mk != null:
		_kill(mk.made)
		mk.set_enabled(false)
	await t.frames(20)


func _kill(list: Array) -> void:
	for a in list:
		if a is Actor and is_instance_valid(a) and not (a as Actor).dead:
			(a as Actor).hurt(1.0e9, {"type": "test"})


## The hole the rubble fell through (Eric's playtesters, 16 Dec): the cells over the heap under the sky, the rest of
## the arcade still roofed, and the fallen catwalk a way from the arcade's floor up to the Eye in the Sky's walk.
func _hole() -> void:
	var under := 0
	for x in range(56, 62):
		for y in range(14, 18):
			under += 1 if t.level.cell(x, y, 0).get("sky", false) else 0
	var roofed: bool = not t.level.cell(53, 15, 0).get("sky", false) and not t.level.cell(63, 15, 0).get("sky", false)
	var way := t.level.path(t.level.center(Vector2i(52, 15)), t.level.center(Vector2i(60, 12), 4.0))
	var up: bool = way.size() > 1 and absf(way[way.size() - 1].y - 4.0) < 1.0
	t.say(under == 24 and roofed and up,
		"the hole over the rubble: %d of its 24 cells under the sky, the arcade either side roofed (%s), the walk reached up the fallen catwalk (%s, %d steps)" % [
			under, roofed, up, way.size()])

