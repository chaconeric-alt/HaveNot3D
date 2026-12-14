extends PanelModule
## PanelClaw - a claw machine seen from above (kind "claw"; Port Liberty's prize arcade, the design doc "Port Liberty:
## level spec", capability 11): the cabinet's real goods, where they lie on its grid (ClawCabinet), and the claw over
## one cell of it. The arrows move the claw a cell at a time on its two axes; Drop runs the panel's `drop` option
## through the bridge (its price is the option gates') with the `claw` effect at that cell, which grips or does not by
## how far off the claw is and what the good allows, the same every time for the same aim. What it did is shown under
## the grid. The panel's own options (a recovered key, a repair: the `release` effect) are buttons under it.
##
## Its data (a `use`'s, with "panel": "claw"): `drop` (an option: "label", "cost"), `claw` {"won", "slip", "miss",
## "over", "empty"} (its words: "%s" is the good's name), the usual `options`.
class_name PanelClaw

const KEYS := ["drop", "claw"]

var _at := Vector2i.ZERO         # the cell the claw is over
var _cells: Array = []           # [row][column] -> [PanelContainer, Label]
var _over: Label
var _result: Label
var _opts: HBoxContainer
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
	_col.add_child(_grid())
	_over = readout("over", "", 17, Color(0.9, 0.85, 0.6))
	_col.add_child(_over)
	_result = readout("result", "", 18, bridge.style.accent)
	_result.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_result.custom_minimum_size = Vector2(560, 0)
	_col.add_child(_result)
	var moves := HBoxContainer.new()
	moves.add_theme_constant_override("separation", 8)
	for m in [["left", "◀", Vector2i(-1, 0)], ["right", "▶", Vector2i(1, 0)], ["back", "▲", Vector2i(0, -1)], ["front", "▼", Vector2i(0, 1)]]:
		moves.add_child(button(m[0], m[1], _move.bind(m[2])))
	var drop: Dictionary = spec.get("drop", {})
	var price := Wagers.label(drop)
	moves.add_child(button("drop", str(drop.get("label", "Drop")) + ("   [%s]" % price if price != "" else ""), _drop))
	_col.add_child(moves)
	_opts = HBoxContainer.new()
	_opts.add_theme_constant_override("separation", 10)
	_col.add_child(_opts)
	refresh()


func _get_minimum_size() -> Vector2:
	return Vector2(0, _col.get_combined_minimum_size().y) if _col != null else Vector2.ZERO


func _cabinet() -> Prop:
	var t: Node = bridge.thing()
	return t as Prop if t is Prop and is_instance_valid(t) else null


func _size() -> Vector2i:
	var pr := _cabinet()
	return ClawCabinet.grid(pr) if pr != null else Vector2i(6, 4)


func _grid() -> GridContainer:
	var n := _size()
	var g := GridContainer.new()
	g.columns = n.x
	g.add_theme_constant_override("h_separation", 4)
	g.add_theme_constant_override("v_separation", 4)
	for y in n.y:
		var row: Array = []
		for x in n.x:
			var box := PanelContainer.new()
			box.custom_minimum_size = Vector2(86, 52)
			var l := bridge.style.label("", 13, Color(0.95, 0.95, 0.9))
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
			l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			box.add_child(l)
			g.add_child(box)
			row.append([box, l])
		_cells.append(row)
	return g


## The goods by the cell they lie in: Vector2i -> the good.
func _goods() -> Dictionary:
	var out := {}
	var pr := _cabinet()
	if pr == null:
		return out
	for pk in ClawCabinet.goods(pr):
		var c := ClawCabinet.cell_of(pr, pk)
		out[Vector2i(floori(c.x), floori(c.y))] = pk
	return out


func refresh() -> void:
	if _cells.is_empty():
		return
	var goods := _goods()
	var words: Dictionary = spec.get("claw", {})
	for y in _cells.size():
		for x in (_cells[y] as Array).size():
			var cell: Array = _cells[y][x]
			var here := Vector2i(x, y)
			var sb := StyleBoxFlat.new()
			sb.bg_color = Color(0.1, 0.16, 0.2, 0.9) if goods.has(here) else Color(0.04, 0.07, 0.09, 0.8)
			sb.border_color = bridge.style.accent if here == _at else Color(0.2, 0.35, 0.38)
			sb.set_border_width_all(3 if here == _at else 1)
			(cell[0] as PanelContainer).add_theme_stylebox_override("panel", sb)
			(cell[1] as Label).text = str(goods[here].d.get("name", "?")) if goods.has(here) else ("✚" if here == _at else "")
	var under: Variant = goods.get(_at)
	_over.text = (str(words.get("over", "Over: %s")) % str(under.d.get("name", ""))) if under != null else str(words.get("empty", "Over: nothing."))
	_options()


## The panel's own options (a key, a repair), as buttons, as they are offered now.
func _options() -> void:
	var offered: Array = Game.interaction.offered()
	var labels: Array = offered.map(func(o: Array) -> String: return str(o[1]))
	var had: Array = _opts.get_children().map(func(b: Node) -> String: return (b as Button).text)
	if labels == had:
		return
	for c in _opts.get_children():
		_opts.remove_child(c)
		c.queue_free()
	for o in offered:
		_opts.add_child(button("opt.%d" % int(o[0]), str(o[1]), func() -> void: Game.interaction.choose(int(o[0]))))


func _move(d: Vector2i) -> void:
	var n := _size()
	_at = Vector2i(clampi(_at.x + d.x, 0, n.x - 1), clampi(_at.y + d.y, 0, n.y - 1))
	_result.text = ""
	refresh()


func _drop() -> void:
	var o: Dictionary = (spec.get("drop", {}) as Dictionary).duplicate()
	o["effects"] = [{"type": "claw", "at": [_at.x, _at.y]}] + Array(o.get("effects", []))
	var r: Dictionary = await bridge.act(o, "drop")
	if not r.get("done", false):
		return
	var words: Dictionary = spec.get("claw", {})
	var got: Dictionary = ClawCabinet.last
	if got.get("won", false):
		_result.text = str(words.get("won", "It grips the %s. It drops into the hatch.")) % str(got.get("name", ""))
	elif got.get("near", false):
		_result.text = str(words.get("slip", "It catches the %s, and slips.")) % str(got.get("name", ""))
	else:
		_result.text = str(words.get("miss", "The claw closes on nothing."))
	refresh()


func say(text: String, working := "") -> void:
	if _result != null:
		_result.text = bridge.fill(working if working != "" else text)
	refresh()


## Where the claw is (the self-test).
func claw_at() -> Vector2i:
	return _at


## The goods by cell, as names (the self-test).
func goods_by_cell() -> Dictionary:
	var out := {}
	var goods := _goods()
	for c in goods:
		out[c] = str(goods[c].d.get("item", ""))
	return out


## The self-test's pick by label: Drop, or one of the panel's options.
func choose_label(label: String) -> bool:
	if str(spec.get("drop", {}).get("label", "Drop")).begins_with(label):
		return press("drop")
	for o in Game.interaction.offered():
		if str(o[1]).begins_with(label):
			return press("opt.%d" % int(o[0]))
	return false
