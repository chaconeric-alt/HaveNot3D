extends RefCounted
## The Proving Range's checks of box magazines and pairs (PlayerFittings; the players' requests and Eric's answers, 13
## Dec: a box magazine is fitted to its gun for life; two guns at once is a skill):
##   - a Gauss Rifle drum walked into with the rifle carried is fitted at once: the rifle holds 100; one for a gun not
##     carried goes into the pack;
##   - a pair of handguns fires twice as fast from twice the magazine, its spread and reload half as much again; only a
##     one-handed gun pairs, and only for a character with Two Guns;
##   - with Two Guns, a second handgun found makes the one carried a pair; without it, it is only ammunition.

var t: SelfTestPart
var pl: Player


func _init(test: SelfTestPart) -> void:
	t = test
	pl = test.pl


func run() -> void:
	await _box_magazine()
	_pair_numbers()
	_pair_found()


func _box_magazine() -> void:
	pl.give_weapon("gauss")
	pl.equip(pl.weapons.find("gauss"))
	var before := int(pl.weapon().get("mag", 0))
	var drum := await _walk_into("gauss_drum")
	var fitted: bool = not is_instance_valid(drum) and pl.arms.fit.fitted.get("gauss", "") == "gauss_drum" and int(pl.weapon().get("mag", 0)) == 100
	Game.haul.erase("arc_cellpack")
	var pack := await _walk_into("arc_cellpack")
	var stowed: bool = not is_instance_valid(pack) and int(Game.haul.get("arc_cellpack", 0)) == 1 and not pl.arms.fit.fitted.has("arc")
	Game.haul.erase("arc_cellpack")
	t.say(fitted and stowed, "a Gauss Rifle drum walked into with the rifle carried is fitted at once (%d shots, then %d); a cell pack for a gun not carried goes into the pack" % [before, int(pl.weapon().get("mag", 0))])


func _pair_numbers() -> void:
	var one := LM.get_def("weapons", "handgun")
	var two := PlayerFittings.as_fitted("handgun", "", true)
	var gunslinger := {"skills": {"two_guns": 1}}
	t.say(is_equal_approx(float(two["rate"]), float(one["rate"]) * 2.0) and int(two["mag"]) == int(one["mag"]) * 2
		and is_equal_approx(float(two["spread"]), float(one["spread"]) * 1.5) and is_equal_approx(float(two["reload"]), float(one["reload"]) * 1.5)
		and PlayerFittings.can_pair("handgun", gunslinger) and not PlayerFittings.can_pair("handgun", {"skills": {}}) and not PlayerFittings.can_pair("gauss", gunslinger),
		"a pair of handguns: %.0f shots a second from %d, spread %.2f, reload %.2f s; only a one-handed gun, only with Two Guns" % [float(two["rate"]), int(two["mag"]), float(two["spread"]), float(two["reload"])])


func _pair_found() -> void:
	var c := State.character()
	if c.is_empty():
		print("INFO  no character being played: a pair found is not tried")
		return
	var had: Dictionary = c.get("skills", {}).duplicate()
	pl.equip(pl.weapons.find("handgun"))
	pl.give_weapon("handgun")                       # without Two Guns: ammunition, no more
	var plain: bool = not pl.arms.fit.pairs.has("handgun")
	c["skills"] = {"two_guns": 1}
	pl.give_weapon("handgun")
	var paired: bool = pl.arms.fit.pairs.has("handgun") and pl.weapon().get("pair", false)
	c["skills"] = had
	pl.arms.fit.pairs.erase("handgun")              # (as it was, for what comes after)
	pl.arms.fit = PlayerFittings.new(pl.arms.fit.fitted, [])
	pl.equip(pl.current)
	t.say(plain and paired, "with Two Guns, a second handgun found makes a pair, one in each hand; without it, it is only ammunition")


## Lay one at the player's feet and let them walk into it. What was laid (freed if taken).
func _walk_into(item: String) -> Node3D:
	var n: Node3D = t.level.spawn_thing({"item": item}, t.level.cell_of(pl.global_position))
	n.global_position = pl.global_position + Vector3(0, 0.4, 0)
	await t.frames(40)
	return n
