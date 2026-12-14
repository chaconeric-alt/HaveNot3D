extends RefCounted
## Tallies - numbers a character keeps for a place made of several levels (Kept): Port Liberty's loyalty points and
## medical debt. The `tally` effect adds to one ({"name": "debt", "add": 25}) or sets it ({"set": 0}); a panel option's
## "tally" ({"debt": [0, 0]}: low and high, either may be null) is offered only while every tally it names is in its
## range; "{tally:debt}" in a panel's words is put as it is now.
## A level's "tallies" say what each is called and what happens as it crosses a line: {"debt": {"name": "Medical
## debt", "cross": [{"at": 0, "up": [effects], "down": [effects]}]}}: "up" runs as it goes from at or below "at" to
## above it, "down" as it comes back. The `tally.changed` event says every change. SPEC.md 5.33.
class_name Tallies


## The `tally` effect: added to, or set; says so, unless quiet or unnamed.
static func fx(ef: Dictionary, _c: Dictionary) -> void:
	var name := str(ef.get("name", ""))
	if name == "":
		return
	var was := Kept.tally(name)
	var now := float(ef["set"]) if ef.has("set") else was + float(ef.get("add", 0.0))
	Tallies.change(name, now, bool(ef.get("quiet", false)))


## The tally comes to `now`: kept, said, announced, and the lines it crossed run their effects.
static func change(name: String, now: float, quiet := false) -> void:
	var was := Kept.tally(name)
	if is_equal_approx(was, now):
		return
	Kept.set_tally(name, now)
	var spec := Tallies.spec(name)
	if not quiet and spec.has("name"):
		Game.say("%s: %s" % [Words.text(str(spec["name"])), Tallies.shown(now)], "info")
	Events.emit("tally.changed", {"name": name, "value": now, "was": was})
	for line in spec.get("cross", []):
		var at := float(line.get("at", 0.0))
		if was <= at and now > at:
			Game.run_effects(line.get("up", []), {})
		elif was > at and now <= at:
			Game.run_effects(line.get("down", []), {})


## What the level says of a tally (its "tallies" entry), or nothing.
static func spec(name: String) -> Dictionary:
	if not (Game.level is Level):
		return {}
	return (Game.level as Level).data.get("tallies", {}).get(name, {})


## Is every tally `ranges` names inside its [low, high] (null: no bound)?
static func in_range(ranges: Dictionary) -> bool:
	for name in ranges:
		var r: Variant = ranges[name]
		var v := Kept.tally(str(name))
		var lo: Variant = r[0] if r is Array and r.size() > 0 else r
		var hi: Variant = r[1] if r is Array and r.size() > 1 else null
		if lo != null and v < float(lo):
			return false
		if hi != null and v > float(hi):
			return false
	return true


## "42", or "2.5": a whole number without its point.
static func shown(v: float) -> String:
	return str(int(v)) if is_equal_approx(v, roundf(v)) else "%.1f" % v


## `s` with "{tally:<name>}" put as each is now.
static func fill(s: String) -> String:
	while s.contains("{tally:"):
		var a := s.find("{tally:")
		var b := s.find("}", a)
		if b < 0:
			break
		var name := s.substr(a + 7, b - a - 7)
		s = s.substr(0, a) + Tallies.shown(Kept.tally(name)) + s.substr(b + 1)
	return s
