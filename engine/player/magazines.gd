extends RefCounted
## PlayerMagazines - the rounds loaded in each gun that has a magazine (its def's `mag`, in shots), and reloading them
## (Eric's testers, 13 Dec: magazines, reload times and a reload you can see set guns apart). Rounds leave the ammo
## carried as they go into the magazine, a shot's worth (`per_shot`) a time; a gun with no ammo of its own (`ammo` null)
## loads from nothing and never runs out. A reload takes `reload` seconds and fills what it can; a gun with
## `reload_each` loads one shot every `reload` seconds instead, and can fire between them (a shotgun's shells), which
## stops the reload. An empty gun reloads by itself when the trigger is pulled; R reloads a part-empty one; changing
## weapons stops a reload, and what was loaded stays loaded. A gun without `mag` has no magazine: it fires straight
## from the ammo carried, as every gun did before. SPEC.md 3.2.
class_name PlayerMagazines

var arms: PlayerWeapons
var loaded: Dictionary = {}       # weapon id -> shots in its magazine
var _gun := ""                    # the gun being reloaded ("" none)
var _left := 0.0                  # seconds left of this reload (of this shot's loading, for `reload_each`)
var _took := 1.0                  # seconds it takes, all told


func _init(weapons: PlayerWeapons, saved: Dictionary) -> void:
	arms = weapons
	for wid in saved:
		loaded[str(wid)] = int(saved[wid])


## Does this gun have a magazine?
static func has_mag(w: Dictionary) -> bool:
	return int(w.get("mag", 0)) > 0


## Shots in its magazine; a gun seen for the first time comes loaded, from the ammo carried.
func shots(wid: String, w: Dictionary) -> int:
	if not loaded.has(wid):
		loaded[wid] = 0
		_load(wid, w, int(w["mag"]))
	return int(loaded[wid])


## The trigger is pulled on it: is a shot loaded and the gun not in the middle of a reload it cannot fire through?
func can_fire(wid: String, w: Dictionary) -> bool:
	if _gun == wid and not (bool(w.get("reload_each", false)) and shots(wid, w) > 0):
		return false
	return shots(wid, w) > 0


## A shot goes: one out of the magazine (and a shell-by-shell reload stops).
func fire(wid: String) -> void:
	loaded[wid] = maxi(0, int(loaded.get(wid, 0)) - 1)
	if _gun == wid:
		_gun = ""


## Start reloading it, if it has room and there is ammo to load. False if it cannot.
func start(wid: String, w: Dictionary) -> bool:
	if _gun == wid:
		return true
	if shots(wid, w) >= int(w["mag"]) or _can_take(w) <= 0:
		return false
	_gun = wid
	_took = maxf(0.05, float(w.get("reload", 1.5)))
	_left = _took
	LM.sound(str(w.get("reload_sound", "click")), null, -4.0)
	Game.changed.emit()
	return true


## Changing weapons, or dying: the reload stops where it is.
func stop() -> void:
	if _gun != "":
		_gun = ""
		Game.changed.emit()


func reloading(wid: String) -> bool:
	return _gun == wid


## One frame of reloading the gun in hand (a reload of another gun has stopped already).
func tick(dt: float, wid: String, w: Dictionary) -> void:
	if _gun == "" or _gun != wid:
		return
	_left -= dt
	if _left > 0.0:
		return
	var each := bool(w.get("reload_each", false))
	_load(wid, w, 1 if each else int(w["mag"]))
	if each and shots(wid, w) < int(w["mag"]) and _can_take(w) > 0:
		_left = _took                                # the next shell
	else:
		_gun = ""
	Game.changed.emit()


## How far through the motion of reloading the hand is: 0 at rest, up to 1 at the bottom of the dip and back (a
## shell-by-shell reload dips once a shell).
func pose() -> float:
	if _gun == "":
		return 0.0
	return sin(PI * clampf(1.0 - _left / _took, 0.0, 1.0))


## Put up to n shots into its magazine, from the ammo carried.
func _load(wid: String, w: Dictionary, n: int) -> void:
	var room: int = int(w["mag"]) - int(loaded.get(wid, 0))
	var k: int = mini(mini(n, room), _can_take(w))
	if k <= 0:
		return
	var kind: Variant = w.get("ammo")
	if kind != null:
		arms.ammo[kind] = int(arms.ammo.get(kind, 0)) - k * int(w.get("per_shot", 1))
	loaded[wid] = int(loaded.get(wid, 0)) + k


## Shots the ammo carried could load (any number for a gun of no ammo).
func _can_take(w: Dictionary) -> int:
	var kind: Variant = w.get("ammo")
	if kind == null:
		return int(w["mag"])
	return int(arms.ammo.get(kind, 0)) / maxi(1, int(w.get("per_shot", 1)))
