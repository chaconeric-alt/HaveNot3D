extends RefCounted
## Concourse A's machines and creatures at war (Eric, 15 Dec: "Robots against bugs", to make the concourse survivable:
## the robots and monsters fight each other, so the player can let them wear each other down), checked by
## robotorium_a_test.gd: the level's factions set the Machines and the Creatures on each other, both still on the
## player; a Monoid and a roach set down awake a few cells apart, the player further off, go for each other rather than
## the player, and one of them is dead before long.

const MONOID_AT := Vector2i(44, 15)
const ROACH_AT := Vector2i(47, 15)

var t: SelfTestPart
var pl: Player


func _init(test: SelfTestPart) -> void:
	t = test
	pl = test.pl


func run() -> void:
	var at_war := Factions.hostile("robots", "monsters") and Factions.hostile("robots", "player") and Factions.hostile("monsters", "player")
	t.go(Vector2i(62, 16))                           # the far side of the rubble: well off
	await t.frames(5)
	var m := t.level.spawn_thing({"actor": "monoid", "alert": true}, MONOID_AT) as Actor
	var r := t.level.spawn_thing({"actor": "roach", "alert": true}, ROACH_AT) as Actor
	await t.frames(60)
	var each_other: bool = is_instance_valid(m) and is_instance_valid(r) and (m.target() == r or r.dead) and (r.target() == m or m.dead)
	var f := 0
	while f < 20 * 60 and is_instance_valid(m) and is_instance_valid(r) and not m.dead and not r.dead:
		await t.frames(30)
		f += 30
	var one_down: bool = not is_instance_valid(m) or not is_instance_valid(r) or m.dead or r.dead
	t.say(at_war and each_other and one_down,
		"the machines and the creatures at war (%s): a Monoid and a roach a few cells apart go for each other, not the player (%s), and one is down in %.0f s" % [
			at_war, each_other, f / 60.0 + 1.0])
	for a in [m, r]:
		if is_instance_valid(a) and not a.dead:
			a.hurt(1.0e9, {"type": "test"})
	await t.frames(10)
