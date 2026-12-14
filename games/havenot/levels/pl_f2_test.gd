extends SelfTestPart
## Port Liberty's Floor Two, played by script (it runs instead of the standard parts; the design doc "Port Liberty:
## level spec", Section 3). The player is made to last; one visit, every way through, one after another.
##   The place: the account kept from below, the cameras watching, the hatch open; the collectors, the slugs and the
##     Account Holder, the patrol, the brood and its maker, the pit boss, the dealer, the Erroneous Asset; every claw
##     machine's goods behind its glass, out of reach.
##   The cameras: a guest who has not wagered, seen, is a Person of Interest; the pit boss will not let them by.
##   Lucky Bastard: his tree (odds, payout, rigged, refuse, insult, exit), a win and a loss on the reels, a machine that
##     remembers, and the diagnostic cartridge's promotional compartment, once.
##   The pit boss three ways: a guest who has played; the cashier's review; the security node's reset (the cameras
##     forget, and a loiterer seen afterwards stays Clear). The Last Honest Dealer's card, once; Mother Fortune's clue.
##   The claw: a good behind the glass cannot be taken by hand; the claw over it lifts it to the hatch; a claw off by a
##     cell slips or closes on nothing; the service key opens the hatch for the rest.
##   The lounge: the badge reader lets a High Roller in; Almighty Credit's first compartment.
##   Then the wings (pl_f2_wings.gd): the red wing's wagers at 1 HP, debt and Delinquency, the collection disputed; the
##     amber wing's nest lured, shut and sealed, the walkway, the stair, the registry voided; a save and a restore.
## Then the standard footprints and movement parts.

const Wings := preload("res://games/havenot/levels/pl_f2_wings.gd")


func replaces_standard() -> bool:
	return true


func run() -> void:
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	Debug.carry_anything = true
	Game.credits = 500
	_system("tier", "guest")
	await frames(20)
	_place()
	await _cameras()
	await _lucky_bastard()
	await _pit_boss()
	await _dealer_and_fortune()
	await _claw()
	await _lounge()
	await Wings.new(self).run()
	await runner.part("footprints").run()
	await _movement()


func w(key: String) -> String:
	return Words.text("@pl.f2." + key)


func sys_state(name: String) -> String:
	return str(level.systems.state.get(name, ""))


func _system(name: String, to: String) -> void:
	Game.run_effects([{"type": "system", "system": name, "to": to}])


## Come up to a robot and give it time to notice, then take the option.
func talk(tag: String, label: String) -> bool:
	var n: Node3D = thing(tag)
	pl.global_position = n.global_position + n.global_transform.basis.z * 2.2 + Vector3(0, 0.05, 0)
	look_at(n.global_position + Vector3(0, 1.4, 0))
	await frames(30)
	return await pick(n, label)


## Open a thing's panel and stay in it.
func open(tag: String) -> bool:
	var n: Node3D = thing(tag)
	close()
	pl.global_position = n.global_position + n.global_transform.basis.z * 1.8
	pl.global_position.y = level.floor_y(pl.global_position + Vector3(0, 0.5, 0)) + 0.05
	n.use(pl)
	await frames(3)
	return Game.hud.in_panel()


## Take the offered option whose label starts so, in the open panel.
func choose(label: String) -> bool:
	for o in Game.interaction.offered():
		if str(o[1]).begins_with(label):
			await Game.interaction.choose(int(o[0]))
			await frames(2)
			return true
	return false


func labels() -> Array:
	return Game.interaction.offered().map(func(o: Array) -> String: return str(o[1]))


func close() -> void:
	if Game.hud.in_panel():
		Game.hud.close_panel()


## Take what was just dropped (a pickup is armed half a second after it is made): 1 if it is carried now.
func grab(kind: String) -> int:
	await frames(40)
	await take(kind)
	var dosed: bool = pl.doses != null and pl.doses.count(kind) > 0
	return 1 if dosed or Carrying.carries(pl, kind) or Profile.keyring().has(kind) or int(Game.haul.get(kind, 0)) > 0 else 0


func kinds_lying(kind: String) -> int:
	return level.get_children().filter(func(n: Node) -> bool:
		return n is Pickup and is_instance_valid(n) and not n.is_queued_for_deletion() and n.d.get("item", "") == kind).size()


func drop_flag(name: String) -> void:
	State.flags_for(name).erase(name)


# ---------------------------------------------------------------- the place
func _place() -> void:
	var systems := sys_state("cams") == "watching" and sys_state("hatch") == "open" and level.systems.kept("tier") \
		and level.systems.kept("status")
	var cast := kinds("pl_collector").size() == 2 and kinds("pl_marrow_slug").size() == 2 and kinds("pl_account_holder").size() == 1 \
		and kinds("pl_cell_patrol").size() == 2 and kinds("pl_kibble_brood").size() == 3 and kinds("pl_pit_boss").size() == 1 \
		and kinds("pl_dealer").size() == 1 and kinds("pl_custodian").size() == 1
	var caged := 0
	for c in ["pl_claw_doctorclaw", "pl_claw_quartermaster", "pl_claw_everybody"]:
		caged += ClawCabinet.goods(thing(c) as Prop).size()
	say(systems and cast and caged == 18 and shut(door(13, 17)) and shut(door(34, 11)),
		"Floor Two: the account kept, the cameras watching, the hatch open; the collectors, slugs, Account Holder, patrol, brood, pit boss, dealer and Asset; 18 goods behind the claws' glass; the west exit and the IV lounge shut (%s %s %d)" % [
			systems, cast, caged])


# ---------------------------------------------------------------- the cameras and the pit boss's refusal
func _cameras() -> void:
	go(Vector2i(22, 10))
	look_at(level.center(Vector2i(23, 7), 3.0))
	var n := 0
	while sys_state("status") != "watched" and n < 240:
		await frames(10)
		n += 10
	var marked := sys_state("status") == "watched"
	await talk("pl_pit_boss", w("pitboss.through"))
	close()
	say(marked and not Game.has_flag("pl_pit_pass") and shut(door(13, 17)),
		"a guest who has not wagered, seen by a casino camera, is a Person of Interest, and the pit boss will not let them by (%.1f s)" % (n / 60.0))


# ---------------------------------------------------------------- Lucky Bastard
func _lucky_bastard() -> void:
	await open("pl_slot_lucky")
	var first: String = Game.interaction.spec.get("text", "")
	await choose(w("lb.chances"))
	var odds_page: bool = Game.interaction.page == "odds"
	await choose(w("lb.payout"))
	var payout: bool = str(Game.interaction.spec.get("text", "")).contains("18%")
	await choose(w("lb.refuse"))
	await choose(w("lb.insult"))
	var insult: bool = Game.interaction.page == "insult"
	await choose(w("m.play"))
	var mod := Game.hud.panel_module() as PanelReels
	var reels := mod != null
	var c0 := Game.credits
	var won := false
	var lost := false
	if reels:
		Debug.next_odds = 0
		mod.press("spin")
		await _spun(mod)
		won = mod.showing() == ["crown", "crown", "crown"] and Game.credits == c0 + 40 and Game.has_flag("pl_lb_won")
		Debug.next_odds = 3
		mod.press("spin")
		await _spun(mod)
		lost = Game.credits == c0 + 30 and Game.has_flag("pl_lb_lost") and Game.has_flag("pl_played")
	say(odds_page and payout and insult and reels and won and lost,
		"Lucky Bastard: odds, payout (the real chances), refuse and insult go page to page; the reels pay three crowns and take a loss (%s %s %s %s %s %s)" % [
			odds_page, payout, insult, reels, won, lost])
	close()
	await open("pl_slot_lucky")
	var again: String = Game.interaction.spec.get("text", "")
	Game.haul["pl_diag_cartridge"] = 1
	await choose(w("lb.rigged"))
	await choose(w("lb.cartridge"))
	var diag: bool = Game.interaction.page == "diagnostic"
	await choose(w("lb.prize"))
	var offered_again: bool = labels().any(func(l: String) -> bool: return l.begins_with(w("lb.prize")))
	await choose(w("lb.report"))
	await choose(w("m.leave"))
	var bye: bool = str(Game.interaction.spec.get("text", "")) == w("lb.exit_t")
	close()
	var chip := await grab("pl_gold_chip")
	say(first != again and diag and not offered_again and bye and chip > 0 and Game.has_flag("pl_lb_compartment"),
		"Lucky Bastard remembers (opens with other words), the cartridge opens his promotional compartment once, and every page has a way out (%s %s %s %d)" % [
			diag, offered_again, bye, chip])


func _spun(mod: PanelReels) -> void:
	for i in 120:
		await frames(1)
		if not mod.spinning() and mod.shows("result") != "":
			return


# ---------------------------------------------------------------- past the pit boss, three ways
func _pit_boss() -> void:
	await talk("pl_pit_boss", w("pitboss.played"))
	close()
	var played := sys_state("status") == "clear" and Game.has_flag("pl_pit_pass") and not shut(door(13, 17))
	_system("status", "watched")
	var c0 := Game.credits
	await pick(thing("pl_cashier"), w("cashier.dispute"))
	close()
	var cashier := sys_state("status") == "clear" and Game.credits == c0 - 25
	_system("status", "watched")
	await pick(thing("pl_node_keypad"), w("nodepad.hack"))
	close()
	var keypad := not shut(door(26, 8))
	await pick(thing("pl_node"), w("node.reset"))
	close()
	var node := sys_state("cams") == "reset" and sys_state("status") == "clear"
	drop_flag("pl_played")
	go(Vector2i(22, 10))
	look_at(level.center(Vector2i(23, 7), 3.0))
	await frames(180)
	var forgotten := sys_state("status") == "clear"
	Game.set_flag("pl_played")
	say(played and cashier and keypad and node and forgotten,
		"past the pit boss three ways: a guest who has played; the cashier's review (25 cr); the security node reset (its keypad bypassed), after which the cameras mark nobody (%s %s %s %s %s)" % [
			played, cashier, keypad, node, forgotten])


func _dealer_and_fortune() -> void:
	var c0 := Game.credits
	await open_talk("pl_dealer")
	await choose(w("dealer.play"))
	await choose(w("dealer.left"))
	var wrong := Game.credits == c0 - 5 and not Game.has_flag("pl_dealer_won")
	await choose(w("dealer.middle"))
	var right := Game.credits == c0 - 10 + 40 and Game.has_flag("pl_dealer_won")
	close()
	await open_talk("pl_dealer")
	var no_more := not labels().any(func(l: String) -> bool: return l.begins_with(w("dealer.play")))
	close()
	await open("pl_fortune")
	await choose(w("fortune.token"))
	var told: String = ""
	for l in Game.hud.find_children("*", "Label", true, false):
		if (l as Label).text.begins_with("\""):
			told = (l as Label).text
	close()
	say(wrong and right and no_more and told != "",
		"the Last Honest Dealer: a wrong card costs 5, the right one pays 40, once; Mother Fortune tells a clue for a token (%s)" % told.left(60))


func open_talk(tag: String) -> void:
	var n: Node3D = thing(tag)
	close()
	pl.global_position = n.global_position + n.global_transform.basis.z * 2.2 + Vector3(0, 0.05, 0)
	look_at(n.global_position + Vector3(0, 1.4, 0))
	await frames(20)
	n.use(pl)
	await frames(3)


# ---------------------------------------------------------------- the claw
func _claw() -> void:
	var cab := thing("pl_claw_doctorclaw") as Prop
	var before := ClawCabinet.goods(cab).size()
	pl.global_position = cab.global_position + cab.global_transform.basis.z * 1.2
	await frames(30)
	var untouched := ClawCabinet.goods(cab).size() == before
	await open("pl_claw_doctorclaw")
	var mod := Game.hud.panel_module() as PanelClaw
	if mod == null:
		say(false, "the claw machine's panel opens its module")
		return
	var goods := mod.goods_by_cell()
	var target: Vector2i = goods.keys()[0]
	for c in goods:                                 # a dose: a health pak would not be taken at full health
		if str(goods[c]).begins_with("pl_dose"):
			target = c
			break
	var kind: String = goods[target]
	var empty := _empty_cell(goods)
	await _aim(mod, empty)
	var c0 := Game.credits
	mod.press("drop")
	await frames(5)
	var missed: bool = not ClawCabinet.last.get("won", true) and ClawCabinet.goods(cab).size() == before and Game.credits == c0 - 5
	await _aim(mod, target)
	mod.press("drop")
	await frames(5)
	var won: bool = ClawCabinet.last.get("won", false) and ClawCabinet.goods(cab).size() == before - 1
	close()
	var got := await grab(kind)
	Game.haul["pl_service_key"] = 1
	await open("pl_claw_doctorclaw")
	mod = Game.hud.panel_module() as PanelClaw
	var opened := mod != null and mod.choose_label(w("claw.key"))
	await frames(5)
	var out := ClawCabinet.goods(cab).is_empty()
	close()
	say(untouched and missed and won and got > 0 and opened and out,
		"the claw: goods behind the glass cannot be taken by hand; the claw over an empty cell closes on nothing (5 cr); over the %s it lifts it to the hatch, taken; the service key opens the hatch for the rest (%s %s %s %d %s %s)" % [
			kind, untouched, missed, won, got, opened, out])


func _empty_cell(goods: Dictionary) -> Vector2i:
	for y in 3:
		for x in 4:
			var c := Vector2i(x, y)
			if not goods.has(c) and not goods.has(c + Vector2i(1, 0)) and not goods.has(c - Vector2i(1, 0)) \
				and not goods.has(c + Vector2i(0, 1)) and not goods.has(c - Vector2i(0, 1)):
				return c
	for y in 3:
		for x in 4:
			if not goods.has(Vector2i(x, y)):
				return Vector2i(x, y)
	return Vector2i(0, 0)


func _aim(mod: PanelClaw, to: Vector2i) -> void:
	for i in 12:
		var at := mod.claw_at()
		if at == to:
			return
		if at.x < to.x:
			mod.press("right")
		elif at.x > to.x:
			mod.press("left")
		elif at.y < to.y:
			mod.press("front")
		else:
			mod.press("back")
		await frames(1)


# ---------------------------------------------------------------- the High Rollers' Lounge
func _lounge() -> void:
	await pick(thing("pl_vip_reader"), w("vip.show"))
	var refused := shut(door(19, 6)) and not Game.has_flag("pl_vip_door")
	_system("tier", "high_roller")
	await pick(thing("pl_vip_reader"), w("vip.show"))
	close()
	var open_door := not shut(door(19, 6))
	var c0 := Game.credits
	await pick(thing("pl_almighty"), w("almighty.first"))
	close()
	say(refused and open_door and Game.credits == c0 + 60,
		"the lounge: its door opens for a High Roller's credentials only; Almighty Credit's first compartment pays a High Roller (%s %s)" % [refused, open_door])


func _movement() -> void:
	close()
	pl.max_hp = 100000.0
	pl.hp = pl.max_hp
	go(Vector2i(19, 13))
	await frames(5)
	await runner.part("movement").run()
