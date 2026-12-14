extends RefCounted
## WeaponCheck - a cloakroom for guns (Port Liberty's weapons check: "temporarily deposit equipment in a retrievable
## locker"). The `stow` effect takes every weapon the player carries into a named locker ({"locker": "front"}); the
## rounds loaded in them go back into the pack first, so nothing is lost. `unstow` gives back what that locker holds.
## Lockers are the character's, kept for the place (Kept), so a death puts them back as the expedition found them; and
## an expedition's end brings home whatever is still checked anywhere (Main banks it with the weapons in hand), so
## gear is never lost by leaving it. From a stow (with or without guns to check) until the unstow, the level's flag
## "stowed:<locker>" is set: the player has checked in there, for a panel option's "when" and "unless". SPEC.md 5.33.
class_name WeaponCheck


## The `stow` effect.
static func stow(ef: Dictionary, _c: Dictionary) -> void:
	var pl: Player = Game.player
	var locker := str(ef.get("locker", "check"))
	if pl == null or pl.weapons.is_empty():          # nothing to check: checked in all the same
		Game.say(str(ef.get("empty", "Nothing to check.")), "info")
		Game.set_flag("stowed:" + locker)
		return
	var held: Array = WeaponCheck.locker(locker)
	for w in pl.weapons:
		if not held.has(w):
			held.append(w)
	pl.arms.carry([], pl.arms.rounds_held())
	Game.set_flag("stowed:" + locker)
	Events.emit("weapons.stowed", {"locker": locker, "weapons": held.duplicate()})


## The `unstow` effect: what the locker holds, back in hand (the first of them drawn).
static func unstow(ef: Dictionary, _c: Dictionary) -> void:
	var pl: Player = Game.player
	var locker := str(ef.get("locker", "check"))
	var held: Array = WeaponCheck.locker(locker)
	if pl == null or held.is_empty():
		return
	var back: Array = held.duplicate()
	for w in pl.weapons:
		if not back.has(w):
			back.append(w)
	held.clear()
	pl.arms.carry(back, pl.arms.rounds_held())
	State.flags_for("stowed:" + locker).erase("stowed:" + locker)
	Events.emit("weapons.unstowed", {"locker": locker, "weapons": back})


## What a locker of the place being played holds (its list, to change in place).
static func locker(name: String) -> Array:
	var rec := Kept.record()
	if not rec.has("stowed"):
		rec["stowed"] = {}
	if not rec["stowed"].has(name):
		rec["stowed"][name] = []
	return rec["stowed"][name]


## Everything still checked, in every locker of every place the character keeps things for, taken out: the
## expedition is over, and it comes home with them.
static func collect_all() -> Array:
	var out: Array = []
	var c := State.character()
	for place in c.get("kept", {}):
		var lockers: Dictionary = c["kept"][place].get("stowed", {})
		for name in lockers:
			for w in lockers[name]:
				if not out.has(w):
					out.append(w)
			(lockers[name] as Array).clear()
	return out
