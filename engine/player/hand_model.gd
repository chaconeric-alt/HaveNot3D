extends RefCounted
## PlayerHandModel - the gun's model in the hand, made for the camera: turned to face away, at the weapon's scale, out
## of the player's own lamp's light (layer 2) and casting no shadow. Its own job, out of PlayerWeapons, which draws a
## gun, puts one away and leaves the hands empty (Eric, 15 Dec: weapons ready on the mouse wheel, one put in the pack).
class_name PlayerHandModel


## The model of weapon `w` under the player's hold, `at` from the right hand.
static func make(pl: Player, w: Dictionary, at: Vector3) -> Node3D:
	var m := LM.spawn_model(w.get("kit", pl.level.kit_id), w.get("model", ""))
	m.rotation.y = PI
	m.scale = Vector3.ONE * w.get("scale", 1.0)
	m.position = at
	pl.hold.add_child(m)
	PlayerHandModel._no_shadow(m)
	PlayerHandModel._layer(m, 2)
	return m


static func _layer(n: Node, mask: int) -> void:
	if n is VisualInstance3D:
		n.layers = mask
	for c in n.get_children():
		PlayerHandModel._layer(c, mask)


static func _no_shadow(n: Node) -> void:
	if n is GeometryInstance3D:
		n.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for c in n.get_children():
		PlayerHandModel._no_shadow(c)
