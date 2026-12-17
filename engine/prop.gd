extends StaticBody3D
## Prop - a kit model standing in the world: machines, terminals, containers, furniture.
## What it does when used or shot comes from the level entry that placed it (SPEC.md, "Props").
class_name Prop

var level: Level
var e: Dictionary
var meta: Dictionary
var kit_id: String
var inst: Node3D
var hp := 0.0
var used := 0
var tag := ""
var _spin: Array = []
var _parts: Array = []
var _open := 0.0
var _open_target := 0.0
var _label: Label3D
var _lockmat: StandardMaterial3D
var _lamp := false                # a refuge's lock ("use" "lock"): its lamp shows its door's
var _rattle := 0.0
var _layer_was := 0
var _lights: Array = []
var _hp0 := 0.0                 # its health as placed: the memory keeps what it has lost
var arch: PropArch              # a scanner arch's walking through it (its "walk"), or null
var power: PropPower             # how it looks without the level's power, if it runs on it (its model's "dark", "hum")


func setup(lv: Level, entry: Dictionary, kit: String) -> void:
	level = lv
	e = entry
	kit_id = kit
	tag = e.get("tag", "")
	_lamp = str(e.get("use", {}).get("type", "")) == "lock"
	meta = LM.model_meta(kit, e["prop"])
	_lockmat = StandardMaterial3D.new()
	_lockmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	glow(Door.OPEN_COLOR)
	var dress := LM.scheme(kit, e["prop"], str(e.get("scheme", "")))     # a shop's colours (the kit's schemes)
	dress["lock"] = _lockmat
	inst = LM.spawn_model(kit, e["prop"], dress)
	add_child(inst)
	if e.has("tip"):
		_tip(e["tip"])
	_add_solids()
	if meta.has("walk") or e.has("walk"):      # a scanner arch: something happens when you walk through (PropArch)
		arch = PropArch.new(self)
	collision_layer = 1
	collision_mask = 0
	if meta.has("solid") and e.get("solid", true):
		_add_solid()
	for part in meta.get("collide", []):                       # parts whose own shape is solid (a heap of rubble's slopes
		var mi := LM.find_node(inst, str(part)) as MeshInstance3D       # and ledges: climbed, walked over)
		if mi != null:
			mi.create_trimesh_collision()
	var l: Light3D = null
	var powered: bool = meta.has("dark") or meta.get("hum") is Dictionary
	var dead: bool = e.get("broken", false) and not powered          # burnt out and on no power of the level's: never lit
	if meta.has("light") and e.get("lit", true) and not dead:
		l = level.make_light(meta["light"], global_transform, level.room_at(level.cell_of(global_position)), 0.0, false)
		l.set_meta("prop", true)
	if powered:                                                # it runs on the level's power (grand architecture)
		power = PropPower.new(self, inst, meta, l)
		if e.get("broken", false):
			power.set_on(false)
	for name in ({} if dead else meta.get("spin", {})):        # (and its turning parts stand still)
		var n := LM.find_node(inst, name)
		if n:
			_spin.append([n, deg_to_rad(meta["spin"][name])])
	for name in meta.get("parts", {}):
		var n2 := LM.find_node(inst, name)
		if n2:
			_parts.append({"n": n2, "rest": n2.transform, "spec": meta["parts"][name]})
	if e.has("hp"):
		hp = e["hp"]
		_hp0 = hp
		add_to_group("breakable")
		if e.has("unstable"):                        # it may go off on its own when the player is near (PropFuse)
			var fz := PropFuse.new()
			fz.name = "Fuse"
			add_child(fz)
			fz.setup(self)
	if e.has("use"):
		add_to_group("usable")
	if e.get("glide") is Dictionary:                 # it glides round a route for ever (PropGlide)
		PropGlide.attach(self)
	if e.get("remake") is Dictionary:                # a booth that makes one kind of robot into another (PropRemake)
		PropRemake.attach(self)
	if e.get("hidden", false):                       # not there until a "show" effect on its tag
		_hide_now.call_deferred()
	_label = PropScreen.dress(self)                  # its pictures, and its display's words (PropScreen)
	set_process(not _spin.is_empty() or not _parts.is_empty() or arch != null or _lamp)



## Several boxes, for things you walk through or under (an arch's posts): meta "solids", [x, y, z, width, height, depth].
func _add_solids() -> void:
	for b in meta.get("solids", []):
		var bs := CollisionShape3D.new()
		var bb := BoxShape3D.new()
		bb.size = Vector3(b[3], b[4], b[5])
		bs.shape = bb
		bs.position = Vector3(b[0], b[1], b[2])
		add_child(bs)


## One box, meta "solid" [width, height, depth]: standing on the floor, or 2.4 m tall on the wall for a wall mount.
func _add_solid() -> void:
	var s: Array = meta["solid"]
	var cs := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = Vector3(s[0], s[1], s[2])
	cs.shape = b
	cs.position = Vector3(0, s[1] / 2 if meta.get("mount", "") != "wall" else 1.4, s[2] / 2 if meta.get("mount", "") == "wall" else 0.0)
	if meta.get("mount", "") == "wall":
		b.size.y = 2.4
	add_child(cs)


## Broken: the fact on the bus ("prop.broken": its key, model, tag and the kind of hurt), and its "on_break" effects
## (Landing Zone 2's cocoon burned with the Gamma inside it: the hatching that would have come does not).
func _broken(info: Dictionary) -> void:
	Events.emit("prop.broken", {"key": level.key_of(self), "prop": str(e.get("prop", "")), "tag": str(e.get("tag", "")),
		"how": str(info.get("type", ""))})
	if e.get("on_break") is Array:
		Game.run_effects(e["on_break"], {"prop": self})


## The colour its lock-coloured surfaces glow (an arch's lights).
func glow(c: Color, k := 2.5) -> void:
	_lockmat.albedo_color = Color(c.r * k, c.g * k, c.b * k)


func _process(dt: float) -> void:
	for s in _spin:
		if power == null or power.on:
			s[0].rotate_y(s[1] * dt)
	if arch != null:
		arch.tick(dt)
	if _lamp:                                        # a refuge's lock: its lamp is its door's
		glow(PropUse.lamp(self))
	if e.get("rattle", false) and used == 0 and Game.player:
		# something inside wants out: the door shivers now and then, if you are near enough to notice
		_rattle -= dt
		if _rattle <= 0.0 and Game.player.global_position.distance_to(global_position) < 9.0:
			_rattle = randf_range(1.6, 4.5)
			LM.sound("rattle", global_position, -4.0)
			for p in _parts:
				var n: Node3D = p["n"]
				var rest: Transform3D = p["rest"]
				var tw := n.create_tween()
				for i in 4:
					tw.tween_property(n, "rotation:y", rest.basis.get_euler().y + (0.05 if i % 2 == 0 else -0.02), 0.045)
				tw.tween_property(n, "rotation:y", rest.basis.get_euler().y, 0.05)
	if _open != _open_target:
		_open = move_toward(_open, _open_target, dt / max(0.05, meta.get("time", 0.5)))
		_pose()


## Put the moving parts where _open (0 shut .. 1 open) says they are.
func _pose() -> void:
	for p in _parts:
		var spec: Dictionary = p["spec"]
		var k := _open * _open * (3.0 - 2.0 * _open)
		var rest: Transform3D = p["rest"]
		var xf := rest
		if spec.has("rot_axis"):
			xf.basis = rest.basis * Basis(LM.vec(spec["rot_axis"]).normalized(), deg_to_rad(spec.get("rot_deg", 0.0)) * k)
		xf.origin = rest.origin + LM.vec(spec.get("move")) * k
		p["n"].transform = xf



## Whether some part of it never stops turning (its model's "spin"): LevelShadows keeps such a thing's shadow off.
func moves() -> bool:
	return not _spin.is_empty()


## What happens when it is walked through (a scanner arch's "walk"), or {} if it is not an arch.
func walk_spec() -> Dictionary:
	return arch.spec if arch != null else {}


## An arch that would react to being walked through now (PropArch.ready).
func walk_ready() -> bool:
	return arch != null and arch.ready()


## Where the player's eye picks it out to use it: its model's "focus" ([x, y, z] in the model: a small locker door in a
## bank of nine), or 1.2 m over where it stands.
func focus_point() -> Vector3:
	if meta.get("focus") is Array:
		return global_transform * LM.vec(meta["focus"])
	return global_position + Vector3(0, 1.2, 0)


## "hidden": true and the effects show / hide. A thing that is shown comes up through the floor.
func _hide_now() -> void:
	visible = false
	_layer_was = collision_layer
	collision_layer = 0
	remove_from_group("usable")
	for l in level.get_children():
		if l is OmniLight3D and l.get_meta("prop", false) and l.global_position.distance_to(global_position) < 4.5 and not l.has_meta("owner"):
			l.set_meta("owner", get_instance_id())
			l.visible = false
			_lights.append(l)
	level.block(level.cell_of(global_position), false, roundi(global_position.y / level.H))


func show_up(on: bool) -> void:
	if on == visible:
		return
	if not on:
		_hide_now()
		return
	_show_now()
	var y := position.y
	position.y = y - 2.2
	create_tween().tween_property(self, "position:y", y, 1.2).set_trans(Tween.TRANS_SINE)
	LM.sound("door_heavy", global_position)


## Knocked over: the model turned about its x and z (degrees), then let down so its lowest point is on the floor.
func _tip(t: Array) -> void:
	inst.rotation = Vector3(deg_to_rad(float(t[0])), 0.0, deg_to_rad(float(t[1]) if t.size() > 1 else 0.0))
	var acc: Array = [null]
	Pickup.bounds(inst, Transform3D.IDENTITY, acc)
	inst.position.y -= (acc[0] as AABB).position.y if acc[0] != null else 0.0


func set_enabled(on: bool) -> void:
	if power != null:
		power.set_on(on and not e.get("broken", false))       # burnt out: dark and still whatever the power does
	if not on and arch != null:
		arch.spend_all()


# ------------------------------------------------------------------ using it
## What E says it does ("" if nothing): PropUse.prompt.
func prompt() -> String:
	return PropUse.prompt(self)


## Used by the player: PropUse.use.
func use(player: Node) -> void:
	PropUse.use(self, player)


func _show_now() -> void:
	visible = true
	collision_layer = _layer_was if _layer_was != 0 else 1
	if e.has("use"):
		add_to_group("usable")
	for l in _lights:
		if is_instance_valid(l):
			l.visible = true


# ------------------------------------------------------------------ the level's memory (LevelMemory)
## What has changed since the level placed it: how often it was used, its lid open, shown or hidden against its
## entry, health lost, an arch's charges.
func remember() -> Dictionary:
	var r := {}
	if used > 0:
		r["used"] = used
	if _open_target > 0.5:
		r["open"] = true
	if visible == bool(e.get("hidden", false)):
		r["shown"] = visible
	if e.has("hp") and hp != _hp0:
		r["hp"] = hp
	if arch != null and arch.left != arch.charges0:
		r["charges"] = arch.left
	for c in ["Glide", "Remake", "Watch"]:
		if has_node(c):
			r.merge(get_node(c).remember())
	return r


func recall(r: Dictionary) -> void:
	used = int(r.get("used", used))
	for c in ["Glide", "Remake", "Watch"]:
		if has_node(c):
			get_node(c).recall(r)
	if r.get("open", false):
		_open = 0.999                                # all but there: it settles open on its next frame, without a sound
		_open_target = 1.0
		set_process(true)
		_clear.call_deferred(true)
	if r.has("shown"):
		(_show_now if r["shown"] else _hide_now).call_deferred()      # after its own hiding, queued as it was placed
	if r.has("hp"):
		hp = float(r["hp"])
	if r.has("charges") and arch != null:
		arch.left = int(r["charges"])
		if arch.left == 0:
			set_enabled(false)


## Open its lid or door (a cache, a locker); 0 shuts it again (a booth's doors, PropRemake).
func open_up(k := 1.0) -> void:
	_open_target = k
	set_process(true)
	_clear(k > 0.5)


## Whether its lid, door or key is open (or opening): it was told so last (open_up).
func is_open() -> bool:
	return _open_target > 0.5


## A model with "clears" (a security cage that lifts) stops nothing while it is open: its solids off, its cells free.
func _clear(open: bool) -> void:
	if not meta.get("clears", false):
		return
	for c in get_children():
		if c is CollisionShape3D:
			c.disabled = open
	if e.get("blocks", meta.has("solid") and meta["solid"][0] >= 1.4):
		for q in LevelData.footprint(Vector2i(int(e["at"][0]), int(e["at"][1])), meta, e.get("face", "s")):
			level.block(q, not open, int(e.get("level", 0)))


func set_screen(text: String) -> void:
	if _label:
		_label.text = Words.text(text)


## Its display's words (null without a display), on the model or on the part that carries them (PropScreen).
func screen_label() -> Label3D:
	return _label


# ------------------------------------------------------------------ breaking it
## Rubble ("breaks"): a blast reaches it though its own bulk stands in the ray's way (Fx.explode).
func open_to_blast() -> bool:
	return e.has("breaks")


func hurt(amount: float, info: Dictionary = {}) -> void:
	if hp <= 0.0 or (e.has("breaks") and not DamageTypes.among(str(info.get("type", "")), e["breaks"])):
		return                                       # rubble: only the kinds of hurt in "breaks" (an explosion) touch it
	hp -= amount
	if hp > 0.0:
		return
	remove_from_group("breakable")
	_broken(info)
	var pos := global_position + Vector3(0, 0.6, 0)
	level.block(level.cell_of(global_position), false)
	if e.has("explode"):
		var x: Dictionary = e["explode"]
		queue_free()
		Fx.explode(level, pos, x.get("radius", 5.0), x.get("damage", 60.0), LM.col(x.get("color"), Color(1.0, 0.5, 0.12)), self)
	else:
		Fx.sparks(level, pos, Color(0.8, 0.8, 0.7), 16, 5.0, 0.6, 0.1)
		LM.sound("break", pos)
		var li := 0
		for it in e.get("loot", []):
			var p := Pickup.new()
			level.add_child(p)
			p.global_position = pos + Vector3(level.dice("loot").randf_range(-0.4, 0.4), 0.2, level.dice("loot").randf_range(-0.4, 0.4))
			p.setup(level, it, kit_id)
			level.spawner.keep(p, self, "loot.%d" % li)
			li += 1
		queue_free()
