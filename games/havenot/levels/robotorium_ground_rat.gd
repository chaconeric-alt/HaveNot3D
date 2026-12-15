extends SelfTestPart
## The Ground Floor's Mall Rat, a thief (its program spec, E12; called by robotorium_ground_more.gd): something dropped
## near it is taken home to its nest; killed carrying another, it drops it. What it cannot get to it gives up (Eric, 13
## Dec: a rat went back and forth between the caved-in drop-off and a wall): a thing in the drop-off it never goes for;
## one it cannot get within reach of (in a crate's box), it leaves, for good.


func run() -> void:
	await _rat()


# ---------------------------------------------------------------- the rat
func _rat() -> void:
	var nest := thing("rat_nest")
	var rat: Actor = level.spawn_thing({"actor": "rt_rat", "faction": "monsters", "lounge": "none"}, Vector2i(25, 9))
	await frames(10)
	var it: Node3D = level.spawn_thing({"item": "fuel_cell", "rest": true}, Vector2i(25, 10))
	go(Vector2i(19, 4))                              # out of the way, in Lobby 3
	var stolen := [false]
	var hoarded := [false]
	var how := ["", false]                           # the clip playing as it takes it; whether it rides on the head bone
	var took := func(p: Dictionary) -> void:
		stolen[0] = stolen[0] or str(p.get("item", "")) in ["fuel_cell", "rt_bolts"]
		if how[0] == "" and rat.anim != null:
			how[0] = str(rat.anim.current_animation)
			_in_jaws.call_deferred(rat, how)             # (it is put in its jaws just after the event)
	var left := func(p: Dictionary) -> void: hoarded[0] = hoarded[0] or str(p.get("item", "")) == "fuel_cell"
	Events.on("item.stolen", took)
	Events.on("item.hoarded", left)
	var n := 0
	while not hoarded[0] and n < 900:
		await frames(10)
		n += 10
	var by_nest := get_tree().get_nodes_in_group("pickups").filter(func(p: Node) -> bool:
		return is_instance_valid(p) and p.d.get("item", "") == "fuel_cell" and p.global_position.distance_to(nest.global_position) < 2.6)
	say(stolen[0] and hoarded[0] and not is_instance_valid(it) and not by_nest.is_empty(),
		"a fuel cell dropped near the Mall Rat: it takes it home to its nest in Dispatch and leaves it there (%.1f s)" % (n / 60.0))
	say(how[0] == "grab" and how[1] == true, "  it rears up on its hind legs to grab it (%s playing as it takes it) and carries it in its jaws (on its head: %s)" % [how[0], how[1]])
	var it2: Node3D = level.spawn_thing({"item": "rt_bolts", "rest": true}, Vector2i(23, 12))      # a cell from the nest
	stolen[0] = false
	n = 0
	while not stolen[0] and n < 300:
		await frames(1)
		n += 1
	var where := rat.global_position
	var held: bool = str(rat.steal.carrying.get("item", "")) == "rt_bolts"
	rat.hurt(1.0e9, {"type": "test"})
	await frames(5)
	var dropped := get_tree().get_nodes_in_group("pickups").filter(func(p: Node) -> bool:
		return is_instance_valid(p) and p.d.get("item", "") == "rt_bolts" and p.global_position.distance_to(where) < 1.5)
	Events.off("item.stolen", took)
	Events.off("item.hoarded", left)
	say(stolen[0] and held and not is_instance_valid(it2) and not dropped.is_empty(),
		"  killed carrying another, it drops it where it falls (took it: %s, carrying: %s, %d there)" % [stolen[0], held, dropped.size()])
	await _out_of_reach()


## A rat by the caved-in drop-off, a locket lying in the rubble and another inside a crate's box: it never goes for the
## first, and gives the second up (GIVE_UP seconds after it last came a metre nearer: within 15 s), for good.
func _out_of_reach() -> void:
	var rat: Actor = level.spawn_thing({"actor": "rt_rat", "faction": "monsters", "lounge": "none"}, Vector2i(16, 30))
	await frames(10)
	var buried: Node3D = level.spawn_thing({"item": "rt_locket", "rest": true}, Vector2i(15, 30))
	var went := false
	for f in 60:
		went = went or rat.steal.after() == buried
		await frames(1)
	buried.queue_free()
	# (in a cell within its reach, 6 m: a cell further off was found only if its wandering happened to bring it near,
	# and how it wanders changed with what else the floor holds; 14 Dec)
	var crate: Node3D = level.spawn_thing({"prop": "crate", "blocks": false}, Vector2i(17, 31))
	var boxed: Node3D = level.spawn_thing({"item": "rt_locket", "rest": true}, Vector2i(17, 31))
	var first := -1
	var gave_up := -1
	for f in 1500:
		if first < 0 and rat.steal.after() == boxed:
			first = f
		if first >= 0 and rat.steal.after() != boxed:
			gave_up = f - first
			break
		await frames(1)
	var again := false
	for f in 180:
		again = again or rat.steal.after() == boxed
		await frames(1)
	say(not went and first >= 0 and gave_up > 0 and gave_up < 60 * 15 and not again and is_instance_valid(boxed),
		"a Mall Rat never goes for a locket in the caved-in rubble (went: %s), and gives up one in a crate's box it cannot reach (%.1f s), for good (again: %s)" % [went, gave_up / 60.0, again])
	for n in [rat, crate, boxed]:
		if is_instance_valid(n):
			n.queue_free()


## Does what the rat carries ride on its head bone? (Set into how[1], after the steal has put it there.)
func _in_jaws(rat: Actor, how: Array) -> void:
	var sk := LM.find_type(rat.vis, "Skeleton3D") as Skeleton3D
	how[1] = sk != null and sk.get_children().any(func(c: Node) -> bool:
		return c is BoneAttachment3D and (c as BoneAttachment3D).bone_name == "head" and c.get_child_count() > 0)
