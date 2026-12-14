extends RefCounted
## Wagers - games of chance on a panel (Port Liberty's casino, the design doc "Port Liberty: level spec", capabilities
## 10 and 12):
##   an option's "wager": {"hp": 20} is paid in health, after any "cost", and never takes the player below 1 (a red-zone
##     machine: "A wager alone cannot reduce HP below 1"). Its label says "[20 HP]".
##   the "health" effect ({"amount": -20, "floor": 1}) does the same for prizes and penalties: health up (never over the
##     most) or down (never under the floor).
##   an option's "odds": [{"p", "name", "show", "pays", "effects", "result"}, ...] is a table of outcomes, one drawn from
##     the level's stream "odds" each time the option goes ahead; the rest of the chance is a loss (the option's "lose"
##     effects and its own "result"). Its label shows the price and the chance to win before anything is wagered, and
##     a reels panel shows the whole table (PanelReels). The outcome drawn is kept (Wagers.last) for the reels to stop on.
## Debug.next_odds makes the next draw a given outcome (the self-test): its index, or the table's size for a loss.
class_name Wagers

static var last: Dictionary = {}          # the outcome drawn last: {"index", "show", "name"}; "index" -1 is a loss


static func register(reg: EffectRegistry) -> void:
	reg.register_gate("wager", Wagers.wager_check, Wagers.wager_pay)
	reg.register("health", Wagers.fx_health)


## The health a wager of `n` really costs now: never more than takes the player to 1.
static func hp_staked(n: float) -> float:
	var pl: Node = Game.player
	if pl == null:
		return 0.0
	return clampf(n, 0.0, maxf(0.0, float(pl.hp) - 1.0))


static func wager_hp(o: Dictionary) -> float:
	var w: Variant = o.get("wager", {})
	return float((w as Dictionary).get("hp", 0)) if w is Dictionary else 0.0


static func wager_check(o: Dictionary, s: Object) -> bool:
	if wager_hp(o) <= 0.0 or hp_staked(wager_hp(o)) > 0.0:
		return true
	LM.sound("denied")
	s.show_panel("%s\n\n%s" % [s.panel_text(), o.get("missing", Wagers.words("wager_none", "You have no health left to wager."))])
	return false


static func wager_pay(o: Dictionary, _s: Object) -> bool:
	var n := hp_staked(wager_hp(o))
	if n > 0.0:
		set_health(-n, 1.0)
	return true


## {"amount": +/-n, "floor": 1}: the player's health moved by amount, never over the most or under the floor.
static func fx_health(ef: Dictionary, _ctx: Dictionary) -> void:
	set_health(float(ef.get("amount", 0)), float(ef.get("floor", 1.0)))


static func set_health(amount: float, floor_hp: float) -> void:
	var pl: Node = Game.player
	if pl == null:
		return
	var low := minf(float(pl.hp), maxf(floor_hp, 0.0))         # never pushed down to a floor it is already under
	pl.hp = clampf(float(pl.hp) + amount, low, float(pl.max_hp))
	Game.changed.emit()


## A line in the game's words (game.json "words"), or the plain one.
static func words(key: String, plain: String) -> String:
	return str(LM.game.get("words", {}).get(key, plain))


# ------------------------------------------------------------------ odds
## One outcome of an option's odds, drawn from the level's stream; {} for the rest (a loss).
static func draw(o: Dictionary) -> Dictionary:
	var table: Array = o.get("odds", [])
	var pick := -1
	if Debug.next_odds >= 0:
		pick = Debug.next_odds if Debug.next_odds < table.size() else -1
		Debug.next_odds = -1
	else:
		var r: float = ((Game.level as Level).dice("odds") if Game.level is Level else Dice.stream("odds")).randf()
		for i in table.size():
			r -= float((table[i] as Dictionary).get("p", 0.0))
			if r < 0.0:
				pick = i
				break
	var out: Dictionary = table[pick] if pick >= 0 else {}
	last = {"index": pick, "show": out.get("show", []), "name": str(out.get("name", ""))}
	return out


## The chance to win anything at all, 0 to 1.
static func win_chance(o: Dictionary) -> float:
	var p := 0.0
	for e in o.get("odds", []):
		p += float((e as Dictionary).get("p", 0.0))
	return minf(p, 1.0)


## What an option with odds says beside its label, before anything is wagered: its price and its chance.
static func label(o: Dictionary) -> String:
	var bits: Array = []
	if int(o.get("cost", 0)) > 0:
		bits.append("%d cr" % int(o["cost"]))
	if wager_hp(o) > 0.0:
		bits.append("%d HP" % int(wager_hp(o)))
	if o.get("odds") is Array:
		bits.append(Wagers.words("odds_win", "%s to win") % percent(win_chance(o)))
	return ", ".join(bits)


## "26%", or "0.5%" for a long shot.
static func percent(p: float) -> String:
	return ("%.1f%%" % (p * 100.0)) if p > 0.0 and p < 0.01 else ("%d%%" % roundi(p * 100.0))


## The table as a player reads it: [[name, chance, what it pays], ...], best first as written.
static func table(o: Dictionary) -> Array:
	var out: Array = []
	for e in o.get("odds", []):
		out.append([str(e.get("name", "")), percent(float(e.get("p", 0.0))), str(e.get("pays", ""))])
	return out
