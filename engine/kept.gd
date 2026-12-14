extends RefCounted
## Kept - what a character keeps of a place made of several levels (an installation): the states of its kept systems
## and its tallies (Port Liberty's customer account: the tier, the staff pass, the security status; loyalty and debt).
## A level's system written "keep": "installation" has one state for every level of its installation, read as each is
## built and written as it changes; a tally is a number kept the same way. Both belong to the character being played,
## as their points and "char:" flags do (Eric, 14 Dec: "the account belongs to the character"): on their record under
## "kept", one entry for each installation, so a new scavenger starts with none, and a death puts them back as they were
## when the expedition set out (State.depart copies the record). A level that is in no installation keeps its own.
## SPEC.md 5.33.
class_name Kept


## The place the level being played keeps things for: its installation, else the level itself.
static func place() -> String:
	if not (Game.level is Level):
		return ""
	return Kept.place_of(str((Game.level as Level).data.get("id", "")))


## The place a level of that id keeps things for.
static func place_of(level_id: String) -> String:
	var inst := Installations.of_level(level_id)
	return inst if inst != "" else level_id


## What is kept for a place: {"systems": {name: state}, "tallies": {name: number}}. On the character's record; with no
## character (never in play), on the world's.
static func record(at: String = "") -> Dictionary:
	var where := at if at != "" else Kept.place()
	var c := State.character()
	var holder: Dictionary = c if not c.is_empty() else State.world()
	if not holder.has("kept"):
		holder["kept"] = {}
	var all: Dictionary = holder["kept"]
	if not all.has(where):
		all[where] = {"systems": {}, "tallies": {}}
	return all[where]


## A kept system's state here, or "" if it has never been set.
static func system(name: String, at: String = "") -> String:
	return str(Kept.record(at)["systems"].get(name, ""))


static func set_system(name: String, to: String, at: String = "") -> void:
	Kept.record(at)["systems"][name] = to


## A tally's value here (nought until set).
static func tally(name: String) -> float:
	return float(Kept.record()["tallies"].get(name, 0.0))


static func set_tally(name: String, v: float) -> void:
	Kept.record()["tallies"][name] = v
