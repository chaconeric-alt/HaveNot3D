extends RefCounted
## PropArch - a scanner arch: something happens when the player walks through it (its model's "walk", with the
## placement's fields over it): its lights in its colour, its sweeping bar, its charges, cost and conditions (SPEC.md,
## "Arches"). Made by Prop.setup when the model or the placement has "walk"; the prop asks it each frame.
class_name PropArch

var prop: Prop
var spec: Dictionary = {}
var left := 0                   # charges left (-1: no end to them)
var charges0 := -1              # as placed: the memory keeps what it has spent
var _cool := 0.0
var _side := 0.0
var _bar: Node3D
var _bar_rest := Vector3.ZERO


func _init(p: Prop) -> void:
	prop = p
	spec = p.meta.get("walk", {}).duplicate(true)
	for k in p.e.get("walk", {}):
		spec[k] = p.e["walk"][k]
	left = int(spec.get("charges", -1))
	charges0 = left
	p.glow(LM.col(spec.get("color"), Door.OPEN_COLOR))
	_bar = LM.find_node(p.inst, "scanbar")
	if _bar:
		_bar_rest = _bar.position


## It would react to being walked through now: not cooling down from the last time, and not a used-up "once" arch.
func ready() -> bool:
	return _cool <= 0.0 and not (spec.get("once", false) and prop.used > 0)


## Spent or switched off: no more charges, its lights grey.
func spend_all() -> void:
	left = 0
	prop.glow(Color(0.25, 0.25, 0.28), 1.0)


func tick(dt: float) -> void:
	_cool -= dt
	var pl: Node3D = Game.player
	if pl == null or not is_instance_valid(pl) or pl.dead:
		return
	var lp: Vector3 = prop.global_transform.affine_inverse() * pl.global_position
	var op: Array = prop.meta.get("opening", [1.25, 2.9])
	var inside: bool = abs(lp.x) < op[0] and lp.y < op[1]
	var was := _side
	_side = signf(lp.z) if abs(lp.z) > 0.05 else _side
	if not inside or was == 0.0 or was == _side or abs(lp.z) > 1.5:
		return
	if _cool > 0.0 or (spec.get("once", false) and prop.used > 0):      # they have just crossed the plane of the arch
		return
	_cool = spec.get("cooldown", 2.0)
	_crossed(pl)


func _crossed(pl: Node3D) -> void:
	var ctx := {"at": prop.global_position, "prop": prop}
	_sweep()
	if left == 0:
		Game.say(spec.get("empty_text", "Nothing happens."), "info")
		return
	var need: String = spec.get("need", "")
	if (need == "hurt" and pl.hp >= pl.max_hp) or (need == "armed" and pl.weapons.size() <= 1) or (spec.has("when") and not Game.has_flag(spec["when"])) \
			or (spec.has("unless") and Game.has_flag(spec["unless"])) or not Interaction.carried_as_asked(spec):
		if spec.has("idle_text"):
			Game.say(spec["idle_text"], "info")
		LM.sound("click", prop.global_position)
		return
	var cost: int = int(spec.get("cost", 0))
	if cost > 0:
		if Game.credits < cost:
			Game.run_effects(spec.get("fail"), ctx)
			Fx.sparks(prop.level, pl.global_position + Vector3(0, 1.0, 0), LM.col(spec.get("color")), 14, 5.0)
			return
		Game.add_credits(-cost)
	prop.used += 1
	if left > 0:
		left -= 1
		if left == 0:
			prop.glow(Color(0.25, 0.25, 0.28), 1.0)
	LM.sound(spec.get("sound", "use"), prop.global_position)
	Fx.flash(prop.level, prop.global_position + Vector3(0, 1.6, 0), LM.col(spec.get("color")), 4.0, 7.0, 0.4)
	Game.run_effects(spec.get("effects"), ctx)
	if prop.tag != "":
		prop.level.notify("walk", prop.tag)


func _sweep() -> void:
	if _bar == null:
		return
	var tw := _bar.create_tween()
	tw.tween_property(_bar, "position:y", _bar_rest.y - prop.meta.get("opening", [1.25, 2.9])[1] + 0.25, 0.35)
	tw.tween_property(_bar, "position:y", _bar_rest.y, 0.35)
