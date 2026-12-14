extends RefCounted
## The Proving Range's checks of what the trigger and the aim key can do (PlayerTrigger; the players' requests, 13 Dec,
## sent by Eric), on guns the test makes (the handgun without its magazine and the rest, one thing added to each):
##   - a burst of three: the second and third shots come a gap apart, then the gun's own wait; mid-burst it fires
##     with the trigger let go; held, it keeps up three shots for every gap, gap and wait;
##   - spinning up: half a second held, it fires at two thirds of its rate; let go, it winds down;
##   - a charged shot (Q): it takes its time, stays charged while another gun is in hand, and does 2.5 times the damage
##     once;
##   - aim that steadies: the aim key does not zoom it, and held, a shot's recoil and climb are a third;
##   - a heavy gun: walking at three quarters, backing away at half, and no dash.

var t: SelfTestPart
var pl: Player
const LANE := 1


func _init(test: SelfTestPart) -> void:
	t = test
	pl = test.pl


func run() -> void:
	_make_guns()
	_burst()
	_spin()
	await _hot()
	_steady()
	_heavy()


func _make_guns() -> void:
	var base: Dictionary = LM.get_def("weapons", "handgun").duplicate(true)
	for k in ["mag", "reload", "reload_each", "reload_sound", "climb", "settle", "first_exact", "falloff", "falloff_from", "drift"]:
		base.erase(k)
	base["range"] = 90.0
	var guns := {
		"range_burst": {"rate": 2.0, "burst": {"shots": 3, "gap": 0.05}},
		"range_spin": {"rate": 12.0, "spin_up": {"time": 1.0, "from": 0.25}},
		"range_hot": {"damage": 20.0, "spread": 0.0, "recoil": 0.0, "hot_shot": {"time": 1.0, "times": 2.5}},
		"range_steady": {"recoil": 1.2, "climb": 6.0, "aim": "steady", "steady": 0.66},
		"range_heavy": {"heavy": {"move": 0.75, "back": 0.5}},
	}
	for id in guns:
		var w: Dictionary = base.duplicate(true)
		w.merge(guns[id], true)
		w["name"] = id
		LM.put_def("weapons", id, w)


func _burst() -> void:
	var w := LM.get_def("weapons", "range_burst")
	var tr := PlayerTrigger.new()
	var waits := [tr.cooldown(w), tr.cooldown(w), tr.cooldown(w)]
	var mid := PlayerTrigger.new()
	mid.cooldown(w)                                   # a burst's first shot gone
	var goes_on := mid.wants(1.0 / 60.0, w, false, true, true)
	var rate := PlayerTrigger.held_rate(w)
	t.say(is_equal_approx(waits[0], 0.05) and is_equal_approx(waits[1], 0.05) and is_equal_approx(waits[2], 0.5) and goes_on
		and is_equal_approx(rate, 3.0 / 0.6), "a burst of three: %.2f s, %.2f s apart, then %.2f s; mid-burst it fires with the trigger let go; held, %.1f shots a second" % [waits[0], waits[1], waits[2], rate])


func _spin() -> void:
	var w := LM.get_def("weapons", "range_spin")
	var tr := PlayerTrigger.new()
	var down := PlayerTrigger.new()
	for i in 30:
		tr.wants(1.0 / 60.0, w, true, true, false)
		down.wants(1.0 / 60.0, w, true, true, false)
	var half := 1.0 / tr.cooldown(w)
	for i in 15:
		down.wants(1.0 / 60.0, w, false, true, false)
	t.say(absf(half - 12.0 * 0.625) < 0.05 and absf(down.spin - 0.25) < 0.01,
		"spinning up from a quarter: half a second held, %.1f shots a second of 12; let go a quarter second, a quarter spun (%.2f)" % [half, down.spin])


func _hot() -> void:
	var dummy := t.level.spawn_thing({"actor": "custodian", "faction": "dummies", "still": true}, Vector2i(13, LANE)) as Actor
	dummy.hp = 100000.0
	pl.give_weapon("range_hot")
	await t.frames(20)
	var plain := await _shot_at(dummy, 8.0)
	await t.frames(20)
	var started := pl.arms.charge()
	await t.frames(30)
	var half_way: bool = pl.arms.trigger.charging() and not pl.arms.trigger.hot("range_hot")
	await t.frames(40)
	var charged: bool = pl.arms.trigger.hot("range_hot")
	pl.equip(0)                                       # another gun in hand, and back: still charged
	await t.frames(10)
	pl.equip(pl.weapons.find("range_hot"))
	await t.frames(10)
	var kept: bool = pl.arms.trigger.hot("range_hot")
	var hot := await _shot_at(dummy, 8.0)
	await t.frames(20)
	var after := await _shot_at(dummy, 8.0)
	t.say(started and half_way and charged and kept and absf(hot - plain * 2.5) < 0.5 and absf(after - plain) < 0.5,
		"Q charges a shot in a second; it stays charged with another gun drawn; it does 2.5 times (%.0f, %.0f, then %.0f)" % [plain, hot, after])
	dummy.queue_free()


func _steady() -> void:
	pl.give_weapon("range_steady")
	var steadies := not pl.arms.aim_zooms()
	var w := pl.weapon()
	pl.arms.recoil = 0.0
	pl.arms.climb = 0.0
	pl.arms.steadying = false
	pl.fire()
	var loose: float = pl.arms.recoil
	var loose_climb := rad_to_deg(pl.arms.climb)
	pl.arms.recoil = 0.0
	pl.arms.climb = 0.0
	pl.arms.steadying = true
	pl.fire()
	var held: float = pl.arms.recoil
	pl.arms.steadying = false
	t.say(steadies and absf(loose - float(w["recoil"])) < 0.01 and absf(held - loose * 0.34) < 0.01 and absf(loose_climb - 6.0) < 0.01,
		"aim that steadies: the aim key does not zoom it, and held, a shot's recoil is a third (%.2f, not %.2f)" % [held, loose])


func _heavy() -> void:
	var w := LM.get_def("weapons", "range_heavy")
	var fwd := PlayerMovement.heavy_share(w, Vector2(0, -1))
	var side := PlayerMovement.heavy_share(w, Vector2(1, 0))
	var back := PlayerMovement.heavy_share(w, Vector2(0, 1))
	t.say(is_equal_approx(fwd, 0.75) and is_equal_approx(side, 0.75) and is_equal_approx(back, 0.5) and not PlayerMovement.can_dash(w)
		and is_equal_approx(PlayerMovement.heavy_share(LM.get_def("weapons", "handgun"), Vector2(0, 1)), 1.0) and PlayerMovement.can_dash(LM.get_def("weapons", "handgun")),
		"a heavy gun in hand: walking and sidestepping at %.2f of the speed, backing away at %.2f, no dash; the handgun leaves it all" % [fwd, back])


## Stand `d` metres from it at the lane's far end, aim at its middle, fire once: the health it lost.
func _shot_at(a: Actor, d: float) -> float:
	var home := t.level.center(Vector2i(13, LANE), 0)
	var mid := Vector3(home.x, a.global_position.y + float(a.d.get("height", 2.0)) / 2.0, home.z)
	for f in 30:
		a.global_position = Vector3(home.x, a.global_position.y, home.z)
		a.velocity = Vector3.ZERO
		pl.global_position = Vector3(home.x - d, pl.global_position.y, home.z)
		pl.velocity = Vector3.ZERO
		t.look_at(mid)
		await t.frames(1)
	var hp := a.hp
	pl.fire()
	await t.frames(3)
	return hp - a.hp
