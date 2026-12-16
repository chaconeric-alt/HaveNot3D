extends RefCounted
## The Pen's checks of the engine abilities of 16 Dec (the design doc's "4-5 Landing Zone 2 and Concourse B", section
## 15), run by pen_test.gd, each made where it is needed and seen to work:
##   - a power field (ActorField): a hit goes into it first, at its kind's rate; broken, what it had not the points for
##     goes through; after "back" seconds it comes back to full; the "field" effect drops it for a while;
##   - an ammunition leech (a latch's "ammo"): it drains that kind, leaves the others alone, and lets go when none is left;
##   - thrown bursts (Burst): a sleep cartridge thrown with G goes off where it lands and is used up, every robot in reach
##     dazed, a roach not; a turn makes robots of another side for a while (fighting the side it is at war with), and
##     they go back, unless turned for good;
##   - telekinesis (Hurl): a loose crate lifted, thrown at the player and hurting them, dropped on the floor; a robot
##     with a hurl among its attacks chooses it with something loose in reach; a prop with a use is never loose;
##   - catching (ActorCatcher): a rocket fired at an egg-bot it faces is turned back at the player, and not again until
##     its cooldown is over;
##   - riding (ActorRider): a Brain Cradle rides a monster's back as it chases the player, and falls when it dies.
class_name PenAbilities

const FAR := Vector2i(2, 3)       # the arena's west end
const NEAR := Vector2i(8, 3)      # its east end

var t: SelfTestPart
var pl: Player


func _init(part: SelfTestPart) -> void:
	t = part
	pl = part.pl


func run() -> void:
	await _field()
	await _drain()
	await _sleep()
	await _turn()
	await _hurl()
	await _catch()
	await _rider()


# ------------------------------------------------------------------ helpers
func _make(id: String, cell: Vector2i, alert := true, more := {}) -> Actor:
	var e := {"actor": id, "alert": alert}
	e.merge(more)
	return t.level.spawn_thing(e, cell) as Actor


func _clear() -> void:
	for a in t.level.actors.duplicate():
		if is_instance_valid(a) and not a.dead:
			a.hurt(a.hp * 10.0 + 10000.0, {"type": "physical"})
	await t.frames(30)
	pl.hp = pl.max_hp


func _until(ok: Callable, limit: int) -> int:
	for i in limit:
		if ok.call():
			return i
		await t.frames(1)
	return -1


# ------------------------------------------------------------------ a power field
func _field() -> void:
	await _clear()
	t.go(FAR)
	var r := _make("rt_reedu", NEAR, false, {"faction": "neutral", "tag": "pen_field"})
	await t.frames(5)
	var hp0 := r.hp
	r.hurt(30.0, {"type": "physical"})               # 30 of its 40 points
	var soaked := r.hp == hp0 and is_equal_approx(r.field.left, r.field.full() - 30.0)
	r.hurt(10.0, {"type": "shock"})                   # at 3 a point: the 10 left take 3.3 of it, 6.7 goes through
	var through := not r.field.up() and r.hp < hp0 and r.hp > hp0 - 10.0
	var back := await _until(func() -> bool: return r.field.left >= r.field.full() - 0.01, 600)
	Game.run_effects([{"type": "field", "tag": "pen_field", "down": 2.0}])
	var hp1 := r.hp
	r.hurt(5.0, {"type": "physical"})
	var dropped := not r.field.up() and r.hp < hp1
	var again := await _until(func() -> bool: return r.field.up(), 600)
	t.say(soaked and through and back > 200 and dropped and again > 100,
		"a power field takes a hit first, breaks under a shock and lets the rest through, comes back after a while, " +
		"and the field effect drops it for its time (back in %d frames, up again in %d)" % [back, again])


# ------------------------------------------------------------------ an ammunition leech
func _drain() -> void:
	await _clear()
	t.go(FAR)
	pl.ammo["cells"] = 12
	var other := ""
	for k in pl.ammo:
		if k != "cells":
			other = str(k)
			break
	if other != "":
		pl.ammo[other] = 40
	var leech := _make("rt_leech", Vector2i(4, 3))
	var on := await _until(func() -> bool: return leech.moves.busy() and leech.moves.at.get("type") == "latch", 400)
	var dry := await _until(func() -> bool: return int(pl.ammo.get("cells", 0)) == 0, 400)
	var off := await _until(func() -> bool: return not leech.moves.busy(), 60)
	t.say(on >= 0 and dry >= 0 and off >= 0 and (other == "" or int(pl.ammo[other]) == 40),
		"a leech latches on, drains the player's cells (and only cells), and lets go when they are gone")


# ------------------------------------------------------------------ bursts
func _sleep() -> void:
	await _clear()
	t.go(Vector2i(6, 3))                              # a throw (8 m at most) from them
	var bots := [Vector2i(8, 2), Vector2i(8, 4), Vector2i(9, 3)].map(func(c: Vector2i) -> Actor: return _make("rt_eggbot_b", c, true, {"faction": "neutral"}))
	var roach := _make("roach", Vector2i(7, 4), false)        # in reach, but no robot
	await t.frames(10)
	Game.haul["rt_sleep_cart"] = 1
	t.look_at(t.level.ld.center(Vector2i(8, 3), 0))
	var thrown := PlayerTools.throw(pl, "rt_sleep_cart")
	var dazed := await _until(func() -> bool: return bots.all(func(b: Actor) -> bool: return b.stun > 10.0), 180)
	var spent := not Game.haul.has("rt_sleep_cart") and not t.level.get_children().any(
		func(n: Node) -> bool: return n is Pickup and n.entry().get("item") == "rt_sleep_cart")
	t.say(thrown and dazed >= 0 and roach.stun <= 0.0 and spent,
		"a sleep cartridge thrown (G) bursts where it lands, every robot in reach dazed and the roach not, and is used up")


func _turn() -> void:
	await _clear()
	t.go(FAR)
	var bots := [Vector2i(8, 2), Vector2i(8, 4), Vector2i(9, 3)].map(func(c: Vector2i) -> Actor: return _make("rt_eggbot_b", c, true, {"faction": "robots"}))
	var other := _make("rt_eggbot_b", Vector2i(3, 6), true, {"faction": "robots"})     # out of the burst's reach
	await t.frames(10)
	Game.run_effects([{"type": "war", "side": "freed", "on": ["robots"]}])
	var at: Vector3 = t.level.ld.center(Vector2i(8, 3), 0)
	var n := Burst.go(t.level, at, "rt_qualia", {"radius": 5.0, "robots": true, "turn": {"to": "freed", "secs": 3.0}})
	var turned := bots.all(func(b: Actor) -> bool: return Factions.of(b) == "freed") and Factions.of(other) == "robots"
	var fight := await _until(func() -> bool: return bots.any(func(b: Actor) -> bool: return b.target() == other), 240)
	var back := await _until(func() -> bool: return bots.all(func(b: Actor) -> bool: return Factions.of(b) == "robots"), 300)
	Burst.go(t.level, at, "rt_qualia", {"radius": 60.0, "robots": true, "turn": {"to": "freed", "secs": 1.0, "keep": 1.0}})
	await t.frames(150)
	var kept := bots.all(func(b: Actor) -> bool: return b.dead or Factions.of(b) == "freed")
	Game.run_effects([{"type": "peace", "side": "freed", "on": ["robots"]}])
	t.say(n == 3 and turned and fight >= 0 and back >= 0 and kept,
		"a burst turns the robots in reach to another side, they go for the side it is at war with, go back when " +
		"its time is up, and stay turned when turned for good")


# ------------------------------------------------------------------ telekinesis
func _hurl() -> void:
	await _clear()
	t.go(FAR)
	var crate := t.level.spawn_thing({"prop": "crate", "loose": true}, Vector2i(7, 3)) as Prop
	var locker := t.level.spawn_thing({"prop": "crate", "hp": 20}, Vector2i(7, 6)) as Prop      # breakable: not loose
	var bot := _make("rt_eggbot_b", NEAR, false, {"faction": "robots"})
	await t.frames(10)
	var attack: Dictionary = (bot.d["attacks"] as Array).filter(func(x: Dictionary) -> bool: return x.get("type") == "hurl")[0]
	var hp0 := pl.hp
	var started := Hurl.start(bot, attack, pl)
	var up := await _until(func() -> bool: return crate.global_position.y > 1.0, 60)
	var hit := await _until(func() -> bool: return pl.hp < hp0, 180)
	var down := await _until(func() -> bool: return not crate.has_meta("hurled"), 120)
	var landed := crate.global_position.y < 0.3 and crate.global_position.distance_to(pl.global_position) < 3.0
	t.say(started and up >= 0 and hit >= 0 and down >= 0 and landed and Hurl.loose(crate) and not Hurl.loose(locker),
		"an egg-bot lifts a loose crate, throws it at the player and hurts them, and it drops on the floor; a prop " +
		"that breaks (or has a use) is never lifted")
	t.go(Vector2i(6, 6))                              # in its hurl's range, and the crate set back for its own choice
	crate.global_position = t.level.ld.center(Vector2i(6, 3), 0)
	bot.alert("woken", pl.global_position)
	var chose := await _until(func() -> bool: return bot.moves.busy() and bot.moves.at.get("type") == "hurl", 1200)
	t.say(chose >= 0, "an egg-bot with something loose in reach chooses its hurl among its attacks")
	locker.queue_free()


# ------------------------------------------------------------------ catching
func _catch() -> void:
	await _clear()
	t.go(FAR)
	var bot := _make("rt_eggbot_b", NEAR, true, {"faction": "robots"})
	var facing := func() -> bool:
		var to := pl.global_position - bot.global_position
		if not is_instance_valid(bot) or bot.dead:
			return true
		return bot.global_transform.basis.z.dot(Vector3(to.x, 0, to.z).normalized()) > 0.8
	var faced := await _until(facing, 300)
	var bhp0 := bot.hp
	var from := pl.global_position + Vector3(0, 1.3, 0)
	var dir := (bot.eye() - from).normalized()
	var p := Projectile.launch(t.level, "rocket", from + dir * 0.6, dir, 60.0, pl, true)
	var caught := await _until(func() -> bool: return not is_instance_valid(p) or p.caught, 120)
	var was_caught: bool = is_instance_valid(p) and p.caught and p.by == bot
	var nearest := 99.0                               # how close the rocket came back to the player before it went off
	for i in 180:
		if not is_instance_valid(p):
			break
		nearest = minf(nearest, p.global_position.distance_to(pl.global_position + Vector3(0, 1.0, 0)))
		await t.frames(1)
	var bot_ok := bot.hp >= bhp0
	await _until(facing, 120)
	from = pl.global_position + Vector3(0, 1.3, 0)
	dir = (bot.eye() - from).normalized()
	var p2 := Projectile.launch(t.level, "rocket", bot.eye() - dir * 4.0, dir, 60.0, pl, true)     # (close: it strafes)
	var hurt := await _until(func() -> bool: return not is_instance_valid(bot) or bot.dead or bot.hp < bhp0, 120)
	t.say(faced >= 0 and caught >= 0 and was_caught and nearest < 3.0 and bot_ok and hurt >= 0,
		"an egg-bot catches a rocket fired at it and sends it back at the player (to %.1f m); the next, in its " % nearest +
		"cooldown, hits it")


# ------------------------------------------------------------------ riding
func _rider() -> void:
	await _clear()
	t.go(Vector2i(9, 6))
	var host := _make("roach", FAR, true, {"tag": "pen_host"})
	var rider := _make("rt_cradle", FAR, false, {"faction": "neutral", "rides": {"tag": "pen_host", "at": [0, 1.0, 0]}})
	await t.frames(5)
	var start := host.global_position
	var worst := 0.0
	for i in 120:
		await t.frames(1)
		if host.dead:
			break
		worst = maxf(worst, rider.global_position.distance_to(host.global_transform * Vector3(0, 1.0, 0)))
	var moved := host.global_position.distance_to(start)
	var rode: bool = rider.get_node("Rider").riding()
	host.hurt(10000.0, {"type": "physical"})
	await t.frames(60)
	var fell: bool = not rider.get_node("Rider").riding() and rider.global_position.y < 0.8
	t.say(rode and moved > 1.0 and worst < 0.05 and fell,
		"a Brain Cradle rides a roach's back as it chases (%.1f m, at most %.3f m off its seat) and falls when it dies" % [moved, worst])
	await _clear()
