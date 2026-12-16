extends RefCounted
## The Pen's crowd checks, run by pen_test.gd (Eric's playtesters, 15 Dec, of Concourse A: "once the monsters and robots
## are awake, there's far too many to fight and the end comes pretty quickly"; Eric chose to limit how many attack at
## once, and a moment's grace after each hit):
##   - the grace (the game's player "grace"): a monster's blow lands, a second straight after it does not, and one
##     after the grace does; what hurts steadily (acid underfoot), and what no monster does (a trap), lands within it;
##   - the turns (LevelTurns, the game's "turns"): six roaches round the player, and never more turns to close in held
##     at once than the game gives, nor more at it at once than that (one finishing a blow begun in its turn aside);
##     more of them than that have a go before long, as the turns go round, and those waiting keep off; with the
##     grace, the crowd's harm a second is at most a blow every grace.
class_name PenCrowds

const MIDDLE := Vector2i(7, 3)    # the big room's middle, clear of its pillar
const AROUND := [Vector2i(3, 2), Vector2i(3, 6), Vector2i(10, 2), Vector2i(10, 6), Vector2i(7, 6), Vector2i(8, 1)]
const WATCH := 360                # frames the crowd is watched (6 s)

var t: SelfTestPart
var pl: Player


func _init(part: SelfTestPart) -> void:
	t = part
	pl = part.pl


func run() -> void:
	await _grace()
	await _turns()


## A blow, a second straight after it, something steady and a trap within the grace; a blow after it.
func _grace() -> void:
	var g := float(LM.game.get("player", {}).get("grace", 0.0))
	var by := t.level.spawn_thing({"actor": "roach", "alert": false}, Vector2i(10, 6)) as Actor     # who did it: asleep
	t.go(MIDDLE)
	await t.frames(30)                               # any grace before this has passed
	var hp0 := pl.hp
	pl.hurt(10.0, {"type": "melee", "by": by})
	var first := pl.hp < hp0
	var hp1 := pl.hp
	pl.hurt(10.0, {"type": "melee", "by": by})
	var second := pl.hp < hp1
	var hp2 := pl.hp
	pl.hurt(10.0, {"type": "acid", "by": by, "steady": true})
	var steady := pl.hp < hp2
	var hp3 := pl.hp
	pl.hurt(10.0, {"type": "trap"})
	var trap := pl.hp < hp3
	await t.frames(int(ceil(g * 60.0)) + 3)
	var hp4 := pl.hp
	pl.hurt(10.0, {"type": "melee", "by": by})
	var after := pl.hp < hp4
	t.say(g > 0.0 and first and not second and steady and trap and after,
		"a monster's blow lands, a second straight after it does not (%s), something steady (%s) and a trap (%s) do; after the grace (%.2f s), a blow lands again (%s)" % [
			not second, steady, trap, g, after])
	by.hurt(1.0e9, {"type": "test"})
	await t.frames(5)


## Six roaches round the player, watched for six seconds.
func _turns() -> void:
	var turns: LevelTurns = t.level.turns
	var most := int(LM.game.get("turns", {}).get("melee", 0))
	t.go(MIDDLE)
	await t.frames(5)
	var crowd: Array = AROUND.map(func(c: Vector2i) -> Actor: return t.level.spawn_thing({"actor": "roach", "alert": true}, c) as Actor)
	var refused0 := turns.refused
	var hp0 := pl.hp
	var held := 0
	var at_once := 0
	var had_a_go := {}
	var waits := 0
	var waits_near := 0
	var f := 0
	while f < WATCH:
		await t.frames(3)
		f += 3
		held = maxi(held, turns.holding("melee"))
		var n := 0
		for r in crowd:
			if not is_instance_valid(r) or r.dead:
				continue
			if r.attacks.busy() and r.target() == pl:
				n += 1
				had_a_go[r.get_instance_id()] = true
			if turns.waiting(r):
				waits += 1
				if Vector2(r.global_position.x - pl.global_position.x, r.global_position.z - pl.global_position.z).length() < 2.5:
					waits_near += 1
		at_once = maxi(at_once, n)
	var lost := hp0 - pl.hp
	var g := float(LM.game.get("player", {}).get("grace", 0.0))
	var bound := (WATCH / 60.0 / g + 1.0) * 9.0 if g > 0.0 else INF       # a blow every grace, of at most a pounce's 9
	t.say(most > 0 and held <= most and at_once <= most + 1 and had_a_go.size() > most and turns.refused > refused0
		and waits > 0 and waits_near <= waits / 5 and lost <= bound,
		"six roaches round the player: at most %d turns to close in held at once (%d), %d at it at once, %d of them had a go as the turns went round, %d refusals, those waiting kept off (%d of %d samples within 2.5 m); %.0f harm in %.0f s (at most %.0f with the grace)" % [
			most, held, at_once, had_a_go.size(), turns.refused - refused0, waits_near, waits, lost, WATCH / 60.0, bound])
	for r in crowd:
		if is_instance_valid(r) and not r.dead:
			r.hurt(1.0e9, {"type": "test"})
	await t.frames(10)
