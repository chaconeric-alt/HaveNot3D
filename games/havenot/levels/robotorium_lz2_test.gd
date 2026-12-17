extends SelfTestPart
## Landing Zone 2, played by script (it runs instead of the standard parts; the design doc's tab "4-5 Landing Zone 2
## and Concourse B: area spec", sections 4 and 6). The player is made to last.
##   The place: its four ways in (from A's fire shutter and its staff door, Lift 2, and back from B), the Ledge and the
##     balcony under the sky, the gallery round the lounge reached up its stair, the balcony up the Ledge's.
##   The quiet way and the cocoon: the cocoon burned before a call, its plate dropped; Lubricant, Plain bought at Heavy
##     Fuel and the winding gear oiled; the car comes up in silence with nothing woken. Then down to the Ground Floor and
##     back, the level's memory forgotten: a first visit again.
##   The Long Ride, the loud way: the call panel; at 10 s the planters' roaches awake, at 15 s the first vent bursts,
##     at 20 s the cocoon hatches the Gamma, at 50 s the car is up and two stragglers come; it opens only when the last
##     of them is dead.
##   Alastair: the ride down to the Ground Floor's Lobby 2 behind its show, Lift 2 powered for good (a world flag), the
##     lobby's shutter open; Lift 2 back up.
##   The Monoids bribed (playtest, 16 Dec), before the visit is forgotten: they split up, one to each key switch, and
##     turn both keys together, facing them, the keys seen turning; the airlock opens with no hand of the player's on
##     either.
##   The second key: alone, key switch 1 springs back; a Virtuous signalled through the glass and Alastair asked, each
##     goes to key switch 2; the two keys together, both seen turned, the airlock opens.
##   Compliance at its post (playtest, 16 Dec): a re-education drone talked to says its own words under its own
##     kicker and offers no "Show me what you do on duty" (asked of one on duty, it had crashed); asked anyway, nothing.
##   The recycling well in the lounge (playtest, 16 Dec): it lists the salvage in the pack, not a trophy, at 60% of its
##     worth; one kind recycled, then all of it: out of the pack, the credits keeping 60%; then it has nothing to take.
##   The screening: a Qualia Cartridge from the lockbox, and the chamber turns caustic, Compliance at war.
##   Captured: taken in (the level's detention), weapons in the confiscation locker, the cell sealed; the remorse capsule
##     lets them out for 25 points, the locker gives the guns back.
##   Screening off at the booth, and through, cartridge and all, into Concourse B.
## Then the standard movement part.


func replaces_standard() -> bool:
	return true


func w(key: String) -> String:
	return Words.text("@rt.lz2." + key)


func _tough() -> void:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp


func run() -> void:
	_tough()
	Debug.carry_anything = true
	await frames(20)
	_place()
	await _quiet_way()
	await _monoid_keys()
	await _fresh_visit()
	await _long_ride()
	await _alastair()
	await _second_key()
	await _compliance_talk()
	await _recycling()
	await _screening()
	await _captured()
	await _through()
	await runner.part("movement").run()


func _ride_actors() -> Array:
	return (level.things_by_tag.get("ride", []) as Array).filter(func(a: Variant) -> bool:
		return is_instance_valid(a) and a is Actor and not a.dead)


func _kill(list: Array) -> void:
	for a in list:
		if is_instance_valid(a) and not a.dead:
			a.hurt(999999.0, {})


func _wait_level(id: String) -> void:
	var n := 0
	while (main.level_id() != id or main.travelling()) and n < 1200:
		await frames(1)
		n += 1
	await frames(3)
	level = main.level
	pl = main.player
	_tough()


## How many pickups of that kind lie in the level.
func _lying(kind: String) -> int:
	return level.get_children().filter(func(n: Node) -> bool:
		return n is Pickup and is_instance_valid(n) and not n.is_queued_for_deletion() and n.d.get("item", "") == kind).size()


# ---------------------------------------------------------------- the quiet way, and the cocoon burned
func _quiet_way() -> void:
	var cocoon: Prop = thing("cocoon")
	cocoon.hurt(500.0, {"type": "fire"})
	await frames(20)
	say(Game.has_flag("rt_lz2_cocoon_burned") and _lying("rt_gamma_plate") == 1,
		"the cocoon burned before any call: the Gamma dies in it, its chitin plate drops")
	Points.add(10, true)
	say(await pick(thing("heavy_fuel"), w("fuel.oil")), "Lubricant, Plain bought at the Heavy Fuel kiosk")
	await frames(40)
	await take("rt_oil_plain")
	say(await pick(thing("gear"), w("gear.oil")) and Game.has_flag("rt_lz2_oiled") and not Carrying.carries(pl, "rt_oil_plain"),
		"  and worked into Lift 2's winding gear")
	say(await pick(thing("call_panel"), w("call.call")) and Game.has_flag("rt_lz2_called") and not Game.has_flag("rt_lz2_loud"),
		"the car called, quiet")
	await frames(51 * 60)
	var awake := _ride_actors().filter(func(a: Actor) -> bool: return a.awake).size()
	say(Game.has_flag("rt_lz2_car") and not door(20, 2).is_locked() and awake == 0 and _ride_actors().size() == 9
		and kinds("rt_gamma").is_empty(), "  the car comes up in silence and opens, nothing woken (%d awake)" % awake)


## Down to the Ground Floor and back with the level forgotten: Landing Zone 2 as on a first visit.
func _fresh_visit() -> void:
	main.travel("robotorium_ground", "lift2")
	await _wait_level("robotorium_ground")
	State.forget_level("robotorium_lz2")
	main.travel("robotorium_lz2", "a")
	await _wait_level("robotorium_lz2")
	say(main.level_id() == "robotorium_lz2" and not Game.has_flag("rt_lz2_oiled") and thing("cocoon") != null
		and _ride_actors().size() == 9 and door(20, 2).is_locked(), "a first visit again: the cocoon whole, the car below")


# ---------------------------------------------------------------- the place
func _place() -> void:
	var ways := ["a", "staff", "lift", "b"]
	var found := ways.filter(func(k: String) -> bool: return not level.arrival(k).is_empty())
	say(found.size() == ways.size() and int(level.arrival("staff").get("level", 0)) == 1,
		"four ways in: from A's fire shutter and staff door (on storey 1), Lift 2, and back from B (%s)" % str(found))
	say(level.cell(1, 21, 0).get("sky", false) and level.cell(13, 21, 0).get("sky", false)
		and level.cell(20, 19, 1).get("sky", false) and not level.cell(10, 9, 0).get("sky", false),
		"the Ledge and the smoking balcony are under the sky; the lounge is not")
	var floored := [level.cell(5, 21, 0), level.cell(20, 19, 1)].all(func(c: Dictionary) -> bool:
		return not (level.ld.kit["styles"].get(str(c.get("style", "")), {}).get("floor", []) as Array).is_empty())
	say(floored, "  each has a floor under foot (playtest, 16 Dec: the sky showed through where none was laid)")
	var up := level.path(level.center(Vector2i(10, 12)), level.center(Vector2i(8, 4), 4.0))
	say(not up.is_empty() and absf(up[-1].y - 4.0) < 1.0, "the gallery round the lounge is reached up its stair (%s)"
		% (str(up[-1]) if not up.is_empty() else "no way"))
	var ledge := level.path(level.center(Vector2i(2, 12)), level.center(Vector2i(20, 19), 4.0))
	say(not ledge.is_empty() and absf(ledge[-1].y - 4.0) < 1.0, "the balcony is reached along the Ledge and up its stair")
	say(thing("cocoon") != null and thing("cocoon").visible and _ride_actors().size() == 9,
		"the cocoon hangs over the fountain; six roaches asleep in the planters, three worms in the dead till (%d)"
		% _ride_actors().size())
	say(door(20, 2).is_locked() and not Factions.hostile("compliance", "player"),
		"Lift 2's doors shut, the car below; Compliance is at war with nobody")


# ---------------------------------------------------------------- the Long Ride
func _long_ride() -> void:
	var start := _ride_actors().size()
	say(await pick(thing("call_panel"), w("call.call")) and Game.has_flag("rt_lz2_loud"), "the car called, the loud way")
	await frames(11 * 60)
	var awake := _ride_actors().filter(func(a: Actor) -> bool: return a.awake).size()
	say(awake >= 6, "at 10 s the lounge wakes (%d awake)" % awake)
	await frames(5 * 60)
	say(_ride_actors().size() >= start + 4, "at 15 s the first vent bursts (%d ride monsters)" % _ride_actors().size())
	await frames(5 * 60)
	say(kinds("rt_gamma").size() == 1 and not thing("cocoon").visible, "at 20 s the cocoon hatches the Gamma")
	_kill(_ride_actors())
	await frames(31 * 60)
	say(Game.has_flag("rt_lz2_car_due") and not Game.has_flag("rt_lz2_car") and door(20, 2).is_locked(),
		"at 50 s the car is up, its doors shut on a lobby with monsters in it (due %s, car %s, locked %s, %d about)"
		% [Game.has_flag("rt_lz2_car_due"), Game.has_flag("rt_lz2_car"), door(20, 2).is_locked(), _ride_actors().size()])
	var last := _ride_actors()
	_kill(last)
	await frames(30)
	say(last.size() >= 2 and Game.has_flag("rt_lz2_car") and not door(20, 2).is_locked(),
		"the last of them dead (%d stragglers), the doors open" % last.size())


# ---------------------------------------------------------------- Alastair, down and back
func _alastair() -> void:
	var shows: Array = []
	var seen := func(p: Dictionary) -> void: shows.append(p.get("show", ""))
	Events.on("travel.show", seen)
	say(await pick(thing("alastair"), w("alastair.ride")), "Alastair: ride down and back")
	await _wait_level("robotorium_ground")
	say(main.level_id() == "robotorium_ground" and shows.has("lift2_down") and State.has_flag("world:rt_lift2")
		and level.cell_of(pl.global_position) == level.arrival("lift2").get("cell"),
		"  down to the Ground Floor's Lobby 2 behind its show, Lift 2 powered for good (%s)" % str(shows))
	say(not door(33, 27).is_locked(), "  Lobby 2's shutter is open: the first shortcut home")
	go(Vector2i(35, 28))
	await frames(5)
	go(Vector2i(37, 28))
	await _wait_level("robotorium_lz2")
	say(main.level_id() == "robotorium_lz2" and shows.has("lift2_ride") and Game.has_flag("rt_lz2_car"),
		"  and back up behind its own show, the car waiting")
	Events.off("travel.show", seen)


# ---------------------------------------------------------------- the second key
func _second_key() -> void:
	var k1 := thing("key1")
	say(await pick(k1, w("key1.turn")) and not Game.has_flag("rt_lz2_open"), "alone, key switch 1 springs back")
	say(await pick(thing("glass_panel"), w("glass.flash")) and Game.has_flag("rt_lz2_k2_virtuous"),
		"a Virtuous robot, signalled through the glass, goes to it on its side")
	say(await pick(thing("alastair"), w("alastair.key")) and Game.has_flag("rt_lz2_k2_alastair"),
		"Alastair goes to key switch 2")
	say(await pick(k1, w("key1.turn")) and Game.has_flag("rt_lz2_open") and _keys_turned()
		and level.systems.state.get("lz2_quarantine", "") == "on", "  the two keys together, both seen turned: the airlock opens")


func _keys_turned() -> bool:
	return [thing("key1"), thing("key2")].all(func(k: Node) -> bool: return k is Prop and (k as Prop).is_open())


## Bribed, the Monoids split up to the two switches and turn both keys together (ParkErrand).
func _monoid_keys() -> void:
	Points.add(20, true)
	var pts := Points.held()
	var smokers: Array = (level.things_by_tag.get("smoker", []) as Array).duplicate()
	say(await pick(thing("smoker"), w("monoids.bribe_pts")) and Points.held() == pts - 20 and not Game.has_flag("rt_lz2_open"),
		"the Monoids on the balcony, bribed with 20 points, set off for the key switches")
	var turning := {}
	var t := 0
	while not Game.has_flag("rt_lz2_open") and t < 60 * 60:
		await frames(10)
		t += 10
		for a in smokers:
			if is_instance_valid(a) and a.anim and a.anim.current_animation == "turnkey":
				turning[a] = true
	await frames(30)
	var at := {}                                      # each Monoid's switch: the nearest, within reach, facing it
	for a in smokers:
		for k in [thing("key1"), thing("key2")]:
			var to: Vector3 = k.global_position - a.global_position
			to.y = 0.0
			if to.length() < 1.4 and a.global_transform.basis.z.dot(to.normalized()) > 0.8:
				at[k] = a
	say(Game.has_flag("rt_lz2_open") and Game.has_flag("rt_lz2_k2_monoid") and level.systems.state.get("lz2_quarantine", "") == "on",
		"  they turn both keys together and the airlock opens (%.1f s after the bribe)" % (t / 60.0))
	say(at.size() == 2 and turning.size() == 2, "  one at each switch, facing it, each turning its key (%d at a switch, %d seen turning)"
		% [at.size(), turning.size()])
	say(_keys_turned(), "  both keys seen turned, and staying so")


# ---------------------------------------------------------------- Compliance at its post
func _compliance_talk() -> void:
	var drones := kinds("rt_reedu")
	var dr: Actor = drones[0] if not drones.is_empty() else null
	var kicker := ""
	var drill := false
	var said := ""
	if dr != null:
		dr.use(pl)
		await frames(2)
		kicker = str(Game.interaction.spec.get("kicker", ""))
		said = str(Game.interaction.spec.get("text", ""))
		drill = Game.interaction.spec.get("options", []).any(func(o: Dictionary) -> bool: return o.get("call", "") == "drill_ask")
		if Game.hud.in_panel():
			Game.hud.close_panel()
		dr.drill_ask()                               # asked anyway (an old panel, a mod): nothing happens
		await frames(2)
	say(dr != null and Game.hud.in_panel() == false and kicker.begins_with("COMPLIANCE") and said.contains("thumbs-up") and not drill,
		"a re-education drone at its post talks under its own kicker (%s), its own words, no drill offered (%s)" % [kicker, drill])


# ---------------------------------------------------------------- the recycling well
func _recycling() -> void:
	var well := thing("recycler")
	var had: Array = Recycler.takes()                # what the pack held of salvage already: put by till after
	for k in had:
		Game.haul.erase(k[0])
	var kept := {"fuel_cell": 3, "cookies": 2, "circuit": 1, "fuel_cell_big": 1}      # (the last a trophy)
	for id in kept:
		Game.haul[id] = int(Game.haul.get(id, 0)) + kept[id]
	var cr_was := Game.credits
	Game.credits = 500                               # (enough held that nothing taken back runs out)
	var cr := Game.credits
	var bulk := Carrying.used()
	var listed := false
	if well != null:
		well.use(pl)
		await frames(2)
		var opts: Array = Game.interaction.spec.get("options", [])
		var text := str(Game.interaction.spec.get("text", ""))
		listed = opts.size() == 4 and text.contains("60%") and text.contains("Fuel cell ×3: 36 cr here (60 at the bunker)") \
			and text.contains("All of it: 63 cr here, 105 at the bunker") and not text.contains("Heavy fuel cell")
		Game.hud.close_panel()
		await frames(2)
	say(listed, "the recycling well lists the pack's salvage, a trophy left out: each kind at 60% of its worth, and all of it")
	var one: bool = await pick(well, "Recycle Fuel cell") and not Game.haul.has("fuel_cell") and int(Game.haul.get("cookies", 0)) == 2 \
		and Game.credits == cr - 24 and Carrying.used() == bulk - 6
	say(one, "  one kind recycled: the three fuel cells gone from the pack (its space with them), 36 of their 60 cr kept (%d)" % (Game.credits - cr))
	var all: bool = await pick(well, "Recycle all") and not Game.haul.has("cookies") and not Game.haul.has("circuit") \
		and int(Game.haul.get("fuel_cell_big", 0)) == 1 and Game.credits == cr - 42
	say(all, "  then all of it: the cookies and the circuit board gone, the trophy kept, 60%% kept of each (%d all told)" % (Game.credits - cr))
	well.use(pl)
	await frames(2)
	var none: bool = Game.hud.in_panel() and Game.interaction.spec.get("options", []).is_empty()
	Game.hud.close_panel()
	Game.haul.erase("fuel_cell_big")
	for k in had:
		Game.haul[k[0]] = k[1]
	Game.credits = cr_was
	say(none, "  and now it has nothing to take")


# ---------------------------------------------------------------- the screening
func _screening() -> void:
	await pick(thing("lockbox"), "Open")
	await frames(40)
	await take("rt_qualia")
	say(Carrying.carries(pl, "rt_qualia"), "a Qualia Cartridge from the lockbox")
	var hp := pl.hp
	say(await pick(thing("airlock"), w("airlock.go")) and Game.has_flag("rt_lz2_infected")
		and not Game.has_flag("rt_lz2_clean") and main.level_id() == "robotorium_lz2",
		"carrying it, the chamber reads INFECTION DETECTED and does not let the player through")
	await frames(30)
	say(pl.hp < hp and Factions.hostile("compliance", "player"), "  the spray burns (%.0f) and Compliance goes to war"
		% (hp - pl.hp))


# ---------------------------------------------------------------- captured
func _captured() -> void:
	var guns := pl.weapons.size()
	var by: Actor = null                              # one of Compliance, landing the blows
	for a in level.actors:
		if is_instance_valid(a) and not a.dead and Factions.of(a) == "compliance":
			by = a
			break
	pl.max_hp = 100.0
	pl.hp = 60.0
	await frames(30)
	pl.hurt(5.0, {"type": "physical", "by": by})      # (the place's threat makes it more)
	await frames(30)
	var left := pl.hp
	var standing: bool = pl.hp > 25.0 and not Game.has_flag("stowed:confiscation") and not level.tags["q_cell"].has(level.cell_of(pl.global_position))
	pl.hurt(40.0, {"type": "physical", "by": by})
	await frames(150)
	say(by != null and standing and not pl.dead, "Compliance's blows: at %.0f of 100 the player fights on; brought under a " % left
		+ "quarter (the level's detention \"below\"), they are taken in, not killed")
	var cell := level.cell_of(pl.global_position)
	say(level.tags["q_cell"].has(cell) and door(22, 18).sealed and pl.weapons.is_empty()
		and Game.has_flag("stowed:confiscation"),
		"taken in: the player wakes in the Quarantine Cell (%s), sealed in, %d weapons in the locker" % [cell, guns])
	_tough()
	Points.add(30, true)
	var pts := Points.held()
	say(await pick(thing("remorse"), w("remorse.take")) and not door(22, 18).sealed and Points.held() == pts - 25,
		"a capsule of complimentary remorse: the door opens, 25 points kept (%d to %d)" % [pts, Points.held()])
	go(Vector2i(19, 18))
	await frames(5)
	say(await pick(thing("confiscation"), w("confiscation.take")) and pl.weapons.size() == guns,
		"the confiscation locker gives the weapons back (%d)" % pl.weapons.size())
	var box := thing("q_evidence")
	var seized := (level.get_children().filter(func(n: Node) -> bool:
		return n is Pickup and n.d.get("item", "") == "rt_qualia" and n.global_position.distance_to(box.global_position) < 4.0)).size()
	await take("rt_qualia")
	say(seized == 1 and Carrying.carries(pl, "rt_qualia"), "the cartridge was taken as evidence, and is taken back from the bin")
	Game.run_effects([{"type": "peace", "side": "compliance", "on": "player"}])


# ---------------------------------------------------------------- through, cartridge and all
func _through() -> void:
	say(await pick(thing("booth"), w("booth.screening")) and Game.has_flag("rt_lz2_screen_off"),
		"the booth's screening switch hacked off")
	say(Carrying.carries(pl, "rt_qualia") and await pick(thing("airlock"), w("airlock.go")), "into the chamber with the cartridge")
	await _wait_level("robotorium_b")
	say(main.level_id() == "robotorium_b", "  and through into Concourse B")
