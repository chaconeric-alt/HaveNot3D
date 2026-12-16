extends RefCounted
## Concourse B's checks of the engine abilities of 16 Dec as the level uses them (the design doc's "4-5 Landing Zone 2
## and Concourse B", section 15), run by robotorium_b_test.gd at their places in its order:
##   - the Brain Cradle rides the Eggernaut's crown (ActorRider);
##   - a Class 1 squad at its filing: told it will "literally" die of boredom, the squad stands dazed (the "daze" effect);
##   - the Overseer at the barricade: taunted, its power field drops and it comes on (the "field" effect);
##   - the Eggernaut's searchlight sweeps the yard and finds the player, and the dormant squad round it is woken; its
##     lamp shot out, it is dark for good (ActorSpotter);
##   - the shopfronts' glass: shot, a pane breaks, its cell open to walk and shoot through; a rocket's blast beside
##     another shatters it (glass takes three times from a blast) (Pane);
##   - the Safety Dance's rhythm floor (RhythmFloor): its turret watches, the Dancers keep step; standing still on it the
##     player is shot and the Dancers come for them; a Tagger Gun's paint over the turret's eye blinds it (Paint);
##   - the Electric Sheep Dispensary's counter has four sleep cartridges (Burst, thrown with G); fed one, an electric
##     sheep follows the player (ActorFollow).
class_name RobotoriumBAbilities

var t: SelfTestPart
var pl: Player


func _init(part: SelfTestPart) -> void:
	t = part
	pl = part.pl


func _one(tag: String) -> Actor:
	for a in t.level.things_by_tag.get(tag, []):
		if is_instance_valid(a) and a is Actor and not a.dead:
			return a
	return null


func _squad(tag: String) -> Array:
	return (t.level.things_by_tag.get(tag, []) as Array).filter(func(a: Variant) -> bool:
		return is_instance_valid(a) and a is Actor and not a.dead)


## Frames until `ok` holds (at most `limit`); -1 if it never did.
func _until(ok: Callable, limit: int) -> int:
	for i in limit:
		if ok.call():
			return i
		await t.frames(1)
	return -1


## The player stood at `cell` until a panel opens with that kicker (the squad or the Overseer come up to talk).
func _hailed(cell: Vector2i, kicker: String, limit: int) -> bool:
	var n := 0
	while n < limit:
		if Game.hud.in_panel() and str(Game.interaction.spec.get("kicker", "")) == kicker:
			return true
		if Game.hud.in_panel():
			Game.hud.close_panel()
		pl.global_position = t.level.center(cell, 0.05)
		await t.frames(10)
		n += 10
	return false


func _choose(label: String) -> bool:
	if not Game.hud.in_panel():
		return false
	for it in Game.interaction.offered():
		if str(it[1]).begins_with(label):
			await Game.interaction.choose(it[0])
			await t.frames(2)
			return true
	return false


# ---------------------------------------------------------------- the Cradle on the crown
func rider() -> void:
	var egg := _one("eggernaut")
	var cradle := _one("cradle")
	var r: ActorRider = cradle.get_node_or_null("Rider") as ActorRider if cradle != null else null
	var off := cradle.global_position.distance_to(egg.global_transform * r.at) if r != null and egg != null else 99.0
	t.say(r != null and r.riding() and r.host == egg and off < 0.05,
		"the Brain Cradle rides the Eggernaut's crown (%.1f m up)" % (cradle.global_position.y if cradle else 0.0))


# ---------------------------------------------------------------- the filing squad
func filing() -> void:
	var w := func(k: String) -> String: return Words.text("@rt.b." + k)
	var spoke := await _hailed(Vector2i(24, 14), w.call("filing.kicker"), 1800)
	t.say(spoke, "a Class 1 squad on the Promenade comes up to the player at its filing")
	var chose: bool = await _choose(w.call("filing.literally"))
	await t.frames(10)
	var squad := _squad("promenade_squad")
	var dazed := squad.filter(func(a: Actor) -> bool: return a.stun > 2.0).size()
	t.say(chose and dazed == squad.size() and squad.size() >= 4,
		"  \"literally\": the whole squad locks up, arguing with itself (%d of %d dazed)" % [dazed, squad.size()])
	for a in squad:                                   # done with: no fight here, its shots would reach the Spa's glass
		a.hurt(9999999.0, {})
	await t.frames(20)


# ---------------------------------------------------------------- the yard: the Overseer, the searchlight
func yard() -> void:
	var w := func(k: String) -> String: return Words.text("@rt.b." + k)
	var ov := _one("overseer")
	var full := ov != null and ov.field != null and ov.field.up() and is_equal_approx(ov.field.left, ov.field.full())
	var spoke := await _hailed(Vector2i(47, 14), w.call("overseer.kicker"), 1800)
	var chose: bool = await _choose(w.call("overseer.literally"))
	await t.frames(10)
	t.say(full and spoke and chose and not ov.field.up() and ActorHail.group("overseer")["state"] == "fight",
		"the Overseer's power field is up; taunted (\"literally\"), it drops and the Overseer comes on")
	var egg := _one("eggernaut")
	var sq := _squad("atrium_squad")
	var slept := sq.filter(func(a: Actor) -> bool: return not a.awake).size()
	var spot := await _until(func() -> bool:
		pl.global_position = t.level.center(Vector2i(49, 12), 0.05)
		return egg.spotter.spotted, 1800)
	await t.frames(40)
	var woke := sq.filter(func(a: Actor) -> bool: return a.awake).size()
	t.say(spot >= 0 and slept == sq.size() and woke >= 3,
		"the Eggernaut's searchlight finds the player in the yard (%d frames), and the dormant squad round it wakes (%d of %d)"
		% [spot, woke, sq.size()])
	var from := pl.global_position + Vector3(0, 1.4, 0)
	var dir := (egg.spotter.lamp_at() - from).normalized()
	for i in 4:
		if egg.spotter.blind:
			break
		Projectile.launch(t.level, "plasma", from + dir * 0.5, dir, 45.0, pl, true)
		await t.frames(30)
	await t.frames(20)
	t.say(egg.spotter.blind and not egg.spotter.spotted, "  its lamp shot out: dark for good")


# ---------------------------------------------------------------- the shopfronts' glass
func glass() -> void:
	var cell := Vector2i(5, 10)                       # Qualia's shop window, west of its doors
	var pane := _pane(cell)
	var before := t.level.path(t.level.center(Vector2i(5, 11)), t.level.center(Vector2i(5, 9)))
	t.go(Vector2i(5, 13))
	var from := pl.global_position + Vector3(0, 1.4, 0)
	var dir := (t.level.center(cell, 1.4) - from).normalized()
	for i in 6:
		if Game.has_flag("pane:5,10,0"):
			break
		Projectile.launch(t.level, "plasma", from + dir * 0.5, dir, 45.0, pl, true)
		await t.frames(20)
	await t.frames(5)
	var through := t.level.path(t.level.center(Vector2i(5, 11)), t.level.center(Vector2i(5, 9)))
	t.say(pane != null and Game.has_flag("pane:5,10,0") and not through.is_empty() and through.size() < before.size()
		and through.size() <= 3, "Qualia's shop window shot out: the pane breaks, and the way is through it (%d steps; %d round by the door before)"
		% [through.size(), before.size()])
	Fx.explode(t.level, t.level.center(Vector2i(12, 10), 0.8) + Vector3(0, 0, 2.6), 4.5, 90.0, Color(1, 0.6, 0.2), pl, false,
		{"kind": "explosive"})                         # a rocket's blast, short of the glass
	await t.frames(5)
	t.say(Game.has_flag("pane:12,10,0"), "  and a rocket's blast beside another shatters it")


func _pane(cell: Vector2i) -> Pane:
	for n in t.level.get_children():
		if n is Pane and (n as Pane).cell == cell:
			return n
	return null


# ---------------------------------------------------------------- sleep cartridges
func sheep() -> void:
	await t.pick(t.thing("pharmacy"), "")
	await t.frames(40)
	var got := await t.take("rt_sleep_cart")
	t.say(int(Game.haul.get("rt_sleep_cart", 0)) == 4 and PlayerTools.kind("rt_sleep_cart") == "bait",
		"four sleep cartridges from the Electric Sheep Dispensary's counter, to throw (G) (%d)" % got)
	var sheep := _one("sheep1")
	var fed: bool = await t.pick(sheep, Words.text("@rt.b.sheep.feed"))
	var start := pl.global_position
	t.go(Vector2i(17, 13))                            # out onto the Promenade
	var came := await _until(func() -> bool: return sheep.global_position.distance_to(pl.global_position) < 5.0, 900)
	t.say(fed and sheep.follower != null and int(Game.haul.get("rt_sleep_cart", 0)) == 3 and came >= 0
		and start != pl.global_position, "an electric sheep fed a sleep cartridge follows the player out of the Dispensary")


# ---------------------------------------------------------------- the Safety Dance
func dance() -> void:
	var fl: RhythmFloor = t.level.rhythm_floors.get("studio", null) as RhythmFloor
	var turret := _one("dance_turret")
	var dancers := _squad("dancers")
	var keep := dancers.all(func(a: Actor) -> bool: return a.target() == null)
	t.say(fl != null and fl.playing and fl.size == Vector2i(9, 6) and turret != null and turret.watcher != null
		and turret.target() == null and dancers.size() == 12 and keep,
		"the Safety Dance: the rhythm floor plays (9 x 6), its turret watches, and twelve Dancers dance, going after nobody")
	var hp0 := pl.hp
	t.go(Vector2i(52, 23))                            # standing still on the floor
	var shot := await _until(func() -> bool: return pl.hp < hp0, 180)
	await t.frames(30)
	var went := dancers.filter(func(a: Actor) -> bool: return is_instance_valid(a) and a.target() == pl).size()
	t.say(shot >= 0 and fl.judged(pl, 3.0) and went >= 1,
		"  standing still on it, the turret shoots the player (%.1f s), and the Dancers go for them (%d)" % [shot / 60.0, went])
	t.go(Vector2i(55, 18))                            # off the floor
	var from := pl.global_position + Vector3(0, 1.4, 0)   # and the turret painted over with a Tagger Gun's shot
	var dir := (turret.eye() - from).normalized()
	Projectile.launch(t.level, "paint", from + dir * 0.5, dir, 0.0, pl, true)
	await t.frames(60)
	t.say(turret.is_blind() and not turret.watcher.watching(), "  a Tagger Gun's paint over the turret's eye: it watches no more")
