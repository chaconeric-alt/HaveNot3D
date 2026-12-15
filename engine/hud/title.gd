extends RefCounted
## HudTitle - the title screen and its Utilities, drawn in HudScreens' box (Eric, 15 Dec: "Let's simplify the first
## screen!"). The first screen: Restore from save and New game, Easy, and the game's own sections (game.json
## "title_screen": a heading and its places, each a label and what it starts: a level, an installation by its id, or a
## generated place, made at the threat level chosen where its generator makes them at one), then the Utilities button.
## Utilities holds the rest: the display settings and the alternative looks, the threat level for generated places,
## the levels of the game's "menu" and the generators' places that the sections leave out, the benchmark, and the
## controls. A game with no "title_screen" shows all of it on the first screen.
class_name HudTitle

var screens: HudScreens
var threat := 0             # the threat level chosen for generated places (Threat; 0: the highest the world has opened)


func _init(s: HudScreens) -> void:
	screens = s


func title() -> void:
	_open(Color(0, 0, 0, 0.78))
	var g: Dictionary = LM.game
	var box := screens.box
	box.add_child(screens.style.label(str(g.get("title", "maze3d")).to_upper(), 84, screens.style.accent))
	var tag := screens.style.label(g.get("tagline", ""), 20, Color(0.9, 0.9, 0.85))
	tag.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(tag)
	box.add_child(_save_row())
	var settings := HudSettings.new(screens.style)
	box.add_child(settings.easy_button(g.get("easy", {})))
	var ts: Dictionary = g.get("title_screen", {})
	if ts.is_empty():                                # (no sections: everything here, as it always was)
		_rest(settings)
		return
	for sec in ts.get("sections", []):
		_section(sec)
	box.add_child(screens.style.label("", 4, Color.WHITE))
	box.add_child(screens.style.button(str(ts.get("utilities", "Utilities")), utilities))


## Everything the first screen leaves out, and the way back to it.
func utilities() -> void:
	_open(Color(0, 0, 0, 0.82))
	var ts: Dictionary = LM.game.get("title_screen", {})
	screens.box.add_child(screens.style.label(str(ts.get("utilities_title", "UTILITIES")), 44, screens.style.accent))
	screens.box.add_child(screens.style.button(str(ts.get("back", "Back to the title")), title, true))
	_rest(HudSettings.new(screens.style))
	screens.box.add_child(screens.style.button(str(ts.get("back", "Back to the title")), title))


func _open(shade: Color) -> void:
	screens.clear()
	screens.overlay.visible = true
	screens.overlay.color = shade


## The settings, the levels and generated places not in the title's sections (all of them, with none), the benchmark
## and the controls.
func _rest(settings: HudSettings) -> void:
	var g: Dictionary = LM.game
	var box := screens.box
	var shown := _in_sections()
	box.add_child(settings.shadows_button())
	box.add_child(settings.culling_button())
	for id in g.get("looks", {}):
		box.add_child(settings.look_button(id, g["looks"][id]))
	box.add_child(screens.style.label("", 8, Color.WHITE))
	var levels: Array = g.get("menu", LM.levels.keys()).filter(func(id: String) -> bool: return not shown.has(id))
	if not levels.is_empty() and not shown.is_empty():
		box.add_child(screens.style.label(str(g.get("title_screen", {}).get("levels_title", "OTHER LEVELS")), 14, Color(0.7, 0.75, 0.75)))
	var grid := _grid(1 if shown.is_empty() else 2)
	for id in levels:
		_place(grid, _label_of(id, {}), id, shown.is_empty())
	for gid in LM.generators:
		_generator_grid(gid, shown)
	box.add_child(screens.style.label("", 8, Color.WHITE))
	_bench_buttons(g.get("bench", {}))
	box.add_child(screens.style.label("WASD move · mouse look · click fire · Shift dash · Space jump\nE use · right mouse zoom · 1-9 / wheel weapons · F lamp · Tab map · Esc pause · F9 save · F10 load · F4 speed\nEasy mode: E also names what you look at · P then writes an image prompt for it (console and clipboard)", 15, Color(0.7, 0.75, 0.75)))


## The first screen's places, section by section: [label, what it starts] (the self-test checks that each starts
## something there is).
func places() -> Array:
	var out: Array = []
	for sec in LM.game.get("title_screen", {}).get("sections", []):
		for p in sec.get("places", []):
			out.append([_label_of(str(p.get("start", "")), p), _start_of(str(p.get("start", "")))])
	return out


## A section of the first screen: its heading, and its places three across.
func _section(sec: Dictionary) -> void:
	screens.box.add_child(screens.style.label(str(sec.get("title", "")), 14, Color(0.7, 0.75, 0.75)))
	var grid := _grid(3)
	for p in sec.get("places", []):
		_place(grid, _label_of(str(p.get("start", "")), p), str(p.get("start", "")), false)


## What the sections start, as named in them (a generated place without its threat level).
func _in_sections() -> Dictionary:
	var out := {}
	for sec in LM.game.get("title_screen", {}).get("sections", []):
		for p in sec.get("places", []):
			out[GeneratedPlaces.base(str(p.get("start", "")))] = true
	return out


## A place's words on its button: the section's label, else its name (an installation's, a level's, a generated
## place's); a generated place made at a threat level says which, when there is more than one to choose from.
func _label_of(id: String, p: Dictionary) -> String:
	var label := str(p.get("label", ""))
	if id.begins_with("gen:"):
		if label == "":
			label = GeneratedPlaces.label_of(id, "Mixed")
		if Threat.opened() > 1 and _start_of(id) != id:
			label += ", " + str(LM.game.get("threat", {}).get("label", "threat %d")) % _level()
		return label
	if label != "":
		return label
	if Installations.has(id):
		return Installations.name_of(id)
	return LM.levels.get(id, {}).get("name", id)


## What a place starts: an installation by its first way in, a generated place at the threat level chosen.
func _start_of(id: String) -> String:
	if Installations.has(id):
		return Installations.start_of(id)
	if id.begins_with("gen:"):
		return GeneratedPlaces.at_threat(id, _level())
	return id


func _level() -> int:
	return threat if threat > 0 and threat <= Threat.opened() else Threat.opened()


func _grid(columns: int) -> GridContainer:
	var grid := GridContainer.new()
	grid.columns = columns
	grid.add_theme_constant_override("h_separation", 8)
	grid.add_theme_constant_override("v_separation", 6)
	screens.box.add_child(grid)
	return grid


func _place(grid: GridContainer, label: String, id: String, big: bool) -> void:
	var home: bool = LM.levels.get(id, {}).get("home", false)
	var target := _start_of(id)
	var bt := screens.style.button(("⌂  " if home else "▸  ") + label, func(): screens.hud.start_requested.emit(target), big)
	if not big:
		bt.add_theme_font_size_override("font_size", 16)
	bt.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grid.add_child(bt)


## A generator's places (GeneratedPlaces) that the sections leave out, under its heading; with the threat levels to
## choose from above them when it makes its places at one and more than one is open.
func _generator_grid(gid: String, shown: Dictionary) -> void:
	var offer := GeneratedPlaces.of(gid, "RANDOM INSTALLATIONS", "Mixed", _level())
	var places: Array = offer["places"].filter(func(p: Array) -> bool: return not shown.has(GeneratedPlaces.base(str(p[1]))))
	if offer.get("threat", false) and Threat.opened() > 1:
		screens.box.add_child(screens.style.label(str(LM.game.get("threat", {}).get("choose", "THREAT LEVEL FOR %s" % offer["title"])), 14, Color(0.7, 0.75, 0.75)))
		screens.box.add_child(_threat_row())
	if places.is_empty():
		return
	screens.box.add_child(screens.style.label(offer["title"], 14, Color(0.7, 0.75, 0.75)))
	var grid := _grid(3)
	for p in places:
		_place(grid, str(p[0]), GeneratedPlaces.base(str(p[1])), false)


## A button for each threat level the world has opened (Threat), the one chosen marked; choosing one shows the
## screen again with the places at that level.
func _threat_row() -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 6)
	var now := _level()
	var again := utilities if not LM.game.get("title_screen", {}).is_empty() else title
	for n in range(1, Threat.opened() + 1):
		var bt := screens.style.button(("● " if n == now else "") + str(LM.game.get("threat", {}).get("label", "threat %d")) % n, func():
			threat = n
			again.call())
		bt.add_theme_font_size_override("font_size", 15)
		row.add_child(bt)
	return row


## Benchmark and Diagnose (Bench), each saying about how long it takes: a run's measured seconds, its warm-up and
## about four seconds to build the level (a minute or so a scene for the benchmark).
func _bench_buttons(bench: Dictionary) -> void:
	var n: int = bench.get("scenes", []).size()
	if n == 0:
		return
	var mins := ceili(n * (float(bench.get("seconds", Bench.SECONDS)) + Bench.WARM + 12.0) / 60.0)
	screens.box.add_child(screens.style.button("Benchmark: measure how fast the game runs on this computer (about %d minutes; your save is not touched)" % mins, func(): screens.hud.bench_requested.emit(false)))
	var d: Dictionary = bench.get("diagnose", {})
	var runs: int = d.get("levels", []).size() * BenchTrials.ALL.size()
	if runs > 0:
		mins = ceili(runs * (float(d.get("seconds", Bench.SECONDS)) + Bench.WARM + 4.0) / 60.0)
		screens.box.add_child(screens.style.button("Diagnose: find what limits the speed on this computer (about %d minutes; your save is not touched)" % mins, func(): screens.hud.bench_requested.emit(true)))


## Restore from save, saying where it comes back to, and New game. A new game replaces the saved world, so when there
## is one it asks for a second press.
func _save_row() -> HBoxContainer:
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 8)
	var w: Dictionary = State.saved()
	var place := _saved_place(w)
	var rb := screens.style.button("Restore from save" + ("   (%s)" % place if place != "" else ""), func(): screens.hud.restore_requested.emit(), place != "")
	rb.disabled = place == ""
	rb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(rb)
	var nb := screens.style.button("New game", func(): pass)
	var asked := [w.is_empty()]                      # (an array, so the press below can change it)
	nb.pressed.connect(func():
		if asked[0]:
			screens.hud.new_game_requested.emit()
		else:
			asked[0] = true
			nb.text = "New game: press again to replace the saved world")
	row.add_child(nb)
	return row


## Where a saved world comes back to, in words: the level it was saved in, or the bunker; "" with nothing saved.
func _saved_place(w: Dictionary) -> String:
	if w.is_empty():
		return ""
	var at: Dictionary = w.get("run", {}).get("where", {})
	var id: String = at.get("id", LM.home_level())
	if id == "":
		return ""
	var name: String = LM.levels.get(id, {}).get("name", id)
	if id.begins_with("gen:"):
		name = "a random installation: " + GeneratedPlaces.name_of(id, "Mixed")
	return "%s, day %d" % [name, int(w.get("world", {}).get("day", 0))]
