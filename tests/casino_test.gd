extends SelfTestPart
## Games of chance on a panel (SPEC 4.12, Wagers; Port Liberty's casino): the health effect keeps to its floor and the
## most; a wager in health never takes the player below 1, and is refused at 1; an option's odds show the price and the
## chance on its label before anything is wagered, draw an outcome (a win runs its effects and says its result; the
## rest is a loss, the option's "lose"); a panel's "says" opens it with the words its flags call for, and a page keeps
## its own; and a reels panel spins on its play and stops on what was drawn, or on three that win nothing, with the
## whole table under it. Its panels are built for the test on a thing of its own, so it names nothing of any game.
## Leaves the player, the credits and the level's flags as it found them. Runs after the conditions part, on every level.

const PLAY := {"label": "Spin", "cost": 10, "lose": [{"type": "flag", "name": "cs_lost"}], "result": "No luck.",
	"odds": [{"p": 0.05, "name": "Three stars", "show": ["star", "star", "star"], "pays": "50 cr",
			"effects": [{"type": "credits", "amount": 50}, {"type": "flag", "name": "cs_won"}], "result": "A winner!"},
		{"p": 0.2, "name": "Three dots", "show": ["dot", "dot", "dot"], "pays": "10 cr",
			"effects": [{"type": "credits", "amount": 10}], "result": "Your money back."}]}
const SYMBOLS := {"star": {"text": "*", "color": [0.9, 0.7, 0.1]}, "dot": {"text": "o"}, "bar": {"text": "="}}

var _t: Node3D


func run() -> void:
	var hp := pl.hp
	var credits := Game.credits
	_t = Node3D.new()
	level.add_child(_t)
	_t.global_position = pl.global_position
	_health()
	await _wagers()
	await _odds()
	await _says()
	await _reels()
	if Game.hud.in_panel():
		Game.hud.close_panel()
	_t.queue_free()
	for f in ["cs_lost", "cs_won", "cs_seen"]:
		State.flags_for(f).erase(f)
	pl.hp = hp
	Game.credits = credits
	Game.changed.emit()
	await frames(2)


## The health effect: down to its floor and no further (one already under it is not pushed down), up to the most.
func _health() -> void:
	pl.hp = 50.0
	Game.run_effects([{"type": "health", "amount": -80}])
	var floored := is_equal_approx(pl.hp, 1.0)
	Game.run_effects([{"type": "health", "amount": 500}])
	var topped := is_equal_approx(pl.hp, pl.max_hp)
	pl.hp = 5.0
	Game.run_effects([{"type": "health", "amount": -2, "floor": 20}])
	say(floored and topped and is_equal_approx(pl.hp, 5.0),
		"the health effect stops at its floor (1), tops up at the most, and never pushes one under its floor down (%.0f)" % pl.hp)


func _open(spec: Dictionary) -> void:
	Game.hud.repanel(_t, spec)
	await frames(2)


func _label(i: int) -> String:
	for o in Game.interaction.offered():
		if int(o[0]) == i:
			return str(o[1])
	return ""


## A wager in health: paid, never below 1; at 1 it is refused and nothing happens.
func _wagers() -> void:
	pl.hp = 30.0
	await _open({"kicker": "Test", "title": "A red machine", "text": "Bet your life.", "options": [
		{"label": "Wager", "wager": {"hp": 20}, "effects": [{"type": "credits", "amount": 1}], "result": "Paid."}]})
	var shown := _label(0).contains("20 HP")
	var c := Game.credits
	await Game.interaction.choose(0)
	var first := is_equal_approx(pl.hp, 10.0) and Game.credits == c + 1
	await Game.interaction.choose(0)
	var floored := is_equal_approx(pl.hp, 1.0) and Game.credits == c + 2
	await Game.interaction.choose(0)
	var refused := is_equal_approx(pl.hp, 1.0) and Game.credits == c + 2
	say(shown and first and floored and refused,
		"a wager in health shows its price, is paid, never takes the player below 1, and is refused at 1 (%s %s %s %s: %.0f HP)" % [
			shown, first, floored, refused, pl.hp])
	Game.hud.close_panel()
	pl.hp = pl.max_hp


## Odds: the label shows the price and the chance before anything is wagered; a win and a loss as drawn.
func _odds() -> void:
	Game.credits = 100
	await _open({"kicker": "Test", "title": "A slot", "text": "Feeling lucky?", "options": [PLAY]})
	var shown := _label(0)
	Debug.next_odds = 0
	await Game.interaction.choose(0)
	var won: bool = Game.credits == 140 and Game.has_flag("cs_won") and Wagers.last.get("index", -1) == 0 \
		and Game.hud.panel_module() == null and _body_has("A winner!")
	Debug.next_odds = 2
	await Game.interaction.choose(0)
	var lost: bool = Game.credits == 130 and Game.has_flag("cs_lost") and Wagers.last.get("index", 0) == -1 and _body_has("No luck.")
	say(shown.contains("10 cr") and shown.contains("25%") and won and lost,
		"an option's odds show its price and chance before the wager (%s), a win pays and says so, the rest is a loss (%s %s)" % [
			shown, won, lost])
	Game.hud.close_panel()


func _body_has(text: String) -> bool:
	return Game.hud.find_children("*", "Label", true, false).any(func(l: Label) -> bool: return l.text.contains(text))


## "says": the panel opens with the words its flags call for; a page keeps its own.
func _says() -> void:
	var spec := {"kicker": "Test", "title": "A machine", "text": "Hello, stranger.",
		"says": [{"when": "cs_seen", "text": "Back again?"}],
		"options": [{"label": "Odds", "go": "odds"}], "pages": {"odds": {"text": "The odds.", "options": []}}}
	await _open(spec)
	var first: String = Game.interaction.spec.get("text", "")
	Game.hud.close_panel()
	Game.set_flag("cs_seen")
	await _open(spec)
	var again: String = Game.interaction.spec.get("text", "")
	await Game.interaction.choose(0)
	var page: String = Game.interaction.spec.get("text", "")
	say(first == "Hello, stranger." and again == "Back again?" and page == "The odds.",
		"a panel's \"says\" opens it as its flags call for (%s / %s), and a page keeps its own words (%s)" % [first, again, page])
	Game.hud.close_panel()


## The reels: the table under them, a spin that stops on the outcome drawn, and one that stops on nothing.
func _reels() -> void:
	Game.credits = 100
	await _open({"kicker": "Test", "title": "Reels", "text": "Spin to win.", "panel": "reels",
		"reels": {"symbols": SYMBOLS}, "play": PLAY})
	var mod := Game.hud.panel_module() as PanelReels
	if mod == null:
		say(false, "a reels panel opens its module")
		return
	var table: bool = mod.find_children("*", "Label", true, false).any(func(l: Label) -> bool: return l.text == "Three stars") \
		and mod.find_children("*", "Label", true, false).any(func(l: Label) -> bool: return l.text == "5%")
	Debug.next_odds = 0
	mod.press("spin")
	await _spun(mod)
	var won: bool = mod.showing() == ["star", "star", "star"] and mod.shows("result") == "A winner!" and Game.credits == 140
	Debug.next_odds = 2
	mod.press("spin")
	await _spun(mod)
	var s := mod.showing()
	var lost: bool = not (s[0] == s[1] and s[1] == s[2]) and mod.shows("result") == "No luck." and Game.credits == 130
	Game.credits = 5
	var broke := mod.press("spin")
	await frames(4)
	var refused := Game.credits == 5 and not mod.spinning()
	say(table and won and lost and broke and refused,
		"a reels panel shows its whole table, stops on the outcome drawn (%s) or on three that win nothing (%s), and refuses a spin it cannot pay for (%s %s %s)" % [
			"stars" if won else str(mod.showing()), s, table, broke, refused])


func _spun(mod: PanelReels) -> void:
	for i in 120:
		await frames(1)
		if not mod.spinning() and mod.shows("result") != "":
			return
