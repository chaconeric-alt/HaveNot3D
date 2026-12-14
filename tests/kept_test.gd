extends SelfTestPart
## What a character keeps for a place (SPEC 5.33, 5.25, 4.12): a kept system's state outlives the level that set it and
## is not laid back over by the level's memory; a tally changes, crosses its lines, prints and gates an option; a
## panel's pages go and come back, each page keeping its own "once"; and the weapons check takes every gun, keeps the
## rounds, gives them back, and sends home what was left. Leaves the character, the level and the player as it found
## them. Runs after the points part, on every level.

var _said: Array = []


func run() -> void:
	Game.toast.connect(_heard)
	_kept_systems()
	_tallies()
	await _pages()
	_weapons_check()
	Game.toast.disconnect(_heard)


func _heard(text: String, kind: String) -> void:
	_said.append([text, kind])


## A system written "keep": "installation" starts where the character left it, on any level of the place.
func _kept_systems() -> void:
	var had: bool = level.data.has("systems")
	var given: Dictionary = level.data.get("systems", {})
	given["kt_valve"] = {"kind": "valve", "keep": "installation"}
	level.data["systems"] = given
	var a := LevelSystems.new(level)
	var first: String = a.state.get("kt_valve", "")
	a.set_state("kt_valve", "open")
	var held := Kept.system("kt_valve", a.place)
	var b := LevelSystems.new(level)
	b.recall({"kt_valve": "shut"})
	var on_character: bool = State.character().get("kept", {}).get(a.place, {}).get("systems", {}).get("kt_valve", "") == "open"
	say(first == "shut" and held == "open" and b.state.get("kt_valve", "") == "open" and on_character,
		"a kept system starts as the character left it (%s, then %s), on their record, and the level's memory does not undo it" % [first, b.state.get("kt_valve", "")])
	given.erase("kt_valve")
	if not had:
		level.data.erase("systems")
	Kept.record(a.place)["systems"].erase("kt_valve")


## A tally: added to and set, said by its name, crossing its line up and back down, printed and gating an option.
func _tallies() -> void:
	var had: bool = level.data.has("tallies")
	var given: Dictionary = level.data.get("tallies", {})
	given["kt_debt"] = {"name": "Test debt", "cross": [{"at": 0, "up": [{"type": "flag", "name": "kt_up"}], "down": [{"type": "flag", "name": "kt_down"}]}]}
	level.data["tallies"] = given
	_said.clear()
	Game.run_effects([{"type": "tally", "name": "kt_debt", "add": 25}])
	var up := Game.has_flag("kt_up") and not Game.has_flag("kt_down")
	var printed := Tallies.fill("owed: {tally:kt_debt}")
	var gated := Tallies.in_range({"kt_debt": [1, null]}) and not Tallies.in_range({"kt_debt": [0, 10]})
	var told := _said.any(func(s: Array) -> bool: return str(s[0]) == "Test debt: 25")
	Game.run_effects([{"type": "tally", "name": "kt_debt", "set": 0}])
	say(up and Game.has_flag("kt_down") and printed == "owed: 25" and gated and told and is_zero_approx(Kept.tally("kt_debt")),
		"a tally adds up (%s), says so, crosses its line up and back down, and gates an option by its range" % printed)
	for f in ["kt_up", "kt_down"]:
		State.flags_for(f).erase(f)
	given.erase("kt_debt")
	if not had:
		level.data.erase("tallies")
	Kept.record()["tallies"].erase("kt_debt")


## A panel's pages: "go" puts a page up and "start" brings the panel back; "once" is kept page by page; a "tally"
## range hides an option.
func _pages() -> void:
	var t := Node3D.new()
	level.add_child(t)
	t.global_position = pl.global_position
	var hud: Hud = Game.hud
	hud.repanel(t, {"kicker": "Test", "title": "A machine", "text": "Hello.", "options": [
		{"label": "Odds", "go": "odds"}, {"label": "Once", "once": true, "result": "Done."},
		{"label": "In debt", "tally": {"kt_debt": [1, null]}}],
		"pages": {"odds": {"text": "The odds.", "options": [{"label": "Back", "go": "start"}, {"label": "Once", "once": true, "result": "Done."}]}}})
	await frames(2)
	var labels := func() -> Array: return Game.interaction.offered().map(func(o: Array) -> String: return str(o[1]))
	var root_first: Array = labels.call()
	await Game.interaction.choose(1)
	var root_after: Array = labels.call()
	await Game.interaction.choose(0)
	var on_page: bool = Game.interaction.page == "odds" and Game.interaction.spec.get("text", "") == "The odds."
	var page_first: Array = labels.call()
	await Game.interaction.choose(1)
	var page_after: Array = labels.call()
	await Game.interaction.choose(0)
	var back: bool = Game.interaction.page == "" and Game.interaction.spec.get("text", "") == "Hello."
	say(root_first == ["Odds", "Once"] and root_after == ["Odds"] and on_page and page_first == ["Back", "Once"]
		and page_after == ["Back"] and back and labels.call() == ["Odds"],
		"a panel's pages go and come back, each keeping its own \"once\", and a tally range hides an option (%s, %s)" % [root_first, page_first])
	hud.close_panel()
	t.queue_free()
	await frames(2)


## The weapons check: every gun into the locker, the rounds kept; back again; and what is left goes home.
func _weapons_check() -> void:
	var was: Array = pl.weapons.duplicate()          # as it found them: the guns, the pack, the magazines, the one in hand
	var ammo0: Dictionary = pl.arms.ammo.duplicate()
	var loaded0: Dictionary = pl.arms.mags.loaded.duplicate()
	var hand0: int = pl.arms.current
	if was.is_empty():
		pl.arms.carry([str(LM.defs.get("weapons", {}).keys()[0])], ammo0)
	var guns: Array = pl.weapons.duplicate()
	var rounds: Dictionary = pl.arms.rounds_held()
	Game.run_effects([{"type": "stow", "locker": "kt_locker"}])
	var empty_handed := pl.weapons.is_empty() and Game.has_flag("stowed:kt_locker")
	var held: Array = WeaponCheck.locker("kt_locker").duplicate()
	var kept_rounds := _total(pl.arms.rounds_held()) == _total(rounds)
	Game.run_effects([{"type": "unstow", "locker": "kt_locker"}])
	var back: bool = pl.weapons.size() == guns.size() and guns.all(func(w: String) -> bool: return pl.weapons.has(w)) \
		and not Game.has_flag("stowed:kt_locker") and WeaponCheck.locker("kt_locker").is_empty()
	Game.run_effects([{"type": "stow", "locker": "kt_locker"}])
	var home: Array = WeaponCheck.collect_all()
	say(empty_handed and held.size() == guns.size() and kept_rounds and back and home.size() == guns.size()
		and WeaponCheck.locker("kt_locker").is_empty(),
		"the weapons check takes all %d guns and keeps their rounds, gives them back, and sends home what is left" % guns.size())
	State.flags_for("stowed:kt_locker").erase("stowed:kt_locker")
	Kept.record().get("stowed", {}).erase("kt_locker")
	pl.arms.carry(was, ammo0)
	pl.arms.mags.loaded = loaded0
	if not was.is_empty():
		pl.arms.equip(hand0)


static func _total(d: Dictionary) -> int:
	var n := 0
	for k in d:
		n += int(d[k])
	return n
