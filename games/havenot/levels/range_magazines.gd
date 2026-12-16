extends RefCounted
## The Proving Range's magazines, reloads, recoil and range (range_test.gd; Eric's testers, 13 Dec: magazine sizes,
## reload times, a reload you see, recoil that makes long-range guns hard to use again and again; SPEC.md 3.2). Each
## is tried on a gun the test makes (LM.put_def): a plain gun (the handgun without any of them) with one thing changed:
##   - a magazine of 5 that reloads in a second: the rounds come out of the ammo carried as it is loaded, an empty one
##     reloads by itself, it cannot fire while reloading, R tops up a part-empty one and keeps what was in it, changing
##     weapons stops a reload, and with nothing left to load it says so and the player changes weapons;
##   - shells loaded one at a time (`reload_each`), fired between;
##   - a magazine on a gun of no ammo, which reloads from nothing;
##   - fall-off from 20 m (`falloff_from`): a shot at 40 m does about 0.6 of one at 8 m;
##   - the first shot true (`first_exact`): with a wide spread every settled shot lands at 40 m, and few without it;
##   - the view's climb (`climb`) rising with a burst and sinking back as the gun settles (`settle`);
##   - a save keeping what is loaded;
## and that the game's arsenal keeps its ladder: every gun that uses ammunition well above the starter gun.

const LANE := 1                    # the range's north row: clear of the dummies the blasts are tried on

var t: SelfTestPart
var pl: Player


func _init(test: SelfTestPart) -> void:
	t = test
	pl = test.pl


func run() -> void:
	_make_guns()
	_static_checks()
	_ladder()
	await _magazine()
	await _shells()
	await _free()
	await _falloff()
	await _first_shot()
	await _climb()
	_saved()


## The test's guns: a plain gun (the handgun without its magazine, recoil's climb and settle, true first shot or
## fall-off) with one thing changed in each.
func _make_guns() -> void:
	var base: Dictionary = LM.get_def("weapons", "handgun").duplicate(true)
	for k in ["mag", "reload", "reload_each", "reload_sound", "climb", "settle", "first_exact", "falloff", "falloff_from", "drift"]:
		base.erase(k)
	base["range"] = 90.0
	var guns := {
		"range_mag": {"ammo": "bullets", "pickup_ammo": 0, "rate": 10.0, "mag": 5, "reload": 1.0},
		"range_shells": {"ammo": "shells", "pickup_ammo": 0, "rate": 4.0, "mag": 3, "reload": 0.5, "reload_each": true},
		"range_free": {"rate": 10.0, "mag": 4, "reload": 0.5},
		"range_fall": {"damage": 20.0, "spread": 0.0, "recoil": 0.0, "falloff": 0.5, "falloff_from": 20.0, "range": 45.0},
		"range_exact": {"spread": 8.0, "recoil": 1.0, "first_exact": true},
		"range_loose": {"spread": 8.0, "recoil": 1.0},
		"range_climb": {"rate": 10.0, "spread": 0.0, "recoil": 0.0, "climb": 3.0, "settle": 6.0},
	}
	for id in guns:
		var w: Dictionary = base.duplicate(true)
		w.merge(guns[id], true)
		w["name"] = id
		LM.put_def("weapons", id, w)


func _static_checks() -> void:
	var fall: Dictionary = LM.get_def("weapons", "range_fall")
	t.say(is_equal_approx(PlayerWeapons.falloff_share(fall, 8.0), 1.0) and is_equal_approx(PlayerWeapons.falloff_share(fall, 20.0), 1.0)
		and is_equal_approx(PlayerWeapons.falloff_share(fall, 32.5), 0.75) and is_equal_approx(PlayerWeapons.falloff_share(fall, 60.0), 0.5),
		"fall-off from 20 m: all of a shot's damage to 20 m, 0.75 at 32.5 m, half from its range of 45 m on")
	var old := {"falloff": 0.6, "range": 34.0}
	t.say(is_equal_approx(PlayerWeapons.falloff_share(old, 17.0), 0.7) and is_equal_approx(PlayerWeapons.falloff_share({}, 50.0), 1.0),
		"without falloff_from it falls from the muzzle, as before (a scattergun's 0.7 at half its range); without falloff, not at all")
	t.say(is_equal_approx(PlayerWeapons.sustained_rate(LM.get_def("weapons", "range_mag")), 5.0 / 1.4)
		and is_equal_approx(PlayerWeapons.sustained_rate(LM.get_def("weapons", "range_shells")), 3.0 / 2.0)
		and is_equal_approx(PlayerWeapons.sustained_rate(LM.get_def("weapons", "range_exact")), float(LM.get_def("weapons", "range_exact")["rate"])),
		"shots a second kept up with reloads (the reload starting as the last shot goes): 5 at 10 a second and a 1 s reload, 3.57; three shells at 4 a second loaded singly in half a second each, 1.5; no magazine, its rate")


## The arsenal's ladder (the weapons plan, after Doom): every gun that uses ammunition keeps up at least 1.75 times
## the starter gun's damage a second, with its reloads (its damage, pellets and a projectile's blast, at its sustained
## rate), and no other gun of no ammunition (the Mall Watch Stunner, whose shot stuns) keeps up more than the starter.
## A tool that hurts nothing at all (the Tagger Gun: its paint blinds a robot's eye) is no rung of the ladder.
func _ladder() -> void:
	var starter: String = str(LM.game.get("player", {}).get("weapons", ["handgun"])[0])
	var base := _per_second(LM.get_def("weapons", starter))
	var least := INF
	var which := ""
	var free_most := 0.0
	for id in LM.defs["weapons"]:
		if id == starter or str(id).begins_with("range_") or LM.get_def("weapons", id).get("mounted", false):      # (a mount is no gun of its own)
			continue
		var w: Dictionary = LM.get_def("weapons", id)
		var r := _per_second(w) / base
		if r <= 0.0:
			continue
		if w.get("ammo") == null:
			free_most = maxf(free_most, r)
		elif r < least:
			least = r
			which = str(w.get("name", id))
	t.say(least >= 1.75 and free_most <= 1.0,
		"every gun that uses ammunition keeps up at least 1.75 times the starter gun's %.0f a second, with reloads (the least: the %s, %.2f times); no other gun of none keeps up more (at most %.2f times)" % [base, which, least, free_most])


static func _per_second(w: Dictionary) -> float:
	var shot: float = float(w.get("damage", 10.0)) * int(w.get("pellets", 1))
	if w.has("projectile"):
		shot += float(LM.get_def("projectiles", str(w["projectile"])).get("blast", {}).get("damage", 0.0))
	return shot * PlayerWeapons.sustained_rate(w)


## Fire until the gun in hand will not (at most `most` shots, or `limit` frames). Returns the shots fired.
func _fire_out(most: int, limit := 240) -> int:
	var n := 0
	for f in limit:
		if n >= most:
			break
		if pl.ready_to_fire() and pl.arms.in_magazine() != 0:
			pl.fire()
			n += 1
		await t.frames(1)
	return n


## Frames until the gun in hand holds `want` shots (at most `limit`).
func _until_loaded(want: int, limit := 200) -> int:
	for f in limit:
		if pl.arms.in_magazine() >= want:
			return f
		await t.frames(1)
	return limit


func _magazine() -> void:
	pl.add_ammo("bullets", 12)
	var had: int = int(pl.ammo.get("bullets", 0))
	pl.give_weapon("range_mag")
	t.say(pl.arms.in_magazine() == 5 and int(pl.ammo.get("bullets", 0)) == had - 5,
		"a gun with a magazine of 5 comes loaded, from the ammo carried (%d loaded, %d of %d left)" % [pl.arms.in_magazine(), int(pl.ammo.get("bullets", 0)), had])
	var shot: int = await _fire_out(5)
	t.say(shot == 5 and pl.arms.in_magazine() == 0 and pl.arms.is_reloading() and not pl.ready_to_fire(),
		"five shots empty it, and it reloads by itself; it cannot fire meanwhile (%d shots, %d left in it)" % [shot, pl.arms.in_magazine()])
	var took: int = await _until_loaded(5)
	t.say(took >= 55 and took <= 66 and int(pl.ammo.get("bullets", 0)) == had - 10,
		"the reload takes its second (%d frames) and loads five more from the ammo carried (%d left)" % [took, int(pl.ammo.get("bullets", 0))])
	pl.add_ammo("bullets", 10)
	await _fire_out(2)
	await t.frames(10)
	var before: int = int(pl.ammo.get("bullets", 0))
	var started: bool = pl.arms.reload()
	await _until_loaded(5)
	t.say(started and pl.arms.in_magazine() == 5 and int(pl.ammo.get("bullets", 0)) == before - 2,
		"R tops up a part-empty magazine, and the three left in it stay (%d taken)" % [before - int(pl.ammo.get("bullets", 0))])
	await _fire_out(1)
	await t.frames(10)
	pl.arms.reload()
	await t.frames(20)
	var gun: int = pl.current
	pl.equip(0)
	await t.frames(70)
	pl.equip(gun)
	t.say(not pl.arms.is_reloading() and pl.arms.in_magazine() == 4,
		"changing weapons stops a reload, and what was loaded stays (%d)" % pl.arms.in_magazine())
	pl.arms.spend_ammo(1000)
	await _fire_out(4)
	await t.frames(30)
	pl.fire()                                        # empty, and nothing to load: it says so, and the player changes guns
	await t.frames(5)
	t.say(pl.weapons[pl.current] != "range_mag", "with nothing left to load, the player changes to a gun that fires (%s)" % pl.weapons[pl.current])


func _shells() -> void:
	pl.add_ammo("shells", 10)
	pl.give_weapon("range_shells")
	await _fire_out(3)
	var first: int = await _until_loaded(1)
	var loading: bool = pl.arms.is_reloading()
	t.say(first >= 27 and first <= 33 and loading, "shells load one at a time, every half second (the first in %d frames), and it goes on loading" % first)
	pl.fire()
	await t.frames(1)
	var after: int = pl.arms.in_magazine()
	var full: int = await _until_loaded(3)
	t.say(after == 0 and full >= 80 and full <= 100, "it fires between shells, and loads again after (%d after the shot; full in %d frames)" % [after, full])


func _free() -> void:
	var had := pl.ammo.duplicate()
	pl.give_weapon("range_free")
	await _fire_out(4)
	var took: int = await _until_loaded(4)
	t.say(took >= 25 and took <= 36 and pl.ammo == had, "a gun of no ammo with a magazine reloads from nothing (%d frames)" % took)


## A dummy at the far end of the lane, shot from 8 m and 40 m.
func _falloff() -> void:
	var dummy := t.level.spawn_thing({"actor": "custodian", "faction": "dummies", "still": true}, Vector2i(13, LANE)) as Actor
	pl.give_weapon("range_fall")
	var near: float = await _shot_at(dummy, 8.0)
	var far: float = await _shot_at(dummy, 40.0)
	var share := far / maxf(near, 0.001)
	t.say(near > 0.0 and share > 0.55 and share < 0.68, "a shot at 40 m does %.2f of one at 8 m (%.1f and %.1f): fall-off from 20 m" % [share, far, near])
	dummy.queue_free()


## Put it back at the lane's far end (shot, a dummy comes on), stand `d` metres from it, aim at its middle, fire
## once: the health it lost.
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


func _first_shot() -> void:
	var dummy := t.level.spawn_thing({"actor": "custodian", "faction": "dummies", "still": true}, Vector2i(13, LANE)) as Actor
	dummy.hp = 100000.0
	var hits := []
	for gun in ["range_exact", "range_loose"]:
		pl.give_weapon(gun)
		var n := 0
		for i in 5:
			var hp: float = dummy.hp
			await _shot_at(dummy, 40.0)
			if dummy.hp < hp:
				n += 1
			await t.frames(30)
		hits.append(n)
	t.say(hits[0] == 5 and hits[1] < 5, "with a spread of 8 degrees, settled shots fly true at 40 m with first_exact (%d of 5), and not without (%d of 5)" % hits)
	dummy.queue_free()


func _climb() -> void:
	pl.give_weapon("range_climb")
	await t.frames(30)
	var shot: int = await _fire_out(5, 60)
	var risen := rad_to_deg(pl.arms.climb)
	await t.frames(180)
	var after := rad_to_deg(pl.arms.climb)
	t.say(shot == 5 and risen > 10.0 and is_zero_approx(after),
		"five quick shots climb the view %.1f degrees (3 a shot, less what settles meanwhile), and it sinks back in 3 s (%.1f)" % [risen, after])


func _saved() -> void:
	pl.equip(pl.weapons.find("range_mag"))
	var p := SavePoint.player_of(pl)
	var cfg := {}
	SavePoint.fit(cfg, p)
	t.say(p.get("mags", {}).has("range_mag") and cfg.get("mags", {}).get("range_shells", -1) == pl.arms.mags.loaded.get("range_shells", -2),
		"a save keeps what is loaded in each gun (%s)" % [p.get("mags", {})])
