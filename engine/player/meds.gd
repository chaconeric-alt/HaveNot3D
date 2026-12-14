extends RefCounted
## PlayerMeds - the med packs carried, and using one (H; Eric's testers, 13 Dec: "portable healing packages with a key
## to use them for in-combat healing"). Each pack is the health it puts back: one bought at the bunker's medical station
## its `healing.pack` (40 in HaveNot); a tonic or a ration found at full health, kept for later, its own `amount`. H uses
## the first: it heals over MEND seconds rather than at once, and H again while it does is not another. As many are
## carried as Carrying.med_packs allows (the game's carrying `meds`, and the gear worn's `meds`: a med pouch). They go
## home with the character and out again (Profile.bank_meds, out_meds). SPEC.md 5.6.
class_name PlayerMeds

const MEND := 1.0                 # seconds a pack takes to put its health back

var pl: Player
var packs: Array = []             # the health each pack carried puts back, the next to be used first
var _left := 0.0                  # health still to come from the pack in use
var _rate := 0.0                  # how fast, a second


func _init(player: Player, saved: Array) -> void:
	pl = player
	for a in saved:
		packs.append(int(a))


## Room for another?
func room() -> bool:
	return packs.size() < Carrying.med_packs(pl.gear)


## Carry one that puts back that much, if there is room. False if not.
func add(amount: int) -> bool:
	if not room() or amount <= 0:
		return false
	packs.append(amount)
	Game.changed.emit()
	return true


## One is being used.
func mending() -> bool:
	return _left > 0.0


## H: use the next pack, if there is one, they are hurt and none is being used already. False if not (said).
func use() -> bool:
	if pl.safe():                                  # the bunker: its bed and its medical station heal wounds
		return false
	if packs.is_empty():
		Game.say(_word("med_none", "No med packs."), "warn")
		return false
	if mending() or pl.hp >= pl.max_hp:
		return false
	var amount := int(packs.pop_front())
	_left = float(amount)
	_rate = _left / MEND
	LM.sound("heal")
	Game.say(_word("med_used", "Med pack: +%d") % amount, "good")
	Game.changed.emit()
	return true


## The pack in use puts back its health, a little a tick.
func tick(dt: float) -> void:
	if _left <= 0.0:
		return
	var n := minf(_left, _rate * dt)
	_left -= n
	pl.heal(n)


func _word(key: String, fallback: String) -> String:
	return str(LM.game.get("words", {}).get(key, fallback))
