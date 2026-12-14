extends Node
## Profile - what a scavenger keeps between expeditions: the bunker, and everything in it. A front over State (the
## saved world, engine/state.gd): the bunker is State's world.home, and Profile.d is that very dictionary, so home.gd
## and the tests read and write it as they always did; the scavenger's record (runs, deaths, best) belongs to the
## character being played (record()). Levels do not touch it; engine/home.gd and Main do.
##   credits   banked salvage money (what the bunker's catalogue is paid from)
##   weapons   every weapon ever brought home (the armoury rack); armor: the best vest brought home, 0..100
##   gear      gear brought home or bought (backpacks, slings), to wear when leaving (Carrying)
##   salvage   item id -> how many brought home (the robot is repaired out of these)
##   trophies  item ids for the trophy case, in the order they were found (the case opens the vault: HomeVault)
##   owned     catalogue model -> how many bought;  decor: what has been put down, and where
##   robot     the robot in the robot room has been repaired
##   keyring   the keys and passes found (items of kind "quest"): kept for good, never sold, never lost (Carrying.carries);
##             keyring_from: where each was found (Keyring, engine/keyring.gd)
##   meds      the med packs kept, the health each puts back (med_store; HomeHealing sells them)
##   ammo      kind -> rounds kept: what comes home, and what is bought at the outfitter (ammo_store; HomeAmmo)
##   auto_heal the player's choice to have the bunker heal every wound with money as they come home (HomeHealing)
## The character's own record (record()) also keeps "wounds": the share of their health they came home without and have
## not healed, which goes out with them (wounds(); Arrival).

var d: Dictionary:
	get:
		return State.home()
var memory_only: bool:          # never read or write the disk (Debug.memory_profile: the self-test, --noprofile)
	get:
		return State.memory_only
var sortie := false             # the next level is entered from the bunker's lift: take the armoury along


func blank() -> Dictionary:
	return WorldState.blank_home()


## Forget the disk: a new world that lives in memory only (Main, when Debug.memory_profile is set).
func keep_in_memory() -> void:
	State.keep_in_memory()


func save() -> void:
	State.save()


## The keys and passes found, in the order they were found (an old world has none yet).
func keyring() -> Array:
	if not d.get("keyring") is Array:
		d["keyring"] = []
	return d["keyring"]


## A key or pass found (a "quest" item picked up): on the keyring from now on, whatever happens on the way home. The
## Carbon House's officer's card and keys were lost on the way home before (Eric's playtesters, 5 Dec). Where it was
## found is noted with it: the level being played, and the day (Keyring names and sorts by it).
func add_to_keyring(id: String) -> void:
	if id == "":
		return
	if not keyring().has(id):
		keyring().append(id)
	var lv: String = str(Game.level.data.get("id", "")) if Game.level != null and is_instance_valid(Game.level) else ""
	if lv == "":
		return
	var from: Array = keyring_from().get(id, [])
	if not from.any(func(f: Dictionary) -> bool: return f.get("level", "") == lv):
		from.append({"level": lv, "key": State.level_key, "day": State.day(), "name": str(Game.level.data.get("name", ""))})
	keyring_from()[id] = from


## Where each key and pass on the keyring was found: id -> [{"level", "key", "day", "name"}] (none for one found before this
## was kept: Keyring works it out from the levels).
func keyring_from() -> Dictionary:
	if not d.get("keyring_from") is Dictionary:
		d["keyring_from"] = {}
	return d["keyring_from"]


# ------------------------------------------------------------------ wounds (HomeHealing; Eric's playtesters, 5 Dec)
## How hurt the character being played is: the share of their health they came home without and have not healed yet
## (0: unhurt, 1: none left). It goes out with them: a level they enter afresh (from the bunker, or the title screen)
## starts them that hurt. A share, not points, so a body made stronger or weaker since keeps the same wounds.
func wounds() -> float:
	return clampf(float(record().get("wounds", 0.0)), 0.0, 1.0)


func set_wounds(share: float) -> void:
	record()["wounds"] = clampf(snappedf(share, 0.0001), 0.0, 1.0)


## Home alive from an expedition with `hp` of `most`: the wounds are kept, and the bunker asks how to heal them.
func come_home(hp: float, most: float) -> void:
	set_wounds(1.0 - hp / maxf(most, 1.0))
	record()["home_hurt"] = wounds() > 0.0


## Did they come home hurt, and has the bunker not asked yet? Asking clears it.
func take_homecoming() -> bool:
	var was: bool = bool(record().get("home_hurt", false))
	record().erase("home_hurt")
	return was


## The player's choice to heal every wound with money as they come home ("auto_heal", the bunker's).
func auto_heal() -> bool:
	return bool(d.get("auto_heal", false))


func set_auto_heal(on: bool) -> void:
	d["auto_heal"] = on


func count(id: String) -> int:
	return int(d["salvage"].get(id, 0))


## How the character being played has done: runs, deaths, best; and their load (load_of).
func record() -> Dictionary:
	return State.character()


## Coming home from an expedition alive: everything carried goes into the bunker: the weapons in hand to the rack,
## the gear worn to the store, the vest to the stand; out of the pack, a weapon to the rack, gear to the store, the rest
## to the salvage (trophies on show too). What they had in hand and wore is their load for next time.
func bank(credits: int, weapons: Array, armor: float, haul: Dictionary, gear: Array = []) -> void:
	d["credits"] = int(d["credits"]) + credits
	var r := record()
	r["best"] = maxi(int(r.get("best", 0)), credits)
	r["runs"] = int(r.get("runs", 0)) + 1
	for w in weapons:
		_keep("weapons", w)
	d["armor"] = maxi(int(d["armor"]), int(minf(armor, Player.BASE_ARMOR)))      # the vest's part (a suit worn is gear)
	for id in haul:
		var item := LM.get_def("items", id)
		match item.get("kind", "treasure"):
			"weapon":
				_keep("weapons", item.get("weapon", id))
			"gear":
				_keep("gear", id)
			_:
				d["salvage"][id] = count(id) + int(haul[id])
				if item.get("trophy", false):
					for i in int(haul[id]):
						d["trophies"].append(id)
	for g in gear:
		_keep("gear", g)
	r["load"] = {"weapons": weapons.duplicate(), "gear": gear.duplicate(), "vest": wears_vest()}
	save()


## Put it in that part of the bunker's store (the rack, the gear) if it is not there already.
func _keep(part: String, id: String) -> void:
	if not d.has(part):
		d[part] = []
	if not d[part].has(id):
		d[part].append(id)


# ------------------------------------------------------------------ the load (Carrying; the rack: HomeArmoury)
## What the character takes when they leave the bunker: {"weapons", "gear"}, what they came home with or chose at the
## rack. A character with none (a new one) takes the game's own kit.
func load_of() -> Dictionary:
	var r := record()
	if not r.has("load"):
		r["load"] = {"weapons": [], "gear": []}
	return r["load"]


## The gear in the load that the bunker has, one a place: what they will wear.
func worn() -> Array:
	return Carrying.wearable(load_of()["gear"].filter(func(g: String) -> bool: return d.get("gear", []).has(g)))


## What they will take from the vault on the next trip (HomeVault): item id -> how many. Spent as they set out.
func taking() -> Dictionary:
	var ld := load_of()
	if not ld.has("take"):
		ld["take"] = {}
	return ld["take"]


func set_taking(id: String, n: int) -> void:
	var tk := taking()
	if n <= 0:
		tk.erase(id)
	else:
		tk[id] = n
	save()


## Setting out by the lift: what they chose from the vault leaves it for the pack (the run's haul), as far as the vault
## has it; a trophy leaves the case too. Brought home unused, it goes back in as anything banked does (bank). The
## choice is spent.
func pack_out() -> void:
	var tk := taking()
	for id in tk:
		var n := mini(int(tk[id]), count(id))
		if n <= 0:
			continue
		d["salvage"][id] = count(id) - n
		for i in n:
			d["trophies"].erase(id)
		Game.haul[id] = int(Game.haul.get(id, 0)) + n
	load_of().erase("take")


## They wear the vest on the stand (unless they chose to leave it there: the stand, HomeArmoury.stand).
func wears_vest() -> bool:
	return bool(load_of().get("vest", true))


func set_vest(on: bool) -> void:
	load_of()["vest"] = on
	save()


## Take that weapon when leaving: false if their hands are full.
func carry(w: String) -> bool:
	var ws: Array = load_of()["weapons"]
	if not ws.has(w):
		if ws.size() >= Carrying.slots(worn()):
			return false
		ws.append(w)
		save()
	return true


func leave(w: String) -> void:
	load_of()["weapons"].erase(w)
	save()


## Wear that gear when leaving, in place of what was chosen for its place.
func wear(g: String) -> void:
	var gs: Array = load_of()["gear"]
	for x in gs.duplicate():
		if Carrying.wear_of(x) == Carrying.wear_of(g):
			gs.erase(x)
	gs.append(g)
	save()


## Not wear it: the hands it gave are given up too, the weapons chosen last first.
func take_off(g: String) -> void:
	load_of()["gear"].erase(g)
	var ws: Array = load_of()["weapons"]
	while ws.size() > Carrying.slots(worn()):
		ws.pop_back()
	save()


## Leaving by the lift: the character's load, as far as the bunker has it and their hands hold it (with no weapon
## chosen, the game's own kit, the handgun); the gear they chose; the vest on the stand; and the bunker's ammunition for
## every gun taken (out_ammo), and its med packs (out_meds). `take`: they are leaving, and what goes out leaves the store; without it, what they would
## take (the rack, the tests).
func outfit(cfg: Dictionary, take := false) -> void:
	var gear := worn()
	var kit: Array = cfg.get("weapons", [])
	var ws: Array = []
	for w in load_of()["weapons"]:
		if ws.size() < Carrying.slots(gear) and not ws.has(w) and (d["weapons"].has(w) or kit.has(w)):
			ws.append(w)
	if ws.is_empty():
		ws = kit.slice(0, Carrying.slots(gear))
	cfg["weapons"] = ws
	cfg["gear"] = gear
	var vest := float(d["armor"]) if wears_vest() else 0.0
	cfg["armor"] = maxf(float(cfg.get("armor", 0.0)), vest) + float(Carrying.armour(gear).get("points", 0.0))      # (armour worn goes out whole)
	cfg["ammo"] = out_ammo(ws, gear, cfg.get("ammo", {}), take)
	cfg["meds"] = out_meds(gear, take)
	cfg["doses"] = PlayerDoses.out(gear, take)
	cfg["fitted"] = {}
	for w in ws:                                     # each gun goes out as the bunker has it: its box magazine, a pair
		if fitted().has(w):
			cfg["fitted"][w] = fitted()[w]
	cfg["pairs"] = ws.filter(func(w: String) -> bool: return pairs().has(w))


# ------------------------------------------------------------------ box magazines and pairs (PlayerFittings)
## The bunker's guns' box magazines: weapon id -> the fitting's item id. For life: they go when the gun goes (sell).
func fitted() -> Dictionary:
	if not d.has("fitted"):
		d["fitted"] = {}
	return d["fitted"]


## The bunker's guns it has two of, fired as a pair.
func pairs() -> Array:
	if not d.has("pairs"):
		d["pairs"] = []
	return d["pairs"]


## Home alive: what was fitted and paired out there is the bunker's guns' now.
func bank_fittings(fits: Dictionary, paired: Array) -> void:
	fitted().merge(fits, true)
	for w in paired:
		if not pairs().has(w):
			pairs().append(w)
	save()


## Fit a box magazine kept in the vault to the bunker's gun (the rack). False if it fits none the bunker has.
func fit_from_vault(item: String) -> bool:
	var w := str(LM.get_def("items", item).get("fits", ""))
	if count(item) <= 0 or w == "" or fitted().get(w, "") == item:
		return false
	d["salvage"][item] = count(item) - 1
	fitted()[w] = item
	save()
	return true


## A gun gone from the bunker (sold): its box magazine and its pair go with it.
func forget_gun(w: String) -> void:
	fitted().erase(w)
	pairs().erase(w)


# ------------------------------------------------------------------ med packs kept at home (HomeHealing sells them)
## The bunker's med packs, the health each puts back (PlayerMeds): what comes home, and what the station sells.
func med_store() -> Array:
	if not d.has("meds"):
		d["meds"] = []
	return d["meds"]


## Home alive: the packs not used go back into the store.
func bank_meds(packs: Array) -> void:
	med_store().append_array(packs)
	save()


## The packs that go out with that gear worn: the store's, first first, as many as can be carried. `take`: they leave
## the store.
func out_meds(gear: Array, take: bool) -> Array:
	var st := med_store()
	var out: Array = st.slice(0, mini(st.size(), Carrying.med_packs(gear)))
	if take:
		d["meds"] = st.slice(out.size())
	return out


# ------------------------------------------------------------------ ammunition kept at home (HomeAmmo sells it)
## The bunker's ammunition, kind -> rounds: what comes home goes into it, and it goes out with the guns that use it. A
## world that has none yet (a new one, or one saved before there was any) starts with the game's carrying
## `ammo_start`, a share of each kind's most.
func ammo_store() -> Dictionary:
	if not d.has("ammo"):
		var share := float(LM.game.get("carrying", {}).get("ammo_start", 0.0))
		var st := {}
		for k in LM.defs.get("ammo", {}):
			st[k] = int(round(float(LM.defs["ammo"][k].get("max", 0)) * share))
		d["ammo"] = st
	return d["ammo"]


## Home alive: every round held, carried or loaded (PlayerWeapons.rounds_held), goes back into the store.
func bank_ammo(rounds: Dictionary) -> void:
	var st := ammo_store()
	for k in rounds:
		st[k] = int(st.get(k, 0)) + int(rounds[k])
	save()


## The ammunition that goes out with those guns and that gear worn: for each kind they use, what the store has, up to
## the most that can be carried (Carrying.ammo_max: a bandolier carries more); short, the supply locker makes it up to
## the game's carrying `ammo_free` share of the kind's most, free (a broke scavenger does not go out with the handgun
## alone); never less than the level gives (`given`). `take`: it leaves the store.
func out_ammo(ws: Array, gear: Array, given: Dictionary, take: bool) -> Dictionary:
	var am: Dictionary = given.duplicate()
	var st := ammo_store()
	var free := float(LM.game.get("carrying", {}).get("ammo_free", 0.5))
	var done := {}
	var kinds: Array = []
	for w in ws:
		kinds.append_array(PlayerWeapons.ammo_kinds(str(w)))      # its own, and its mount's (a grenade launcher's)
	for kind in kinds:
		if done.has(kind):                           # worked out already for another gun
			continue
		done[kind] = true
		var have := int(st.get(kind, 0))
		var base := int(LM.defs.get("ammo", {}).get(kind, {}).get("max", 20))
		var out := mini(Carrying.ammo_max(kind, gear), maxi(have, int(ceil(base * free))))
		am[kind] = maxi(int(am.get(kind, 0)), out)
		if take:
			st[kind] = have - mini(have, out)
	return am


## The scavenger retires. The bunker and everything in it stay, for whoever takes it over (State.retire).
func retire() -> void:
	State.retire()
