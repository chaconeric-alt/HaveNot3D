extends RefCounted
## The Proving Range's checks of the sights and the mount (PlayerSights; the players' requests and Eric's answers, 13
## Dec), on guns the test makes (the handgun without its magazine and the rest, silent, one thing added to each):
##   - drift: a settled first shot that flies true has the gun's drift and nothing more; Firearms 3 all but ends it;
##   - a laser: its dot lies where the cross hairs are, hip-fire is a third tighter, and a monster near the dot that
##     can see it notices it;
##   - a monster shot sees another in sight go and look, one behind a wall does not (a silent gun: no noise tells them);
##   - a smart sight: aiming, T locks the dummy at 20 m; a shot aimed three degrees off it is turned onto it, and without
##     the lock it misses;
##   - the mount: V fires the Gauss Rifle's grenade launcher from the grenades, and with none left it says so and the
##     rifle stays in hand.

var t: SelfTestPart
var pl: Player
const LANE := 1


func _init(test: SelfTestPart) -> void:
	t = test
	pl = test.pl


func run() -> void:
	_make_guns()
	pl.hp = pl.max_hp                                # (the rockets earlier left them hurt; the dummies woken here strike back)
	_drift()
	await _laser()
	await _witness()
	await _smart()
	_mount()


func _make_guns() -> void:
	var base: Dictionary = LM.get_def("weapons", "handgun").duplicate(true)
	for k in ["mag", "reload", "reload_each", "reload_sound", "climb", "settle", "first_exact", "falloff", "falloff_from", "drift"]:
		base.erase(k)
	base["range"] = 90.0
	base["noise"] = 0.0
	var guns := {
		"range_drift": {"drift": 1.5, "first_exact": true},
		"range_laser": {"laser": [1.0, 0.1, 0.1]},
		"range_quiet": {"damage": 5.0, "spread": 0.0, "recoil": 0.0},
		"range_smart": {"spread": 0.0, "recoil": 0.0, "smart": 4.0},
	}
	for id in guns:
		var w: Dictionary = base.duplicate(true)
		w.merge(guns[id], true)
		w["name"] = id
		LM.put_def("weapons", id, w)


func _drift() -> void:
	var w := LM.get_def("weapons", "range_drift")
	pl.give_weapon("range_drift")
	pl.arms.recoil = 0.0
	var settled := rad_to_deg(pl.arms.next_spread(w))
	var trained := rad_to_deg(PlayerSights.drift_for(w, {"skills": {"firearms": 3}}))
	t.say(absf(settled - 1.5) < 0.01 and trained < 0.05, "drift: a settled true shot still wanders %.1f degrees; Firearms 3 all but ends it (%.2f)" % [settled, trained])


func _laser() -> void:
	var dummy := _dummy(Vector2i(13, LANE))
	pl.give_weapon("range_laser")
	var w := pl.weapon()
	await _aim_at(dummy, 8.0, 0.0)
	await t.frames(20)
	var on: bool = pl.sights.laser_on(w)
	var near: float = pl.sights.dot.distance_to(dummy.global_position + Vector3(0, float(dummy.d.get("height", 2.0)) / 2.0, 0))
	pl.arms.recoil = 0.0
	var tight := pl.arms.next_spread(w) / (deg_to_rad(float(w["spread"])) * (1.0 + float(w["recoil"]) * 0.5))
	t.say(on and near < 1.5 and absf(tight - 0.67) < 0.01 and dummy.aware.state_name() != "unaware",
		"a laser: its dot on what the cross hairs are on (%.2f m off), hip-fire %.2f as wide, and the dummy under it noticed (%s)" % [near, tight, dummy.aware.state_name()])
	dummy.queue_free()


func _witness() -> void:
	var shot := _dummy(Vector2i(13, LANE))
	var sees := _dummy(Vector2i(13, LANE + 2))
	var walled := _dummy(Vector2i(13, 5))
	await t.frames(5)
	var before := [sees.aware.state_name(), walled.aware.state_name()]
	pl.give_weapon("range_quiet")
	await _aim_at(shot, 8.0, 0.0)
	var hp := shot.hp
	pl.fire()
	await t.frames(5)
	t.say(shot.hp < hp and before == ["unaware", "unaware"] and sees.aware.state_name() != "unaware" and walled.aware.state_name() == "unaware",
		"a dummy shot by a silent gun: one in sight of it goes to look (%s), one behind the wall does not (%s)" % [sees.aware.state_name(), walled.aware.state_name()])
	for d in [shot, sees, walled]:
		d.queue_free()


func _smart() -> void:
	var dummy := _dummy(Vector2i(13, LANE + 2))       # (the lane past the range's own dummies)
	pl.give_weapon("range_smart")
	Debug.hold_zoom = true
	await _aim_at(dummy, 20.0, 0.0)
	await t.frames(20)
	var locked: bool = pl.sights.lock() and pl.sights.locked == dummy
	await _aim_at(dummy, 20.0, 3.0)
	var hp := dummy.hp
	pl.fire()
	await t.frames(3)
	var hit := dummy.hp < hp
	pl.sights.lock()                                 # T again: let go
	await _aim_at(dummy, 20.0, 3.0)
	hp = dummy.hp
	pl.fire()
	await t.frames(3)
	var missed := is_equal_approx(dummy.hp, hp)
	Debug.hold_zoom = false
	t.say(locked and hit and missed, "a smart sight: aiming, T locks the dummy (%s); a shot three degrees off is turned onto it (%s), and without the lock misses (%s)" % [locked, hit, missed])
	dummy.queue_free()


func _mount() -> void:
	pl.give_weapon("gauss")
	var gauss := pl.weapons.find("gauss")
	pl.equip(gauss)
	pl.arms.ammo["grenades"] = 1
	var kinds := PlayerWeapons.ammo_kinds("gauss")
	var first: bool = pl.arms.fire_alt()
	var left := int(pl.ammo.get("grenades", -1))
	pl.arms.step(1.5, 0.0, 0.0, false)               # the mount's wait goes by
	var second: bool = pl.arms.fire_alt()
	t.say(first and left == 0 and not second and pl.current == gauss and kinds == ["bullets", "grenades"],
		"V fires the Gauss Rifle's grenade launcher from the grenades (%d left); out of them it does not, and the rifle stays in hand; the rifle's ammunition: %s" % [left, kinds])


func _dummy(cell: Vector2i) -> Actor:
	var a := t.level.spawn_thing({"actor": "custodian", "faction": "dummies", "still": true}, cell) as Actor
	a.hp = 100000.0
	return a


## Stand `d` metres before it on its lane, looking `off` degrees to the side of its middle, for half a second.
func _aim_at(a: Actor, d: float, off: float) -> void:
	var at := a.global_position
	var mid := Vector3(at.x, at.y + float(a.d.get("height", 2.0)) / 2.0, at.z)
	for f in 30:
		a.global_position = at
		a.velocity = Vector3.ZERO
		pl.global_position = Vector3(at.x - d, pl.global_position.y, at.z)
		pl.velocity = Vector3.ZERO
		t.look_at(mid + Vector3(0, 0, tan(deg_to_rad(off)) * d))
		await t.frames(1)
