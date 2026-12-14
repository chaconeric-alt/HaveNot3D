extends RefCounted
## Conditions - what a timed affliction changes while it lasts, past hurting and holding: Port Liberty's chemicals
## ("Port Liberty: level spec", capability 7: "timed changes to speed, damage, aim, sight and skills, one at a time";
## SPEC.md 5.23). An affliction kind in the game's `afflictions` may carry:
##   "mods": {...}      what it changes while it lasts (below)
##   "secs": 30         how long it lasts when nothing says (an item's `afflict` effect with no `secs`)
##   "slot": "chemical" one of a slot at a time: a new one ends the one before, without its `then`
##   "lock": 60         seconds from its start in which nothing else of its slot can be given ("no other chemical
##                      for 60 s")
##   "fragile": true    it ends when its body is hurt (Marrow-Mend: "stops when hurt")
##   "then": {kind: s}  given when it runs out (Second Wind's slow legs after)
##   "flag": "name"     a level flag set while it lasts, cleared when it ends: a panel option `when` it opens
## The mods, each read where it matters:
##   speed, jump    times the walking speed, the jump (PlayerMovement)
##   dash           times the dash's cooldown (0.3: it comes back fast)
##   taken, dealt   times the damage the player takes and deals (Game.take_scale, Game.deal_scale)
##   drift          times a gun's drift (PlayerSights)
##   knock          times how far a hit throws the player (Player.hurt)
##   stun           times how long a stun holds (0: never)
##   regen          health a second (Afflictions)
##   dark           true: sees in the dark (PlayerCamera: night vision)
##   skills         {skill id: ranks}: added to the character's ranks while it lasts (CharacterSheet.rank)
## The `afflict` effect gives one to the player ({"kind", "secs"}, or {"one_of": [kinds]}, drawn from the level's
## stream); `clear` ends them ({"slot"}, {"kind"}, or every one). Given in a safe place (the bunker), it waits for the
## next expedition: it starts as the player arrives (send_off, Arrival). What is on the player goes with them between
## levels and into a save (carried, put_back).
class_name Conditions


static func kinds() -> Dictionary:
	return LM.game.get("afflictions", {})


static func def(kind: String) -> Dictionary:
	return Conditions.kinds().get(kind, {})


static func register(fx: EffectRegistry) -> void:
	fx.register("afflict", Conditions._fx_afflict)
	fx.register("clear", Conditions._fx_clear)


## Give that one to a body for that long (its `secs` if < 0): its slot's last one ends, unless the slot is locked (then
## nothing, and false). True if given.
static func give(body: Node3D, kind: String, secs := -1.0) -> bool:
	var d := Conditions.def(kind)
	if d.is_empty() or body == null or not "afflictions" in body:
		return false
	if secs < 0.0:
		secs = float(d.get("secs", 30.0))
	var af := Afflictions.of(body)
	var slot := str(d.get("slot", ""))
	if slot != "":
		if af.locked(slot):
			if body == Game.player:
				Game.say(Conditions._word("cond_locked", "Nothing more takes for now."), "warn")
			return false
		for k in af.left.keys():
			if k != kind and af.has(k) and str(Conditions.def(k).get("slot", "")) == slot:
				af.end(k, false)
		if d.has("lock"):
			af.lock_slot(slot, float(d["lock"]))
	af.give(kind, secs)
	return true


## Every mod of that name on the body now, multiplied (1 with none).
static func mul(body: Node, mod: String) -> float:
	var f := 1.0
	for m in Conditions._mods(body):
		if m.has(mod):
			f *= float(m[mod])
	return f


## Every mod of that name on the body now, added (0 with none).
static func sum(body: Node, mod: String) -> float:
	var n := 0.0
	for m in Conditions._mods(body):
		n += float(m.get(mod, 0.0))
	return n


## Does any condition on it have that mod, true?
static func any(body: Node, mod: String) -> bool:
	return Conditions._mods(body).any(func(m: Dictionary) -> bool: return bool(m.get(mod, false)))


## The ranks a condition on the player adds to a skill (Professor Brain's Hacking and Mechanics).
static func skill(id: String) -> int:
	var n := 0
	for m in Conditions._mods(Game.player):
		n += int(m.get("skills", {}).get(id, 0))
	return n


## What is on it that goes with it: kind -> seconds left (every kind with mods, a slot or a flag).
static func carried(body: Node) -> Dictionary:
	var out := {}
	var af: Afflictions = body.afflictions if body != null and "afflictions" in body else null
	if af == null:
		return out
	for k in af.left:
		var d := Conditions.def(k)
		if af.has(k) and (d.has("mods") or d.has("slot") or d.has("flag")):
			out[k] = af.left[k]
	return out


## Back on it, as carried.
static func put_back(body: Node3D, held: Dictionary) -> void:
	for k in held:
		Conditions.give(body, str(k), float(held[k]))


## The conditions on the player in a line for the HUD: "Skin of Steel 23  ·  Marrow-Mend 9", or "".
static func shown(pl: Node) -> String:
	var bits: Array = []
	var held := Conditions.carried(pl)
	for k in held:
		bits.append("%s %d" % [str(Conditions.def(k).get("name", k)), ceili(float(held[k]))])
	return "  ·  ".join(bits)


## Given at home: kept on the character to start as they arrive on their next expedition.
static func send_off() -> Dictionary:
	var c: Dictionary = State.character()
	if not c.has("send_off"):
		c["send_off"] = {}
	return c["send_off"]


## Arriving from the bunker: what waited at home starts now.
static func set_off(pl: Node3D) -> void:
	var held := Conditions.send_off().duplicate()
	Conditions.send_off().clear()
	Conditions.put_back(pl, held)


static func _mods(body: Node) -> Array:
	var out: Array = []
	if body == null or not is_instance_valid(body) or not "afflictions" in body or body.afflictions == null:
		return out
	var af: Afflictions = body.afflictions
	for k in af.left:
		if af.has(k):
			var m: Variant = Conditions.def(k).get("mods")
			if m is Dictionary:
				out.append(m)
	return out


static func _fx_afflict(ef: Dictionary, _ctx: Dictionary) -> void:
	var pl := Game.player
	if pl == null:
		return
	var kind := str(ef.get("kind", ""))
	var pool: Array = ef.get("one_of", [])
	if not pool.is_empty():
		kind = str(Dice.pick(pl.level.dice("afflict"), pool))
	var secs := float(ef.get("secs", -1.0))
	if pl.safe():                                    # at home: it waits for the next expedition
		Conditions.send_off()[kind] = secs if secs >= 0.0 else float(Conditions.def(kind).get("secs", 30.0))
		return
	Conditions.give(pl, kind, secs)


static func _fx_clear(ef: Dictionary, _ctx: Dictionary) -> void:
	var pl := Game.player
	if pl == null or pl.afflictions == null:
		return
	var af: Afflictions = pl.afflictions
	for k in af.left.keys():
		var d := Conditions.def(k)
		if ef.has("slot") and str(d.get("slot", "")) != str(ef["slot"]):
			continue
		if ef.has("kind") and k != str(ef["kind"]):
			continue
		af.end(k, false)
	if not ef.has("slot") and not ef.has("kind"):
		af.unlock()


static func _word(key: String, fallback: String) -> String:
	return str(LM.game.get("words", {}).get(key, fallback))
