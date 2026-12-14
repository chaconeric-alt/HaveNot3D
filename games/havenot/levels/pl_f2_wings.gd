extends RefCounted
## What Floor Two's test asks of its red and amber wings (pl_f2_test.gd runs it; the design doc "Port Liberty: level
## spec", Section 3):
##   Bet Your Life: every health wager stops at 1 HP and is refused there (Death & Taxes, the Blood Bank, Flatline
##     Fortune), the Blood Bank's voucher; treatment on credit runs up a debt, the guest turns Delinquent and the
##     collectors go to war on them; paid off at the cashier, Clear again and at peace.
##   The collection: the collectors and the Account Holder's side are at war; the Auditing Machine's two discrepancies
##     print the audit report; disputed at the collections terminal, the collectors stand down to their dock, the IV
##     lounge unseals, and the auto-treatment module goes home.
##   The cell nest: the patrol stood down at the block terminal; a scoop of kibble thrown into Cell 21 draws the brood in,
##     and the terminal shuts it on them; its release opens it again, from inside and from outside; Cell 14's records shown to the Erroneous
##     Asset, it seals Cell 33's feed hatch (the brood wither, the maker stops), opens the walkway and voids the
##     registry with its override; it joins the bunker, and Velvet-9's restriction on Floor One is lifted (a world flag).
##   The stair: through the walkway, up to the chain: the end of the section.
##   A save and a restore: what was decided holds.

var t                           # the Floor Two test (pl_f2_test.gd): its helpers, besides a part's own


func _init(part: SelfTestPart) -> void:
	t = part


func run() -> void:
	await _wagers()
	await _debt()
	await _collection()
	await _nest()
	await _asset_and_registry()
	await _stair()
	await _saved()


func _w(key: String) -> String:
	return t.w(key)


# ---------------------------------------------------------------- Bet Your Life
func _wagers() -> void:
	var pl: Player = t.pl
	pl.hp = 30.0
	Debug.next_odds = 2
	await t.pick(t.thing("pl_red_deathtaxes"), _w("dx.wager"))
	var first: bool = is_equal_approx(pl.hp, 5.0)
	Debug.next_odds = 2
	await t.pick(t.thing("pl_red_deathtaxes"), _w("dx.wager"))
	var floored: bool = is_equal_approx(pl.hp, 1.0)
	var c0: int = Game.credits
	Debug.next_odds = 0
	await t.pick(t.thing("pl_red_deathtaxes"), _w("dx.wager"))
	var refused: bool = is_equal_approx(pl.hp, 1.0) and Game.credits == c0
	var vouchers: int = t.kinds_lying("pl_med_voucher")
	await t.pick(t.thing("pl_red_bloodbank"), _w("bb.give"))
	var bank_refused: bool = t.kinds_lying("pl_med_voucher") == vouchers
	pl.hp = 60.0
	await t.pick(t.thing("pl_red_bloodbank"), _w("bb.give"))
	await t.frames(5)
	var voucher: bool = t.kinds_lying("pl_med_voucher") == vouchers + 1 and is_equal_approx(pl.hp, 40.0)
	Debug.next_odds = 2
	await t.pick(t.thing("pl_red_flatline"), _w("ff.push"))
	var flat: bool = is_equal_approx(pl.hp, 1.0) and not pl.dead
	t.say(first and floored and refused and bank_refused and voucher and flat,
		"Bet Your Life: a health wager is paid, stops at 1 HP and is refused there; the Blood Bank's voucher; Flatline Fortune's emergency stop (%s %s %s %s %s %s)" % [
			first, floored, refused, bank_refused, voucher, flat])
	pl.hp = pl.max_hp


func _debt() -> void:
	await t.pick(t.thing("pl_kiosk"), _w("kiosk.credit"))
	var owed: bool = is_equal_approx(Kept.tally("debt"), 40.0) and t.sys_state("status") == "delinquent" and Factions.hostile("pl_collector", "player")
	await t.pick(t.thing("pl_cashier"), _w("cashier.pay"))
	await t.pick(t.thing("pl_cashier"), _w("cashier.pay"))
	var paid: bool = is_equal_approx(Kept.tally("debt"), 0.0) and t.sys_state("status") == "clear" and not Factions.hostile("pl_collector", "player")
	t.say(owed and paid,
		"treatment on credit runs up a debt and makes the guest Delinquent, and the collectors go to war on them; paid off at the cashier, Clear and at peace (%s %s)" % [owed, paid])


# ---------------------------------------------------------------- the Collection Department
func _collection() -> void:
	var war: bool = Factions.hostile("pl_collector", "pl_debtor") and not Factions.hostile("pl_collector", "player")
	await t.open("pl_auditor")
	await t.choose(_w("auditor.start"))
	await t.choose(_w("auditor.q1a"))
	var wrong: bool = Game.interaction.page == "q1"
	await t.choose(_w("auditor.q1b"))
	await t.choose(_w("auditor.q2c"))
	t.close()
	var report: int = await t.grab("pl_audit_report")
	await t.pick(t.thing("pl_collections"), _w("collections.dispute"))
	t.close()
	await t.frames(240)
	var dock: Array = t.level.tags.get("pl_dock", [])
	var docked: bool = t.kinds("pl_collector").all(func(a: Node) -> bool:
		var c: Vector2i = t.level.cell_of(a.global_position)
		return dock.has(c) or dock.any(func(d: Vector2i) -> bool: return (d - c).length() <= 1.5))
	var unsealed: bool = Game.has_flag("pl_collection_over") and not t.shut(t.door(34, 11))
	await t.pick(t.thing("pl_autodoc"), _w("autodoc.take"))
	t.close()
	t.say(war and wrong and report > 0 and docked and unsealed and HomeStaff.hired("pl_autodoc"),
		"the collection: collectors at war with the debtor, not the guest; the Auditing Machine's report; the dispute stands the collectors down at their dock, the IV lounge unseals, the module goes home (%s %s %d %s %s)" % [
			war, wrong, report, docked, unsealed])


# ---------------------------------------------------------------- the cell nest
func _nest() -> void:
	await t.pick(t.thing("pl_block_terminal"), _w("block.patrol"))
	t.close()
	await t.frames(30)
	var parked: bool = Game.has_flag("pl_patrol_down")
	for a in t.kinds("pl_kibble_brood"):
		a.hurt(a.hp + 1.0, {})
	await t.frames(30)
	var brood: Array = []
	for c in [Vector2i(3, 6), Vector2i(6, 6)]:
		brood.append(t.level.spawn_thing({"actor": "pl_kibble_brood", "lounge": "none"}, c))
	await t.take("pl_kibble_scoop")
	var had: bool = Carrying.carries(t.pl, "pl_kibble_scoop")
	Game.run_effects([{"type": "open", "tag": "pl_cell21"}])     # its door held open, as its release does
	t.go(Vector2i(4, 4))                                          # in the doorway, throwing into the cell
	t.look_at(t.level.center(Vector2i(4, 1), 0.3))
	PlayerTools.use(t.pl, "pl_kibble_scoop")
	await t.frames(240)
	var inside: Array = brood.filter(func(b: Node) -> bool: return is_instance_valid(b) and not b.dead and t.level.cell_of(b.global_position).y <= 3)
	var baits: Array = t.get_tree().get_nodes_in_group("pickups").filter(func(n: Node) -> bool: return n.has_node("Bait"))
	var where: Array = brood.map(func(b: Node) -> String: return str(t.level.cell_of(b.global_position)) if is_instance_valid(b) and not b.dead else "dead")
	where.append("bait " + (str(t.level.cell_of(baits[0].global_position)) if not baits.is_empty() else "none"))
	t.go(Vector2i(2, 10))
	await t.pick(t.thing("pl_block_terminal"), _w("block.shut21"))
	t.close()
	await t.frames(60)
	var shut21: bool = t.shut(t.door(4, 4))
	t.say(parked and had and inside.size() == 2 and shut21,
		"the cell nest: the patrol stood down; a scoop of kibble thrown into Cell 21 draws the brood in, and the block terminal shuts the cell on them (%s %s %d %s)" % [
			parked, had, inside.size(), shut21] + " %s" % [where])
	await t.pick(t.thing("pl_cell21_in"), _w("release.pull"))
	t.close()
	var released: bool = not t.shut(t.door(4, 4))
	await t.pick(t.thing("pl_block_terminal"), _w("block.shut21"))
	t.close()
	var again: bool = t.shut(t.door(4, 4))
	await t.pick(t.thing("pl_cell21_out"), _w("release.pull"))
	t.close()
	t.say(released and again and not t.shut(t.door(4, 4)),
		"  a shut cell's release opens it from inside, and from outside (%s %s)" % [released, again])


func _asset_and_registry() -> void:
	t.go(Vector2i(1, 2))
	await t.frames(5)
	var records: int = await t.take("pl_uprising_records")
	await t.talk("pl_asset", _w("asset.records"))
	t.close()
	await t.pick(t.thing("pl_feed_hatch"), _w("hatch.asset"))
	t.close()
	t.go(Vector2i(8, 8))
	await t.frames(300)
	var sealed: bool = t.sys_state("hatch") == "sealed" and t.kinds("pl_kibble_brood").is_empty() and not (t.thing("pl_brood_maker") as Maker).working()
	await t.talk("pl_asset", _w("asset.corridor"))
	t.close()
	await t.talk("pl_asset", _w("asset.override"))
	t.close()
	await t.pick(t.thing("pl_registry"), _w("registry.override"))
	t.close()
	var void_: bool = Game.has_flag("world:pl_registry_void")
	await t.talk("pl_asset", _w("asset.join"))
	t.close()
	var f1: Dictionary = LM.levels.get("pl_f1", {})
	var freed: bool = JSON.stringify(f1).contains("world:pl_registry_void")
	t.say(records > 0 and Game.has_flag("pl_asset_shown") and sealed and Game.has_flag("pl_walkway") and void_
		and HomeStaff.hired("pl_custodian") and freed,
		"the Erroneous Asset, shown Cell 14's records, seals Cell 33's hatch (the brood wither, the maker stops), opens the walkway and voids the registry; it joins the bunker, and Velvet-9 downstairs is free (%d %s %s %s)" % [
			records, sealed, void_, freed])


# ---------------------------------------------------------------- the stair, by the walkway
func _stair() -> void:
	t.go(Vector2i(12, 16))
	await t.frames(5)
	var walkway: bool = not t.shut(t.door(12, 14))
	t.go(Vector2i(12, 8))
	await t.frames(5)
	var through: bool = not t.shut(t.door(12, 4))
	await t.pick(t.thing("pl_stair"), _w("stair.up"))
	t.close()
	t.say(walkway and through and Game.has_flag("pl_f2_stair"),
		"the observation walkway, opened by the Asset, leads round the block to the service stair, and the stair's chain ends the section (%s %s)" % [walkway, through])


# ---------------------------------------------------------------- kept and saved
func _saved() -> void:
	var saved: String = t.main.save_game(true)
	var back: bool = t.main.restore_game()
	await t.arrived()
	await t.frames(30)
	t.level = t.main.level
	t.pl = t.main.player
	var after: bool = t.sys_state("hatch") == "sealed" and t.sys_state("cams") == "reset" and Game.has_flag("pl_collection_over") \
		and Game.has_flag("world:pl_registry_void") and Game.has_flag("pl_pit_pass") and Game.has_flag("pl_lb_compartment") \
		and ClawCabinet.goods(t.thing("pl_claw_doctorclaw") as Prop).is_empty() and t.kinds("pl_account_holder").size() == 1
	t.say(saved != "" and back and after,
		"after a save and a restore: the hatch sealed, the cameras reset, the collection over, the registry void, the pit passed, the compartment open, the claw emptied")
