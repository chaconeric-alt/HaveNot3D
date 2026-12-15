extends RefCounted
## The Proving Range's checks of a weapon swung, not fired (PlayerMelee; Eric, 15 Dec: "add melee combat and add a hand
## to hand weapon ... that can be used silently to allow fighting without drawing the swarm"), on the Robotorium's Loss
## Prevention Baton:
##   - its card says it is swung, and how much harder it hits the unaware;
##   - a swing at a monster within reach and unaware of you does its damage `sneak` times over; awake, its damage once;
##     out of reach, nothing;
##   - a swing tells the bus it was not loud (`player.fired`, which Concourse A's first leg listens for), a shot that it
##     was;
##   - a monster deep asleep a step behind you sleeps on through the blows; a handgun shot wakes it;
##   - the swing (the playtesters, 15 Dec: "more forceful! Swinging down from the top of the screen, or coming in
##     sideways and a downward angle"): the blow lands most of the way through the strike, not on the press; the baton
##     chops then slashes; the chop is raised high, tip up, and ends low, tip down; the slash is drawn back up past the
##     right, tipped down to the left, and ends low on the left; put away mid-swing, the blow is lost.

var t: SelfTestPart
var pl: Player
const LANE := 1


func _init(test: SelfTestPart) -> void:
	t = test
	pl = test.pl


func run() -> void:
	var w := LM.get_def("weapons", "rt_baton")
	var says := WeaponStats.specials(w)
	t.say(w.get("melee") is Dictionary and says.contains("3"), "the baton's card says it is swung, and hits the unaware three times as hard (%s)" % says)
	var fired: Array = []
	var listen := func(p: Dictionary) -> void:
		fired.append(bool(p.get("loud", true)))
	Events.on("player.fired", listen)
	var dummy := t.level.spawn_thing({"actor": "custodian", "faction": "dummies", "still": true}, Vector2i(13, LANE)) as Actor
	var sleeper := t.level.spawn_thing({"actor": "custodian", "faction": "dummies", "still": true, "asleep": true}, Vector2i(6, LANE)) as Actor
	dummy.hp = 100000.0
	dummy.set_physics_process(false)                  # held where the test puts it, thinking nothing
	pl.give_weapon("rt_baton")
	pl.equip(pl.weapons.find("rt_baton"))
	await t.frames(10)
	var unaware: bool = not dummy.awake
	var sneak := await _swing_at(dummy, 1.6, sleeper)
	dummy.awake = true
	var plain := await _swing_at(dummy, 1.6, sleeper)
	var far := await _swing_at(dummy, 4.0, sleeper)
	var base := float(w["damage"]) * Game.deal_scale()     # (less what the Custodian's casing turns)
	t.say(unaware and plain > base * 0.5 and plain <= base + 0.5 and absf(sneak - plain * 3.0) < 1.0 and far == 0.0,
		"a swing within reach does %.0f awake (%.0f before its armour), %.0f to the unaware; out of reach, %.0f" % [plain, base, sneak, far])
	var slept: bool = is_instance_valid(sleeper) and not sleeper.awake
	var swings_quiet: bool = fired.size() == 3 and not fired.has(true)
	pl.give_weapon("handgun")
	pl.equip(pl.weapons.find("handgun"))
	await t.frames(10)
	await _swing_at(dummy, 6.0, sleeper)
	await t.frames(20)
	var woke: bool = is_instance_valid(sleeper) and sleeper.awake
	t.say(swings_quiet and fired.size() == 4 and fired[3] and slept and woke,
		"the swings were quiet on the bus (%s), a shot loud; a monster deep asleep a step behind slept through the blows (%s) and woke to the shot (%s)" % [
			fired, slept, woke])
	Events.off("player.fired", listen)
	for m in [sleeper, dummy]:                       # (the sleeper, woken, would set about the player)
		if m == sleeper:
			await _down(sleeper)
		else:
			await _swing(dummy)
			await _down(dummy)


func _down(m: Actor) -> void:
	if is_instance_valid(m) and not m.dead:
		m.hurt(m.hp * 10.0 + 100000.0, {"type": "physical"})
	await t.frames(20)
	pl.hp = pl.max_hp


## Stand `d` metres from it in the lane, the sleeper a step behind, face its middle, use what is in hand once: the
## health it lost.
func _swing_at(a: Actor, d: float, behind: Actor) -> float:
	var home := t.level.center(Vector2i(13, LANE), 0)
	var mid := Vector3(home.x, a.global_position.y + float(a.d.get("height", 2.0)) / 2.0, home.z)
	for f in 40:
		a.global_position = Vector3(home.x, a.global_position.y, home.z)
		a.velocity = Vector3.ZERO
		pl.global_position = Vector3(home.x - d, pl.global_position.y, home.z)
		pl.velocity = Vector3.ZERO
		if is_instance_valid(behind):
			behind.global_position = Vector3(home.x - d - 1.8, behind.global_position.y, home.z)
			behind.velocity = Vector3.ZERO
		t.look_at(mid)
		await t.frames(1)
	var hp := a.hp
	pl.fire()
	await t.frames(20)                               # (a blow lands most of the way through its strike)
	return hp - a.hp


func _swing(dummy: Actor) -> void:
	pl.give_weapon("rt_baton")
	pl.equip(pl.weapons.find("rt_baton"))
	dummy.awake = true
	await _swing_at(dummy, 1.6, null)                 # (where it stands, and the next swing a chop again)
	var hp := dummy.hp
	pl.fire()
	var first: String = pl.arms.melee.style()
	await t.frames(3)
	var not_yet: bool = is_equal_approx(dummy.hp, hp)
	await t.frames(17)
	var landed: bool = dummy.hp < hp
	await t.frames(40)
	pl.fire()
	var second: String = pl.arms.melee.style()
	await t.frames(40)
	hp = dummy.hp
	pl.fire()
	await t.frames(2)
	pl.equip(pl.weapons.find("handgun"))             # put away mid-swing
	await t.frames(20)
	var lost: bool = is_equal_approx(dummy.hp, hp)
	t.say(not_yet and landed and first == "chop" and second == "slash" and lost,
		"a swing lands its blow mid-strike, not on the press (%s, then %s); the baton chops and slashes in turn (%s, %s); put away mid-swing, the blow is lost (%s)" % [
			not_yet, landed, first, second, lost])
	var tip := func(p: Array) -> Vector3: return Basis.from_euler(p[1]) * Vector3(0, 0, -1)
	var top := PlayerMelee.WIND
	var end := PlayerMelee.WIND + PlayerMelee.STRIKE
	var c0 := PlayerMelee.pose_at("chop", top)
	var c1 := PlayerMelee.pose_at("chop", end)
	var s0 := PlayerMelee.pose_at("slash", top)
	var s1 := PlayerMelee.pose_at("slash", end)
	var t0: Vector3 = tip.call(c0)
	var t1: Vector3 = tip.call(c1)
	var u0: Vector3 = tip.call(s0)
	var u1: Vector3 = tip.call(s1)
	var rest: Array = PlayerMelee.pose_at("chop", end + PlayerMelee.HOLD + PlayerMelee.BACK)
	t.say(c0[0].y > 0.4 and t0.y > 0.8 and c1[0].y < 0.0 and t1.y < -0.5
		and s0[0].x > 0.3 and s0[0].y > 0.3 and u0.x < -0.4 and u0.y < -0.2 and s1[0].x < -0.3 and s1[0].y < 0.0 and u1.y < u0.y
		and (rest[0] as Vector3).is_zero_approx() and (rest[1] as Vector3).is_zero_approx(),
		"the chop raised %.2f m, its tip up (%.2f), and ended %.2f m, tip down (%.2f); the slash drawn back %.2f m right and %.2f m up, tipped left (%.2f) and down (%.2f), and ended %.2f m to the left; then back to rest" % [
			c0[0].y, t0.y, c1[0].y, t1.y, s0[0].x, s0[0].y, u0.x, u0.y, s1[0].x])
