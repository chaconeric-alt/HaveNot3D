extends SelfTestPart
## The run's log (RunLog; the log screen, L; Eric's playtesters, 12 Dec: "a log of what was said ... relate who said it
## ... also report other events"). A message on the screen is written in it with its kind; the same one again soon
## after is counted on the last, not written twice; a monster's words in the air are written under its name; a panel's
## words under its title, the option chosen as "You", and the answer under the title again; a monster the player kills
## is written as an event that says so, and the level entered has its heading. L opens the log screen, its newest entry at the bottom with who said it, and L
## shuts it again. Near the end of the standard parts: it waits frames, and a monster is made and killed.


func run() -> void:
	var lg: RunLog = Game.run_log
	Game.say("Log test: a message", "warn")
	var e: Dictionary = lg.entries[-1]
	var count := lg.entries.size()
	Game.say("Log test: a message", "warn")
	say(e["text"] == "Log test: a message" and e["kind"] == "warn" and e["who"] == "" and lg.entries.size() == count
		and int(lg.entries[-1]["n"]) == 2, "a message on the screen goes in the run's log with its kind, and again soon after is counted, not written twice (%s)" % RunLog.line(lg.entries[-1]))
	var heading := "— %s —" % str(level.data.get("name", ""))
	say(lg.entries.any(func(x: Dictionary) -> bool: return x["kind"] == "event" and x["text"] == heading),
		"the level entered has its heading in the log (%s)" % heading)
	var m := level.spawn_thing({"actor": "nurse_bot"}, level.cell_of(pl.global_position)) as Actor
	await frames(2)
	m.speak("LOG TEST LINE", Color.WHITE)
	e = lg.entries[-1]
	say(e["who"] == m.display_name() and e["text"] == "LOG TEST LINE" and e["kind"] == "said",
		"a monster's words in the air go in the log under its name (%s)" % RunLog.line(e))
	await _panel(lg)
	m.hurt(m.hp * 10.0 + 10000.0, {"type": "physical", "by": pl})
	await frames(3)
	var died := lg.entries.filter(func(x: Dictionary) -> bool: return x["kind"] == "event" and str(x["text"]).begins_with(m.display_name()))
	say(not died.is_empty() and str(died[-1]["text"]).ends_with("by you"), "a monster the player kills goes in the log, and says so (%s)" % (
		RunLog.line(died[-1]) if not died.is_empty() else "none"))
	await _screen(m.display_name())


## A panel made for the test: its words under its title, the option as "You", the answer under the title.
func _panel(lg: RunLog) -> void:
	Game.hud.open_panel(null, {"title": "LOG TEST PANEL", "text": "It says something.", "options": [{"label": "Ask it", "result": "It answers."}]})
	await frames(1)
	var opened: Dictionary = lg.entries[-1]
	await Game.interaction.choose(0)
	var last: Array = lg.entries.slice(lg.entries.size() - 2)
	Game.hud.close_panel()
	Game.hud.begin_play()
	await frames(1)
	say(opened["who"] == "LOG TEST PANEL" and opened["text"] == "It says something." and last[0]["who"] == "You"
		and last[0]["text"] == "Ask it" and last[1]["who"] == "LOG TEST PANEL" and last[1]["text"] == "It answers.",
		"a panel's words go in the log under its title, the option chosen as You and its answer under the title (%s / %s / %s)" % [
			RunLog.line(opened), RunLog.line(last[0]), RunLog.line(last[1])])


## L opens the log screen, the newest entry at the bottom and in view, with who said it; L shuts it.
func _screen(name: String) -> void:
	Game.hud.begin_play()
	await _press(KEY_L)
	var fit: HudFit = Game.hud.menu_fit()
	var rows: Array = []
	if fit != null:
		await frames(2)
		rows = fit.scroll.get_child(0).get_children().filter(func(n: Node) -> bool: return n is RichTextLabel)
	var bar: VScrollBar = fit.scroll.get_v_scroll_bar() if fit != null else null
	var at_bottom: bool = bar != null and (bar.max_value <= bar.page or fit.scroll.scroll_vertical >= int(bar.max_value - bar.page) - 2)
	var named := rows.any(func(r: RichTextLabel) -> bool: return r.get_parsed_text().contains(name + ":"))
	await _press(KEY_L)
	say(fit != null and rows.size() > 3 and named and at_bottom and Game.hud.menu_fit() == null and not get_tree().paused,
		"L opens the log screen, scrolled to its newest entry, each with who said it, and L shuts it (%d entries)" % rows.size())


func _press(key: Key) -> void:
	for down in [true, false]:
		var ev := InputEventKey.new()
		ev.keycode = key
		ev.physical_keycode = key
		ev.pressed = down
		Input.parse_input_event(ev)
		await frames(2)
