extends RefCounted
## HudLog - the log screen (L, or from the pause screen): the run's log (RunLog), the newest at the bottom and scrolled
## to it, each entry stamped with the time into the run, who said it (a monster's name, a panel's title, "You") in
## colour, and what. The world waits while it is open, as on the inventory and the key ring (Eric's playtesters, 12
## Dec: to read back what the creatures said without being distracted during battle).
class_name HudLog

const SHOWN := 150                 # the most recent entries shown
const SIZE := 17                   # its lettering
const COLOURS := {"said": Color(1.0, 0.62, 0.42), "you": Color(0.45, 0.9, 1.0), "warn": Color(1.0, 0.78, 0.3),
	"bad": Color(1.0, 0.42, 0.38), "good": Color(0.55, 1.0, 0.55), "event": Color(0.66, 0.7, 0.72)}


static func draw(s: HudScreens) -> void:
	s.clear()
	s.overlay.color = Color(0, 0, 0, 0.84)
	s.overlay.visible = true
	var w: Dictionary = LM.game.get("words", {})
	s.box.add_child(s.style.label(str(w.get("log_title", "LOG")), 44, s.style.accent))
	var entries: Array = Game.run_log.entries
	if entries.is_empty():
		s.box.add_child(s.style.label(str(w.get("log_none", "Nothing said or done yet on this expedition.")), 18, Color.WHITE))
	for e in entries.slice(maxi(0, entries.size() - SHOWN)):
		s.box.add_child(entry(e, s.style))
	var note := s.style.label(str(w.get("log_note", "What monsters and machines said, what you chose, the messages, "
		+ "and what died, since you set out. The newest is at the bottom.")), 15, Color(0.7, 0.75, 0.75))
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	s.box.add_child(note)
	s.box.add_child(s.style.button(str(w.get("log_back", "Back   (L or Esc)")), s.hud.begin_play, true))
	s.fit.to_bottom()


## One entry: its time, who in their colour, and the words (wrapped).
static func entry(e: Dictionary, style: HudStyle) -> RichTextLabel:
	var r := RichTextLabel.new()
	r.bbcode_enabled = true
	r.fit_content = true
	r.scroll_active = false
	r.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	r.add_theme_font_override("normal_font", style.font)
	r.add_theme_font_size_override("normal_font_size", SIZE)
	r.add_theme_color_override("default_color", COLOURS.get(str(e["kind"]), Color.WHITE) if str(e["who"]) == "" else Color.WHITE)
	var at := int(e["at"])
	var text := "[color=#8a9396][%02d:%02d][/color]  " % [at / 60, at % 60]
	if str(e["who"]) != "":
		text += "[color=#%s]%s:[/color]  " % [COLOURS.get(str(e["kind"]), COLOURS["said"]).to_html(false), _plain(str(e["who"]))]
	text += _plain(str(e["text"]))
	if int(e["n"]) > 1:
		text += "[color=#8a9396]   ×%d[/color]" % int(e["n"])
	r.text = text
	return r


## Words with their square brackets made safe for BBCode.
static func _plain(t: String) -> String:
	return t.replace("[", "[lb]")
