extends SelfTestPart
## Concourse B, played by script (it runs instead of the standard parts; the design doc's tab "4-5 Landing Zone 2 and
## Concourse B: area spec", sections 5 to 9). The player is made to last.
##   The place: the airlock in, three sides and the truce between two of them, the mezzanines up the escalators, the
##     east end at Threat 3, the Eggernaut and its Brain Cradle seen from the Hall of Meat's Overlook.
##   Qualia: blank cartridges from the stockroom charged at the Installer.
##   The checkpoint: walked through carrying a cartridge, the player is infected: Compliance at war, the lockdown, its
##     shutters across the Promenade; the monitoring desk lifts it, and reclassifies the hardliners: the truce broken.
##   The Spa: its breaker cut, the eight Virtuous strapped in it are up and fighting, and follow the player; told to
##     wait, they hold where they are.
##   Sorry, given a cartridge, stages a sit-in: the Decanter floor's squads go out to the yard.
##   The Princess: praised three times and given a gem, she opens the back door.
##   The Decanter stopped: its maker makes no more, and the Eggernaut stands down; the Brain Cradle, its own way.
##   Feeding time wakes the Gallery's exhibits; Rise & Grind's switch stops its belts and stones.
##   The Safety Dance: the sommelier's code opens the DJ's back office, its switch darkens the floor, and the way on.
##   Captured: Compliance takes the player into a Spa recliner, the weapons into its locker, and back.
##   The abilities of 16 Dec as B uses them (RobotoriumBAbilities): the Cradle riding the Eggernaut, a filing squad
##     dazed by a word, the Overseer's field dropped by a taunt, the searchlight, the shop glass, the sleep cartridges.
## Then the standard movement part.


var ab: RobotoriumBAbilities


func replaces_standard() -> bool:
	return true


func w(key: String) -> String:
	return Words.text("@rt.b." + key)


func _tough() -> void:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp


func run() -> void:
	_tough()
	Debug.carry_anything = true
	await frames(20)
	_place()
	ab = RobotoriumBAbilities.new(self)              # the abilities of 16 Dec as B uses them (robotorium_b_abilities.gd)
	ab.rider()
	await ab.filing()
	await _spa()
	await _qualia()
	await _checkpoint()
	await _desk()
	await _sorry()
	await _princess()
	await ab.yard()
	await _decanter()
	await _gallery_and_gym()
	await ab.dance()
	await _studio()
	await ab.glass()                                 # (late: a blast is heard far off, and wakes what sleeps)
	await ab.sheep()
	await _captured()
	await runner.part("movement").run()


func _tagged(tag: String) -> Array:
	return (level.things_by_tag.get(tag, []) as Array).filter(func(a: Variant) -> bool:
		return is_instance_valid(a) and a is Actor and not a.dead)


func _kill(list: Array) -> void:
	for a in list:
		if is_instance_valid(a) and not a.dead:
			a.hurt(9999999.0, {})


# ---------------------------------------------------------------- the place
func _place() -> void:
	say(not level.arrival("airlock").is_empty() and level.cell_of(pl.global_position).x <= 3,
		"the player comes in at the airlock from Landing Zone 2")
	say(Factions.hostile("eggs", "player") and Factions.hostile("studio", "player") and not Factions.hostile("compliance", "player")
		and not Factions.hostile("eggs", "compliance") and not Factions.hostile("virtuous", "player"),
		"the hardliners and the Dance Studio fight the player; Compliance and the hardliners keep their truce; the Virtuous fight nobody")
	var hostile := level.actors.filter(func(a: Actor) -> bool:
		return is_instance_valid(a) and not a.dead and Factions.hostile(Factions.of(a), "player")).size()
	say(hostile >= 60, "many more basic enemies than A's corners: %d at war with the player from the start" % hostile)
	var up := level.path(level.center(Vector2i(3, 14)), level.center(Vector2i(10, 11), 4.0))
	var mid := level.path(level.center(Vector2i(24, 13)), level.center(Vector2i(30, 16), 4.0))
	say(not up.is_empty() and absf(up[-1].y - 4.0) < 1.0 and not mid.is_empty() and absf(mid[-1].y - 4.0) < 1.0,
		"the mezzanines are reached up the escalators")
	say(Threat.at(level, Vector2i(50, 13)) == 3 and Threat.at(level, Vector2i(10, 13)) == 2
		and Threat.at(level, Vector2i(38, 5)) == 3, "the east end is Threat 3 (%s), the west Threat 2 (%s)"
		% [level.room_at(Vector2i(50, 13)), level.room_at(Vector2i(10, 13))])
	var cradle := thing("cradle")
	var eye := level.center(Vector2i(45, 17), 4.0 + 1.6)
	say(cradle != null and kinds("rt_eggernaut").size() == 1 and level.los(eye, cradle.global_position + Vector3(0, 1.0, 0)),
		"the unfinished Eggernaut in the Atrium, its Brain Cradle in sight from the Hall of Meat's Overlook")


# ---------------------------------------------------------------- Qualia's Installer
func _qualia() -> void:
	await pick(thing("qualia_stock"), "Search")
	await frames(40)
	await take("rt_qualia_blank")
	say(int(Game.haul.get("rt_qualia_blank", 0)) == 6, "six blank cartridges from Qualia's stockroom")
	say(await pick(thing("installer"), w("installer.charge")), "one charged at the Installer")
	await frames(40)
	await take("rt_qualia")
	say(Carrying.carries(pl, "rt_qualia"), "  a Qualia Cartridge in the pack")


# ---------------------------------------------------------------- the checkpoint, infection, the lockdown
func _cross(arch: Node3D) -> void:
	for dx in [-1.4, -0.5, 0.4, 1.3]:
		pl.global_position = arch.global_position + Vector3(dx, 0.05, 0)
		await frames(4)


func _checkpoint() -> void:
	var arch: Node3D = thing("checkpoint_arch")
	await _cross(arch)
	await frames(20)
	say(Game.has_flag("rt_b_infected") and Factions.hostile("compliance", "player"),
		"carrying a cartridge through checkpoint 1: infected, and Compliance goes to war")
	say(Game.has_flag("rt_b_lockdown") and door(22, 13).sealed and door(43, 13).sealed
		and level.systems.state.get("b_lockdown", "") == "engaged", "  the lockdown: both shutter lines drop across the Promenade")


func _desk() -> void:
	var desk := thing("monitor")
	say(await pick(desk, w("monitor.lift")) and Game.has_flag("rt_b_calm") and not door(22, 13).sealed
		and not Factions.hostile("compliance", "player"), "the monitoring desk lifts the lockdown: the shutters up, Compliance calm")
	say(await pick(desk, w("monitor.reclassify")) and Factions.hostile("eggs", "compliance"),
		"  and reclassifies the hardliners: the truce is broken")


# ---------------------------------------------------------------- the Spa
func _spa() -> void:
	var strapped := _tagged("spa_virtuous")
	say(strapped.size() == 8 and strapped.all(func(a: Actor) -> bool: return not a.awake), "eight Virtuous strapped in the Spa")
	say(await pick(thing("spa_breaker"), w("spa_breaker.cut")) and Game.has_flag("rt_b_spa_free"),
		"the Spa's breaker cut in the north corridor")
	await frames(20)
	var up := _tagged("spa_virtuous").filter(func(a: Actor) -> bool: return a.awake).size()
	say(up == 8 and level.systems.state.get("b_spa", "") == "off" and Factions.hostile("freed", "compliance"),
		"  they are up (%d), and at war with their ward" % up)
	var freed := _tagged("spa_virtuous")
	say(freed.all(func(a: Actor) -> bool: return a.follower != null and a.follower.following),
		"  and they follow the player (%d)" % freed.filter(func(a: Actor) -> bool: return a.follower != null).size())
	await frames(240)
	var near := freed.filter(func(a: Actor) -> bool: return a.global_position.distance_to(pl.global_position) < 16.0).size()
	var told := await pick(freed[0], ActorFollow.word("follow_all_wait", "Everyone: wait here"))
	say(near >= 4 and told and _tagged("spa_virtuous").all(func(a: Actor) -> bool: return not a.follower.following),
		"  they come out to the player (%d near), and told to wait (E: everyone), they hold where they are" % near)


# ---------------------------------------------------------------- Sorry's sit-in
func _sorry() -> void:
	var sorry := thing("sorry")
	say(await pick(sorry, w("sorry.give")) and Game.has_flag("rt_b_sorry_qualia") and not Carrying.carries(pl, "rt_qualia"),
		"a cartridge for Sorry")
	var squad := _tagged("decanter_squad")
	var was := squad.map(func(a: Actor) -> Vector3: return a.global_position)
	say(await pick(sorry, w("sorry.help")) and Game.has_flag("rt_b_sitin"), "  the Virtuous sit in at the barricade")
	await frames(900)
	var gone := 0
	for i in squad.size():
		if is_instance_valid(squad[i]) and (squad[i] as Actor).global_position.distance_to(was[i]) > 4.0:
			gone += 1
	say(gone >= 1, "  and the Decanter floor's squads go out to deal with it (%d of %d out)" % [gone, squad.size()])


# ---------------------------------------------------------------- the Princess at the back door
func _princess() -> void:
	await pick(thing("qualia_case"), "Open")
	await frames(40)
	await take("rt_gem")
	var grille := thing("grille")
	say(door(40, 2).is_locked() and Carrying.carries(pl, "rt_gem"), "the back door is shut; a sapphire from Qualia's display case")
	for i in 3:
		await pick(grille, w("princess.praise"))
	say(Game.has_flag("rt_b_praise3") and await pick(grille, w("princess.gem")) and not door(40, 2).is_locked(),
		"the Princess praised three times and given the gem: the back door opens")


# ---------------------------------------------------------------- the Decanter, the Eggernaut, the Cradle
func _decanter() -> void:
	_kill(_tagged("decanter"))
	await frames(30)
	var made := kinds("rt_decanted").size()
	say(Game.has_flag("rt_b_decanter"), "the Decanter wrecked")
	await frames(60)
	var eggernaut: Actor = _tagged("eggernaut")[0] if not _tagged("eggernaut").is_empty() else null
	say(kinds("rt_decanted").size() <= made and eggernaut != null and eggernaut.off_duty,
		"  no more Decanted, and the Eggernaut stands down")
	_kill(_tagged("cradle"))
	await frames(30)
	say(Game.has_flag("rt_b_cradle"), "the Brain Cradle burst")


# ---------------------------------------------------------------- the Gallery, Rise & Grind
func _gallery_and_gym() -> void:
	say(_tagged("exhibits").all(func(a: Actor) -> bool: return not a.awake), "the Gallery's exhibits are asleep")
	say(await pick(thing("keeper"), w("keeper.feed")) and Game.has_flag("rt_b_feeding"), "FEEDING TIME pressed")
	await frames(20)
	var awake := _tagged("exhibits").filter(func(a: Actor) -> bool: return a.awake).size()
	say(awake == _tagged("exhibits").size() and awake >= 3, "  every exhibit is loose (%d)" % awake)
	say(await pick(thing("gym_switch"), w("gym.off")) and Game.has_flag("rt_b_gym_off")
		and level.systems.state.get("b_gym", "") == "off", "Rise & Grind's switch stops its belts and grindstones")


# ---------------------------------------------------------------- the Safety Dance
func _studio() -> void:
	say(door(62, 23).sealed and door(60, 25).sealed, "the way on and the DJ's back office are shut")
	say(await pick(thing("sommelier"), w("sommelier.studio")) and Game.has_flag("rt_b_code"), "the sommelier tells the code")
	say(await pick(thing("dj_keypad"), w("keypad.code")) and not door(60, 25).sealed, "  2091 opens the DJ's back office")
	say(await pick(thing("dj_switch"), w("dj.cut")) and Game.has_flag("rt_b_studio_dark"), "the DJ booth's power cut")
	await frames(20)
	say(not door(62, 23).sealed and level.systems.state.get("b_studio", "") == "off", "  the floor dark and the way on open")
	thing("way_on").use(pl)
	await frames(5)
	say(Game.has_flag("rt_b_studio_through"), "  through the Dance Studio")


# ---------------------------------------------------------------- captured
func _captured() -> void:
	var guns := pl.weapons.size()
	Game.run_effects([{"type": "detain"}])
	await frames(150)
	var cell := level.cell_of(pl.global_position)
	say(level.tags["spa_bed"].has(cell) and pl.weapons.is_empty() and Game.has_flag("stowed:b_confiscation"),
		"taken in: the player wakes in a Spa recliner (%s), %d weapons in its locker" % [cell, guns])
	_tough()
	say(await pick(thing("spa_locker"), w("spa_locker.take")) and pl.weapons.size() == guns,
		"the Spa's confiscation locker gives the weapons back")
