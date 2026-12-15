extends SelfTestPart
## Port Liberty's Floor One, played by script (it runs instead of the standard parts; the design doc "Port Liberty:
## level spec", Section 2). The player is made to last; one visit, every way through, one after another.
##   The place: the account's systems kept from the Gate, the fountains leaking, the garden dark, the air off; the mites
##     in the plaza and their maker, the creepers, the Lost Guest, the leech; the fountain shuts the cells it stands on.
##     The garden's creepers at rest: two puddles on the floor, one a bag of goo hanging from the ceiling.
##   The drained counter: the leech clinging by it drains the pharmacy's pill counter dark, and its shelf refuses; the
##     leech dead, the counter sells a dose, carried.
##   The shut way (no shot fired): a Valued Customer, Old Fashioned opens the staff door; the valves shut the fountains;
##     every Fizz Mite withers and the maker stops.
##   The sterile way: a Fizz Mite sample to Doctor Happy, who sterilizes the fountains; a mite made then withers; Dry
##     Martini gives purified water; Doctor Happy joins the bunker.
##   The garden: Professor Brain gives the Hacking for Miss Absolutely's diagnostic, which opens the garden's back door;
##     the lighting panel lights the garden, the creeper on the ceiling lets go and drops to the floor, and every Velvet
##     Creeper withers; Duchess's module makes a High Roller.
##   Room 117: the air plant key runs the vents, and the Lost Guest, who needs stale air, dies; the recordings.
##   Recruits: Lovelace's pep talk is a condition; she and Fizzy join the bunker.
##   Kept: after a save and a restore, the garden lit, the fountains sterile, the vents on, a High Roller; a valve shut
##     by hand holds through a save, and is forgotten a day later.
## Then the standard footprints and movement parts, and last, up the guest escalator to Floor Two.

const PLACE := "port_liberty"


func replaces_standard() -> bool:
	return true


func run() -> void:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	Debug.carry_anything = true
	await frames(20)
	_place()
	_creepers_resting()
	await _drained_counter()
	await _shut_way()
	await _sterile_way()
	await _garden()
	await _room117()
	await _recruits()
	await _kept_and_saved()
	_forget()
	await runner.part("footprints").run()
	await _movement()
	await _ride_up()


func w(key: String) -> String:
	return Words.text("@pl.f1." + key)


func _sys(name: String) -> String:
	return str(level.systems.state.get(name, ""))


func _fx(effects: Array) -> void:
	Game.run_effects(effects)


func _system(name: String, to: String) -> void:
	_fx([{"type": "system", "system": name, "to": to}])


## Take what was just dropped: a pickup is armed half a second after it is made.
func grab(kind: String) -> int:
	await frames(40)
	await take(kind)
	return 1 if Profile.keyring().has(kind) or int(Game.haul.get(kind, 0)) > 0 else 0


func kinds_lying(kind: String) -> int:
	return level.get_children().filter(func(n: Node) -> bool:
		return n is Pickup and is_instance_valid(n) and not n.is_queued_for_deletion() and n.d.get("item", "") == kind).size()


## Talk to a robot: come up to it and give it time to notice, then take the option.
func talk(tag: String, label: String) -> bool:
	var n: Node3D = thing(tag)
	pl.global_position = n.global_position + n.global_transform.basis.z * 2.2 + Vector3(0, 0.05, 0)
	look_at(n.global_position + Vector3(0, 1.4, 0))
	await frames(30)
	return await pick(n, label)


func _close() -> void:
	if Game.hud.in_panel():
		Game.hud.close_panel()


# ---------------------------------------------------------------- the place
func _place() -> void:
	var systems := _sys("fountains") == "leaking" and _sys("sterilizer") == "off" and _sys("garden") == "dark" \
		and _sys("air") == "off" and level.systems.kept("tier") and level.systems.kept("status")
	var cast := kinds("pl_fizz_mite").size() == 3 and kinds("pl_velvet_creeper").size() == 3 \
		and kinds("pl_lost_guest").size() == 1 and kinds("pl_neon_leech").size() == 1
	var maker := thing("pl_mite_maker") as Maker
	var idle := maker != null and not maker.working()
	var fountain := level.is_blocked(Vector2i(27, 11), 0)
	say(systems and cast and idle and fountain,
		"Floor One: the account kept, the fountains leaking, the garden dark, the air off; mites, creepers, the Lost Guest and the leech; the fountain shuts its cells (%s %s %s %s; %d %d %d %d)" % [
			systems, cast, idle, fountain, kinds("pl_fizz_mite").size(), kinds("pl_velvet_creeper").size(),
			kinds("pl_lost_guest").size(), kinds("pl_neon_leech").size()])


## The garden's Velvet Creepers at rest (Eric, 14 Dec): a puddle on the floor (its dormant clip) or a bag of goo
## hanging from the ceiling (its climb's hang clip).
func _creepers_resting() -> void:
	var hanging := 0
	var puddles := 0
	for c in kinds("pl_velvet_creeper"):
		var clip: String = c.anim.current_animation if c.anim else ""
		if c.surf == 2 and clip == "hang":
			hanging += 1
		elif c.surf == 0 and clip == "puddle":
			puddles += 1
	say(hanging == 1 and puddles == 2,
		"the garden's Velvet Creepers at rest: one a bag of goo hanging from the ceiling, two puddles on the floor (%d %d)" % [hanging, puddles])


# ---------------------------------------------------------------- the leech and the pill counter
func _drained_counter() -> void:
	await frames(40)
	var drained := Game.has_flag("drained:pl_counter")
	Game.credits = 200
	var refused := not await pick(thing("pl_counter"), w("counter.mend"))
	_close()
	var leech: Actor = kinds("pl_neon_leech")[0]
	leech.hurt(leech.hp + 1.0, {})
	await frames(40)
	var back := not Game.has_flag("drained:pl_counter")
	var sold := await pick(thing("pl_counter"), w("counter.mend"))
	_close()
	say(drained and refused and back and sold and pl.doses.count("pl_dose_mend") == 1,
		"the leech by the pill counter drains it dark and its shelf refuses; the leech dead, it sells a dose, carried (%s %s %s %s %d)" % [
			drained, refused, back, sold, pl.doses.count("pl_dose_mend")])


# ---------------------------------------------------------------- past the plaza: the valves (no shot fired)
func _shut_way() -> void:
	_system("tier", "valued")
	await talk("pl_old_fashioned", w("oldfashioned.back"))
	_close()
	var opened := Game.has_flag("pl_staffdoor") and not shut(door(30, 21))
	await pick(thing("pl_valves"), w("valves.shut"))
	_close()
	go(Vector2i(28, 13))                             # into the plaza: the maker would start, but the feed is shut
	await frames(150)
	var maker := thing("pl_mite_maker") as Maker
	var withered := kinds("pl_fizz_mite").is_empty()
	say(opened and _sys("fountains") == "shut" and withered and not maker.working(),
		"the plaza with no shot fired: Old Fashioned opens the staff door, the valves shut the feed, every mite withers, the maker stops (the ride up is the last check)")


# ---------------------------------------------------------------- the sterile way, and Doctor Happy
func _sterile_way() -> void:
	_system("fountains", "leaking")                  # (as on the next day: the valve did not hold)
	var samples := await take("pl_mite_sample")
	await talk("pl_happy", w("happy.sample"))
	_close()
	await talk("pl_happy", w("happy.sterilize"))
	_close()
	var sterile := _sys("sterilizer") == "on" and Game.has_flag("pl_sterile")
	level.spawn_thing({"actor": "pl_fizz_mite", "at": [28, 9], "alert": true}, Vector2i(28, 9))
	await frames(150)
	var withered := kinds("pl_fizz_mite").is_empty()
	await talk("pl_martini", w("martini.safe"))
	_close()
	await frames(5)
	var water := kinds_lying("pl_purified_water") == 1
	await talk("pl_happy", w("happy.join"))
	_close()
	say(samples > 0 and sterile and withered and water and HomeStaff.hired("pl_doctor_happy"),
		"the sterile way: a mite sample to Doctor Happy, the fountains sterilized, a mite made then withers; Dry Martini's water; Doctor Happy joins the bunker")


# ---------------------------------------------------------------- the Moonlight Garden, and Duchess
func _garden() -> void:
	pl.doses.add("pl_dose_professor")
	pl.doses.take("pl_dose_professor")
	var brain := CharacterSheet.rank(CharacterSheet.current(), "hacking") >= 1
	await talk("pl_absolutely", w("absolutely.run"))
	_close()
	var backdoor := Game.has_flag("pl_backdoor") and not shut(door(9, 4))
	await pick(thing("pl_breaker"), w("breaker.on"))
	_close()
	go(Vector2i(10, 5))
	await frames(90)
	var dropped := true                              # the light hurts them, and the one on the ceiling lets go of it
	for c in kinds("pl_velvet_creeper"):
		dropped = dropped and c.surf != 2
	await frames(270)
	var withered := kinds("pl_velvet_creeper").is_empty()
	await take("pl_etiquette_module")
	await talk("pl_duchess", w("duchess.module"))
	_close()
	var creds := await grab("pl_vip_credentials")
	say(brain and backdoor and _sys("garden") == "lit" and dropped and withered and _sys("tier") == "high_roller" and creds == 1,
		"the garden: Professor Brain's Hacking runs Miss Absolutely's diagnostic, the back door opens, the lights come up, the creeper on the ceiling drops and every creeper withers; Duchess makes a High Roller")


# ---------------------------------------------------------------- Room 117
func _room117() -> void:
	var keys := await take("pl_vent_key")
	await pick(thing("pl_vents"), w("vents.key"))
	_close()
	go(Vector2i(16, 5))
	await frames(300)
	var gone := kinds("pl_lost_guest").is_empty()
	var tapes := await take("pl_recordings")
	say(keys > 0 and _sys("air") == "on" and gone and tapes > 0,
		"Room 117: the air plant key runs the vents, the Lost Guest dies of fresh air, and Miss Peaches' recordings are found")


# ---------------------------------------------------------------- recruits
func _recruits() -> void:
	await talk("pl_lovelace", w("lovelace.pep"))
	_close()
	var pep := pl.afflictions != null and pl.afflictions.has("pl_pep_talk")
	await talk("pl_lovelace", w("lovelace.join"))
	_close()
	await talk("pl_fizzy", w("fizzy.join"))
	_close()
	say(pep and HomeStaff.hired("pl_lovelace") and HomeStaff.hired("pl_fizzy") and HomeStaff.count() >= 3,
		"Lovelace's pep talk works on the player; she and Fizzy join the bunker (%d staff)" % HomeStaff.count())


# ---------------------------------------------------------------- kept and saved
func _kept_and_saved() -> void:
	_system("fountains", "shut")
	var saved: String = main.save_game(true)
	var back: bool = main.restore_game()
	await arrived()
	await frames(30)
	level = main.level
	pl = main.player
	var after := _sys("garden") == "lit" and _sys("sterilizer") == "on" and _sys("air") == "on" and _sys("fountains") == "shut" \
		and _sys("tier") == "high_roller" and Game.has_flag("pl_duchess_done") and kinds("pl_lost_guest").is_empty()
	say(saved != "" and back and after,
		"after a save and a restore: the garden lit, the fountains sterile and shut, the vents on, a High Roller, Duchess's module returned")


## A valve shut by hand does not hold: laid back the same day it is as it was; a day later it starts as the level says.
func _forget() -> void:
	var mem := level.systems.remember()
	var same := LevelSystems.new(level)
	same.recall(mem, 0)
	var later := LevelSystems.new(level)
	later.recall(mem, 1)
	say(same.state.get("fountains", "") == "shut" and later.state.get("fountains", "") == "leaking" and later.state.get("garden", "") == "lit",
		"a system written forget holds through a save, and a day later starts as its level says (the fountains leak again; the garden stays lit)")


## Up the guest escalator: it sets its flag and carries a Guest to Floor Two, at the escalator head (the last check: the
## test ends on Floor Two).
func _ride_up() -> void:
	_close()
	var asked: Array = []
	var heard := func(lv: String, arrive: String, _show: String) -> void:
		asked.append([lv, arrive, Game.has_flag("pl_f1_escalator")])
	Game.travel_requested.connect(heard)
	await pick(thing("pl_escalator"), w("escalator.ride"))
	await arrived()
	await frames(30)
	Game.travel_requested.disconnect(heard)
	level = main.level
	pl = main.player
	var up: bool = level.data.get("id", "") == "pl_f2" and level.cell_of(pl.global_position).distance_to(Vector2i(23, 24)) <= 1.5
	var at_top := level.cell_of(pl.global_position)
	var n2: Node3D = null
	for t in level.things.values():                  # Floor Two's way down: the escalator at its head
		if t is Prop and str(t.e.get("prop", "")) == "pl_escalator":
			n2 = t
	if n2 != null:
		n2.use(pl)
		await frames(5)
		await arrived()
		await frames(30)
		level = main.level
		pl = main.player
	var back: bool = level.data.get("id", "") == "pl_f1" and level.cell_of(pl.global_position).distance_to(Vector2i(30, 8)) <= 1.5
	say(asked.size() == 1 and asked[0][0] == "pl_f2" and asked[0][1] == "escalator" and asked[0][2] and up and back,
		"up the guest escalator: its flag set, the ride carries the Guest to Floor Two's escalator head (%s, at %s), and Floor Two's escalator brings them back to its foot (%s)" % [
			asked, at_top, back])


func _movement() -> void:
	_close()
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	go(Vector2i(16, 16))
	await frames(5)
	await runner.part("movement").run()
