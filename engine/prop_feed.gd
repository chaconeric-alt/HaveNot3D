extends Node
## PropFeed - lines shown on a prop as they are made, each voted on by a crowd (Eric's playtesters, 15 Dec, of Concourse
## A's Insult Composer: "a way to see the composer creating creative and humorous insults (maybe have them scrolling
## across a video screen), and graphics suggesting some kind of scoring or voting mechanism ... a fairly large number").
## A prop entry's "feed": {"lines", "compose", "words", "boards", "every", "needs"}:
##   - "lines": a words key whose entry is a list of lines, shown in a shuffled order, none again until all have been;
##   - "compose": a words key whose entry is {"say": [templates], "parts": {name: [words]}}: lines put together between
##     them ({name} in a template is one of that part), two in five;
##   - "words": a words key whose entry is the board's own words: title, live, now, group, audiences (five), approval
##     ("%d"), votes ("%s"), verdicts (lowest band to highest), crawl ("%s %d %s"), halted, halted_line;
##   - "boards": the tag of the props whose picture places show the board (every place their model has);
##   - "every": seconds a line (9); "needs": the level's systems it needs (LevelSystems): without them, it is halted.
## The board (a 1280 x 720 picture drawn as the game runs): the title, the line typed out, then the focus group's vote:
## a bar for each audience filling to its share, the approval, the votes, and the verdict by the approval's band.
## The crawl: the model's "band" ({"at", "radius", "height"}: a ring round it), a line at a time running round it.
## Each line's vote is drawn from the level's dice ("feed <key>"), so the same run shows the same. Far from the
## camera, nothing is redrawn. SPEC.md 4.5.
class_name PropFeed

const BOARD := Vector2i(1280, 720)
const BAND := Vector2i(2048, 128)
const TYPE := 1.6                  # seconds the line takes to type out
const FILL := 1.4                  # and the bars to fill, after it
const CRAWL := 190.0               # pixels a second the crawl runs
const AWAKE := 70.0                # metres from the camera: farther, nothing is redrawn
const COMPOSED := 0.4              # of the lines, put together from parts

var pr: Prop
var spec: Dictionary
var words: Dictionary
var lines: Array = []
var grammar: Dictionary = {}
var rng: RandomNumberGenerator
var line := ""                     # the line now
var composed := false              # put together from parts
var approval := 0
var shares: Array = []             # each audience's, in turn
var votes := 0
var verdict := ""
var shown := 0                     # lines shown so far
var _order: Array = []             # the hand-written lines not yet shown, in the order they will be
var _t := 0.0                      # seconds into the line
var _halted := false
var _board: SubViewport
var _band: SubViewport
var _ui: Dictionary = {}
var _crawl: Label
var _once := 1.0                   # how wide one turn of the crawl's line is, in pixels
var _boards_put := false


## The feed on `prop`, made from its entry.
static func attach(prop: Prop) -> PropFeed:
	var f := PropFeed.new()
	f.name = "PropFeed"
	f.pr = prop
	f.spec = prop.e["feed"]
	prop.add_child(f)
	return f


## The feed on `prop`, or null.
static func of(prop: Node) -> PropFeed:
	return prop.get_node_or_null("PropFeed") as PropFeed if prop != null else null


func _ready() -> void:
	words = Words.fill(spec.get("words", "")) if spec.has("words") else {}
	var l: Variant = Words.fill(spec.get("lines", ""))
	lines = l if l is Array else []
	var g: Variant = Words.fill(spec.get("compose", "")) if spec.has("compose") else {}
	grammar = g if g is Dictionary else {}
	rng = pr.level.dice("feed " + pr.level.key_of(pr))
	_board = _viewport(BOARD)
	_make_board()
	if pr.meta.get("band") is Dictionary:
		_band = _viewport(BAND)
		_make_band(pr.meta["band"])
	next_line()


## The next line: a hand-written one, or now and then one put together; and its vote.
func next_line() -> void:
	_t = 0.0
	shown += 1
	_halted = halted()
	if _halted:
		line = str(words.get("halted_line", ""))
		composed = false
		approval = 0
		shares = []
		votes = 0
		verdict = ""
	else:
		composed = not grammar.is_empty() and (lines.is_empty() or rng.randf() < COMPOSED)
		line = compose() if composed else _next_written()
		approval = 30 + int(pow(rng.randf(), 0.7) * 69.0)
		shares = []
		for a in words.get("audiences", []):
			shares.append(clampi(approval + rng.randi_range(-28, 24), 3, 99))
		votes = rng.randi_range(900, 48000)
		var vs: Array = words.get("verdicts", [""])
		verdict = str(vs[clampi((approval - 30) * vs.size() / 70, 0, vs.size() - 1)])
	_show()


## How many of the hand-written lines are still to come before they are all shown and shuffled again.
func left() -> int:
	return _order.size()


## Without the systems it needs, it is halted.
func halted() -> bool:
	return spec.get("needs") is Dictionary and not pr.level.systems.ok(spec["needs"])


## One line put together: a template, each {part} one of that part.
func compose() -> String:
	var says: Array = grammar.get("say", [])
	if says.is_empty():
		return ""
	var s := str(says[rng.randi() % says.size()])
	var parts: Dictionary = grammar.get("parts", {})
	for k in parts:
		var token := "{%s}" % k
		var list: Array = parts[k]
		var at := s.find(token)
		while at >= 0:                               # each {part} its own pick
			var pick := str(list[rng.randi() % list.size()]) if not list.is_empty() else ""
			s = s.substr(0, at) + pick + s.substr(at + token.length())
			at = s.find(token, at + pick.length())
	return s


func _next_written() -> String:
	if _order.is_empty():
		var last: int = -1 if shown <= 1 else lines.find(line)
		for i in lines.size():
			_order.append(i)
		for i in range(_order.size() - 1, 0, -1):    # shuffled, from the feed's own dice
			var j := rng.randi_range(0, i)
			var tmp: int = _order[i]
			_order[i] = _order[j]
			_order[j] = tmp
		if _order.size() > 1 and _order[0] == last:   # (not the one just shown, at a reshuffle)
			_order.push_back(_order.pop_front())
	return str(lines[_order.pop_front()])


func _process(dt: float) -> void:
	if not _boards_put:
		_put_boards()
	_t += dt
	var every := float(spec.get("every", 9.0))
	if _t >= every or halted() != _halted:
		next_line()
	var near := _near()
	for vp in [_board, _band]:
		if vp != null:
			vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS if near else SubViewport.UPDATE_DISABLED
	if not near:
		return
	_animate()
	if _crawl != null:                               # the crawl: its line over and over, round the whole band; a new
		_crawl.position.x -= CRAWL * dt              # line comes in at the next turn of the old one
		if _crawl.position.x <= -_once:
			_crawl.position.x += _once
			_fill_crawl()


func _near() -> bool:
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	return cam != null and cam.global_position.distance_to(pr.global_position) < AWAKE


# ------------------------------------------------------------------ drawing
func _viewport(size: Vector2i) -> SubViewport:
	var vp := SubViewport.new()
	vp.size = size
	vp.disable_3d = true
	vp.transparent_bg = false
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	return vp


func _label(text: String, at: Vector2, size: int, c: Color, width := 0.0) -> Label:
	var l := Label.new()
	l.text = text
	l.position = at
	var ls := LabelSettings.new()
	ls.font_size = size
	ls.font_color = c
	ls.outline_size = 4
	ls.outline_color = Color(0, 0, 0)
	l.label_settings = ls
	if width > 0.0:
		l.size = Vector2(width, 0)
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_board.add_child(l)
	return l


func _rect(at: Vector2, size: Vector2, c: Color) -> ColorRect:
	var r := ColorRect.new()
	r.position = at
	r.size = size
	r.color = c
	_board.add_child(r)
	return r


func _make_board() -> void:
	_rect(Vector2.ZERO, Vector2(BOARD), Color(0.05, 0.04, 0.13))
	_rect(Vector2(0, 0), Vector2(BOARD.x, 76), Color(0.26, 0.05, 0.3))
	_ui["title"] = _label(str(words.get("title", "")), Vector2(36, 14), 44, Color(1.0, 0.78, 0.2))
	_ui["dot"] = _rect(Vector2(1110, 30), Vector2(18, 18), Color(1.0, 0.15, 0.1))
	_ui["live"] = _label(str(words.get("live", "")), Vector2(1140, 18), 36, Color(1.0, 0.3, 0.25))
	_ui["now"] = _label(str(words.get("now", "")), Vector2(36, 92), 26, Color(0.45, 0.9, 1.0))
	_ui["line"] = _label("", Vector2(36, 130), 52, Color(1, 1, 1), 1208.0)
	_ui["group"] = _label(str(words.get("group", "")), Vector2(36, 402), 28, Color(0.45, 0.9, 1.0))
	var bars: Array = []
	var aud: Array = words.get("audiences", [])
	for i in aud.size():
		var y := 446.0 + i * 40.0
		_label(str(aud[i]), Vector2(36, y - 4), 26, Color(0.85, 0.85, 0.9))
		_rect(Vector2(330, y), Vector2(660, 28), Color(0.12, 0.12, 0.2))
		var fill := _rect(Vector2(330, y), Vector2(0, 28), Color.from_hsv(0.08 + i * 0.12, 0.85, 1.0))
		var pct := _label("", Vector2(1004, y - 4), 26, Color(1, 1, 1))
		bars.append([fill, pct])
	_ui["bars"] = bars
	_ui["approval"] = _label("", Vector2(36, 654), 40, Color(1.0, 0.85, 0.25))
	_ui["votes"] = _label("", Vector2(480, 662), 30, Color(0.8, 0.8, 0.85))
	_ui["stamp"] = _rect(Vector2(870, 648), Vector2(372, 58), Color(0.75, 0.05, 0.08))
	_ui["verdict"] = _label("", Vector2(886, 652), 38, Color(1, 1, 1))


func _make_band(b: Dictionary) -> void:
	var bg := ColorRect.new()
	bg.size = Vector2(BAND)
	bg.color = Color(0.02, 0.01, 0.03)
	_band.add_child(bg)
	_crawl = Label.new()
	var ls := LabelSettings.new()
	ls.font_size = 92
	ls.font_color = Color(1.0, 0.72, 0.15)
	_crawl.label_settings = ls
	_crawl.position = Vector2(0, 6)
	_band.add_child(_crawl)
	var mesh := CylinderMesh.new()
	mesh.top_radius = float(b.get("radius", 1.5))
	mesh.bottom_radius = mesh.top_radius
	mesh.height = float(b.get("height", 0.8))
	mesh.cap_top = false
	mesh.cap_bottom = false
	mesh.radial_segments = 48
	mesh.rings = 1
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_texture = _band.get_texture()
	m.uv1_scale = Vector3(1, -1, 1)                  # (a cylinder's picture runs upside down: read from outside, upright)
	var q := MeshInstance3D.new()
	q.name = "Band"
	q.mesh = mesh
	q.set_surface_override_material(0, m)
	q.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	q.position = LM.vec(b["at"])
	pr.inst.add_child(q)
	_fill_crawl()


## The crawl's text: its line as many times over as it takes to fill the band and a turn more (`_once`: how wide one
## turn of it is, which the crawl runs before it starts again).
func _fill_crawl() -> void:
	var one := _crawl_text() + "     *     "
	_crawl.text = one
	_once = maxf(1.0, _crawl.get_minimum_size().x)
	_crawl.text = one.repeat(int(ceil(float(BAND.x) / _once)) + 1)


func _crawl_text() -> String:
	if _halted:
		return "%s  ...  %s" % [words.get("halted", ""), line]
	var fmt := str(words.get("crawl", "%s %d %s"))
	return fmt % [line, approval, verdict]


## The board's picture on every place of every prop the feed's "boards" tag names (once the level has them all).
func _put_boards() -> void:
	_boards_put = true
	for b in pr.level.things_by_tag.get(str(spec.get("boards", "")), []):
		if b is Prop and is_instance_valid(b):
			for slot in (b as Prop).meta.get("pictures", {}):
				var q := PropScreen.put(b, slot, _board.get_texture())
				(q.get_surface_override_material(0) as StandardMaterial3D).texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR


## A new line on the board: its words, typed out from nothing; the bars empty.
func _show() -> void:
	(_ui["title"] as Label).text = str(words.get("halted" if _halted else "title", ""))
	(_ui["line"] as Label).text = line
	(_ui["line"] as Label).visible_ratio = 0.0
	for k in ["group", "now", "approval", "votes", "stamp", "verdict", "dot", "live"]:
		(_ui[k] as CanvasItem).visible = not _halted
	for i in (_ui["bars"] as Array).size():
		var bar: Array = _ui["bars"][i]
		(bar[0] as ColorRect).size.x = 0.0
		(bar[1] as Label).text = ""
		(bar[0] as ColorRect).visible = not _halted
	(_ui["approval"] as Label).text = str(words.get("approval", "%d")) % approval if not _halted else ""
	(_ui["votes"] as Label).text = str(words.get("votes", "%s")) % _thousands(votes) if not _halted else ""
	(_ui["verdict"] as Label).text = verdict


## Typed out, then the bars fill to their shares; the live dot blinks.
func _animate() -> void:
	(_ui["line"] as Label).visible_ratio = clampf(_t / TYPE, 0.0, 1.0)
	(_ui["dot"] as ColorRect).visible = not _halted and fmod(_t, 1.0) < 0.6
	var k := clampf((_t - TYPE) / FILL, 0.0, 1.0)
	k = 1.0 - pow(1.0 - k, 3.0)
	for i in mini(shares.size(), (_ui["bars"] as Array).size()):
		var bar: Array = _ui["bars"][i]
		(bar[0] as ColorRect).size.x = 660.0 * float(shares[i]) / 100.0 * k
		(bar[1] as Label).text = "%d%%" % roundi(float(shares[i]) * k) if k > 0.0 else ""
	for key in ["approval", "votes", "stamp", "verdict"]:
		(_ui[key] as CanvasItem).visible = not _halted and k >= 1.0


static func _thousands(n: int) -> String:
	var s := str(n)
	var out := ""
	while s.length() > 3:
		out = "," + s.substr(s.length() - 3) + out
		s = s.substr(0, s.length() - 3)
	return s + out
