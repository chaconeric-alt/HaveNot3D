extends SelfTestPart
## Signs are clear of what hangs on the walls (Eric, 13 Dec: "another issue with overlapping signage": Landing Zone 1's
## Today's Footfall counter half behind the A shutter's roll housing). Every sign's board (its lettering and whatever
## it stands on: a monitor, a plate) is measured against every prop hung on a wall (a shutter, a showcase, a panel):
## where their boxes share more than OVERLAP of a cubic metre, the sign is cut by it. Not in the standard parts: the
## levels with many signs on busy walls run it (the Robotorium's).

const OVERLAP := 0.002           # cubic metres two boxes may share: a sign may touch what it stands beside


func run() -> void:
	var signs: Array = []
	var walls: Array = []
	for n in level.get_children():
		if n is SignBoard:
			signs.append(n)
		elif n is Prop and str(LM.model_meta(n.e.get("kit", level.kit_id), str(n.e.get("prop", ""))).get("mount", "")) == "wall":
			walls.append(n)
	var cut: Array = []
	for s in signs:
		var sb := _box(s)
		if sb.size == Vector3.ZERO:
			continue
		for p in walls:
			var shared := sb.intersection(_box(p))
			if shared.size.x * shared.size.y * shared.size.z > OVERLAP:
				cut.append("%s at %s, by the %s" % [_words(s), level.cell_of(s.global_position), str(p.e.get("prop", "?"))])
	say(cut.is_empty(), "no sign is cut by what hangs on its wall (%d signs, %d things on walls%s)" % [signs.size(), walls.size(),
		"" if cut.is_empty() else "; " + "; ".join(cut.slice(0, 4))])


## The box a node's drawn parts fill, in the level's space (empty if it draws nothing).
func _box(n: Node3D) -> AABB:
	var box := AABB()
	var first := true
	for v in n.find_children("*", "VisualInstance3D", true, false):
		var vi := v as VisualInstance3D
		if not vi.is_visible_in_tree():
			continue
		var b: AABB = vi.global_transform * vi.get_aabb()
		box = b if first else box.merge(b)
		first = false
	return box


func _words(s: Node) -> String:
	for l in s.find_children("*", "Label3D", true, false):
		return "\"%s\"" % (l as Label3D).text.replace("\n", " ").left(24)
	return "a sign"
