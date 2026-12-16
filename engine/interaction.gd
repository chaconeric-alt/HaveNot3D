extends RefCounted
## Interaction - the rules of panels: what a terminal, a sign, a conversation or a piece of bunker furniture offers,
## and what happens when one of its options is chosen: conditions, costs, hack and risk rolls, "used" marks, effects
## and callbacks. One per run (Game.interaction). The HUD only draws: it shows what offered() lists and hands the
## choice to choose(). SPEC.md, "Terminals".
##
## A panel may have pages ("pages": {name: {"text", "options", "title", "picture"}}): an option's "go" puts the page of
## that name up in place, and "go": "start" the panel as it opened. With "when", "unless", "once" and the level's flags,
## that is a bounded dialogue tree (Port Liberty's machines); a panel's "says" opens it with the words its flags call
## for (said). An option's "tally" ({"debt": [1, null]}) offers it only while the tallies it names are in range
## (Tallies). An option's "odds" and "wager" make it a game of chance (Wagers).
##
## What has been used is kept by the thing's key (key_of: the same on every load of its level) in the level's memory
## (State), not written into the level's dictionaries, so level data stays as it was loaded, and a terminal used on an
## earlier visit is still used on the next.
class_name Interaction

var view: Object = null          # what draws the panel (the HUD): draw_panel(text, working, final), close_panel(), in_panel()
var thing: Node = null           # what the open panel belongs to
var spec: Dictionary = {}        # what it says and offers: {"kicker", "title", "text", "picture", "options": [...]}
var answer_picture: Variant = null      # the chosen option's own picture, shown with its answer (PanelPicture)
var _choosing := ""              # the option being worked through: its key (a list's index, a module's action id)
var page := ""                   # the page up ("": the panel as it opened); its options' used marks are "<page>/<i>"
var root: Dictionary = {}        # the panel as it opened, which its pages are laid over
var _used: Dictionary:          # thing key -> {option key (a list's index as a string, a module's action id): true}; in the level's memory
	get:
		return State.memory()["used"]
var _marks: Dictionary:         # thing key -> {name: true}: anything else a thing has done once ("prize": a riddle was paid)
	get:
		return State.memory()["marks"]


## The key marks are kept under: the thing's own key (Level.key_of), which is the same on every load of its level, so
## they can be saved. Something the level did not make (built by hand in a test) falls back to its node id.
func key_of(t: Object) -> String:
	if t == null:
		return ""
	if t.has_meta("key"):
		return str(t.get_meta("key"))
	return "id:%d" % t.get_instance_id()


func reset() -> void:
	thing = null
	spec = {}
	answer_picture = null
	page = ""
	root = {}


## A panel is up for `t`, saying and offering what `s` says (the HUD calls this from open_panel and repanel).
func open(t: Node, s: Dictionary) -> void:
	thing = t
	spec = s
	answer_picture = null
	page = str(s.get("_page", ""))
	if page == "":
		root = s


## The panel as it says it now: a panel (or page) with "says", [{"text", "when", "unless", "tally"}, ...], opens with the
## first of them whose flags and tallies hold (a machine that remembers being played, won at or refused), else its
## "text". A copy: level data stays as it was loaded.
static func said(s: Dictionary) -> Dictionary:
	if not (s.get("says") is Array):
		return s
	for e in s["says"]:
		if not (e is Dictionary):
			continue
		if e.has("when") and not Game.has_flag(str(e["when"])):
			continue
		if e.has("unless") and Game.has_flag(str(e["unless"])):
			continue
		if e.get("tally") is Dictionary and not Tallies.in_range(e["tally"]):
			continue
		var out := s.duplicate()
		out["text"] = e.get("text", s.get("text", ""))
		return out
	return s


## The panel as its page `name` shows it: the panel as it opened, with the page's words and options laid over it.
## "start" (unless the panel has a page of that name) is the panel as it opened.
func page_spec(name: String) -> Dictionary:
	var pages: Dictionary = root.get("pages", {})
	if not pages.has(name):
		return root
	var out := root.duplicate()
	if not (pages[name] as Dictionary).has("says"):     # the page's own words, not the panel's opening ones
		out.erase("says")
	out.merge(pages[name], true)
	out["_page"] = name
	return out


## What an option's used mark is kept under: its index, on a page "<page>/<index>".
func option_key(i: int) -> String:
	return str(i) if page == "" else "%s/%d" % [page, i]


# ------------------------------------------------------------------ marks
func is_used(t: Object, i: Variant) -> bool:
	return _used.get(key_of(t), {}).has(str(i))


func forget_used(t: Object) -> void:
	_used.erase(key_of(t))


func set_mark(t: Object, name: String) -> void:
	if not _marks.has(key_of(t)):
		_marks[key_of(t)] = {}
	_marks[key_of(t)][name] = true


func has_mark(t: Object, name: String) -> bool:
	return _marks.get(key_of(t), {}).has(name)


# ------------------------------------------------------------------ what is offered
## An option's `with` (offered only while carrying one of those items) and `without` (only while carrying none): a
## scanner that reads what is in the pack (Landing Zone 2's screening), where `carrying` would show a locked option.
static func carried_as_asked(o: Dictionary) -> bool:
	if Game.player == null:
		return not o.has("with")
	for k in ["with", "without"]:
		if not o.has(k):
			continue
		var any := false
		for id in (o[k] if o[k] is Array else [o[k]]):
			any = any or Carrying.carries(Game.player, str(id))
		if any != (k == "with"):
			return false
	return true



## The options to show now, in order: [[index into spec.options, label], ...]. `final`: that was an answer, so only what
## may follow it ("after": true) is offered.
func offered(final := false) -> Array:
	var out: Array = []
	var opts: Array = spec.get("options", [])
	for i in opts.size():
		var o: Dictionary = opts[i]
		if o.has("when") and not Game.has_flag(o["when"]):
			continue
		if o.has("unless") and Game.has_flag(o["unless"]):
			continue
		if o.get("once", false) and thing != null and is_used(thing, option_key(i)):
			continue
		if o.get("tally") is Dictionary and not Tallies.in_range(o["tally"]):
			continue
		if not Interaction.carried_as_asked(o):
			continue
		if final and not o.get("after", false):
			continue
		var lab: String = o.get("label", "")
		if int(o.get("points", 0)) > 0:                  # a price in points shows it
			lab += "   [%s]" % Points.label(int(o["points"]))
		if o.has("hack"):                                # a hack shows its odds
			lab += "   [hack: %d%%]" % roundi(Game.hack_chance(float(o.get("hard", 0.0))) * 100.0)
		if o.has("carrying"):                            # and an option that needs a tool says which
			lab += "   [needs %s]" % Carrying.names(OptionGates.needs(o))
		if o.has("skill"):                               # and one that needs a skill, how much
			lab += "   [%s]" % OptionGates.skill_names(o)
		if o.get("odds") is Array or Wagers.wager_hp(o) > 0.0:     # and a wager its price and its chance, before it is made
			lab += "   [%s]" % Wagers.label(o)
		if o.get("needs") is Dictionary and Game.level is Level and not (Game.level as Level).systems.ok(o["needs"]):
			lab += "   [needs %s]" % (Game.level as Level).systems.wanted(o["needs"])      # and one the systems stop
		out.append([i, lab, str(o.get("hint", ""))])   # "hint": what the button says when the mouse is over it
	return out


# ------------------------------------------------------------------ choosing
## The player picked option i of the open panel: it runs (run), then its answer is shown, or the panel closes.
func choose(i: int) -> void:
	var o: Dictionary = spec["options"][i]
	var who: Node = thing
	var r := await run(o, option_key(i))
	if not r["done"]:
		return
	Game.run_log.add("you", "You", str(o.get("label", "")))          # the run's log (L): what was chosen, and the answer
	if str(r["text"]) != str(spec.get("text", "")):
		Game.run_log.said(str(spec.get("title", "")), str(r["text"]))
	answer_picture = o.get("picture")                # what it shows with what it says: a camera still, a schematic
	if o.get("close", false):
		close_panel()
	elif o.has("go") and view.has_method("repanel"):          # another page of the panel, in place
		view.repanel(who, page_spec(str(o["go"])))
	else:
		view.draw_panel(r["text"], "", o.get("final", false))
	if o.has("call") and who != null and is_instance_valid(who) and who.has_method(o["call"]):      # something the thing itself does
		who.call(o["call"])


## An option, or a module's action (the Rich panel UI spec: every change a panel makes goes this way), run for the
## open panel's thing: its gates first (conditions, tools, skill, cost, a hack, a risk), then its used mark, its effects
## at the thing and its "do". `key` is what its used mark is kept under: a list's index, a module's action id.
## Returns {"done": false} when a gate stopped it or the panel went; else {"done": true, "text": what it says}.
func run(o: Dictionary, key: String) -> Dictionary:
	_choosing = key
	var reg: EffectRegistry = Game.effects
	for k in reg.gates():                            # "carrying", "skill", "cost", "hack": what has to be got past first (engine/option_gates.gd)
		var check: Callable = reg.gate(k)["check"]
		if o.has(k) and check.is_valid():
			var ok: bool = await check.call(o, self)
			if not ok:
				return {"done": false}
	if _live():
		_mark_used(key)
		Events.emit("thing.used", {"key": key_of(thing), "prop": str(thing.e.get("prop", "")) if thing is Prop else "", "use": "option",
			"option": key.to_int() if key.is_valid_int() else key})
		if o.has("screen"):
			thing.set_screen(o["screen"])
	var ctx := panel_ctx()
	for k in reg.gates():                            # ... and what is settled once it goes ahead ("cost" is paid; "risk" can still undo it)
		var settle: Callable = reg.gate(k)["settle"]
		if o.has(k) and settle.is_valid() and not settle.call(o, self):
			return {"done": false}
	LM.sound("confirm")
	Game.run_effects(o.get("effects"), ctx)
	var drawn := {}
	if o.get("odds") is Array:                       # a game of chance: one outcome drawn, or the rest, a loss (Wagers)
		drawn = Wagers.draw(o)
		Game.run_effects(o.get("lose") if drawn.is_empty() else drawn.get("effects"), ctx)
	if o.has("do"):                                  # the panel's owner does something, and may put up another panel or close this one
		var was := spec
		(o["do"] as Callable).call()
		if not in_panel() or not is_same(was, spec):
			return {"done": false}
	var result: String = o.get("result", spec.get("text", ""))
	if drawn.has("result"):                          # what a win says
		result = str(drawn["result"])
	elif o.has("results"):                           # one of several things it might say
		result = Dice.pick(OptionGates.rolls(), o["results"])
	return {"done": true, "text": result}


func _live() -> bool:
	return thing != null and is_instance_valid(thing)


func _mark_used(key: String) -> void:
	var k := key_of(thing)
	if not _used.has(k):
		_used[k] = {}
	_used[k][key] = true


# ------------------------------------------------------------------ the session, as the option gates see it
func in_panel() -> bool:
	return view != null and view.in_panel()


func panel_text() -> String:
	return spec.get("text", "")


func show_panel(text: String, working := "") -> void:
	view.draw_panel(text, working, false)


func close_panel() -> void:
	view.close_panel()


## Where the effects of an option happen: at the thing the panel belongs to.
func panel_ctx() -> Dictionary:
	if thing is Node3D and _live():
		return {"at": (thing as Node3D).global_position, "prop": thing}
	return {}


## The option being chosen went wrong: it can be chosen again.
func unmark_used() -> void:
	if _live():
		_used.get(key_of(thing), {}).erase(_choosing)
