extends RefCounted
## HomeAmmo - buying ammunition at the outfitter (the weapons plan, step 3; Eric's testers, 13 Dec: "Characters should
## be able to buy ammo at the Bunker as they buy healing"). The bunker keeps ammunition (Profile.ammo_store): every
## round that comes home goes into it, and it goes out with the guns that use it, as much as the character can carry
## (Profile.out_ammo). Here each kind the bunker's guns use is sold by the round, at its ammo def's `price` (credits a
## round), up to the most the character can carry: "fill up" a kind, or "top up" every kind the guns being taken use.
## Short of money, it buys what can be paid for. Its words are the game's (defs/home.json: ammo_*).
class_name HomeAmmo

var home: Home


func _init(h: Home) -> void:
	home = h


## Credits a round of that kind; 0 if it is not for sale.
static func price(kind: String) -> float:
	return float(LM.defs.get("ammo", {}).get(kind, {}).get("price", 0.0))


## What that many rounds cost, rounded up to a whole credit.
static func cost(kind: String, n: int) -> int:
	return int(ceil(n * HomeAmmo.price(kind) - 0.0001))


## The kinds for sale: those the bunker's guns use (the rack and the game's own kit), in the game's order.
func kinds() -> Array:
	return _used_by(home.armoury.weapons())


## The kinds the guns the character will take use (their load; with none chosen, the game's own kit).
func taking() -> Array:
	var ws: Array = Profile.load_of()["weapons"]
	return _used_by(ws if not ws.is_empty() else LM.game.get("player", {}).get("weapons", []))


## The most of it the character can carry, with what they will wear.
func most(kind: String) -> int:
	return Carrying.ammo_max(kind, Profile.worn())


## Rounds the store has room for, up to that most.
func room(kind: String) -> int:
	return maxi(0, most(kind) - int(Profile.ammo_store().get(kind, 0)))


## Buy up to n rounds into the store, as many as the room and the credits allow. How many were bought.
func buy(kind: String, n: int) -> int:
	if price(kind) <= 0.0:
		return 0
	n = mini(mini(n, room(kind)), int(floor(int(Profile.d["credits"]) / price(kind) + 0.0001)))
	if n <= 0:
		return 0
	Profile.d["credits"] = int(Profile.d["credits"]) - cost(kind, n)
	var st := Profile.ammo_store()
	st[kind] = int(st.get(kind, 0)) + n
	Profile.save()
	Game.credits = int(Profile.d["credits"])
	Game.changed.emit()
	return n


## Fill that kind up to the most that can be carried, said; the panel shown again.
func fill(kind: String) -> int:
	var want := room(kind)
	var spent := int(Profile.d["credits"])
	var n := buy(kind, want)
	spent -= int(Profile.d["credits"])
	_said(n, want, home.word("ammo_bought") % [n, _name(kind), spent])
	return n


## Fill every kind the guns being taken use. Rounds bought in all.
func top_up() -> int:
	var spent := int(Profile.d["credits"])
	var n := 0
	var want := 0
	for k in taking():
		want += room(k)
		n += buy(k, room(k))
	spent -= int(Profile.d["credits"])
	_said(n, want, home.word("ammo_topped") % [n, spent])
	return n


## The panel: what the store holds of each kind, against the most that can be carried; a line to fill each kind not
## full, and one to top up what the guns being taken use.
func shop() -> void:
	var lines: Array = []
	var opts: Array = []
	for k in kinds():
		var have := int(Profile.ammo_store().get(k, 0))
		lines.append(home.word("ammo_line") % [_name(k), have, most(k)])
		if room(k) > 0:
			opts.append({"label": home.word("ammo_fill") % [_name(k), room(k), cost(k, room(k))], "do": fill.bind(k)})
	var all := 0
	for k in taking():
		all += cost(k, room(k))
	if all > 0:
		opts.push_front({"label": home.word("ammo_top_up") % all, "do": top_up})
	opts.append({"label": home.word("outfitter_back_shop"), "do": home.armoury.outfitter})
	var text: String = home.word("ammo_text") % [int(Profile.d["credits"]), "\n".join(lines) if not lines.is_empty() else home.word("list_none")]
	home.panel(home.word("ammo_kicker"), home.word("ammo_title"), text, opts)


func _used_by(ws: Array) -> Array:
	var used := {}
	for w in ws:
		var k: Variant = LM.get_def("weapons", str(w)).get("ammo")
		if k != null:
			used[k] = true
	return LM.defs.get("ammo", {}).keys().filter(func(k: String) -> bool: return used.has(k) and price(k) > 0.0)


## Say how it went: nothing wanted, nothing paid for, or `done`; what the player carries here shows what was bought.
func _said(n: int, want: int, done: String) -> void:
	home.dress()
	if want <= 0:
		Game.say(home.word("ammo_full"), "info")
	elif n <= 0:
		Game.say(home.word("ammo_short") % int(Profile.d["credits"]), "warn")
		LM.sound("denied")
	else:
		Game.say(done, "good")
	if Game.hud and Game.hud.in_panel():
		shop()


func _name(kind: String) -> String:
	return str(LM.defs.get("ammo", {}).get(kind, {}).get("name", kind))
