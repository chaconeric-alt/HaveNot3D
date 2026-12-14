extends RefCounted
## What the bunker's test asks of ammunition kept at home (Profile.ammo_store, out_ammo, bank_ammo; HomeAmmo; the
## weapons plan, step 3: Eric's testers, 13 Dec, "buy ammo at the Bunker as they buy healing"). With the store as a new
## world has it:
##   - it starts with half of each kind's most (the game's carrying `ammo_start`): 40 of 80 shells, 180 of 360 cells;
##   - what the lift would take leaves the store alone; setting out takes it: a Pump Scattergun goes with all 40;
##   - with the store empty, the supply locker makes a gun's kind up to a quarter of its most, free (20 shells);
##   - home alive, the rounds carried and those loaded in a magazine go back into the store;
##   - the outfitter sells by the round up to what can be carried, at the ammo def's price: with 100 cr, 50 shells at
##     2 cr; with nothing, none; with more, the rest of the 80 and no further; half-credit cells are paid rounded up;
##   - "top up" fills every kind the guns being taken use, and the outfitter's first line opens the counter;
##   - a bandolier from the outfitter carries a quarter more of every kind (100 shells), an ammunition rig double, in
##     the store and in a level alike.
## The store, the credits and the load are put back as they were.

var t: SelfTestPart
var hm: Home


func _init(part: SelfTestPart) -> void:
	t = part
	hm = t.level.home


func run() -> void:
	var was_store: Variant = Profile.d.get("ammo")
	var was_credits := int(Profile.d["credits"])
	var was_load: Dictionary = Profile.load_of().duplicate(true)
	var was_gear: Array = Profile.d.get("gear", []).duplicate()
	Profile.d.erase("ammo")
	var st := Profile.ammo_store()
	t.say(int(st.get("shells", -1)) == 40 and int(st.get("cells", -1)) == 180, "a new bunker keeps half a load of each ammunition (%d shells, %d cells)" % [int(st.get("shells", -1)), int(st.get("cells", -1))])
	_setting_out()
	_coming_home()
	await _buying()
	_bandolier()
	Profile.d["gear"] = was_gear
	if was_store == null:
		Profile.d.erase("ammo")
	else:
		Profile.d["ammo"] = was_store
	Profile.d["credits"] = was_credits
	Profile.record()["load"] = was_load
	Game.credits = was_credits


## What goes out with a gun: the store's, as far as it goes and the most allows; short, a quarter free.
func _setting_out() -> void:
	var st := Profile.ammo_store()
	var looked := Profile.out_ammo(["handgun", "scattergun"], [], {}, false)
	t.say(int(looked.get("shells", 0)) == 40 and int(st["shells"]) == 40 and not looked.has("cells"),
		"  what the lift would take, the scattergun's 40 shells, leaves the store as it is (%s; %d in store)" % [looked, int(st["shells"])])
	var took := Profile.out_ammo(["handgun", "scattergun"], [], {}, true)
	t.say(int(took.get("shells", 0)) == 40 and int(st["shells"]) == 0, "  setting out takes them: %d shells go, %d stay" % [int(took.get("shells", 0)), int(st["shells"])])
	var short := Profile.out_ammo(["scattergun"], [], {}, true)
	t.say(int(short.get("shells", 0)) == 20 and int(st["shells"]) == 0, "  with none in store, the supply locker gives a quarter load free (%d shells)" % int(short.get("shells", 0)))
	st["cells"] = 500
	var capped := Profile.out_ammo(["plasma"], [], {}, true)
	t.say(int(capped.get("cells", 0)) == 360 and int(st["cells"]) == 140, "  and no more than can be carried: 360 of 500 cells go, 140 stay (%d, %d)" % [int(capped.get("cells", 0)), int(st["cells"])])


## Home alive: what is carried and what is loaded come back.
func _coming_home() -> void:
	var st := Profile.ammo_store()
	st["shells"] = 0
	var arms: PlayerWeapons = t.pl.arms
	var kept_ammo: Dictionary = arms.ammo.duplicate()
	var kept_loaded: Dictionary = arms.mags.loaded.duplicate()
	arms.ammo["shells"] = 7
	arms.mags.loaded["scattergun"] = 3
	Profile.bank_ammo(arms.rounds_held())
	t.say(int(st["shells"]) == 10, "home alive, the 7 shells carried and the 3 loaded go back into the store (%d)" % int(st["shells"]))
	arms.ammo = kept_ammo
	arms.mags.loaded = kept_loaded


## A bandolier: a quarter more of every kind, at home and in a level; an ammunition rig, double.
func _bandolier() -> void:
	var st := Profile.ammo_store()
	st["shells"] = 80
	Profile.d["credits"] = 1000
	var i := -1
	for g in hm.armoury.goods().size():
		if hm.armoury.goods()[g][0] == "bandolier":
			i = g
	var bought := i >= 0 and hm.armoury.buy(i)
	Profile.wear("bandolier")
	var room := hm.ammo.room("shells")
	t.say(bought and room == 20 and hm.ammo.most("shells") == 100 and Carrying.ammo_max("cells", ["ammo_rig"]) == 720,
		"a bandolier from the outfitter carries a quarter more: 100 shells, room for 20 in the store; an ammunition rig, 720 cells (%d, %d)" % [hm.ammo.most("shells"), room])
	var kept_gear: Array = t.pl.gear.duplicate()
	var kept: int = int(t.pl.ammo.get("shells", 0))
	t.pl.gear = ["bandolier"]
	t.pl.arms.ammo["shells"] = 80
	var more := t.pl.add_ammo("shells", 10)
	t.say(more and int(t.pl.ammo["shells"]) == 90, "  and in a level, wearing it, 80 shells take 10 more (%d)" % int(t.pl.ammo["shells"]))
	t.pl.gear = kept_gear
	t.pl.arms.ammo["shells"] = kept
	Profile.take_off("bandolier")


## The outfitter's ammunition, by the round.
func _buying() -> void:
	var st := Profile.ammo_store()
	var shop: HomeAmmo = hm.ammo
	st["shells"] = 0
	Profile.d["credits"] = 100
	var n := shop.buy("shells", 999)
	t.say(n == 50 and int(st["shells"]) == 50 and int(Profile.d["credits"]) == 0, "the outfitter sells shells at 2 cr: 100 cr buy 50 (%d bought, %d cr left)" % [n, int(Profile.d["credits"])])
	t.say(shop.buy("shells", 10) == 0, "  with nothing banked, none")
	Profile.d["credits"] = 1000
	n = shop.buy("shells", 999)
	t.say(n == 30 and int(st["shells"]) == 80 and int(Profile.d["credits"]) == 940 and shop.room("shells") == 0,
		"  with more, the other 30 and no further: 80 is what can be carried (%d bought, %d cr left)" % [n, int(Profile.d["credits"])])
	st["cells"] = 0
	n = shop.buy("cells", 3)
	t.say(n == 3 and int(Profile.d["credits"]) == 938, "  three cells at half a credit cost 2 cr, rounded up (%d cr left)" % int(Profile.d["credits"]))
	Profile.record()["load"] = {"weapons": ["handgun", "plasma"], "gear": []}
	hm.armoury.outfitter()
	await t.frames(2)
	var host: HudPanels = Game.hud.panel_host()
	host.press(1)                                   # the outfitter's first line: the ammunition counter
	await t.frames(2)
	host.press(1)                                   # its first: top up what is being taken (the musket's cells)
	await t.frames(2)
	t.say(int(st["cells"]) == 360 and int(Profile.d["credits"]) == 938 - 179 and shop.taking() == ["cells"],
		"  the outfitter's first line opens the counter, and \"top up\" fills the cells the musket will take: 357 for 179 cr (%d cells, %d cr left)" % [int(st["cells"]), int(Profile.d["credits"])])
	Game.hud.close_panel()
