extends RefCounted
## GeneratedPlaces - what the title screen and the bunker's lift offer of the game's generators (game.json
## "generators"): for each, a heading and its places, each [label, what to start]: "gen:<generator>" leaves everything
## to the seed, "gen:<generator>:<theme>" is one of its themes. A generator may say its own (its menu(): "title",
## "any" and "themes" as [label, theme]); one that does not offers the game's generator_themes (the rooms generator),
## under the heading and the label for "any" that the caller gives, as the title screen and the lift always did.
class_name GeneratedPlaces


## A generator's heading and places (see above). A generator whose menu says "threat": true makes its places at a
## threat level (Threat), `threat` (the highest the world has opened, without one): "gen:<generator>:<theme>:<level>"
## ("gen:<generator>::<level>" leaves the theme to the seed); its "threat" is then true.
static func of(gid: String, title: String, any: String, threat := 0) -> Dictionary:
	var g: Object = LM.generators.get(gid)
	if g != null and g.has_method("menu"):
		var m: Dictionary = g.menu()
		var lv: String = (":%d" % (threat if threat > 0 else Threat.opened())) if m.get("threat", false) else ""
		var own: Array = [[str(m.get("any", any)), "gen:" + gid + (":" + lv if lv != "" else "")]]
		for th in m.get("themes", []):
			own.append([str(th[0]), "gen:%s:%s%s" % [gid, th[1], lv]])
		return {"title": str(m.get("title", title)), "places": own, "threat": lv != ""}
	var places: Array = [[any, "gen:" + gid]]
	var themes: Dictionary = LM.game.get("generator_themes", {})
	for th in themes:
		if themes[th].get("menu", true):          # kept off the menus; still playable with --level=gen:<generator>:<theme>
			places.append([str(themes[th].get("title", th)), "gen:%s:%s" % [gid, th]])
	return {"title": title, "places": places}


## What a generated place is called ("gen:rooms:crypt" is "Crypt"; "gen:rooms", `any`), as its menu names it, its
## threat level after it if it has one; a theme kept off the menus by the game's generator_themes title, else its id.
static func name_of(id: String, any: String) -> String:
	var bits := id.substr(4).split(":")
	var lv := int(bits[2]) if bits.size() > 2 else 0
	for p in GeneratedPlaces.of(bits[0], "", any, lv)["places"]:
		if p[1] == id:
			return str(p[0]) + (", " + str(LM.game.get("threat", {}).get("label", "threat %d")) % lv if lv > 0 else "")
	if bits.size() > 1:
		return str(LM.game.get("generator_themes", {}).get(bits[1], {}).get("title", bits[1]))
	return any


## A generated place's id without its threat level: "gen:installation:medical:3" is "gen:installation:medical",
## "gen:installation::3" is "gen:installation" (what the title screen's sections name).
static func base(id: String) -> String:
	var bits := id.split(":")
	if bits.size() > 3:
		bits = bits.slice(0, 3)
	while bits.size() > 2 and bits[bits.size() - 1] == "":
		bits.remove_at(bits.size() - 1)
	return ":".join(bits)


## A generated place (named without a level) at a threat level, if its generator makes its places at one: the id to
## start ("gen:installation:medical" at 2 is "gen:installation:medical:2"); `threat` 0, the highest opened.
static func at_threat(id: String, threat := 0) -> String:
	var gid := id.substr(4).split(":")[0]
	for p in GeneratedPlaces.of(gid, "", "", threat)["places"]:
		if GeneratedPlaces.base(str(p[1])) == GeneratedPlaces.base(id):
			return str(p[1])
	return id


## What a generated place (named without a level) is called on its generator's menu, `any` for one that leaves
## everything to the seed and offers no name of its own; "" if its generator offers no such place.
static func label_of(id: String, any: String) -> String:
	var gid := id.substr(4).split(":")[0]
	for p in GeneratedPlaces.of(gid, "", any, 0)["places"]:
		if GeneratedPlaces.base(str(p[1])) == GeneratedPlaces.base(id):
			return str(p[0])
	return ""
