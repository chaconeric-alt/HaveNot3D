extends RefCounted
## PlayerFittings - what the player's own guns have that their defs do not (the players' requests and Eric's answers,
## 13 Dec):
##   - a box magazine (an item of kind `fitting`: `fits` a weapon id, `mag` the shots it holds) is fitted to that gun
##     for life: picked up while the gun is carried, at once; otherwise at the bunker's rack, or bought fitted at the
##     outfitter. Sell the gun and it goes with it (Profile "fitted"); more can be found or bought;
##   - a pair: a one-handed gun (`hands`: 1) found again by a character who can fire two at once (the Two Guns skill:
##     CharacterSheet "dual") is a pair, fired one hand then the other: twice the rate and twice the magazine, its spread
##     half as wide again and its reload half as long again (PAIR_*). Kept with the bunker's gun (Profile "pairs").
## PlayerWeapons reads every gun through def_of, so the HUD, the magazines and the stat cards see the gun as it is.
class_name PlayerFittings

const PAIR_RATE := 2.0
const PAIR_MAG := 2.0
const PAIR_SPREAD := 1.5
const PAIR_RELOAD := 1.5

var fitted: Dictionary = {}       # weapon id -> the fitting's item id
var pairs: Dictionary = {}        # weapon id -> true: carried as a pair
var _cache: Dictionary = {}       # weapon id -> its def as fitted


func _init(fits: Dictionary, paired: Variant) -> void:
	for wid in fits:
		fitted[str(wid)] = str(fits[wid])
	for wid in (paired if paired is Array else []):
		pairs[str(wid)] = true


## The gun as it is: its def with its fitting's magazine, and as a pair (a copy; the def itself never changes).
func def_of(wid: String) -> Dictionary:
	if not _cache.has(wid):
		_cache[wid] = PlayerFittings.as_fitted(wid, str(fitted.get(wid, "")), pairs.has(wid))
	return _cache[wid]


## A gun's def with a fitting (an item id, or "") and as a pair or not.
static func as_fitted(wid: String, fitting: String, pair: bool) -> Dictionary:
	var w := LM.get_def("weapons", wid)
	if fitting == "" and not pair:
		return w
	w = w.duplicate(true)
	var it: Dictionary = LM.defs.get("items", {}).get(fitting, {})
	if int(it.get("mag", 0)) > 0:
		w["mag"] = int(it["mag"])
		w["fitted"] = str(it.get("name", fitting))
	if pair:
		w["rate"] = float(w.get("rate", 4.0)) * PAIR_RATE
		w["spread"] = float(w.get("spread", 1.0)) * PAIR_SPREAD
		if int(w.get("mag", 0)) > 0:
			w["mag"] = int(round(int(w["mag"]) * PAIR_MAG))
			w["reload"] = float(w.get("reload", 1.5)) * PAIR_RELOAD
		w["pair"] = true
	return w


## Would that fitting go on a gun carried (one it fits, not fitted with it already)?
func fits(item: String, carried: Array) -> bool:
	var wid := str(LM.defs.get("items", {}).get(item, {}).get("fits", ""))
	return wid != "" and carried.has(wid) and fitted.get(wid, "") != item


## A fitting for a gun carried: fitted, for life. False if it fits no gun here or the gun has it already.
func fit(item: String, carried: Array) -> bool:
	if not fits(item, carried):
		return false
	var wid := str(LM.defs["items"][item]["fits"])
	fitted[wid] = item
	_cache.erase(wid)
	return true


## A one-handed gun found again: a pair, if the character can fire two at once. False if not.
func pair(wid: String) -> bool:
	if pairs.has(wid) or not PlayerFittings.can_pair(wid):
		return false
	pairs[wid] = true
	_cache.erase(wid)
	return true


## A one-handed gun, and a character who can fire one in each hand (Two Guns; the one being played, if none is given).
static func can_pair(wid: String, c: Dictionary = {}) -> bool:
	return int(LM.get_def("weapons", wid).get("hands", 2)) == 1 \
		and CharacterSheet.gives(c if not c.is_empty() else CharacterSheet.current(), "dual") >= 1.0
