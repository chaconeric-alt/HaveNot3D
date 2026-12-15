extends RefCounted
## PropUse - what E says a prop does, and using it: its entry's "use" block, gated by its "when" flag and the level's
## systems it "needs", handed to its use type's handler (PropUses, in the EffectRegistry). Moved out of Prop (15 Dec)
## when a use's prompt came to depend on what the use acts on: a refuge's lock says "Lock" or "Unlock" as its door
## stands ("lock", PropUses.lock). SPEC.md 4.5.
class_name PropUse


## What E says it does: "" if nothing (no use, a cache already opened), the use's prompt, the refusal of the systems it
## needs after it, or its "locked_prompt" while its "when" flag is not set.
static func prompt(pr: Prop) -> String:
	var u: Dictionary = pr.e.get("use", {})
	if u.is_empty():
		return ""
	var says := _says(pr, u)
	if pr.e.get("needs") is Dictionary and not pr.level.systems.ok(pr.e["needs"]):
		return says + "  [" + pr.level.systems.refusal(pr.e["needs"]) + "]"
	if u.get("once", u.get("type", "") in ["cache", "locker"]) and pr.used > 0:
		return ""
	if u.has("when") and not Game.has_flag(u["when"]):
		return u.get("locked_prompt", "")
	return says


## The use's own prompt: for a lock, the first of its two while its door is open, the second while it is sealed.
static func _says(pr: Prop, u: Dictionary) -> String:
	var p: Variant = u.get("prompt", "Use")
	if p is Array:
		var d := door_of(pr)
		return Words.text(str(p[1 if d != null and d.sealed else 0])) if p.size() > 1 else Words.text(str(p[0]))
	return str(p)


## The door a use names ("door": [x, y], on the prop's own storey), or null.
static func door_of(pr: Prop) -> Door:
	var at: Variant = pr.e.get("use", {}).get("door")
	if not at is Array or at.size() < 2:
		return null
	var s := int(pr.e.get("level", 0))
	var c := Vector2i(int(at[0]), int(at[1]))
	return pr.level.doors.get(c) if s == 0 else pr.level.doors_up.get(Vector3i(c.x, c.y, s))


## The lamp of a lock's door, for the lock's own (Prop._process): open while there is no door.
static func lamp(pr: Prop) -> Color:
	var d := door_of(pr)
	return d.lamp() if d != null else Door.OPEN_COLOR


## Used: refused (said, and a buzz) while its flag is not set or its systems are down; otherwise its handler runs, and
## the bus and the level's "use" triggers are told.
static func use(pr: Prop, player: Node) -> void:
	var u: Dictionary = pr.e.get("use", {})
	if prompt(pr) == "":
		return
	if u.has("when") and not Game.has_flag(u["when"]):
		Game.say(u.get("locked", "Nothing happens."), "warn")
		LM.sound("denied", pr.global_position)
		return
	if pr.e.get("needs") is Dictionary and not pr.level.systems.ok(pr.e["needs"]):      # it needs the level's systems
		Game.say(pr.level.systems.refusal(pr.e["needs"]), "warn")
		LM.sound("denied", pr.global_position)
		return
	if not Game.effects.use(u.get("type", "effects"), u, {"prop": pr, "player": player}):      # engine/prop_uses.gd
		return
	Events.emit("thing.used", {"key": pr.level.key_of(pr), "prop": str(pr.e.get("prop", "")), "use": str(u.get("type", "effects")), "option": -1})
	if pr.tag != "":
		pr.level.notify("use", pr.tag)
