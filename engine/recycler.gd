extends RefCounted
## Recycler - a recycling well (a prop's `use` of type `recycle`, SPEC.md 4.9; Concourse A's playtest, 16 Dec: "a
## recycling station in each Landing Zone so that players can convert a pack full of money items (Fuel Cells, Cookies,
## Circuit Boards, etc.) into money without returning to the Bunker ... 'Recycle All' or select individual items ...
## 60% of what they'd get at the Bunker"). Used, it lists the salvage in the pack it takes (treasure worth credits, not
## a trophy), each kind with how many, what it is worth at the bunker and what it is worth here (its `rate` of that,
## 0.6), and the totals; then "Recycle all", or one kind at a time, a page of kinds at a time.
## What it does to the money: salvage is counted in the run's credits as it is picked up (Pickup) and banked with them
## at the bunker, so the pack's worth is already in the credits shown. Recycled here, a thing leaves the pack (its space
## with it) and the credits keep `rate` of its worth: the rest is taken back, as putting a thing down takes all of it
## back (PlayerDrop); never below none (credits spent since are not asked back). Its words are the use block's (`kicker`, `title`, `text`, `line`, `totals`, `all`, `one`, `none`,
## `done`, `more`), with plain ones if it has none.
class_name Recycler

const RATE := 0.6
const PAGE := 8                  # kinds a page offers one at a time

var _page := 0


func register(reg: EffectRegistry) -> void:
	reg.register("use:recycle", use)


## The kinds in the pack it takes: [[item id, how many], ...], in the order the game's items are written.
static func takes() -> Array:
	var out: Array = []
	for id in LM.defs.get("items", {}):
		var n := int(Game.haul.get(id, 0))
		var it: Dictionary = LM.defs["items"][id]
		if n > 0 and str(it.get("kind", "treasure")) == "treasure" and int(it.get("value", 10)) > 0 and not it.get("trophy", false):
			out.append([id, n])
	return out


## What one of it is worth at the bunker, and here.
static func worth(id: String) -> int:
	return int(LM.get_def("items", id).get("value", 10))


static func here(id: String, rate: float) -> int:
	return int(round(worth(id) * rate))


func use(u: Dictionary, ctx: Dictionary) -> bool:
	_page = 0
	open(ctx["prop"], u)
	return true


## The panel: what it takes, what that is worth at the bunker and here, and the ways to recycle it.
func open(pr: Node, u: Dictionary) -> void:
	var rate := float(u.get("rate", RATE))
	var kinds := takes()
	var spec := {"kicker": _w(u, "kicker", "RECYCLING"), "title": _w(u, "title", "Recycling well"), "options": []}
	if kinds.is_empty():
		spec["text"] = _w(u, "none", "Nothing in your pack it takes.")
		Game.hud.repanel(pr, spec)
		return
	var lines: Array = [_w(u, "text", "It takes salvage at %d%% of what the bunker would give.") % int(round(rate * 100))]
	var at_home := 0
	var kept := 0
	var space := 0
	for k in kinds:
		var name := str(LM.get_def("items", k[0]).get("name", k[0]))
		lines.append(_w(u, "line", "%s ×%d: %d cr here (%d at the bunker)") % [name, k[1], here(k[0], rate) * k[1], worth(k[0]) * k[1]])
		at_home += worth(k[0]) * k[1]
		kept += here(k[0], rate) * k[1]
		space += Carrying.bulk(k[0]) * k[1]
	lines.append(_w(u, "totals", "All of it: %d cr here, %d at the bunker; it frees %d of your pack.") % [kept, at_home, space])
	spec["text"] = "\n".join(lines)
	spec["options"].append({"label": _w(u, "all", "Recycle all: %d cr") % kept, "do": recycle.bind(pr, u, "")})
	_page = mini(_page, (kinds.size() - 1) / PAGE)
	for k in kinds.slice(_page * PAGE, _page * PAGE + PAGE):
		var name := str(LM.get_def("items", k[0]).get("name", k[0]))
		spec["options"].append({"label": _w(u, "one", "Recycle %s ×%d: %d cr") % [name, k[1], here(k[0], rate) * k[1]],
			"do": recycle.bind(pr, u, str(k[0]))})
	if kinds.size() > PAGE:
		spec["options"].append({"label": _w(u, "more", "More..."), "do": _next.bind(pr, u)})
	Game.hud.repanel(pr, spec)


## Recycle every one of a kind (or of every kind, ""): out of the pack, the credits keeping `rate` of its worth.
func recycle(pr: Node, u: Dictionary, which: String) -> void:
	var rate := float(u.get("rate", RATE))
	var said: Array = []
	var kept := 0
	var at_home := 0
	for k in takes():
		if which != "" and str(k[0]) != which:
			continue
		var id := str(k[0])
		var n := int(k[1])
		Game.haul.erase(id)
		Game.add_credits(-mini((worth(id) - here(id, rate)) * n, maxi(Game.credits, 0)))     # (counted as it was picked up)
		kept += here(id, rate) * n
		at_home += worth(id) * n
		said.append("%s ×%d" % [str(LM.get_def("items", id).get("name", id)), n])
		Events.emit("salvage.recycled", {"item": id, "count": n, "kept": here(id, rate) * n, "worth": worth(id) * n})
	if said.is_empty():
		return
	LM.sound("confirm")
	Game.say(_w(u, "done", "Recycled %s: %d cr kept of %d.") % [", ".join(said), kept, at_home], "loot")
	Game.changed.emit()
	open(pr, u)


func _next(pr: Node, u: Dictionary) -> void:
	_page += 1
	if _page * PAGE >= takes().size():
		_page = 0
	open(pr, u)


static func _w(u: Dictionary, key: String, plain: String) -> String:
	return Words.text(u.get(key, plain))
