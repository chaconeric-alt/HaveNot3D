extends Node
## PropFeed - lines shown on a prop as they are made, each voted on by a crowd (Eric's playtesters, 15 Dec, of Concourse
## A's Insult Composer: "a way to see the composer creating creative and humorous insults (maybe have them scrolling
## across a video screen), and graphics suggesting some kind of scoring or voting mechanism ... a fairly large number";
## Eric: "make it a circular screen ABOVE the composer on the roof. Make it BIG. And when the player looks up at it,
## make the graphic complex and write the words in the air so they can be read / viewed in the log").
## A prop entry's "feed": {"lines", "compose", "words", "boards", "every", "needs"}:
##   - "lines": a words key whose entry is a list of lines, shown in a shuffled order, none again until all have been;
##   - "compose": a words key whose entry is {"say": [templates], "parts": {name: [words]}}: lines put together between
##     them ({name} in a template is one of that part), two in five;
##   - "words": a words key whose entry is the screen's own words: title, live, now, audiences (five), approval ("%d"),
##     votes ("%s"), verdicts (lowest approval band to highest), crawl ("%s %d %s"), halted, halted_line, speaker (whose
##     words they are, in the air and the log);
##   - "boards": the tag of props whose picture places show the screen too; "every": seconds a line (9); "needs": the
##     level's systems it needs (LevelSystems): without them, it is halted.
## The screen is round (PropFeedDial, drawn as the game runs): on the model's `dome` ({"at", "radius"}: a disc facing
## down, set in the ceiling) and on the boards' places. The crawl: the model's `band` ({"at", "radius", "height"}), a
## line at a time running round it. Looked up at (the view meets the dome, nothing in the way), the line now is written
## in the air in front of the player, once, and in the log under the speaker's name (Game.run_log). Each line's vote is
## drawn from the level's dice ("feed <key>"). Farther than AWAKE from the camera, nothing is redrawn. SPEC.md 4.5.
class_name PropFeed

const BAND := Vector2i(2048, 128)
const CRAWL := 190.0               # pixels a second the crawl runs
const AWAKE := 70.0                # metres from the camera: farther, nothing is redrawn
const COMPOSED := 0.4              # of the lines, put together from parts
const AIR := 6.0                   # metres in front of the eye the words in the air are written, at most
const AIR_BELOW := 0.28             # how far below the line of sight the words hang, for each metre out (about 16 degrees)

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
var spoken := 0                    # lines written in the air (and the log), looked up at
var _order: Array = []             # the hand-written lines not yet shown, in the order they will be
var _t := 0.0                      # seconds into the line
var _halted := false
var _said := false                 # the line now has been written in the air
var _board: SubViewport
var _dial: PropFeedDial
var _band: SubViewport
var _crawl: Label
var _once := 1.0                   # how wide one turn of the crawl's line is, in pixels
var _dome: MeshInstance3D
var _air: Label3D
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
	_board = _viewport(Vector2i(PropFeedDial.SIZE, PropFeedDial.SIZE), true)
	_dial = PropFeedDial.new()
	_dial.words = words
	_board.add_child(_dial)
	if pr.meta.get("dome") is Dictionary:
		_make_dome(pr.meta["dome"])
	if pr.meta.get("band") is Dictionary:
		_band = _viewport(BAND, false)
		_make_band(pr.meta["band"])
	next_line()


## The next line: a hand-written one, or now and then one put together; and its vote.
func next_line() -> void:
	_t = 0.0
	shown += 1
	_said = false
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
	_dial.show_line(line, shares, approval, str(words.get("votes", "%s")) % _thousands(votes), verdict, _halted)


## Without the systems it needs, it is halted.
func halted() -> bool:
	return spec.get("needs") is Dictionary and not pr.level.systems.ok(spec["needs"])


## How many of the hand-written lines are still to come before they are all shown and shuffled again.
func left() -> int:
	return _order.size()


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
	_dial.time = _t
	_dial.queue_redraw()
	if _crawl != null:                               # the crawl: its line over and over, round the whole band; a new
		_crawl.position.x -= CRAWL * dt              # line comes in at the next turn of the old one
		if _crawl.position.x <= -_once:
			_crawl.position.x += _once
			_fill_crawl()
	if not _said and looked_at():
		_speak(maxf(3.0, every - _t))


func _near() -> bool:
	var cam := get_viewport().get_camera_3d() if is_inside_tree() else null
	return cam != null and cam.global_position.distance_to(pr.global_position) < AWAKE


## Is the player looking up at the dome: does the camera's view meet it, within its radius, with nothing in the way?
func looked_at() -> bool:
	var cam := get_viewport().get_camera_3d() if _dome != null and is_inside_tree() else null
	if cam == null:
		return false
	var from := cam.global_position
	var fwd := -cam.global_transform.basis.z
	var y := _dome.global_position.y
	if fwd.y <= 0.05 or y <= from.y:
		return false
	var hit := from + fwd * ((y - from.y) / fwd.y)
	var off := Vector2(hit.x - _dome.global_position.x, hit.z - _dome.global_position.z).length()
	return off < float(pr.meta["dome"].get("radius", 8.0)) and hit.distance_to(from) < AWAKE \
		and pr.level.los(from, hit - Vector3(0, 0.4, 0))


## The line now written in the air in front of the player, for `life` seconds, and in the log under the speaker's name.
func _speak(life: float) -> void:
	_said = true
	spoken += 1
	var cam := get_viewport().get_camera_3d()
	if is_instance_valid(_air):
		_air.queue_free()
	_air = Label3D.new()
	_air.name = "WordsInTheAir"
	_air.text = line
	_air.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_air.no_depth_test = true
	_air.font_size = 48
	_air.pixel_size = 0.0055
	_air.width = 2.6 / _air.pixel_size
	_air.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_air.outline_size = 12
	_air.modulate = Color(1.0, 0.82, 0.35, 0.0)
	pr.level.add_child(_air)
	var d := minf(AIR, cam.global_position.distance_to(_dome.global_position) * 0.5)
	var b := cam.global_transform.basis                 # a little below the line of sight, so the screen is still seen
	_air.global_position = cam.global_position - b.z * d - b.y * d * AIR_BELOW
	var tw := _air.create_tween()
	tw.tween_property(_air, "modulate:a", 1.0, 0.3)
	tw.parallel().tween_property(_air, "position:y", _air.position.y + 0.5, life)
	var fade := _air.create_tween()
	fade.tween_interval(maxf(0.3, life - 1.0))
	fade.tween_property(_air, "modulate:a", 0.0, 1.0)
	fade.tween_callback(_air.queue_free)
	Game.run_log.said(str(words.get("speaker", words.get("title", ""))), line)


## What is written in the air now ("" if nothing).
func in_the_air() -> String:
	return _air.text if is_instance_valid(_air) else ""


# ------------------------------------------------------------------ drawing
func _viewport(size: Vector2i, clear: bool) -> SubViewport:
	var vp := SubViewport.new()
	vp.size = size
	vp.disable_3d = true
	vp.transparent_bg = clear
	vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	add_child(vp)
	return vp


## The round screen: a disc of the dome's radius, facing down where the model's `dome` says, showing the dial.
func _make_dome(d: Dictionary) -> void:
	var r := float(d.get("radius", 8.0))
	var quad := QuadMesh.new()
	quad.size = Vector2(2 * r, 2 * r)
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	m.alpha_scissor_threshold = 0.5
	m.albedo_texture = _board.get_texture()
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR
	m.disable_fog = true
	_dome = MeshInstance3D.new()
	_dome.name = "Dome"
	_dome.mesh = quad
	_dome.set_surface_override_material(0, m)
	_dome.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_dome.basis = Basis(Vector3.RIGHT, PI / 2)       # facing down
	_dome.position = LM.vec(d["at"])
	pr.inst.add_child(_dome)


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


## The screen on every place of every prop the feed's "boards" tag names (once the level has them all).
func _put_boards() -> void:
	_boards_put = true
	for b in pr.level.things_by_tag.get(str(spec.get("boards", "")), []):
		if b is Prop and is_instance_valid(b):
			for slot in (b as Prop).meta.get("pictures", {}):
				var q := PropScreen.put(b, slot, _board.get_texture())
				(q.get_surface_override_material(0) as StandardMaterial3D).texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR


static func _thousands(n: int) -> String:
	var s := str(n)
	var out := ""
	while s.length() > 3:
		out = "," + s.substr(s.length() - 3) + out
		s = s.substr(0, s.length() - 3)
	return s + out
