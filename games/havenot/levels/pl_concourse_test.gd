extends SelfTestPart
## Port Liberty's Gate, played by script (it runs instead of the standard parts; the design doc "Port Liberty: level
## spec", Section 1). The player is made to last; one visit, the four ways past the checkpoint one after another.
##   The place: the forecourt is open to a sky, its walls painted with the zone's lines; three cameras watch, the rest
##     are scenery.
##   Walk in armed: through the scanner arch with two guns, a Trespasser: the gate stays shut and the checkpoint's turrets
##     go to war; the security console's reset puts it right, and they make peace.
##   The culvert: the grate levered open, up into the closet and out into reception; the cameras see an unregistered
##     guest, a Person of Interest; Miss Peaches registers them, a Guest, status clear, 5 Reward Points, a guest card.
##   Show credentials: payroll cards found and cashed (25 credits), a faction ID reissued from one; shown to Miss
##     Peaches, a Valued Customer with a complimentary service; shown at the reader, the gate opens to an armed
##     contractor, and the arch lets them by.
##   Check the weapons: every gun into the locker, the rounds kept, and back from the Armed Guest hatch.
##   Lost property and the valet: the booth's key opens the luggage; its claim ticket gets the glove box.
##   The account is the character's: kept for Port Liberty on their record, and still so after a save and a restore.
## Then the standard movement part.

const PLACE := "port_liberty"


func replaces_standard() -> bool:
	return true


var _points := 0                 # the character's Reward Points as the test began: Miss Peaches' loyalty adds to them


func run() -> void:
	_points = Points.held()
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	Debug.carry_anything = true
	await frames(20)
	_place()
	await _culvert()
	await _armed()
	await _credentials()
	await _weapons_check()
	await _lost_and_valet()
	await _kept_and_saved()
	await runner.part("footprints").run()
	await _movement()


func w(key: String) -> String:
	return Words.text("@pl.gate." + key)


func _status() -> String:
	return str(level.systems.state.get("status", ""))


func _tier() -> String:
	return str(level.systems.state.get("tier", ""))


## Take what was just dropped: a pickup is armed half a second after it is made.
func grab(kind: String) -> int:
	await frames(40)
	await take(kind)
	return 1 if Profile.keyring().has(kind) or int(Game.haul.get(kind, 0)) > 0 else 0


## How many pickups of that kind lie in the level.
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


## Walk through the scanner arch, south to north.
func _cross_arch() -> void:
	var arch: Node3D = thing("pl_arch")
	pl.global_position = arch.global_position + Vector3(0, 0.05, 1.2)
	await frames(4)
	pl.global_position = arch.global_position + Vector3(0, 0.05, 0.4)
	await frames(4)
	pl.global_position = arch.global_position + Vector3(0, 0.05, -0.5)
	await frames(6)
	go(Vector2i(10, 11))
	await frames(3)


# ---------------------------------------------------------------- the place
func _place() -> void:
	var sky: bool = level.builder.env.background_mode == Environment.BG_SKY
	var deco := 0
	var watching := 0
	for n in level.find_children("TrimDeco", "", true, false):
		deco += (n as MultiMeshInstance3D).multimesh.instance_count
	for n in level.find_children("Watch", "", true, false):
		watching += 1 if n is PropWatch else 0
	say(sky and deco > 50 and watching == 3 and door(10, 8).is_locked(),
		"the Gate: a sky over the forecourt, %d painted stripes, %d cameras that watch, the gate shut" % [deco, watching])


# ---------------------------------------------------------------- walk in armed
func _armed() -> void:
	pl.arms.give_weapon("scattergun")
	var start_ok := _status() == "clear"
	await _cross_arch()
	var tres := _status() == "trespasser" and Factions.hostile("pl_security", "player") and Game.has_flag("pl_trespassed")
	var shut := door(10, 8).is_locked() or not door(10, 8).working
	await pick(thing("pl_booth"), w("booth.reset"))
	say(start_ok and tres and shut and _status() == "clear" and not Factions.hostile("pl_security", "player"),
		"walk in armed: a Trespasser, the turrets at war and the gate kept shut; the console's reset makes peace (%s)" % _status())


# ---------------------------------------------------------------- the culvert
func _culvert() -> void:
	Game.haul["aa_crowbar"] = 1
	var ok := await pick(thing("pl_hasp"), w("pry.tool"))
	Game.haul.erase("aa_crowbar")
	var grate := not door(2, 18).is_locked()
	go(Vector2i(1, 12))
	await frames(10)
	go(Vector2i(1, 7))
	await frames(10)
	var closet := Game.has_flag("pl_closet_open") and not door(3, 6).is_locked()
	go(Vector2i(5, 5))
	look_at(level.center(Vector2i(6, 7), 2.0))
	await frames(40)
	var seen := _status() == "watched"
	await talk("pl_peaches", w("peaches.register"))
	var cards := await grab("pl_guest_card")
	say(ok and grate and closet and seen and _tier() == "guest" and _status() == "clear" and Game.has_flag("pl_registered")
		and Points.held() - _points == 5 and cards == 1,
		"the culvert: the grate levered, out through the closet, a Person of Interest until Miss Peaches registers a Guest (%d Reward Points)" % (Points.held() - _points))


# ---------------------------------------------------------------- credentials
func _credentials() -> void:
	var found := await take("pl_payroll_card")
	var cr: int = Game.credits
	await pick(thing("pl_kiosk"), w("kiosk.cash"))
	var cashed := Game.credits == cr + 25 and int(Game.haul.get("pl_payroll_card", 0)) == found - 1
	await pick(thing("pl_kiosk"), w("kiosk.reissue"))
	var ids := await grab("pl_faction_id")
	await talk("pl_peaches", w("peaches.show_id"))
	var valued := _tier() == "valued" and Points.held() - _points == 15
	pl.hp = pl.max_hp - 100.0                        # (so a health pak is taken, not kept)
	await talk("pl_peaches", w("peaches.comp"))
	var given := kinds_lying("health")
	await grab("health")
	var comp: int = given - kinds_lying("health")
	await pick(thing("pl_reader"), w("reader.id"))
	var open := not door(10, 8).is_locked() and Game.has_flag("pl_armed_ok")
	await _cross_arch()
	say(found >= 2 and cashed and ids == 1 and valued and comp == 1 and open and _status() == "clear",
		"credentials: %d payroll cards, one cashed, a faction ID reissued: a Valued Customer, the gate open to an armed contractor" % found)


# ---------------------------------------------------------------- the weapons check
func _weapons_check() -> void:
	var guns: Array = pl.weapons.duplicate()
	await pick(thing("pl_check"), w("check.stow"))
	var checked := pl.weapons.is_empty() and Game.has_flag("stowed:front")
	await pick(thing("pl_hatch"), w("hatch.take"))
	say(checked and pl.weapons.size() == guns.size() and not Game.has_flag("stowed:front"),
		"the weapons check takes all %d guns and the Armed Guest hatch gives them back" % guns.size())


# ---------------------------------------------------------------- lost property and the valet
func _lost_and_valet() -> void:
	await pick(thing("pl_booth"), w("booth.key"))
	var key := await grab("pl_lost_key")
	await pick(thing("pl_luggage"), w("luggage.key"))
	var tickets := await grab("pl_valet_ticket")
	await talk("pl_valet", w("valet.ticket"))
	await frames(360)
	var boxes := await grab("pl_glove_box")
	say(key == 1 and tickets == 1 and boxes == 1 and Game.has_flag("pl_valet_done"),
		"lost property: the booth's key opens the luggage, and its claim ticket gets the valet's glove box")


# ---------------------------------------------------------------- the account is the character's
func _kept_and_saved() -> void:
	var rec: Dictionary = State.character().get("kept", {}).get(PLACE, {})
	var kept_ok: bool = rec.get("systems", {}).get("tier", "") == "valued" and Points.held() - _points == 15
	var saved: String = main.save_game(true)
	var back: bool = main.restore_game()
	await arrived()
	await frames(30)
	level = main.level
	pl = main.player
	var after := _tier() == "valued" and _status() == "clear" and Game.has_flag("pl_id_reissued") and Game.has_flag("pl_luggage_open")
	say(kept_ok and saved != "" and back and after,
		"the account is the character's, kept for Port Liberty, and still a Valued Customer after a save and a restore")


func _movement() -> void:
	if Game.hud.in_panel():
		Game.hud.close_panel()
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	go(Vector2i(10, 16))
	await frames(5)
	await runner.part("movement").run()
