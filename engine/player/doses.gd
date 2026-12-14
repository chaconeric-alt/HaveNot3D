extends RefCounted
## PlayerDoses - the doses carried: Port Liberty's chemicals and anything else taken when the player chooses ("Port
## Liberty: level spec", capability 7). An item of kind "dose" is carried rather than taken at once; its `use` is the
## effects it runs when taken (`{"type": "afflict", "kind": "pl_skin_of_steel"}`), and its `verb` what the button says
## ("Take"). As many are carried as Carrying.doses allows (the game's carrying `doses`, and the gear worn's `doses`). The
## inventory screen has a button for each kind carried. They go home with the character into the bunker's store, and
## out again with the next expedition, as med packs do (bank, out). SPEC.md 5.23.
class_name PlayerDoses

var pl: Player
var carried: Array = []           # item ids, in the order they were picked up


func _init(player: Player, saved: Array) -> void:
	pl = player
	for id in saved:
		carried.append(str(id))


## Room for another?
func room() -> bool:
	return carried.size() < Carrying.doses(pl.gear)


## Carry one of that item, if there is room. False if not.
func add(id: String) -> bool:
	if not room():
		return false
	carried.append(id)
	Game.changed.emit()
	return true


## How many of that item are carried.
func count(id: String) -> int:
	return carried.count(id)


## Take one of that item now: its `use` runs. False if none is carried.
func take(id: String) -> bool:
	if not carried.has(id):
		return false
	carried.erase(id)
	var d: Dictionary = LM.defs.get("items", {}).get(id, {})
	LM.sound(str(d.get("sound", "heal")))
	Game.say(PlayerDoses._word("dose_taken", "%s: taken.") % str(d.get("name", id)), "good")
	Game.run_effects(d.get("use"))
	Game.changed.emit()
	return true


## The inventory screen's buttons: one for each kind of dose carried ("Take: Skin of Steel  ×2").
static func buttons(player: Player, style: HudStyle, after: Callable) -> Array:
	var out: Array = []
	var seen: Array = []
	for id in player.doses.carried:
		if seen.has(id):
			continue
		seen.append(id)
		var d: Dictionary = LM.defs.get("items", {}).get(id, {})
		var n := player.doses.count(id)
		var label := "%s: %s%s" % [str(d.get("verb", PlayerDoses._word("dose_verb", "Take"))), str(d.get("name", id)), "  ×%d" % n if n > 1 else ""]
		out.append(style.button(label, func() -> void:
			after.call()
			player.doses.take(id)))
	return out


# ------------------------------------------------------------------ the bunker's store (Profile's record)
## The bunker's doses: what comes home, and what its pharmacy sells.
static func store() -> Array:
	if not Profile.d.has("doses"):
		Profile.d["doses"] = []
	return Profile.d["doses"]


## Home alive: the doses not taken go into the store.
static func bank(list: Array) -> void:
	PlayerDoses.store().append_array(list)
	Profile.save()


## The doses that go out with that gear worn: the store's, first first, as many as can be carried. `take`: they leave
## the store.
static func out(gear: Array, take: bool) -> Array:
	var st := PlayerDoses.store()
	var go: Array = st.slice(0, mini(st.size(), Carrying.doses(gear)))
	if take:
		Profile.d["doses"] = st.slice(go.size())
	return go


static func _word(key: String, fallback: String) -> String:
	return str(LM.game.get("words", {}).get(key, fallback))
