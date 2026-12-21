extends RefCounted
## LevelDrops - open sky with nothing under it (Eric's playtesters, 14 Dec: a helipad off Concourse A, "open to the
## sky ... Falling off would be fatal!"). A cell whose legend entry says `"drop": true` is air, not floor: the builder
## lays no floor or ceiling there and puts a wall on it only against real rock (a building's outside face, never the
## void beyond the map, nor the rock behind a window that is its wall's face); one that says `"sky": true` is a floor
## out in the open (the helipad's deck): no ceiling, its walls as a drop's. The collision has no slab under a drop at
## its storey or any below, nothing walks into it, and anything that goes over the edge falls until it is KILL metres
## under the lowest floor, where it dies. The safety floor under the level (LevelCollision: nothing falls out of the
## world) is then further down still. Nothing changes for a level without drops. SPEC 4.2.
class_name LevelDrops

const KILL := 8.0                # metres under the level's lowest floor at which a fall has killed
const BELOW := 6.0               # how far under that the safety floor goes

var ld: LevelData
var columns: Dictionary = {}     # Vector2i(x, y) -> the highest storey with a drop there: air from it down
var _gust := Vector3.ZERO        # the wind blowing over the open air (the "gust" effect), from when until when (ms)
var _gust_from := 0
var _gust_until := 0


func _init(data: LevelData) -> void:
	ld = data
	for f in ld.floors:                          # (a floor under the sky has a floor: only drops make columns)
		var fc: Array = ld.floors[f]
		for i in fc.size():
			if fc[i].get("drop", false):
				var p := Vector2i(i % ld.w, i / ld.w)
				columns[p] = maxi(int(columns.get(p, f)), f)


## Does the level have any?
func any() -> bool:
	return not columns.is_empty()


## Is (x, y) open sky on storey s or above it (so nothing is under it here)?
func open_below(x: int, y: int, s: int) -> bool:
	var p := Vector2i(x, y)
	return columns.has(p) and s <= int(columns[p])


## Is a cell out in the open air: a drop, or a floor under the sky ("sky": true, a helipad's deck)?
static func open_air(c: Dictionary) -> bool:
	return c.get("drop", false) or c.get("sky", false)


## Is the cell at (x, y) of floor f a drop?
func is_drop(x: int, y: int, f := 0) -> bool:
	return ld.cell(x, y, f).get("drop", false)


## The height below which a body has fallen to its death (-INF for a level with no drops).
func kill_y() -> float:
	return ld.f_min * ld.H - KILL if any() else -INF


## Where the safety floor goes: under the kill height when there are drops, else just under the lowest floor.
func safety_y() -> float:
	return kill_y() - BELOW if any() else ld.f_min * ld.H - 0.9


## Should a wall stand on this side of a drop cell? Only against real rock: not the void (the sky goes on), not the
## rock behind a piece that is its wall's face (a window looking out: `faced`, LevelOccluders.faced), not another drop.
func wall_toward(n: Vector2i, s: int, faced: Dictionary) -> bool:
	if ld.cell(n.x, n.y, 0).get("void", false) or ld.cell(n.x, n.y, s).get("drop", false) or faced.has(Vector3i(n.x, n.y, s)):
		return false
	return not ld.open_s(n.x, n.y, s) and not _over_low_rock(n.x, n.y, s)


## Over the top of rock (or a door in it) whose legend entry says how many storeys it stands ("tall": 1, a cottage's outside among towers):
## no wall is drawn there, and it hides nothing, so the sky goes on over its roof. (Its collision goes all the way up.)
func _over_low_rock(x: int, y: int, s: int) -> bool:
	var c := ld.cell(x, y, 0)
	return s >= int((c.get("entry", {}) as Dictionary).get("tall", 1 << 20))


## The rock that hides nothing when there are drops: outside the building (the main map's void, " ", at that column,
## on every storey) and every storey under open sky. Without drops it is all rock, as before.
func hides_nothing(x: int, y: int, s: int) -> bool:
	if not any():
		return false
	return ld.cell(x, y, 0).get("void", false) or open_below(x, y, s) or _over_low_rock(x, y, s)


## The "gust" effect: {"dirs": ["s", "e", "w"], "speed": 3.5, "secs": 1.5, "lead": 1.5, "say": text, "sound": id}:
## felt only by a player out in the open air (on a "sky" floor: a helipad), who is told `say` and hears `sound`, and
## `lead` seconds later is pushed that way at that speed for `secs`, the way one of `dirs` points, drawn from the
## level's own stream (`rng`). Walking against it holds them; near an edge it may be enough. Indoors, nothing.
func gust(ef: Dictionary, rng: RandomNumberGenerator) -> void:
	var pl: Node3D = Game.player
	if pl == null or not is_instance_valid(pl) or not LevelDrops.open_air(ld.cell_at(pl.global_position)):
		return
	if ef.has("say"):
		Game.say(Words.text(ef["say"]), "warn")
	if ef.has("sound"):
		LM.sound(str(ef["sound"]))
	var dirs: Array = ef.get("dirs", ["s"])
	var d: Vector2i = LevelData.DIRS[LevelData.DIR_NAMES.get(str(dirs[rng.randi() % dirs.size()]), 2)]
	_gust = Vector3(d.x, 0, d.y) * float(ef.get("speed", 3.5))
	_gust_from = Debug.now_msec() + int(float(ef.get("lead", 0.0)) * 1000.0)
	_gust_until = _gust_from + int(float(ef.get("secs", 1.5)) * 1000.0)


## What the wind does to something standing at `pos` now (on a floor out in the open air, while a gust blows).
func gust_push(pos: Vector3) -> Vector3:
	var now := Debug.now_msec()
	if _gust_until == 0 or now < _gust_from or now > _gust_until:
		return Vector3.ZERO
	return _gust if LevelDrops.open_air(ld.cell_at(pos)) else Vector3.ZERO


## The way the wind blows now (zero when still): the self-test's look at a gust.
func wind() -> Vector3:
	var now := Debug.now_msec()
	return _gust if _gust_until != 0 and now >= _gust_from and now <= _gust_until else Vector3.ZERO
