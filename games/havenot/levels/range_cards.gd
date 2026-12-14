extends RefCounted
## The Proving Range's checks of the weapons' stat cards (WeaponStats, WeaponTable, the weapons screen; Eric, 13 Dec:
## "Gun statistics should be visible ... so a player can make comparisons between weapons"):
##   - the Frontier Handgun's card says what its data does: 12 a shot, 4 a second, about 36 a second with its reloads,
##     a magazine of 12, all of its damage to 20 m, half at 45 m and none past 60 m, recoil 1 of 5, no ammunition;
##   - against it, the Pump Scattergun is better a shot and worse in reach, as the colours will say;
##   - recoil runs from the Polonium Laser Carbine's 1 to the Wasteland Hand-Cannon's 5, the Raptor between;
##   - a launcher's shot counts its rocket's blast;
##   - the weapons screen draws them side by side, a column a gun, the first the one compared with.

var t: SelfTestPart


func _init(part: SelfTestPart) -> void:
	t = part


func run() -> void:
	var rows := _by_key(WeaponStats.rows("handgun"))
	var hd := LM.get_def("weapons", "handgun")
	var dps := 12.0 * PlayerWeapons.sustained_rate(hd)
	t.say(rows["damage"]["value"] == 12.0 and rows["rate"]["value"] == 4.0 and absf(float(rows["dps"]["value"]) - dps) < 0.01
		and rows["mag"]["value"] == 12 and rows["reach"]["value"] == 20.0 and absf(float(rows["half"]["value"]) - 45.0) < 0.01
		and rows["recoil"]["value"] == 1 and rows["ammo"]["value"] == null,
		"the handgun's card: %s a shot, %s a second, %s a second with reloads, a magazine of %s, full to %s, half at %s, recoil %s" % [
			rows["damage"]["text"], rows["rate"]["text"], rows["dps"]["text"], rows["mag"]["text"], rows["reach"]["text"], rows["half"]["text"], rows["recoil"]["text"]])
	var sg := _by_key(WeaponStats.rows("scattergun"))
	t.say(WeaponStats.better(sg["damage"], rows["damage"]) == 1 and WeaponStats.better(sg["reach"], rows["reach"]) == -1
		and WeaponStats.better(sg["recoil"], rows["recoil"]) == -1 and WeaponStats.better(rows["damage"], rows["damage"]) == 0,
		"  against it the scattergun is better a shot (%s), worse in reach (%s) and recoil (%s)" % [sg["damage"]["text"], sg["reach"]["text"], sg["recoil"]["text"]])
	var r := func(id: String) -> int: return WeaponStats.recoil(LM.get_def("weapons", id))
	t.say(r.call("polonium") == 1 and r.call("handcannon") == 5 and r.call("raptor") > 1 and r.call("raptor") < 5,
		"recoil from 1 (the laser carbine) to 5 (the hand-cannon), the Raptor %d" % r.call("raptor"))
	var lc := LM.get_def("weapons", "launcher")
	var blast := float(LM.get_def("projectiles", str(lc["projectile"]))["blast"]["damage"])
	t.say(is_equal_approx(WeaponStats.per_shot(lc), float(lc["damage"]) + blast), "a launcher's shot counts its rocket's blast (%d)" % roundi(WeaponStats.per_shot(lc)))
	await _screen()


## The weapons screen: a column a gun beside the labels, a row a stat beside the names.
func _screen() -> void:
	var ids := ["handgun", "scattergun", "rail"]
	var table := WeaponTable.make(HudStyle.new(), ids, {}, [])
	var cells := table.get_child_count()
	var rows: int = WeaponStats.rows("handgun").size()
	t.say(table.columns == 4 and cells == 4 * (rows + 1), "the weapons screen sets them side by side: %d columns, %d cells (%d stats)" % [table.columns, cells, rows])
	table.free()
	Game.hud.show_weapons(ids)
	await t.frames(3)
	t.say(Game.hud.menu_fit() != null, "  and the screen opens")
	Game.hud.begin_play()
	await t.frames(2)


func _by_key(rows: Array) -> Dictionary:
	var out := {}
	for row in rows:
		out[row["key"]] = row
	return out
