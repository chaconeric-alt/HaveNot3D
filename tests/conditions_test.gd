extends SelfTestPart
## Timed conditions (SPEC 5.23, Conditions; Port Liberty's chemicals): a condition's mods reach the player's speed,
## damage dealt and taken, jump, skills and sight in the dark; one of a slot replaces the last; a lock keeps the slot
## shut; one that runs out leaves its `then`; a fragile one ends when hurt and heals while it lasts; a stun can be
## refused; a time one slows the world and not the player; a dose is carried, taken and runs its use; the clear effect ends them; and what is on the player goes into
## a save and waits at home for the next expedition. Its kinds and item are made for the test and taken away after, so it
## names nothing of any game. Leaves the player as it found them. Runs after the kept part, on every level.

const KINDS := {
	"ct_fast": {"name": "Test Fast", "slot": "ct", "secs": 5, "flag": "ct_flag", "mods": {"speed": 1.5, "dealt": 2.0, "taken": 0.5, "skills": {"hacking": 1}}},
	"ct_slow": {"name": "Test Slow", "slot": "ct", "secs": 0.5, "mods": {"speed": 0.5}, "then": {"ct_after": 2}},
	"ct_after": {"name": "Test After", "secs": 2, "mods": {"jump": 2.0}},
	"ct_lock": {"name": "Test Lock", "slot": "ct", "secs": 1, "lock": 3, "mods": {}},
	"ct_mend": {"name": "Test Mend", "secs": 4, "fragile": true, "mods": {"regen": 10}},
	"ct_brave": {"name": "Test Brave", "secs": 5, "mods": {"stun": 0}},
	"ct_dark": {"name": "Test Dark", "secs": 5, "mods": {"dark": true}},
	"ct_time": {"name": "Test Time", "secs": 0.5, "mods": {"time": 0.5}},
}


func run() -> void:
	var pl: Player = Game.player
	var kinds: Dictionary = LM.game.get("afflictions", {})
	LM.game["afflictions"] = kinds
	for k in KINDS:
		kinds[k] = KINDS[k]
	LM.defs["items"]["ct_dose"] = {"name": "Test Dose", "kind": "dose", "use": [{"type": "afflict", "kind": "ct_fast"}]}
	var hp := pl.hp
	_mods(pl)
	await _slots(pl)
	await _mend_and_stun(pl)
	await _dark(pl)
	await _time(pl)
	_doses(pl)
	_carried(pl)
	Game.run_effects([{"type": "clear"}])
	for k in KINDS:
		kinds.erase(k)
	LM.defs["items"].erase("ct_dose")
	pl.hp = hp
	Game.changed.emit()


## Its mods reach the player: speed, the damage dealt and taken, a skill's rank and its flag; the HUD shows it.
func _mods(pl: Player) -> void:
	var base_deal := Game.deal_scale()
	var base_take := Game.take_scale()
	var rank := CharacterSheet.rank(CharacterSheet.current(), "hacking")
	Game.run_effects([{"type": "afflict", "kind": "ct_fast"}])
	var ok := is_equal_approx(pl.afflictions.speed_factor(), 1.5) and is_equal_approx(Game.deal_scale(), base_deal * 2.0) \
		and is_equal_approx(Game.take_scale(), base_take * 0.5) and Game.has_flag("ct_flag") \
		and CharacterSheet.rank(CharacterSheet.current(), "hacking") == rank + 1 and Conditions.shown(pl).contains("Test Fast")
	say(ok, "a condition's mods reach the player: speed %.2f, dealt x%.1f, taken x%.1f, Hacking %d, its flag, the HUD (%s)" % [
		pl.afflictions.speed_factor(), Game.deal_scale() / base_deal, Game.take_scale() / base_take,
		CharacterSheet.rank(CharacterSheet.current(), "hacking"), Conditions.shown(pl)])


## One of a slot replaces the last (its flag comes down); one that runs out leaves its `then`; a lock keeps the slot
## shut until it is cleared.
func _slots(pl: Player) -> void:
	Conditions.give(pl, "ct_slow")
	var replaced := not pl.afflictions.has("ct_fast") and not Game.has_flag("ct_flag") and is_equal_approx(pl.afflictions.speed_factor(), 0.5)
	await frames(50)
	var after := not pl.afflictions.has("ct_slow") and pl.afflictions.has("ct_after") and is_equal_approx(Conditions.mul(pl, "jump"), 2.0)
	say(replaced and after, "one of a slot replaces the last, and one that runs out leaves what it leaves behind (jump x%.1f)" % Conditions.mul(pl, "jump"))
	Conditions.give(pl, "ct_lock")
	var refused := not Conditions.give(pl, "ct_fast")
	await frames(80)
	var still := not Conditions.give(pl, "ct_fast")
	Game.run_effects([{"type": "clear"}])
	var freed := Conditions.give(pl, "ct_fast") and not pl.afflictions.has("ct_after")
	say(refused and still and freed, "a lock keeps its slot shut after it ends, and the clear effect ends everything and frees it")
	Game.run_effects([{"type": "clear", "slot": "ct"}])


## A fragile one heals while it lasts and ends at the first hurt; a condition can refuse a stun.
func _mend_and_stun(pl: Player) -> void:
	var was_calm := Game.calm
	Game.calm = true                                 # nothing turns on the player while it heals: a bite is not the condition,
	var stood := pl.global_position                  # ... nor a trap or a shot in flight (a quiet floor, and back after)
	var spot := quiet_spot()
	if spot != Vector3.INF:
		pl.global_position = spot
		pl.velocity = Vector3.ZERO
	var before: Array = pl.afflictions.left.keys().filter(func(k: String) -> bool: return pl.afflictions.left[k] > 0.0)
	for k in before:                                 # ... nor burning or poison left from a fight before
		pl.afflictions.end(k, false)
	await frames(3)
	pl.hp = pl.max_hp * 0.5
	var was := pl.hp
	Conditions.give(pl, "ct_mend")
	await frames(60)
	var healed := pl.hp - was
	Game.calm = was_calm
	pl.global_position = stood
	pl.hurt(1.0, {})
	var ended := not pl.afflictions.has("ct_mend")
	Conditions.give(pl, "ct_brave")
	pl.afflictions.give("stun", 2.0)
	var unheld := not pl.afflictions.stunned()
	Game.run_effects([{"type": "clear"}])
	say(healed > 7.0 and ended and unheld, "a fragile condition heals (%.1f in a second) and ends when hurt; another refuses a stun" % healed)


## Seeing in the dark: the camera's own brightened environment, and back to the level's when it ends.
func _dark(pl: Player) -> void:
	Conditions.give(pl, "ct_dark")
	await frames(3)
	var on := pl.cam.environment != null and pl.cam.environment.ambient_light_energy >= 1.2
	Game.run_effects([{"type": "clear", "kind": "ct_dark"}])
	await frames(3)
	say(on and pl.cam.environment == null, "a condition with dark lets the player see in the dark, and the dark comes back when it ends")


## A slowed world (a condition's "time"): the world's clock runs at half, the player keeps their pace and lives the
## condition's seconds in their own time, and the world comes back as it ends.
func _time(pl: Player) -> void:
	Conditions.give(pl, "ct_time")
	await frames(3)
	var slowed := is_equal_approx(Engine.time_scale, 0.5)
	await frames(40)
	var back := is_equal_approx(Engine.time_scale, 1.0) and not pl.afflictions.has("ct_time")
	say(slowed and back, "a condition with time slows the world to half and not the player, and lasts its seconds in the player's time (%s %s)" % [slowed, back])
	Engine.time_scale = 1.0


## A dose is carried, taken from the inventory, and runs its use.
func _doses(pl: Player) -> void:
	var had: Array = pl.doses.carried.duplicate()
	pl.doses.carried.clear()
	var added := pl.doses.add("ct_dose") and pl.doses.add("ct_dose")
	var taken := pl.doses.take("ct_dose") and pl.afflictions.has("ct_fast") and pl.doses.count("ct_dose") == 1
	var none := not pl.doses.take("missing")
	say(added and taken and none, "a dose is carried (%d left), taken, and runs its use" % pl.doses.count("ct_dose"))
	pl.doses.carried = had
	Game.run_effects([{"type": "clear"}])


## What is on the player goes into a save, and comes back with the time it had left; given at home, it waits for the
## next expedition and starts as they arrive.
func _carried(pl: Player) -> void:
	Conditions.give(pl, "ct_fast", 4.0)
	var held := SavePoint.player_of(pl).get("conditions", {}) as Dictionary
	Game.run_effects([{"type": "clear"}])
	Conditions.put_back(pl, held)
	var back := pl.afflictions.has("ct_fast") and absf(float(pl.afflictions.left.get("ct_fast", 0.0)) - 4.0) < 0.2
	Game.run_effects([{"type": "clear"}])
	var safe: bool = pl.cfg.get("safe", false)
	pl.cfg["safe"] = true
	Game.run_effects([{"type": "afflict", "kind": "ct_after"}])
	var waiting := Conditions.send_off().has("ct_after") and not pl.afflictions.has("ct_after")
	pl.cfg["safe"] = safe
	Conditions.set_off(pl)
	var started := pl.afflictions.has("ct_after") and Conditions.send_off().is_empty()
	say(back and waiting and started, "conditions go into a save with their time left, and one given at home waits for the next expedition")
