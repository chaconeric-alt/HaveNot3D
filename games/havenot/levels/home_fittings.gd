extends RefCounted
## What the bunker's test asks of box magazines and pairs at home (HomeArmoury; Profile.fitted, pairs; Eric, 13 Dec:
## "Box magazines should be fitted to a gun for life. If you upgrade your gun and get rid of it, the magazine goes"):
##   - the outfitter will not sell a box magazine for a gun the bunker does not have, and fits one for a gun it has;
##   - one kept in the vault is fitted at the rack, and is gone from the vault;
##   - the lift takes the gun with its magazine; sold, the gun's magazine goes with it;
##   - a second of a one-handed gun bought by a character with Two Guns makes a pair.
## The store, the rack and the credits are put back as they were.

var t: SelfTestPart
var hm: Home


func _init(part: SelfTestPart) -> void:
	t = part
	hm = t.level.home


func run() -> void:
	var was := {"weapons": Profile.d["weapons"].duplicate(), "salvage": Profile.d["salvage"].duplicate(), "credits": int(Profile.d["credits"]),
		"fitted": Profile.fitted().duplicate(), "pairs": Profile.pairs().duplicate()}
	var was_load: Dictionary = Profile.load_of().duplicate(true)
	var was_threat: Variant = State.world().get("threat")
	State.world()["threat"] = 4                      # the outfitter's better goods come in as the world opens
	Profile.d["credits"] = 5000
	Profile.d["weapons"].erase("gauss")
	var drum := _goods_index("gauss_drum")
	var cell := _goods_index("arc_cellpack")
	var refused: bool = drum >= 0 and not hm.armoury.buy(drum) and not Profile.fitted().has("gauss")
	Profile.d["weapons"].append("arc")
	var bought: bool = cell >= 0 and hm.armoury.buy(cell) and Profile.fitted().get("arc", "") == "arc_cellpack"
	t.say(refused and bought, "the outfitter sells no drum without a Gauss Rifle, and fits a cell pack to the Arc Carbine on the rack")
	Profile.d["weapons"].append("gauss")
	Profile.d["salvage"]["gauss_drum"] = 1
	var kept: Array = hm.armoury.fittings_kept()
	hm.armoury.rack()
	var fit: bool = Profile.fit_from_vault("gauss_drum")
	Game.hud.close_panel()
	t.say(kept == ["gauss_drum"] and fit and Profile.fitted().get("gauss", "") == "gauss_drum" and Profile.count("gauss_drum") == 0,
		"  a drum kept in the vault is offered at the rack and fitted there, and is gone from the vault")
	Profile.record()["load"] = {"weapons": ["gauss"], "gear": []}
	var cfg := {"weapons": ["handgun"], "ammo": {}}
	Profile.outfit(cfg)
	var sold: bool = hm.armoury.sell("gauss")
	t.say(cfg.get("fitted", {}).get("gauss", "") == "gauss_drum" and sold and not Profile.fitted().has("gauss"),
		"  the lift takes the rifle with its drum; sold, the drum goes with it")
	_pair()
	for k in ["weapons", "salvage", "credits", "fitted", "pairs"]:
		Profile.d[k] = was[k]
	Profile.record()["load"] = was_load
	Game.credits = int(was["credits"])
	if was_threat == null:
		State.world().erase("threat")
	else:
		State.world()["threat"] = was_threat


func _pair() -> void:
	var c := State.character()
	var had: Dictionary = c.get("skills", {}).duplicate()
	c["skills"] = {"two_guns": 1}
	Profile.d["weapons"].append("varja")
	var i := _goods_index("varja")
	var second: bool = i >= 0 and hm.armoury.buy(i) and Profile.pairs().has("varja") and not hm.armoury.buy(i)
	c["skills"] = had
	t.say(second, "  with Two Guns, a second Varja from the outfitter makes a pair, and a third is not sold")


func _goods_index(item: String) -> int:
	var g: Array = hm.armoury.goods()
	for i in g.size():
		if g[i][0] == item:
			return i
	return -1
