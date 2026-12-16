extends SelfTestPart
## The Rhythm Room's own test (it runs instead of the standard parts): rhythm floors (RhythmFloor, ActorWatcher, an
## actor that keeps step; SPEC.md 4.5, 5.20).
##   The routine: a wave and a checker light the plates they should, beat by beat.
##   The beat: a floor counts its beats in time, and on the last beat of its song the way out opens, then seals.
##   Standing still: on the Steady floor (every plate lit) the player who stands still is shot; one who keeps moving
##     is not.
##   The wave: riding the lit band beat after beat the player is never shot; caught off it when the beat falls, they
##     are, and the Dancers who keep step go for them, and let them be again once back in step.
##   Others: a follower left standing on a floor is shot; a Dancer dazed by a burst, standing still on the floor, is
##     shot too, by its own turret.
##   The Tagger Gun (Paint): its shots leave splats; the Wave floor's turret painted over is blind for good, and the
##     player caught off the band is not shot; a Dancer painted sees again after its seconds; a roach wipes its eyes;
##     the camera painted near its eye looks no more; the level remembers the turret blind.
##   Stopped: the floor disabled (the DJ's power cut), nobody is judged.

var steady: RhythmFloor
var wave: RhythmFloor


func replaces_standard() -> bool:
	return true


func run() -> void:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	steady = level.rhythm_floors.get("steady") as RhythmFloor
	wave = level.rhythm_floors.get("wave") as RhythmFloor
	ActorFollow.everyone(level, false)               # the escort waits where it is, off the floors, for now
	await frames(20)
	_routine()
	await _the_beat()
	await _standing_still()
	await _the_wave()
	await _others()
	await _tagger()
	await _stopped()


## Frames until `ok` holds (at most `limit`); -1 if it never did.
func _until(ok: Callable, limit: int) -> int:
	for i in limit:
		if ok.call():
			return i
		await frames(1)
	return -1


## Wait for the next beat to fall, then a frame.
func _next_beat(f: RhythmFloor) -> void:
	var n := f.beat_n
	await _until(func() -> bool: return f.beat_n != n, 60)
	await frames(1)


func _dancers() -> Array:
	return (level.things_by_tag.get("dancers", []) as Array).filter(func(a: Variant) -> bool:
		return is_instance_valid(a) and a is Actor and not a.dead)


# ---------------------------------------------------------------- the routine
func _routine() -> void:
	var sz := Vector2i(6, 4)
	var st := {"kind": "wave", "width": 2, "advance": 1}
	var cols := func(into: int) -> Array:
		return range(6).filter(func(x: int) -> bool: return RhythmFloor.lit(st, x, 0, sz, into))
	var ok: bool = cols.call(0) == [0, 1] and cols.call(1) == [1, 2] and cols.call(5) == [0, 5]
	var ck := {"kind": "checker", "every": 2}
	ok = ok and RhythmFloor.lit(ck, 0, 0, sz, 0) and not RhythmFloor.lit(ck, 1, 0, sz, 0) and RhythmFloor.lit(ck, 1, 0, sz, 2) \
		and RhythmFloor.lit(ck, 0, 0, sz, 1)
	var down := {"kind": "wave", "width": 1, "advance": 1, "along": "y"}
	ok = ok and RhythmFloor.lit(down, 3, 2, sz, 2) and not RhythmFloor.lit(down, 3, 1, sz, 2)
	say(ok, "the routine: a wave two plates wide moves a plate a beat and comes round again; a checker swaps every two beats; a wave can run down the floor")


# ---------------------------------------------------------------- the beat and the song
func _the_beat() -> void:
	var n0 := wave.beat_n
	await frames(300)                                # five seconds: eight beats of 0.6 s and a third
	var beats := wave.beat_n - n0
	var door := level.things_by_tag.get("way_out", [null])[0] as Door
	var shut0 := door != null and door.sealed
	var song := wave.beats_in_song()
	var opened := await _until(func() -> bool: return door != null and not door.sealed, 900)
	var at := wave.beat_n % song
	var resealed := await _until(func() -> bool: return door.sealed, 300)
	say((beats == 8 or beats == 9) and song == 20 and shut0 and opened >= 0 and at == 0 and resealed >= 150 and resealed <= 200,
		"the floor keeps the beat (%d in 5 s); on the last beat of its 12 s song the way out opens, and seals 3 s later" % beats)


# ---------------------------------------------------------------- standing still
func _standing_still() -> void:
	var c := Vector2i(3, 4)
	go(c)
	var hp0 := pl.hp
	await frames(150)                                # 2.5 s standing still on a lit plate
	var shot := pl.hp < hp0
	var judged := steady.judged(pl, 2.0)
	go(Vector2i(7, 8))
	await frames(150)
	var hp1 := pl.hp
	for i in 10:                                     # keeping moving round the plates for 3 s
		go(Vector2i(2 + i % 3, 2 + (i / 3) % 3))
		await frames(18)
	say(shot and judged and pl.hp == hp1, "on the Steady floor, standing still: shot (%.0f); keeping moving: never" % (hp0 - hp1))
	go(Vector2i(7, 8))


# ---------------------------------------------------------------- the wave
func _lit_cell(f: RhythmFloor, lit: bool) -> Vector2i:
	for y in f.size.y:
		for x in f.size.x:
			var c := f.cell0 + Vector2i(x, y)
			if f.lit_cell(c) == lit:
				return c
	return f.cell0


func _the_wave() -> void:
	await frames(400)                                # what the last check set off is over
	var dancers := _dancers()
	var calm := dancers.all(func(a: Actor) -> bool: return a.target() == null)
	var hp0 := pl.hp
	for i in 8:                                      # each beat, onto a plate lit for the next
		await _next_beat(wave)
		go(_lit_cell(wave, true) + Vector2i(0, i % 2))
	await _next_beat(wave)
	var rode := pl.hp == hp0 and not wave.judged(pl, 6.0)
	go(_lit_cell(wave, false))                       # caught off the band when the beat falls
	await _next_beat(wave)
	var caught := wave.judged(pl, 1.0) and pl.hp < hp0
	await frames(30)
	var went := dancers.filter(func(a: Actor) -> bool: return a.target() == pl).size()
	go(Vector2i(7, 8))                                # off the floor, and left alone long enough
	var let_be := await _until(func() -> bool: return dancers.all(func(a: Actor) -> bool: return a.target() != pl), 720)
	say(calm and rode, "riding the lit band beat after beat, the player is never shot, and the Dancers only dance")
	say(caught and went >= 1, "  caught off it when the beat falls: shot, and the Dancers who keep step go for them (%d)" % went)
	say(let_be >= 300, "  six seconds back in step, the Dancers let them be (%.1f s)" % (let_be / 60.0))


# ---------------------------------------------------------------- others on the floor
func _others() -> void:
	var esc: Actor = (level.things_by_tag.get("escort", []) as Array)[0]
	var hp0 := esc.hp
	esc.follower.follow_me(false)
	go(Vector2i(3, 2))                                # the player on the Steady floor; the escort comes to stand by them
	var shot := await _until(func() -> bool: return esc.hp < hp0, 900)
	go(Vector2i(7, 8))
	ActorFollow.everyone(level, false)
	say(shot >= 0, "a follower standing still at its place on a floor is shot (%.1f s)" % (shot / 60.0))
	var d: Actor = _dancers()[0]
	d.global_position = level.center(Vector2i(4, 3))   # a Dancer on the Steady floor ...
	var dhp := d.hp
	Burst.go(level, d.global_position, "rt_qualia", {"radius": 2.0, "robots": true, "sleep": 3.0})
	var hit := await _until(func() -> bool: return d.dead or d.hp < dhp, 180)
	say(hit >= 0, "  a Dancer dazed by a burst, standing still on the floor, is shot by the turret (%.1f s)" % (hit / 60.0))


# ---------------------------------------------------------------- the Tagger Gun
func _shoot_paint(at: Vector3) -> void:
	var from := pl.global_position + Vector3(0, 1.4, 0)
	var dir := (at - from).normalized()
	Projectile.launch(level, "paint", from + dir * 0.5, dir, 0.0, pl, true)
	await frames(45)


func _tagger() -> void:
	var gun: Dictionary = LM.get_def("weapons", "tagger")
	say(gun.get("ammo", "") == "paint" and float(gun.get("damage", 1)) == 0.0 and LM.get_def("items", "tagger").get("weapon", "") == "tagger",
		"the Tagger Gun: no harm, paint for ammunition, and a pickup")
	go(Vector2i(9, 7))
	var turret: Actor = thing("wave_turret")
	var hp0 := turret.hp
	await _shoot_paint(turret.eye())
	var splats := get_tree().get_nodes_in_group("paint_splats").size()
	say(turret.is_blind() and not turret.watcher.watching() and turret.hp == hp0 and splats >= 1
		and turret.remember().get("blind", false), "painted over, the Wave floor's turret is blind for good (no harm done, a splat, remembered)")
	var hp1 := pl.hp
	for i in 3:                                      # caught off the band, beat after beat
		await _next_beat(wave)
		go(_lit_cell(wave, false))
	await _next_beat(wave)
	await frames(20)
	say(wave.judged(pl, 2.0) and pl.hp == hp1, "  out of step on its floor, the player is not shot")
	go(Vector2i(7, 9))
	var d: Actor = _dancers()[0]
	d.global_position = level.center(Vector2i(10, 9))
	await frames(5)
	await _shoot_paint(d.eye())
	var blind := d.is_blind()
	await frames(780)                                # its 12 s, and a little
	say(blind and not d.is_blind(), "  a Dancer painted is blind, and wipes it off after its seconds")
	var roach := level.spawn_thing({"actor": "roach", "alert": false}, Vector2i(5, 8)) as Actor
	await frames(5)
	await _shoot_paint(roach.global_position + Vector3(0, 0.3, 0))
	say(not roach.is_blind(), "  a roach wipes its eyes")
	var cam: PropWatch = thing("camera").get_node("Watch") as PropWatch
	go(Vector2i(12, 3))
	await frames(30)
	var saw := cam.seeing
	await _shoot_paint(cam.eye_at())
	await frames(30)
	say(saw and cam.painted and not cam.working() and not cam.seeing and thing("camera").remember().get("painted", false),
		"  the camera painted near its eye looks no more (remembered)")


# ---------------------------------------------------------------- stopped
func _stopped() -> void:
	Game.run_effects([{"type": "disable", "tag": "steady_floor"}, {"type": "pacify", "tag": "steady_turret"}])
	go(Vector2i(3, 3))
	var hp0 := pl.hp
	await frames(180)
	say(not steady.playing and not steady.judged(pl, 10.0) and pl.hp == hp0,
		"the floor stopped (the DJ's power cut): standing still on it, nobody is judged")
