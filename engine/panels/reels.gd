extends PanelModule
## PanelReels - a slot machine's reels (kind "reels"; Port Liberty's casino, the design doc "Port Liberty: level spec",
## capability 12): three reel windows, the machine's whole table of odds under them (Wagers.table: what each outcome is,
## its real chance, what it pays), the player's credits, and Spin. Spin runs the panel's `play` option through the
## bridge, so its price, its odds and its effects are the option gates' and Wagers' own; the reels are only a picture
## of what was drawn: they spin a moment and stop on the outcome's `show` (three symbols), or on three that win nothing.
## `back`, if given, is a button that goes to that page of the panel (its words in `back_label`).
##
## Its data (a panel's or a page's, with "panel": "reels"): `reels` {"symbols": {id: {"text", "color", "picture"}}},
## `play` (an option: "label", "cost" or "wager", "odds" with each outcome's "show" [three symbol ids], "lose",
## "result"), `back` (a page name), `back_label`.
class_name PanelReels

const KEYS := ["reels", "play", "back", "back_label"]
const SPIN_TICKS := 12           # tenths of a second the reels spin before the last one stops

var _faces: Array = []           # three [PanelContainer, Label, TextureRect]
var _result: Label
var _credits: Label
var _spin_btn: Button
var _left := 0                   # ticks of spinning left
var _stop: Array = []            # the three symbols the reels stop on
var _said := ""                  # what the spin said, shown as the reels stop
var _now: Array = []             # the three symbols showing
var _col: VBoxContainer


func build() -> void:
	_col = VBoxContainer.new()
	_col.add_theme_constant_override("separation", 10)
	add_child(_col)
	_col.minimum_size_changed.connect(update_minimum_size)
	var intro := bridge.style.label(bridge.fill(str(spec.get("text", ""))), 18, Color(0.75, 0.95, 0.9))
	intro.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	intro.custom_minimum_size = Vector2(560, 0)
	_col.add_child(intro)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	for i in 3:
		row.add_child(_face(i))
	_col.add_child(row)
	_result = readout("result", "", 18, bridge.style.accent)
	_result.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_result.custom_minimum_size = Vector2(560, 0)
	_col.add_child(_result)
	_col.add_child(_table())
	_credits = readout("credits", "", 16, Color(0.75, 0.95, 0.9))
	_col.add_child(_credits)
	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override("separation", 10)
	var play: Dictionary = spec.get("play", {})
	_spin_btn = button("spin", "%s   [%s]" % [str(play.get("label", "Spin")), Wagers.label(play)], _spin)
	buttons.add_child(_spin_btn)
	if spec.has("back"):
		buttons.add_child(button("back", str(spec.get("back_label", "Back")), func() -> void: bridge.go(str(spec["back"]))))
	_col.add_child(buttons)
	_show(_symbols().slice(0, 3))


func _get_minimum_size() -> Vector2:
	return Vector2(0, _col.get_combined_minimum_size().y) if _col != null else Vector2.ZERO


func _face(i: int) -> PanelContainer:
	var box := PanelContainer.new()
	box.name = "Reel%d" % i
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.96, 0.93, 0.86)
	sb.border_color = Color(0.85, 0.65, 0.25)
	sb.set_border_width_all(3)
	sb.set_corner_radius_all(6)
	box.add_theme_stylebox_override("panel", sb)
	box.custom_minimum_size = Vector2(140, 120)
	var pic := TextureRect.new()
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pic.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	pic.custom_minimum_size = Vector2(110, 90)
	box.add_child(pic)
	var l := readout("reel%d" % i, "", 30, Color.BLACK)
	l.remove_theme_color_override("font_shadow_color")
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	box.add_child(l)
	_faces.append([box, l, pic])
	return box


## The whole table, before anything is wagered: each outcome, its real chance, what it pays.
func _table() -> GridContainer:
	var g := GridContainer.new()
	g.columns = 3
	g.add_theme_constant_override("h_separation", 24)
	var dim := Color(0.6, 0.8, 0.78)
	for row in Wagers.table(spec.get("play", {})):
		for c in 3:
			g.add_child(bridge.style.label(str(row[c]), 15, Color(0.9, 0.85, 0.6) if c == 2 else dim))
	return g


func _symbols() -> Array:
	var s: Array = (spec.get("reels", {}) as Dictionary).get("symbols", {}).keys()
	return s if not s.is_empty() else ["?"]


## The reels show these three symbols.
func _show(ids: Array) -> void:
	var syms: Dictionary = (spec.get("reels", {}) as Dictionary).get("symbols", {})
	_now = [str(ids[0 % ids.size()]), str(ids[1 % ids.size()]), str(ids[2 % ids.size()])]
	for i in 3:
		var sym: Dictionary = syms.get(str(ids[i % ids.size()]), {})
		var f: Array = _faces[i]
		var tex: Texture2D = PanelPicture.texture(str(sym["picture"])) if sym.has("picture") else null
		(f[2] as TextureRect).texture = tex
		(f[1] as Label).text = "" if tex != null else str(sym.get("text", ids[i % ids.size()]))
		(f[1] as Label).add_theme_color_override("font_color", LM.col(sym.get("color"), Color.BLACK))


func refresh() -> void:
	if _credits != null:
		_credits.text = "%d cr" % Game.credits


## Ten times a second: the reels spin, then stop one by one, left first.
func tick() -> void:
	refresh()
	if _left <= 0:
		return
	_left -= 1
	var now: Array = []
	var syms := _symbols()
	for i in 3:
		var stopped := _left <= (2 - i) * 3
		now.append(_stop[i] if stopped else syms[randi() % syms.size()])     # randi: only how it looks
	_show(now)
	if _left == 0:
		_landed()


func _landed() -> void:
	_show(_stop)
	_result.text = _said
	_spin_btn.disabled = false


func _spin() -> void:
	if _left > 0:
		return
	_spin_btn.disabled = true
	_result.text = ""
	var r: Dictionary = await bridge.act(spec.get("play", {}), "spin")
	if not r.get("done", false):
		_spin_btn.disabled = false
		return
	_said = bridge.fill(str(r.get("text", "")))
	_stop = stops()
	_left = 1 if Debug.quick_hacks else SPIN_TICKS
	if _left == 1:
		tick()


## What the reels stop on: the outcome drawn's three symbols, or three that win nothing.
func stops() -> Array:
	var show: Array = Wagers.last.get("show", [])
	if show.size() == 3:
		return show
	var syms := _symbols()
	var wins: Array = []
	for e in (spec.get("play", {}) as Dictionary).get("odds", []):
		wins.append(e.get("show", []))
	for tries in 20:
		var three := [syms[randi() % syms.size()], syms[randi() % syms.size()], syms[randi() % syms.size()]]
		if not wins.has(three) and not (three[0] == three[1] and three[1] == three[2]):
			return three
	return [syms[0], syms[min(1, syms.size() - 1)], syms[0]]


## The symbols the reels show now (the self-test).
func showing() -> Array:
	return _now.duplicate()


## Are the reels still spinning (the self-test waits)?
func spinning() -> bool:
	return _left > 0


func say(text: String, working := "") -> void:
	if _result != null:
		_result.text = working if working != "" else text


## The self-test's pick by label: Spin, or Back.
func choose_label(label: String) -> bool:
	if str(spec.get("play", {}).get("label", "Spin")).begins_with(label):
		return press("spin")
	if label.begins_with(str(spec.get("back_label", "Back"))):
		return press("back")
	return false
