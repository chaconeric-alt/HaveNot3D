extends StaticBody3D
## Pane - a window cell whose glass can be broken (its legend entry's "hp": {"window": true, "hp": 150, "broken":
## "rt_window_smashed", "takes": {"explosive": 3}}; the design doc's "4-5 Landing Zone 2 and Concourse B", section 15: B's shop glass). It stands as
## any window does (LevelSpawner._window): the window's model across the cell, glass that stops bodies and shots but
## not sight, the cell shut to walking. Shot or blasted for "hp" (each kind of hurt at its "takes"), it breaks: the glass
## and its model are gone, the cell is open to walking and shots (the walking graph joins it up: LevelNav.open_cell), and "broken" (a kit model: shards and a twisted frame) is left in it if given. The
## level remembers it broken (its flag "pane:<x>,<y>,<storey>"), so it is broken on the way back. "pane.broken" goes on
## the bus. SPEC.md 2.2, window cells.
class_name Pane

var level: Level
var cell := Vector2i.ZERO
var storey := 0
var hp := 0.0
var broken_model := ""
var takes: Dictionary = {}
var _model: Node3D = null


## Put up the window at `p` as a pane that breaks, if its entry asks for it; false if not (an ordinary window).
static func make(lv: Level, p: Vector2i, c: Dictionary, across: bool) -> bool:
	var e: Dictionary = c.get("entry", {})
	if float(e.get("hp", 0.0)) <= 0.0:
		return false
	var pn := Pane.new()
	pn.level = lv
	pn.cell = p
	pn.storey = int(c["f"])
	pn.hp = float(e["hp"])
	pn.broken_model = str(e.get("broken", ""))
	pn.takes = e.get("takes", {})
	pn.collision_layer = Level.GLASS
	pn.collision_mask = 0
	lv.add_child(pn)
	pn.position = lv.ld.center(p, pn.storey * lv.ld.H)
	pn.rotation.y = 0.0 if across else PI / 2
	if Game.has_flag(pn.flag()):                     # broken on an earlier visit
		pn._open(false)
		return true
	pn.add_to_group("breakable")                     # a blast near it breaks it too (Fx.explode)
	pn._model = LM.spawn_model(lv.kit_id, str(c["window"]))
	if pn._model:
		pn.add_child(pn._model)
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(lv.ld.C, lv.ld.H, 0.5)
	cs.shape = bs
	cs.position = Vector3(0, lv.ld.H / 2, 0)
	pn.add_child(cs)
	return true


func flag() -> String:
	return "pane:%d,%d,%d" % [cell.x, cell.y, storey]


func hurt(amount: float, info: Dictionary = {}) -> void:
	if hp <= 0.0:
		return
	hp -= amount * DamageTypes.taken(takes, str(info.get("type", "")))
	Fx.sparks(level, global_position + Vector3(0, 1.4, 0), Color(0.7, 0.9, 1.0), 4, 3.0)
	if hp <= 0.0:
		_open(true)


## The glass gone: the cell open, what is left of the window in it, and the level told.
func _open(now: bool) -> void:
	hp = 0.0
	remove_from_group("breakable")
	for ch in get_children():
		ch.queue_free()
	collision_layer = 0
	level.ld.open_window(cell.x, cell.y, storey)
	level.nav_graph.open_cell(cell.x, cell.y, storey)    # walkable now: monsters come through it too
	if broken_model != "":
		var m := LM.spawn_model(level.kit_id, broken_model)
		if m:
			add_child(m)
	if not now:
		return
	Game.set_flag(flag())
	Fx.sparks(level, global_position + Vector3(0, 1.6, 0), Color(0.75, 0.9, 1.0), 40, 8.0, 1.0)
	LM.sound("break", global_position + Vector3(0, 1.4, 0))
	Events.emit("pane.broken", {"at": [cell.x, cell.y], "level": storey})


## A blast reaches it though its own glass is between (Fx.explode asks).
func open_to_blast() -> bool:
	return true
