extends Area3D
## Pickup - anything you take by walking into it: treasure, health, armour, ammunition, key cards, weapons, gear. One
## set down to stay ("placed": a Wet Floor sign, PlayerTools) is taken up with E instead.
## Defined in a game's defs (items) and placed by a level. What goes in the pack (treasure, gear for a place already
## worn) must fit, or it is left where it lies (Carrying, SPEC.md 5.17). A weapon found with every hand full asks what to
## do (PlayerHandsFull), and the choice takes it with take_in_hand or take_into_pack.
class_name Pickup

var level: Level
var d: Dictionary
var _vis: Node3D
var _t := 0.0
var _base_y := 0.0
var _armed := 0.5
var _rest := false          # lying on a shelf, in a case or on the floor: it does not hover or turn
var _refused := false       # too much to carry, and said so: not said again until the player steps off it
var _away := false          # laid down by the player ("dropped"): not taken by touch until they have stepped off it
var _offered := false       # a weapon with every hand full, and asked what to do: not asked again until they step off it


func setup(lv: Level, entry: Dictionary, kit_id: String) -> void:
	level = lv
	d = LM.get_def("items", entry["item"]).duplicate()
	for k in entry:
		d[k] = entry[k]
	collision_layer = 8
	collision_mask = 2
	_away = d.get("dropped", false)
	var cs := CollisionShape3D.new()
	var s := SphereShape3D.new()
	_rest = d.get("rest", false)
	s.radius = 1.3 if _rest else 0.9      # near enough to reach on to the shelf
	cs.shape = s
	add_child(cs)
	var over := {}
	var c := LM.col(d.get("glow"), Color(1.0, 0.8, 0.3))
	if d.get("kind", "") == "key":
		c = Door.LOCK_COLORS.get(d.get("color", "red"), Color.WHITE)
		var m := StandardMaterial3D.new()
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		m.albedo_color = Color(c.r * 2, c.g * 2, c.b * 2)
		over["lock"] = m
	_vis = LM.spawn_model(d.get("kit", kit_id), d.get("model", "item_chips"), over)
	_vis.scale = Vector3.ONE * d.get("scale", 1.6) * (0.72 if _rest else 1.0)
	add_child(_vis)
	if _rest:                                        # it sits on what it is on
		var acc: Array = [null]
		bounds(_vis, Transform3D.IDENTITY, acc)
		if acc[0] != null:
			_vis.position.y -= (acc[0] as AABB).position.y
		_vis.rotation.y = randf_range(-0.5, 0.5)
		cs.position.y = 0.3
	var l := OmniLight3D.new()
	l.light_color = c
	l.light_energy = 0.35 if _rest else 0.6
	l.omni_range = 1.6 if _rest else 2.5
	l.position.y = 0.25 if _rest else 0.0
	add_child(l)
	if d.get("kind", "") == "treasure":
		Game.stats["treasure_total"] += 1
	if d.get("placed", false):                       # set down to stay (PlayerTools): taken up with E, not walked into
		add_to_group("usable")
	body_entered.connect(_on_body)
	_t = randf() * 6.0


static func bounds(n: Node, xf: Transform3D, acc: Array) -> void:
	if n is Node3D:
		xf = xf * (n as Node3D).transform
	if n is MeshInstance3D and (n as MeshInstance3D).mesh != null:
		var b: AABB = xf * (n as MeshInstance3D).mesh.get_aabb()
		acc[0] = b if acc[0] == null else (acc[0] as AABB).merge(b)
	for c in n.get_children():
		bounds(c, xf, acc)



## It lies still on a shelf, in a case or on the floor (not hovering).
## What it was made from, to be made again (the level's memory keeps a pickup made while playing: a cache's loot).
func entry() -> Dictionary:
	return d.duplicate(true)


func resting() -> bool:
	return _rest

func _ready() -> void:
	_base_y = position.y
	add_to_group("pickups")                          # what the character's Sense can find (HudMap.sensed)


func _process(dt: float) -> void:
	_t += dt
	_armed -= dt
	if not _rest:
		_vis.rotation.y = _t * 1.6
		_vis.position.y = sin(_t * 2.2) * 0.08
	var pl := Game.player
	if pl and _armed <= 0.0:
		if overlaps_body(pl) and not _away:
			_on_body(pl)
		elif not overlaps_body(pl):
			_refused = false
			_away = false
			_offered = false


func _on_body(b: Node) -> void:
	if b != Game.player or _armed > 0.0 or _away or is_queued_for_deletion() or d.get("placed", false) or caged():
		return
	_take()


## Behind a claw machine's glass (ClawCabinet): not taken by touch or by E until it is won.
func caged() -> bool:
	return bool(d.get("caged", false))


## Out of its cabinet: it can be taken, in a moment.
func uncage() -> void:
	d.erase("caged")
	_armed = 0.5


## A thing set down to stay ("placed"): what E says, and taking it up again.
func prompt() -> String:
	return _words("take_up", "Take up the %s") % str(d.get("name", "")) if d.get("placed", false) else ""


func use(_player: Node) -> void:
	if not is_queued_for_deletion() and not caged():
		_take()


func focus_point() -> Vector3:
	return global_position + Vector3(0, 0.5, 0)


func _take() -> void:
	var pl := Game.player
	var name: String = d.get("name", d.get("id", "something"))
	var goes := ""                                   # where it goes, for what the pack holds: Carrying.place_for
	var fits: bool = d.get("kind") == "fitting" and pl.arms.fit.fits(str(d.get("item", "")), pl.weapons)      # a box magazine for a gun carried
	if _hands_full(pl):                              # a new gun with every hand full: ask (the world waits)
		if not _offered:
			_offered = true
			PlayerHandsFull.offer(pl, self)
		return
	if d.get("kind", "treasure") in ["treasure", "gear"] or (d.get("kind") == "fitting" and not fits) \
			or (d.get("kind") == "weapon" and not pl.weapons.has(d.get("weapon", ""))):
		goes = Carrying.place_for(pl, d)
		if goes == "":
			_too_much(name)
			return
	match d.get("kind", "treasure"):
		"treasure":
			_treasure(name)
		"health":
			if pl.hp >= pl.max_hp:                   # whole: kept as a med pack for later, if there is room (PlayerMeds)
				if not pl.meds.add(int(d.get("amount", 25))):
					return
				Game.say(_words("kept", "%s: kept for later (H).") % name, "good")
			else:
				Game.say("%s  +%d" % [name, pl.heal(d.get("amount", 25))], "good")
		"armor":
			if pl.armor >= pl.max_armor:
				return
			pl.armor = min(pl.max_armor, pl.armor + d.get("amount", 25))
			Game.say(name, "good")
		"ammo":
			if not pl.add_ammo(d.get("ammo", "bullets"), int(d.get("amount", 10))):
				return
			Game.say("%s  +%d" % [name, d.get("amount", 10)], "loot")
		"dose":                                      # carried, to be taken when the player chooses (PlayerDoses)
			if not pl.doses.add(str(d.get("item", ""))):
				Game.say(_words("dose_full", "No room for another dose: %s.") % name, "warn")
				return
			Game.say(_words("dose_kept", "%s: carried (I to take it).") % name, "loot")
		"quest":                                     # something the story wants: it sets its "flag", and says what it is
			Profile.add_to_keyring(str(d.get("item", "")))      # ... and stays on the keyring for good
			Game.say(d.get("text", name), "key")
		"key":
			Game.give_key(d.get("color", "red"))
			Game.say("%s card. Somebody's whole career, once." % str(d.get("color", "red")).capitalize(), "key")
		"weapon":
			pl.give_weapon(d.get("weapon", ""))      # into a free hand, drawn (a full hand asked first: _hands_full)
			Game.say(name, "key")
		"fitting":                                   # fitted to its gun for life, if it is carried; else in the pack
			if fits:
				pl.arms.fit.fit(str(d.get("item", "")), pl.weapons)
				pl.arms.equip(pl.current)
				Game.say(_words("fitted", "%s: fitted, for good.") % name, "key")
			else:
				_stow()
				Game.say(_words("stowed", "%s: in the pack.") % name, "key")
		"gear":
			if goes == "worn":
				pl.gear.append(str(d.get("item", "")))
				if d.get("armor") is Dictionary:          # armour put on: its points with it, a fresh suit
					pl.armor = minf(pl.max_armor, pl.armor + float(d["armor"].get("points", 0.0)))
				Game.say(_words("worn", "%s: worn.") % name, "key")
			else:
				_stow()
				Game.say(_words("stowed", "%s: in the pack.") % name, "key")
	_taken()


## A gun not carried, found with every hand full (and the game counting hands).
func _hands_full(pl: Player) -> bool:
	return d.get("kind") == "weapon" and not pl.weapons.has(d.get("weapon", "")) and Carrying.limited() \
		and pl.weapons.size() >= Carrying.slots(pl.gear)


## Chosen with every hand full (PlayerHandsFull): the gun into a hand, at place `at` on the wheel, drawn, with the
## ammunition found with it.
func take_in_hand(at: int) -> void:
	if is_queued_for_deletion():
		return
	Game.player.arms.give_weapon(str(d.get("weapon", "")), at)
	Game.say(str(d.get("name", "")), "key")
	_taken()


## ... or into the pack, as anything that goes there (its bulk).
func take_into_pack() -> void:
	if is_queued_for_deletion():
		return
	_stow()
	Game.say(_words("stowed", "%s: in the pack.") % str(d.get("name", "")), "key")
	_taken()


## Taken: its sound, points, effects, flag and tag, said on the bus, and gone.
func _taken() -> void:
	LM.sound(d.get("sound", "pickup"))
	if int(d.get("points", 0)) != 0:               # the character's points (Points: Reward Points)
		Points.add(int(d["points"]))
	Game.run_effects(d.get("effects"))
	if d.has("flag"):
		Game.set_flag(d["flag"])
	if d.has("tag"):
		level.notify("pickup", d["tag"])
	Events.emit("item.taken", {"key": level.key_of(self), "item": str(d.get("item", d.get("weapon", d.get("id", "")))), "kind": str(d.get("kind", "treasure")), "count": 1})
	Game.changed.emit()
	queue_free()


## Treasure: its credits, and into the haul. One worth nothing in credits but with words of its own says them (LBS1).
func _treasure(name: String) -> void:
	Game.add_credits(int(d.get("value", 10)))
	Game.stats["treasure"] += 1
	Game.haul[d.get("item", "")] = int(Game.haul.get(d.get("item", ""), 0)) + 1
	if int(d.get("value", 10)) == 0 and d.has("text"):
		Game.say(d["text"], "key")
	else:
		Game.say("%s  +%d cr" % [name, d.get("value", 10)], "loot")


## Into the pack: the run's haul, banked in the bunker if the player gets out (a weapon to the rack, gear to the store).
func _stow() -> void:
	var id := str(d.get("item", ""))
	Game.haul[id] = int(Game.haul.get(id, 0)) + 1


## Too much to carry: said once, until the player steps off it.
func _too_much(name: String) -> void:
	if not _refused:
		Game.say(_words("too_much", "Too much to carry: %s.") % name, "warn")
		LM.sound("denied")
	_refused = true


## A line in the game's words (game.json "words"), or the plain one.
func _words(key: String, plain: String) -> String:
	return str(LM.game.get("words", {}).get(key, plain))
