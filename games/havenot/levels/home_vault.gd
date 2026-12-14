extends RefCounted
## What the bunker's test asks of the vault (HomeVault; Profile.taking, pack_out; Eric, 13 Dec: everything found in a
## list, to take along). With a curio (the Null Sphere), two trophies (Employees of the Century) and circuit boards kept:
##   - the list groups them: curios, trophies, salvage;
##   - "take one" takes no more than are kept, and no more than the pack holds (the game's limits on);
##   - setting out, what was chosen leaves the vault (and a trophy the case) for the pack, and the choice is spent;
##   - home again unused, it goes back in, and pays nothing;
##   - the trophy case opens it, and its first line takes one.
## The bunker's store, the haul and the credits are put back as they were.

var t: SelfTestPart
var hm: Home


func _init(part: SelfTestPart) -> void:
	t = part
	hm = t.level.home


func run() -> void:
	var was_salvage: Dictionary = Profile.d["salvage"].duplicate()
	var was_trophies: Array = Profile.d["trophies"].duplicate()
	var was_credits := int(Profile.d["credits"])
	var was_load: Dictionary = Profile.load_of().duplicate(true)
	var was_haul: Dictionary = Game.haul.duplicate()
	var was_record: Dictionary = Profile.record().duplicate(true)       # banking counts a run
	Profile.d["salvage"] = {"null_sphere": 1, "statuette": 2, "circuit": 30}
	Profile.d["trophies"] = ["statuette", "statuette"]
	Profile.load_of().erase("take")
	var gs: Array = hm.vault.groups()
	var names: Array = gs.map(func(g: Array) -> String: return str(g[0]))
	t.say(names == ["curios", "trophies", "salvage"] and gs[1][1] == ["statuette"], "the vault lists what is kept by group: %s" % [names])
	_choosing()
	_out_and_back()
	await _panel()
	Profile.d["salvage"] = was_salvage
	Profile.d["trophies"] = was_trophies
	Profile.d["credits"] = was_credits
	Profile.record().merge(was_record, true)
	Profile.record()["load"] = was_load
	Game.haul.clear()
	Game.haul.merge(was_haul)


func _choosing() -> void:
	var v: HomeVault = hm.vault
	var two := v.take_one("statuette") and v.take_one("statuette")
	t.say(two and not v.take_one("statuette") and Profile.taking().get("statuette") == 2, "  \"take one\" takes the two trophies kept, and no third")
	Debug.carry_anything = false                     # the game's own limits
	var cap := Carrying.capacity(Profile.worn())
	var n := 0
	while v.take_one("circuit"):
		n += 1
	t.say(n > 0 and v.bulk_taken() <= cap and v.bulk_taken() + Carrying.bulk("circuit") > cap,
		"  and no more than the pack holds: %d circuit boards beside them fill it (bulk %d of %d)" % [n, v.bulk_taken(), cap])
	Debug.carry_anything = true
	Profile.set_taking("circuit", 2)


func _out_and_back() -> void:
	Game.haul.clear()
	Profile.pack_out()
	t.say(int(Game.haul.get("statuette", 0)) == 2 and int(Game.haul.get("circuit", 0)) == 2 and Profile.count("statuette") == 0
		and Profile.count("circuit") == 28 and not Profile.d["trophies"].has("statuette") and Profile.taking().is_empty(),
		"setting out, they leave the vault and the case for the pack, and the choice is spent (pack: %s)" % [Game.haul])
	var credits := int(Profile.d["credits"])
	Profile.bank(0, [], 0.0, Game.haul.duplicate())
	t.say(Profile.count("statuette") == 2 and Profile.count("circuit") == 30 and Profile.d["trophies"].count("statuette") == 2
		and int(Profile.d["credits"]) == credits, "  home again unused, they go back in, and pay nothing (%d cr as before)" % int(Profile.d["credits"]))


func _panel() -> void:
	Profile.load_of().erase("take")
	hm.use_prop(null, "trophy")
	await t.frames(2)
	var host: HudPanels = Game.hud.panel_host()
	host.press(1)                                    # the first line: take the curio
	await t.frames(2)
	t.say(Game.hud.in_panel() and Profile.taking().get("null_sphere") == 1, "the trophy case opens the vault, and its first line takes the Null Sphere (%s)" % [Profile.taking()])
	Game.hud.close_panel()
