extends SelfTestPart
## Menus: the title, pause, inventory, weapons, controls and end screens and a panel with many options, shown on the shortest
## screen the game has. Then the Controls screen names every action's key, and M turns the sound off and on.
## Each must sit inside the window, and every button must be reachable: on screen as it is, or scrolled to (HudFit). A
## menu that runs off the bottom of the window with no way to scroll fails here.
##
## The HUD is drawn on a canvas at least 1600 x 900 that is scaled to the window (project settings: stretch mode
## canvas_items, aspect expand), so a 16:9 window gives the least room: 1600 x 900 whatever its size in pixels.

const SMALL := Vector2i(1280, 720)
const OPTIONS := 24          # a panel with more options than the small window can show at once


func run() -> void:
	var win: Window = get_tree().root
	var was := win.size
	win.size = SMALL
	await frames(2)
	var hud: Hud = Game.hud
	var many: Array = []
	for i in OPTIONS:
		many.append({"label": "Option %d" % (i + 1), "do": func(): pass})
	for what in ["title", "utilities", "pause", "inventory", "weapons", "controls", "end", "panel"]:
		match what:
			"title":
				hud.show_title()
			"utilities":
				hud.show_utilities()
			"pause":
				hud.show_pause()
			"inventory":
				hud.show_inventory()
			"weapons":                               # the guns carried side by side (none carried: an empty table)
				hud.show_weapons()
			"controls":
				hud.show_controls()
			"end":
				hud.show_end({"title": "Out", "text": "How it went."})
			"panel":
				hud.begin_play()
				hud.repanel(null, {"kicker": "Test", "title": "Many options", "text": "A panel with more options than fit.", "options": many})
		await frames(3)
		await _check(hud.menu_fit(), what, win)
		if what == "panel":
			hud.close_panel()
	await _title_screen(hud)
	await _keys_and_sound(hud)
	hud.begin_play()
	win.size = was
	await frames(2)


## The title screen (Eric, 15 Dec: "Let's simplify the first screen!"): with the game's sections, the first screen is
## Restore and New game, Easy, the sections' places and Utilities, and each place starts a level, an installation or a
## generated place there is; Utilities has a button for every level of the game's menu the sections leave out.
func _title_screen(hud: Hud) -> void:
	var ts: Dictionary = LM.game.get("title_screen", {})
	if ts.is_empty():
		return
	var places: Array = HudTitle.new(null).places()
	var wrong: Array = places.filter(func(p: Array) -> bool: return str(p[0]) == "" or not _starts(str(p[1])))
	hud.show_title()
	await frames(2)
	var first: Array = []
	_buttons(hud.menu_fit().scroll.get_child(0), first)
	hud.show_utilities()
	await frames(2)
	var util: Array = []
	_buttons(hud.menu_fit().scroll.get_child(0), util)
	var texts: Array = util.map(func(b: Button) -> String: return b.text)
	var on_first: Array = ts.get("sections", []).reduce(func(acc: Array, sec: Dictionary) -> Array:
		return acc + sec.get("places", []).map(func(p: Dictionary) -> String: return str(p.get("start", ""))), [])
	var missing: Array = LM.game.get("menu", []).filter(func(id: String) -> bool:
		var name: String = Installations.name_of(id) if Installations.has(id) else str(LM.levels.get(id, {}).get("name", id))
		return not on_first.has(id) and not texts.any(func(t: String) -> bool: return t.ends_with(name)))
	say(wrong.is_empty() and first.size() == places.size() + 4 and missing.is_empty(),
		"the title screen is Restore, New game, Easy, %d places in %d sections and Utilities (%d buttons), each place something there is%s; Utilities has the other %d levels%s" % [
		places.size(), ts.get("sections", []).size(), first.size(), "" if wrong.is_empty() else " (not: %s)" % [wrong],
		LM.game.get("menu", []).size() - on_first.filter(func(id: String) -> bool: return LM.game.get("menu", []).has(id)).size(),
		"" if missing.is_empty() else " (not: %s)" % [missing]])


## Does a title screen's place start something there is: a level (at a way in), or a generated place its generator offers?
func _starts(t: String) -> bool:
	if t.begins_with("gen:"):
		return LM.generators.has(t.substr(4).split(":")[0]) and GeneratedPlaces.label_of(GeneratedPlaces.base(t), "Mixed") != ""
	return LM.levels.has(t.split("@")[0])


## The Controls screen names the keys of every action the game defines (easy mode's only when it is on); M, pressed,
## turns the sound off in play and on again from the pause screen, whose Sound button says which.
func _keys_and_sound(hud: Hud) -> void:
	hud.show_controls()
	await frames(2)
	var text := " ".join(_texts(hud.menu_fit().scroll, []))
	var missing: Array = []
	for a in MainKeys.KEYS:
		for k in MainKeys.names(a):
			var word := RegEx.create_from_string("\\b%s\\b" % k)
			if (a != "image_prompt" or Game.easy) and word.search(text) == null and not missing.has(a):
				missing.append(a)
	say(missing.is_empty(), "the Controls screen names the keys of every action%s" % ("" if missing.is_empty() else ": not %s" % [missing]))
	var was := Game.muted
	hud.begin_play()
	await _press(KEY_M)
	var off := Game.muted != was and AudioServer.is_bus_mute(0) == Game.muted
	hud.show_pause()
	await _press(KEY_M)
	var says: Array = []
	_buttons(hud.menu_fit().scroll.get_child(0), says)
	says = says.filter(func(b: Button) -> bool: return b.text.begins_with("Sound:"))
	say(off and Game.muted == was and AudioServer.is_bus_mute(0) == was and says.size() == 1
		and says[0].text.begins_with("Sound: off" if was else "Sound: on"),
		"M turns the sound off in play and on again from the pause screen, and its Sound button says which")
	Game.set_muted(was)


func _press(key: Key) -> void:
	for down in [true, false]:
		var ev := InputEventKey.new()
		ev.keycode = key
		ev.physical_keycode = key
		ev.pressed = down
		Input.parse_input_event(ev)
		await frames(2)


func _texts(n: Node, into: Array) -> Array:
	if n is Label:
		into.append(n.text)
	for c in n.get_children():
		_texts(c, into)
	return into


## Is the frame inside the window, and can every button in it be brought into view?
func _check(fit: HudFit, what: String, win: Window) -> void:
	if fit == null:
		say(false, "the %s menu shows on a 16:9 window (nothing showing)" % what)
		return
	var view := fit.get_viewport_rect()
	var inside := view.grow(0.5).encloses(fit.scroll.get_global_rect())
	var buttons: Array = []
	_buttons(fit.scroll.get_child(0), buttons)
	var lost := 0
	for b in buttons:
		fit.scroll.ensure_control_visible(b)
		await frames(1)
		if not fit.scroll.get_global_rect().grow(1.0).encloses(b.get_global_rect()):
			lost += 1
	fit.to_top()
	say(inside and lost == 0 and not buttons.is_empty(), "the %s menu fits a 16:9 window (%dx%d; %d buttons, %s%s)" % [what, view.size.x, view.size.y, buttons.size(),
		"all on screen" if fit.fits() else "scrolls to every one", "" if lost == 0 else "; %d out of reach" % lost])


func _buttons(n: Node, into: Array) -> void:
	for c in n.get_children():
		if c is Button and c.is_visible_in_tree():
			into.append(c)
		_buttons(c, into)
