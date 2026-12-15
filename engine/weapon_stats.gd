extends RefCounted
## WeaponStats - what a weapon's numbers come to, as a player would compare them (the weapons plan, step 3; Eric, 13
## Dec: "Gun statistics should be visible / able to be called up on an inventory screen so a player can make
## comparisons between weapons"; Borderlands' cards). From its def alone (and, for ammunition, what the player has):
## damage a shot (its pellets, and a projectile's blast), shots a second, damage a second kept up with its reloads
## (PlayerWeapons.sustained_rate), the magazine and reload, its reach (all of its damage to `falloff_from`, half at the
## distance its fall-off halves it, none past `range`), recoil on a scale of 1 to 5, drift, its ammunition, the kind of hurt
## and how far a shot is heard. Each row: {"key", "text", "value" (a number to compare, or null), "more_is_better"}.
## The labels are the game's words (`stat_*`); WeaponTable (engine/hud/weapon_table.gd) draws them side by side.
class_name WeaponStats

## The damage of one shot: every pellet, and the blast of what it fires.
static func per_shot(w: Dictionary) -> float:
	var d := float(w.get("damage", 0.0)) * int(w.get("pellets", 1))
	var blast: Variant = WeaponStats._projectile(w).get("blast")
	return d + float(blast.get("damage", 0.0)) if blast is Dictionary else d


## What it fires, if a projectile: its def; else empty.
static func _projectile(w: Dictionary) -> Dictionary:
	var id: Variant = w.get("projectile")
	return LM.defs.get("projectiles", {}).get(str(id), {}) if id != null else {}


## Damage a second, kept up through its reloads.
static func dps(w: Dictionary) -> float:
	return WeaponStats.per_shot(w) * PlayerWeapons.sustained_rate(w)


## Where its fall-off has taken half its damage, in metres; -1 if it never does (or fires a projectile, which does not
## fall off).
static func half_at(w: Dictionary) -> float:
	var fall := float(w.get("falloff", 0.0))
	if fall < 0.5 or w.get("projectile") != null:
		return -1.0
	var from := float(w.get("falloff_from", 0.0))
	return from + (float(w.get("range", 60.0)) - from) * 0.5 / fall


## Recoil from 1 (barely moves) to 5 (climbs hard and settles slowly): its spread's bloom, the view's climb, and a slow
## settle.
static func recoil(w: Dictionary) -> int:
	var kick := float(w.get("recoil", 0.5)) + 0.3 * float(w.get("climb", 0.0)) + (0.3 if float(w.get("settle", 6.0)) < 3.0 else 0.0)
	for i in 4:
		if kick <= [0.9, 1.6, 2.5, 4.0][i]:
			return i + 1
	return 5


## The rows of its card. `ammo`: the rounds the player holds of each kind; `gear`: what they wear (the most they carry);
## `as_is`: the gun as it is (PlayerFittings: a box magazine, a pair), if not its def.
static func rows(wid: String, ammo: Dictionary = {}, gear: Array = [], as_is: Dictionary = {}) -> Array:
	var w := as_is if not as_is.is_empty() else LM.get_def("weapons", wid)
	var kind: Variant = w.get("ammo")
	var mag := int(w.get("mag", 0))
	var half := WeaponStats.half_at(w)
	var hurt := str(w.get("kind", WeaponStats._projectile(w).get("kind", "bullet")))
	var out := [
		_row("damage", "%d" % roundi(WeaponStats.per_shot(w)), WeaponStats.per_shot(w), true),
		_row("rate", "%.1f" % float(w.get("rate", 4.0)), float(w.get("rate", 4.0)), true),
		_row("dps", "%d" % roundi(WeaponStats.dps(w)), WeaponStats.dps(w), true),
		_row("mag", "%d" % mag if mag > 0 else "—", mag if mag > 0 else null, true),
		_row("reload", "%.1f s%s" % [float(w.get("reload", 1.5)), _word("stat_each", " a shell") if w.get("reload_each", false) else ""] if mag > 0 else "—",
			float(w.get("reload", 1.5)) * (mag if w.get("reload_each", false) else 1) if mag > 0 else null, false),
		_row("reach", "%d m" % int(w.get("falloff_from", w.get("range", 60))) if w.get("projectile") == null else _word("stat_thrown", "as far as it flies"),
			float(w.get("falloff_from", w.get("range", 60))) if w.get("projectile") == null else null, true),
		_half_row(w, half),
		_row("recoil", "%d / 5" % WeaponStats.recoil(w), WeaponStats.recoil(w), false),
		_row("drift", "%.1f°" % float(w.get("drift", 0.0)), float(w.get("drift", 0.0)), false),
		_row("ammo", _ammo_text(w, kind, ammo, gear), null, true),
		_row("kind", str(DamageTypes.all().get(DamageTypes.canon(hurt), {}).get("name", hurt.capitalize())), null, true),
		_row("noise", "%d m" % int(w.get("noise", PlayerWeapons.NOISE)), float(w.get("noise", PlayerWeapons.NOISE)), false),
		_row("special", WeaponStats.specials(w), null, true),
	]
	return out


## What sets it apart, in words: a burst, spinning up, a charged shot, aim that steadies, weight; "—" for none.
static func specials(w: Dictionary) -> String:
	var bits: Array = []
	if w.get("melee") is Dictionary:
		bits.append(_word("stat_melee", "swung, quiet: %.0f times as hard on the unaware") % float(w["melee"].get("sneak", 1.0)))
	if w.get("burst") is Dictionary:
		bits.append(_word("stat_burst", "bursts of %d") % int(w["burst"].get("shots", 3)))
	if w.get("spin_up") is Dictionary:
		bits.append(_word("stat_spin", "spins up over %.1f s") % float(w["spin_up"].get("time", 1.0)))
	if w.get("hot_shot") is Dictionary:
		bits.append(_word("stat_hot", "Q charges a shot: %.1f times") % float(w["hot_shot"].get("times", 2.5)))
	if str(w.get("aim", "zoom")) == "steady":
		bits.append(_word("stat_steady", "aiming steadies it"))
	if w.get("heavy") is Dictionary:
		bits.append(_word("stat_heavy", "heavy: slows you"))
	if w.get("reload_each", false):
		bits.append(_word("stat_single", "loads a round at a time"))
	if w.get("laser") != null:
		bits.append(_word("stat_laser", "laser scope"))
	if w.get("smart") != null:
		bits.append(_word("stat_smart", "smart sight: T locks on, aiming"))
	if w.get("alt") != null:
		bits.append(_word("stat_alt", "V: %s") % str(LM.defs.get("weapons", {}).get(str(w["alt"]), {}).get("name", w["alt"])))
	if w.has("fitted"):
		bits.append(_word("stat_fitted", "fitted: %s") % str(w["fitted"]))
	if w.get("pair", false):
		bits.append(_word("stat_pair", "a pair, one in each hand"))
	elif int(w.get("hands", 2)) == 1:
		bits.append(_word("stat_one_hand", "one-handed"))
	return ", ".join(bits) if not bits.is_empty() else "—"


## How a value compares with another's: 1 better, -1 worse, 0 the same or not to be compared.
static func better(row: Dictionary, other: Dictionary) -> int:
	if row["value"] == null or other["value"] == null or is_equal_approx(float(row["value"]), float(other["value"])):
		return 0
	var more := float(row["value"]) > float(other["value"])
	return 1 if more == bool(row["more_is_better"]) else -1


## The label of a row, in the game's words.
static func label(key: String) -> String:
	return _word("stat_" + key, {"damage": "Damage a shot", "rate": "Shots a second", "dps": "Damage a second, with reloads",
		"mag": "Magazine", "reload": "Reload", "reach": "Full damage to", "half": "Half damage at", "recoil": "Recoil",
		"ammo": "Ammunition", "kind": "Hurts as", "noise": "Heard from", "special": "Special", "drift": "Drift"}.get(key, key))


## Where it is down to half: a hitscan gun whose fall-off never halves it is at full strength all the way (compared as
## its whole reach); a projectile's does not fall off at all.
static func _half_row(w: Dictionary, half: float) -> Dictionary:
	var reach := int(w.get("range", 60))
	if w.get("projectile") != null:
		return _row("half", "—", null, true)
	if half < 0.0:
		return _row("half", "%s, %s %d m" % [_word("stat_never", "never"), _word("stat_none_past", "none past"), reach], float(reach), true)
	return _row("half", "%d m, %s %d m" % [roundi(half), _word("stat_none_past", "none past"), reach], half, true)


static func _ammo_text(w: Dictionary, kind: Variant, ammo: Dictionary, gear: Array) -> String:
	if kind == null:
		return _word("stat_unlimited", "none needed")
	var name := str(LM.defs.get("ammo", {}).get(str(kind), {}).get("name", kind))
	var each := int(w.get("per_shot", 1))
	return "%s%s, %d / %d" % [name, " ×%d" % each if each > 1 else "", int(ammo.get(kind, 0)), Carrying.ammo_max(str(kind), gear)]


static func _row(key: String, text: String, value: Variant, more_is_better: bool) -> Dictionary:
	return {"key": key, "text": text, "value": value, "more_is_better": more_is_better}


static func _word(key: String, fallback: String) -> String:
	return str(LM.game.get("words", {}).get(key, fallback))
