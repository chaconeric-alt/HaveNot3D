extends RefCounted
## The Proving Range's checks of a weapon swung, not fired (PlayerMelee; Eric, 15 Dec: "add melee combat and add a hand
## to hand weapon ... that can be used silently to allow fighting without drawing the swarm"), on the Robotorium's Loss
## Prevention Baton:
##   - its card says it is swung, and how much harder it hits the unaware;
##   - a swing at a monster within reach and unaware of you does its damage `sneak` times over; awake, its damage once;
##     out of reach, nothing;
##   - a swing tells the bus it was not loud (`player.fired`, which Concourse A's first leg listens for), a shot that it
##     was;
##   - a monster deep asleep a step behind you sleeps on through the blows; a handgun shot wakes it.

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
	for m in [dummy, sleeper]:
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
	await t.frames(3)
	return hp - a.hp
