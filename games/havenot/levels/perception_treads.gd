extends RefCounted
## What the Listening Post's test asks of tracks (ActorTreads; Eric, 16 Dec, of the simple Eggbot: "make the 'tank
## treads' appear to move driven by wheels ... When the Eggbot rotates, one tread stops and the other rotates the bot",
## and its egg's top "its own object so the yellow eye can rotate like a tank turret ... move and track independently").
## An Eggbot is made in the hall facing east, its own thinking stopped, and carried by the test: 0.3 m ahead (its hubs
## turned by that over their radius), on to 3 m (both treads run alike, each belt rolled by as many links); then turned
## on the spot a quarter to the left (the left tread stands, the right runs the quarter circle, and the body has gone
## round the left tread, which has not moved) and back to the right (the other way about). Then, thinking again and
## woken, with the player off to its left: its turret is on them before its hull has come round.

var t: SelfTestPart


func _init(part: SelfTestPart) -> void:
	t = part


func run() -> void:
	var m := t.level.spawn_thing({"actor": "eggbot", "face": "e"}, Vector2i(3, 6)) as Actor
	await t.frames(2)
	if m == null or m.treads == null:
		t.say(false, "an Eggbot has treads (none)")
		return
	m.set_physics_process(false)                     # the test carries it
	var tr: ActorTreads = m.treads
	var spec: Dictionary = m.d["treads"]
	var s: float = m.vis.scale.x
	await _ahead(m, 0.3)
	var sk := LM.find_type(m.vis, "Skeleton3D") as Skeleton3D
	var hub := sk.find_bone(str(spec["wheels_l"][0]))
	var turned := rad_to_deg((sk.get_bone_rest(hub).basis.get_rotation_quaternion().inverse() * sk.get_bone_pose_rotation(hub)).get_angle())
	var want := rad_to_deg(0.3 / (float(spec["wheel"]) * s))
	t.say(absf(turned - want) < 6.0, "0.3 m ahead, an Eggbot's hubs turn by that over their radius (%.0f degrees; %.0f wanted)" % [turned, want])
	await _ahead(m, 2.7)
	var belt := LM.find_node(m, str(spec["belts"][1])) as MeshInstance3D
	var roll: float = belt.get_instance_shader_parameter("roll") if belt else 0.0
	t.say(absf(tr.ran(0) - 3.0) < 0.15 and absf(tr.ran(1) - 3.0) < 0.15 and absf(roll - tr.ran(1) / (float(spec["link"]) * s)) < 0.5,
		"  3 m ahead, both treads run 3 m (%.2f, %.2f) and the belts roll as many links (%.0f)" % [tr.ran(0), tr.ran(1), roll])
	await _spin(m, tr, PI / 2, 0, "left")
	await _spin(m, tr, -PI / 2, 1, "right")
	await _turret(m)
	m.hurt(m.hp * 10.0 + 10000.0, {"type": "physical"})
	await t.frames(20)
	t.pl.hp = t.pl.max_hp


func _ahead(m: Actor, metres: float) -> void:
	var n := int(round(metres / 0.05))
	var step: Vector3 = m.global_basis.z.normalized() * (metres / n)
	for i in n:
		m.global_position += step
		await t.frames(1)
	await t.frames(2)


## Turned `angle` on the spot over 45 frames: tread `inner` stands (and stays where it was), the other runs round.
func _spin(m: Actor, tr: ActorTreads, angle: float, inner: int, way: String) -> void:
	var half: float = float(m.d["treads"]["gauge"]) * m.vis.scale.x * 0.5
	var side := 1.0 if inner == 0 else -1.0
	var pivot: Vector3 = m.global_position + m.global_basis.x.normalized() * (half * side)
	var was := [tr.ran(0), tr.ran(1)]
	var from: Vector3 = m.global_position
	for i in 45:
		m.rotation.y += angle / 45.0
		await t.frames(1)
	await t.frames(2)
	var after: Vector3 = m.global_position + m.global_basis.x.normalized() * (half * side)
	var stood: float = tr.ran(inner) - was[inner]
	var ran: float = tr.ran(1 - inner) - was[1 - inner]
	var moved := Vector2(m.global_position.x - from.x, m.global_position.z - from.z).length()
	var chord := 2.0 * half * sin(absf(angle) / 2.0)
	t.say(absf(stood) < 0.02 and absf(ran - absf(angle) * half * 2.0) < 0.08 and absf(moved - chord) < chord * 0.15
		and Vector2(after.x - pivot.x, after.z - pivot.z).length() < 0.06,
		"turned a quarter %s on the spot, the inner tread stands (%.2f m) and the outer runs %.2f m (%.2f wanted); the body goes round the stopped tread (%.2f m, %.2f wanted; the tread %.2f m from where it was)" % [
			way, stood, ran, absf(angle) * half * 2.0, moved, chord, Vector2(after.x - pivot.x, after.z - pivot.z).length()])


## Thinking and woken (and over its start, which turns it to what woke it), then the player off to its left: the
## turret turns to them faster than the hull does.
func _turret(m: Actor) -> void:
	m.set_physics_process(true)
	t.pl.global_position = m.global_position + m.global_basis.z.normalized() * 6.0 + Vector3(0, 0.05, 0)
	t.pl.velocity = Vector3.ZERO
	m.alert("woken", t.pl.global_position)
	await t.frames(60)
	var left: Vector3 = m.global_basis.x.normalized()
	t.pl.global_position = m.global_position + left * 6.0 + Vector3(0, 0.05, 0)
	t.pl.velocity = Vector3.ZERO
	await t.frames(24)
	var to: Vector3 = t.pl.global_position - m.global_position
	var bore: Vector3 = m.aim.bore() if m.aim else Vector3.ZERO
	var off := rad_to_deg(Vector2(bore.x, bore.z).angle_to(Vector2(to.x, to.z)))
	var body := rad_to_deg(Vector2(m.global_basis.z.x, m.global_basis.z.z).angle_to(Vector2(to.x, to.z)))
	t.say(m.aim != null and m.aim.active() and absf(off) < 15.0 and absf(body) > 25.0,
		"woken, with the player to its left, its turret is on them (%.0f degrees off) before its hull has come round (%.0f degrees off)" % [off, body])
