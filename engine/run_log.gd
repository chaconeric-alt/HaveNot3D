extends RefCounted
## RunLog - what was said and what happened on this expedition, to read back once the fight is over (Eric's
## playtesters, 12 Dec: "a log of what was said so they could go back and read what the creatures or monsters said
## without being distracted during battle ... relate who said it ... also report other events"). The log screen (L)
## shows it (HudScreens.run_log). Kept by Game for the run: a new expedition starts it empty, travel and a save come
## back to keep it. Written to by:
##   - a monster's words in the air (Actor.speak: its barks, what it shouts as it attacks, an off-duty one's greeting
##     and its idle talk), under its name;
##   - a panel's words (a hail, a conversation, a terminal), under its title, the option chosen ("You") and its answer;
##   - every message on the screen (Game.say), under nobody;
##   - deaths (`actor.died`: what killed it, if the player) and the levels entered (Main, before a level's intro), as
##     events.
## The same line again within REPEAT seconds is counted on the last, not written again (a pack of roaches dying).
class_name RunLog

const MOST := 300                  # entries kept, the oldest dropped first
const REPEAT := 10.0               # seconds within which the same entry again only counts

var entries: Array = []            # each {"at": seconds into the run, "who", "text", "kind", "n": times}


## Write an entry: `kind` "said" (someone's words), "you" (the player's choice), "info", "warn", "good", "bad" (a
## message's kind) or "event". Empty text writes nothing.
func add(kind: String, who: String, text: String) -> void:
	text = text.strip_edges()
	if text == "":
		return
	var at: float = float(Game.stats.get("time", 0.0)) if Game.stats is Dictionary else 0.0
	if not entries.is_empty():
		var last: Dictionary = entries[-1]
		if last["text"] == text and last["who"] == who and last["kind"] == kind and at - float(last["at"]) < REPEAT:
			last["n"] = int(last["n"]) + 1
			last["at"] = at
			return
	entries.append({"at": at, "who": who, "text": text, "kind": kind, "n": 1})
	if entries.size() > MOST:
		entries.pop_front()


## Someone's words: `who` said `text`.
func said(who: String, text: String) -> void:
	add("said", who, text)


func clear() -> void:
	entries.clear()


## An entry as one line of the log: "[03:12]  CUSTODIAN:  TIDY UP" (×n when it came more than once).
static func line(e: Dictionary) -> String:
	var at := int(e["at"])
	var head := "[%02d:%02d]  " % [at / 60, at % 60]
	var who := str(e["who"])
	var n := "   ×%d" % int(e["n"]) if int(e["n"]) > 1 else ""
	return head + (who + ":  " if who != "" else "") + str(e["text"]).replace("\n", "  ") + n


# ------------------------------------------------------------------ listening
## A level entered (Main): its heading, "— Concourse A —".
func entered(level_name: String) -> void:
	add("event", "", "— %s —" % level_name)


## The events it writes down: deaths. Called once, by Game, when the event bus is up.
func listen() -> void:
	Events.on("actor.died", _on_died)


func _on_died(ev: Dictionary) -> void:
	var name := str(LM.get_def("actors", str(ev.get("kind", ""))).get("name", ev.get("kind", "")))
	var how := "destroyed" if ev.get("robot", false) else "killed"
	add("event", "", "%s %s%s" % [name, how, " by you" if ev.get("by", "") == "player" else ""])
