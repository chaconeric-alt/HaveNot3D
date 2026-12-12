extends RefCounted
## What the Listening Post's test asks of a long body (ActorSpine; Eric, 12 Dec: the Chatterpillar, "slithering like a
## snake"). A Chatterpillar is made in the hall, its own thinking stopped, and carried by the test: 3 m straight east,
## then a quarter turn to the north round a curve 2 m across. Its tail must lie back along the way it came (bent toward
## east from its new heading, more toward the tip, the near bones less), no further off than its def's `most`; and
## standing still past its `settle`, the body must straighten behind it.

var t: SelfTestPart


func _init(part: SelfTestPart) -> void:
	t = part


func run() -> void:
	var m := t.level.spawn_thing({"actor": "chatterpillar", "face": "e"}, Vector2i(3, 6)) as Actor
	await t.frames(2)
	if m == null or m.spine == null:
		t.say(false, "a Chatterpillar has a spine (none)")
		return
	m.set_physics_process(false)                     # the test carries it
	var at: Vector3 = m.global_position
	var yaw := PI / 2                                # facing east (+X): face_yaw("e")
	m.rotation.y = yaw
	for i in 30:                                     # 3 m east, a tenth a frame
		at.x += 0.1
		m.global_position = at
		await t.frames(1)
	var r := 2.0
	var c := at + Vector3(0, 0, -r)                  # turning left, to the north (-Z), round c
	for i in 30:
		var a := PI / 2 * (i + 1) / 30.0
		m.global_position = c + Vector3(r * sin(a), 0, r * cos(a))
		m.rotation.y = yaw + a
		await t.frames(1)
	for i in 10:                                     # on north, a little, the bones easing round
		m.global_position += Vector3(0, 0, -0.1)
		await t.frames(1)
	var sp: ActorSpine = m.spine
	var n := sp.bones()
	var first := sp.bend(0)
	var last := sp.bend(n - 1)
	var most := float(m.d["spine"].get("most", 100.0))
	t.say(n >= 10 and absf(last) > 45.0 and absf(last) <= most + 0.5 and absf(last) > absf(first) and signf(last) == signf(sp.bend(n / 2)),
		"a Chatterpillar's tail lies back along its way round a corner, more toward its tip (%d bones: the first %.0f degrees off its heading, the middle %.0f, the tip %.0f; most %.0f)" % [
			n, first, sp.bend(n / 2), last, most])
	await t.frames(int((float(m.d["spine"].get("settle", 2.0)) + 1.5) * 60))
	t.say(absf(sp.bend(n - 1)) < 3.0, "standing still, its body straightens behind it (the tip %.1f degrees off)" % sp.bend(n - 1))
	m.set_physics_process(true)
	m.hurt(m.hp * 10.0 + 10000.0, {"type": "physical"})
	await t.frames(20)
