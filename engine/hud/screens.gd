extends RefCounted
## HudScreens - the full-screen overlays: the title screen and its Utilities (HudTitle), the pause screen (with Save),
## the controls, what the player carries, and the end of a level (dead or out, the stats, the way home). It only builds
## them; the HUD decides when (its state), and its signals start levels and save.
class_name HudScreens

var hud: Hud
var style: HudStyle
var overlay: ColorRect
var box: VBoxContainer
var fit: HudFit             # centres the box in the window, and scrolls it when it is taller or wider than the window
var title_screen: HudTitle  # the title screen and its Utilities


func _init(h: Hud, s: HudStyle) -> void:
	hud = h
	style = s
	overlay = ColorRect.new()
	overlay.set_anchors_preset(Control.PRESET_FULL_RECT)
	overlay.color = Color(0, 0, 0, 0.72)
	box = VBoxContainer.new()
	box.custom_minimum_size = Vector2(760, 0)
	box.add_theme_constant_override("separation", 14)
	fit = HudFit.new(box)
	overlay.add_child(fit)
	title_screen = HudTitle.new(self)


func clear() -> void:
	for c in box.get_children():
		box.remove_child(c)
		c.queue_free()
	fit.to_top()


## The title screen, and its Utilities (HudTitle).
func title() -> void:
	title_screen.title()


func utilities() -> void:
	title_screen.utilities()


func pause() -> void:
	clear()
	overlay.color = Color(0, 0, 0, 0.72)
	overlay.visible = true
	box.add_child(style.label("PAUSED", 56, style.accent))
	box.add_child(style.button("Resume", hud.begin_play, true))
	box.add_child(style.button(str(LM.game.get("words", {}).get("carry_button", "What you carry   (I)")), hud.show_inventory))
	box.add_child(style.button(str(LM.game.get("words", {}).get("log_button", "Log   (L)")), hud.show_log))
	box.add_child(style.button("Controls", hud.show_controls))
	box.add_child(style.button(("Sound: off" if Game.muted else "Sound: on") + "   (M)", func():
		Game.set_muted(not Game.muted)
		pause()))
	var sv := style.button("Save", func(): pass)
	sv.pressed.connect(func():
		hud.save_requested.emit()
		sv.text = "Saved")
	box.add_child(sv)
	box.add_child(style.button("Start the level again", func(): hud.restart_requested.emit()))
	box.add_child(style.button("Back to the title (saves first)", func(): hud.start_requested.emit("")))
	box.add_child(style.button("Quit (saves first)", func():
		hud.get_tree().root.propagate_notification(Node.NOTIFICATION_WM_CLOSE_REQUEST)      # Main saves, as when the window is closed
		hud.get_tree().quit()))


## What each key and button does (the pause screen's Controls; Eric, 5 Dec). The keys of the game's actions come from
## its bindings (MainKeys), so the list says what they are now; those read by a node of their own (Esc, 1 to 9, F4,
## F9, F10, the bunker's decorating keys) are written as they are, after "=". Easy mode's and the bunker's only where
## they work.
const CONTROLS := [
	["MOVING", [["Move", "move_forward move_left move_back move_right"], ["Look around", "=Mouse"], ["Jump", "jump"],
		["Dash", "dash"]]],
	["FIGHTING", [["Fire", "fire"], ["Aim (zoom in)", "=Hold the right mouse button"],
		["Change weapon", "=1 to 9, or the mouse wheel"], ["Put the weapon in hand in the pack", "stow"], ["Reload", "reload"], ["Use a med pack", "med"], ["Charge the next shot", "hot_shot"], ["Fire the gun's mount", "alt_fire"],
		["Lock on (smart sight, aiming)", "lock"]]],
	["USING THINGS", [["Use, open, talk, pick up", "use"], ["Lamp on or off", "flashlight"],
		["Set down or throw your last tool or bait", "tool"], ["Map: small or large", "map"],
		["What you carry", "inventory"], ["Key ring: every key and pass, by place", "keyring"],
		["Log: what was said, and what happened", "log"], ["Choose in a panel", "=1 to 9, or click"],
		["Step away from a panel", "=Esc"]]],
	["THE GAME", [["Pause, and this menu", "=Esc"], ["Sound off or on", "mute"], ["Save", "=F9"],
		["Back to your last save", "=F10"], ["Frame rate and timings", "=F4"]]],
]
const EASY := ["EASY MODE", [["Name what you look at (then use it)", "use"], ["An image prompt for what was named", "image_prompt"]]]
const BUNKER := ["IN THE BUNKER", [["Decorate: on or off", "=B"], ["Place the piece", "=Left mouse button"], ["Turn it", "=R"],
	["Next piece", "=Z, or the mouse wheel"], ["Take back the nearest", "=X"]]]


func controls() -> void:
	clear()
	overlay.color = Color(0, 0, 0, 0.8)
	overlay.visible = true
	box.add_child(style.label("CONTROLS", 44, style.accent))
	var parts: Array = CONTROLS.duplicate()
	if Game.easy:
		parts.append(EASY)
	if Game.level != null and Game.level.data.get("home", false):
		parts.append(BUNKER)
	var cols := HBoxContainer.new()                  # two columns: the first three parts, then the rest
	cols.add_theme_constant_override("separation", 60)
	for c in 2:
		var col := VBoxContainer.new()
		col.add_theme_constant_override("separation", 8)
		for part in (parts.slice(0, 3) if c == 0 else parts.slice(3)):
			col.add_child(style.label(part[0], 20, style.accent))
			var grid := GridContainer.new()
			grid.columns = 2
			grid.add_theme_constant_override("h_separation", 28)
			grid.add_theme_constant_override("v_separation", 4)
			for row in part[1]:
				var what := style.label(row[0], 18, Color.WHITE)
				what.custom_minimum_size = Vector2(300, 0)
				grid.add_child(what)
				grid.add_child(style.label(_keys_for(row[1]), 18, Color(0.75, 0.95, 0.9)))
			col.add_child(grid)
		cols.add_child(col)
	box.add_child(cols)
	box.add_child(style.button("Back   (Esc)", hud.show_pause, true))


## The keys for a Controls row: "=" and the words as written, or the actions' keys from the bindings. Several actions
## (moving) give their first keys in a row, "W A S D", and any others after: "(also Up, Down)".
func _keys_for(what: String) -> String:
	if what.begins_with("="):
		return what.substr(1)
	var first: Array = []
	var more: Array = []
	for a in what.split(" "):
		var k: Array = MainKeys.names(a)
		if not k.is_empty():
			first.append(k[0])
			more.append_array(k.slice(1))
	var s := " ".join(first) if what.contains(" ") else ", ".join(first + more)
	if what.contains(" ") and not more.is_empty():
		s += "   (or %s)" % ", ".join(more)
	return s


## What the player carries (I, or from the pause screen; Eric's playtesters, 5 Dec, could not find it): in hand, worn,
## in the pack, and the keys, passes and cards for this place (Keyring.here), each with what becomes of it at home;
## the rest of the key ring is counted, and the key ring screen (K) shows it all.
func inventory() -> void:
	clear()
	overlay.color = Color(0, 0, 0, 0.8)
	overlay.visible = true
	var pl: Player = Game.player
	var w: Dictionary = LM.game.get("words", {})
	box.add_child(style.label(str(w.get("carry_title", "WHAT YOU CARRY")), 44, style.accent))
	var hand: Array = []                             # the guns ready on the wheel, the one drawn marked
	for wid in pl.weapons:
		var wd := LM.get_def("weapons", wid)
		var am: Variant = wd.get("ammo")
		hand.append(("▸ " if wid == pl.arms.in_hand() else "   ") + str(wd.get("name", wid)) + ("" if am == null else "   %d %s" % [int(pl.ammo.get(am, 0)), am]))
	var ready := "   %d / %d" % [pl.weapons.size(), Carrying.slots(pl.gear)] if Carrying.limited() else ""
	_carry_part(str(w.get("carry_hand", "IN HAND")) + ready, hand)
	_carry_part(str(w.get("carry_worn", "WORN")), pl.gear.map(func(id: Variant) -> String: return _item_name(str(id))))
	var pack: Array = []
	for id in Game.haul:
		var it := LM.get_def("items", str(id))
		var worth := int(it.get("value", 0)) * int(Game.haul[id])
		pack.append("%s%s%s" % [_item_name(str(id)), "  ×%d" % int(Game.haul[id]) if int(Game.haul[id]) > 1 else "",
			("   %d cr" % worth if worth > 0 else "") + ("   trophy" if it.get("trophy", false) else "")])
	var room := "   %d / %d" % [Carrying.used(), Carrying.capacity(pl.gear)] if Carrying.limited() else ""
	_carry_part(str(w.get("carry_pack", "PACK")) + room, pack)
	for b in PlayerTools.buttons(pl, style, hud.begin_play):      # set down or throw a tool or bait carried
		box.add_child(b)
	for b in PlayerDoses.buttons(pl, style, hud.begin_play):      # take a dose carried
		box.add_child(b)
	for b in PlayerStow.buttons(pl, style, hud.show_inventory):   # take a gun out of the pack, ready (PlayerStow)
		box.add_child(b)
	var lay := HFlowContainer.new()                  # lay things down to clear space (PlayerDrop), side by side
	for b in PlayerDrop.buttons(pl, style, hud.show_inventory):
		(b as Button).add_theme_font_size_override("font_size", 15)
		lay.add_child(b)
	if lay.get_child_count() > 0:
		box.add_child(lay)
	_carry_part(str(w.get("carry_keys", "KEYS AND PASSES FOR HERE")), Keyring.here())
	if LM.game.has("points"):                       # the character's points (Points), wherever they are
		_carry_part(Points.title().to_upper(), ["%d" % Points.held()])
	var others: Array = Keyring.by_place().filter(func(p: Dictionary) -> bool: return p["place"] != Keyring.here_place())
	var more: int = others.reduce(func(n: int, p: Dictionary) -> int: return n + p["lines"].size(), 0)
	var note := style.label(str(w.get("carry_note", "Treasure is sold when you get home and trophies go to the case; "
		+ "weapons go to the rack, gear to the store. Keys and passes stay on your key ring for good.")) + "\n"
		+ (str(w.get("carry_more", "On your key ring as well: %d from %d other places.")) % [more, others.size()] if more > 0 else ""), 16, Color(0.75, 0.8, 0.8))
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(note)
	box.add_child(style.button(str(w.get("carry_back", "Back   (I or Esc)")), hud.begin_play, true))
	box.add_child(style.button(str(w.get("carry_keyring", "Key ring   (K)")), hud.show_keyring))
	if not pl.weapons.is_empty():
		box.add_child(style.button(str(w.get("carry_weapons", "Your weapons side by side")), hud.show_weapons.bind([])))


## Weapons' stat cards side by side (WeaponTable), the first the one the rest are compared with: from the inventory,
## the guns carried, the one in hand first; from the bunker's rack, the guns there, those chosen first. Three beside the
## first at a time (`from`: the first of them), and a button for the next three.
func weapons(ids: Array, from := 0) -> void:
	clear()
	overlay.color = Color(0, 0, 0, 0.85)
	overlay.visible = true
	var pl: Player = Game.player
	var w: Dictionary = LM.game.get("words", {})
	box.add_child(style.label(str(w.get("weapons_title", "WEAPONS, SIDE BY SIDE")), 44, style.accent))
	var shown: Array = ids.slice(0, 1) + ids.slice(1 + from, 4 + from)
	var as_is := {}                                  # each as it is: carried, as the player has it; else as the bunker does
	for id in shown:
		as_is[id] = pl.arms.fit.def_of(str(id)) if pl != null and pl.weapons.has(id) \
			else PlayerFittings.as_fitted(str(id), str(Profile.fitted().get(id, "")), Profile.pairs().has(id))
	box.add_child(WeaponTable.make(style, shown, pl.ammo if pl != null else {}, pl.gear if pl != null else [], as_is))
	var note := style.label(str(w.get("weapons_note", "Each against the first: green is better, red worse. Damage a second "
		+ "counts the time spent reloading.")), 16, Color(0.75, 0.8, 0.8))
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(note)
	box.add_child(style.button(str(w.get("weapons_back", "Back   (Esc)")), hud.begin_play, true))
	if ids.size() > 4:
		var next := from + 3 if 4 + from < ids.size() else 0           # round again to the first three after the last
		box.add_child(style.button(str(w.get("weapons_next", "The next weapons")), hud.show_weapons.bind(ids, next)))
	if pl != null and not pl.weapons.is_empty():
		box.add_child(style.button(str(w.get("weapons_carry", "What you carry   (I)")), hud.show_inventory))


## The key ring (K, or from the inventory): every key, pass and ID the character holds, place by place, each named with
## where it came from (Keyring; Eric's playtesters, 5 Dec).
func keyring() -> void:
	clear()
	overlay.color = Color(0, 0, 0, 0.8)
	overlay.visible = true
	var w: Dictionary = LM.game.get("words", {})
	box.add_child(style.label(str(w.get("keyring_title", "KEY RING")), 44, style.accent))
	var places := Keyring.by_place()
	for p in places:
		_carry_part(str(p["name"]).to_upper() if str(p["name"]) != "" else str(w.get("keyring_somewhere", "FOUND SOMEWHERE")),
			p["lines"].map(func(e: Dictionary) -> String: return e["short"]))
	if places.is_empty():
		box.add_child(style.label(str(w.get("keyring_none", "Nothing yet: no keys, no passes, no cards.")), 18, Color.WHITE))
	var note := style.label(str(w.get("keyring_note", "Passes and IDs open what asks for them, wherever it is, for good. "
		+ "A key card opens its own level's doors of its colour, and is still there when you go back.")), 16, Color(0.75, 0.8, 0.8))
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(note)
	box.add_child(style.button(str(w.get("keyring_back", "Back   (K or Esc)")), hud.begin_play, true))
	box.add_child(style.button(str(w.get("keyring_carry", "What you carry   (I)")), hud.show_inventory))


func _carry_part(head: String, lines: Array) -> void:
	box.add_child(style.label(head, 20, style.accent))
	var t := style.label("\n".join(lines) if not lines.is_empty() else "—", 18, Color.WHITE)
	t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(t)


func _item_name(id: String) -> String:
	return str(LM.get_def("items", id).get("name", id))


## The end of a level: dead, or out with the level's own title and text; the stats; home, the last save (dead), again,
## or the title.
func end(info: Dictionary) -> void:
	clear()
	var dead: bool = info.get("dead", false)
	overlay.color = Color(0.1, 0, 0, 0.78) if dead else Color(0, 0, 0, 0.8)
	overlay.visible = true
	var words: Dictionary = LM.game.get("words", {})
	if dead:
		box.add_child(style.label(words.get("death_title", "YOU DIED"), 64, Color(1, 0.3, 0.2)))
		var dt := style.label(str(info.get("text", words.get("death_text", ""))), 19, Color.WHITE)     # (how, when it says: a fall)
		dt.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		box.add_child(dt)
	else:
		box.add_child(style.label(str(info.get("title", words.get("end_title", "Level complete"))).to_upper(), 56, style.accent))
		var t := style.label(info.get("text", ""), 19, Color.WHITE)
		t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		box.add_child(t)
	var s: Dictionary = Game.stats
	box.add_child(style.label("Salvage  %d cr      Finds  %d / %d      Kills  %d      Time  %d:%02d" % [Game.credits, s["treasure"], s["treasure_total"], s["kills"], int(s["time"]) / 60, int(s["time"]) % 60], 17, Color(0.8, 0.85, 0.85)))
	var home_id := LM.home_level()
	var at_home: bool = Game.level != null and Game.level.data.get("home", false)
	if home_id != "" and not at_home:
		var s2: String = "Wake up in the bunker (nothing from the trip is kept)" if dead else "Home to the bunker (%d cr banked)" % Game.credits
		box.add_child(style.button(s2, func(): hud.start_requested.emit(home_id), not dead))
	if dead and not State.saved().is_empty():         # a death is not final until the player goes on from it
		box.add_child(style.button("Back to your last save (F10)", func(): hud.restore_requested.emit()))
	box.add_child(style.button("Go again", func(): hud.restart_requested.emit(), home_id == "" or dead))
	box.add_child(style.button("Back to the title", func(): hud.start_requested.emit("")))
