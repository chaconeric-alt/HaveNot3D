extends RefCounted
## PlayerTrigger - what pulling the trigger does beyond one shot a cooldown (players' requests, 13 Dec, sent by Eric):
##   - burst (`burst`: {"shots": 3, "gap": 0.06}): a pull fires that many shots `gap` seconds apart, then the gun
##     waits its `rate`'s time; held, it fires burst after burst;
##   - spin up (`spin_up`: {"time": 1.0, "from": 0.35}): held (or firing: a shot within the last half second), the
##     rate climbs from `from` of its `rate` to all of it over `time` seconds, and falls back as fast once let go;
##   - hot-shot (`hot_shot`: {"time": 1.5, "times": 2.5}): Q charges the gun's next shot over `time` seconds; charged,
##     it stays charged (out of a fight too, and while another gun is in hand) until that gun fires, and the shot does
##     `times` its damage. Firing while it charges stops the charging.
## PlayerWeapons asks it whether to fire this frame (wants), how long to wait after a shot (cooldown) and what a shot is
## worth (spend). SPEC.md 3.2.
class_name PlayerTrigger

const SPIN_HOLD := 0.5            # seconds after a shot a spinning gun counts as still being fired

var spin := 0.0                   # 0..1: how far the gun in hand has spun up
var _since := 1.0                 # seconds since the last shot
var _burst_left := 0              # shots of this burst still to come
var _charging := ""               # the gun being charged ("" none), and how long it has been
var _charged_for := 0.0
var _hot: Dictionary = {}         # gun id -> true: its next shot is charged


## The trigger this frame: does a shot go? `cooled`: the gun has cooled and can fire; `held`: it was held last frame.
func wants(dt: float, w: Dictionary, pressing: bool, held: bool, cooled: bool) -> bool:
	_since += dt
	var su: Variant = w.get("spin_up")
	if su is Dictionary:
		var t := maxf(0.05, float(su.get("time", 1.0)))
		var on := pressing or _since < SPIN_HOLD
		spin = clampf(spin + (dt if on else -dt) / t, 0.0, 1.0)
	if not cooled:
		return false
	if _burst_left > 0:                            # the rest of a burst goes whether the trigger is held or not
		return true
	return pressing and (w.get("auto", true) or not held)


## A shot has gone: how long until the next may.
func cooldown(w: Dictionary) -> float:
	_since = 0.0
	var rate := float(w.get("rate", 4.0))
	var su: Variant = w.get("spin_up")
	if su is Dictionary:
		rate *= lerpf(float(su.get("from", 0.35)), 1.0, spin)
	var b: Variant = w.get("burst")
	if b is Dictionary:
		if _burst_left == 0:
			_burst_left = int(b.get("shots", 3))
		_burst_left -= 1
		if _burst_left > 0:
			return float(b.get("gap", 0.06))
	return 1.0 / maxf(rate, 0.01)


## A burst stops short: a shot could not go (empty, reloading).
func end_burst() -> void:
	_burst_left = 0


## Another gun drawn: a burst stops, the spin is lost, charging stops (a charged shot stays charged).
func stop() -> void:
	_burst_left = 0
	spin = 0.0
	_charging = ""


## Q: start charging the gun in hand's next shot. False if it cannot be charged, or is charged already.
func charge(wid: String, w: Dictionary) -> bool:
	if not w.get("hot_shot") is Dictionary or _hot.has(wid) or _charging == wid:
		return false
	_charging = wid
	_charged_for = 0.0
	LM.sound("charge")
	Game.changed.emit()
	return true


## Charging goes on; charged, it is said.
func tick(dt: float, wid: String, w: Dictionary) -> void:
	if _charging == "" or _charging != wid:
		_charging = ""
		return
	_charged_for += dt
	if _charged_for >= float(w.get("hot_shot", {}).get("time", 1.5)):
		_hot[wid] = true
		_charging = ""
		LM.sound("ping")
		Game.changed.emit()


## Is its next shot charged, or being charged?
func hot(wid: String) -> bool:
	return _hot.has(wid)


func charging() -> bool:
	return _charging != ""


## A shot of that gun goes: what its damage is multiplied by (a charged shot's `times`, once), and charging stops.
func spend(wid: String, w: Dictionary) -> float:
	_charging = ""
	if _hot.has(wid):
		_hot.erase(wid)
		return float(w.get("hot_shot", {}).get("times", 2.5))
	return 1.0


## Shots a second a gun keeps up while held: its rate, spun up; a burst's shots over the burst and the wait after it.
static func held_rate(w: Dictionary) -> float:
	var rate := float(w.get("rate", 4.0))
	var b: Variant = w.get("burst")
	if b is Dictionary:
		var n := float(b.get("shots", 3))
		return n / ((n - 1.0) * float(b.get("gap", 0.06)) + 1.0 / maxf(rate, 0.01))
	return rate
