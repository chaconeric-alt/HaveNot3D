extends Node3D
## RhythmFloor - a dance floor whose plates light in a pattern on a beat, and that judges who is on it (the design
## doc's "4-5 Landing Zone 2 and Concourse B", section 15, "the rhythm floor": the Safety Dance). A level thing:
##   {"rhythm_floor": "studio", "at": [x, y], "size": [9, 6], "beat": 0.6, "song": 90, "still": 1.0,
##    "routine": [{"kind": "wave", "width": 4, "advance": 0.5, "beats": 32}, {"kind": "checker", "every": 2, ...}],
##    "lit": [r, g, b], "dark": [r, g, b], "sounds": {"beat": "rt_kick", "bar": "rt_clap"}, "bar": 4, "tag": ...}
## Its plates are its cells, `size` of them from `at`, on its storey. It keeps the beat (`beat` seconds, counted in
## physics time, so a self-test plays the same every time) and the song (`song` seconds of beats): each beat it plays
## its beat sound where it lies (its bar sound on the first of each `bar`), and on the last beat of each song the
## level's "song" triggers named for it go off (a door that opens on the beat). Its routine is a list of steps, each
## for `beats` beats, played in turn round the song:
##   wave     plates lit in a band `width` plates wide across x (`along`: "y" across y), moving `advance` plates a beat
##            (negative: the other way), round and round
##   checker  alternate plates lit, swapping every `every` beats
## The plates lit between two beats are the ones shown: when the beat falls, whoever is on the floor and not on a lit
## plate is out of step, and so is whoever has stood still on it for `still` seconds (an actor is judged only for
## standing still, and not while it attacks). Each is told with `missed` (the body, and why: "unlit" or "still"), which
## its watchers act on (ActorWatcher: a turret that shoots only the out of step) and its dancers remember
## (`judged`: an actor whose def "keeps_step" goes only for those out of step lately: ActorFoes). The player is told
## too ("rhythm.missed" on the bus; the game's words `rhythm_unlit`, `rhythm_still`). A "disable" effect on its tag
## stops it (the DJ booth's power cut): dark plates, no beat, nobody judged; the level's memory keeps it stopped.
class_name RhythmFloor

signal missed(body: Node3D, why: String)

const STILL_SPEED := 0.8          # metres a second: slower than this counts as standing still
const FLASH := 8.0                # how fast a plate's flash on the beat fades

var level: Level
var name_id := ""
var cell0 := Vector2i.ZERO
var size := Vector2i(1, 1)
var storey := 0
var playing := true
var beat_n := 0                   # beats since it started (the song's beat is beat_n % beats_in_song)
var e: Dictionary
var _t := 0.0
var _since := 9.0                 # seconds since the last beat (the flash)
var _still: Dictionary = {}       # body -> seconds it has stood still on the floor
var _last: Dictionary = {}        # body -> where it was the tick before (moving is going somewhere, whatever moved it)
var _judged: Dictionary = {}      # body -> seconds since it was last judged out of step
var _mm: MultiMesh
var _light: OmniLight3D
var _lit_now: PackedByteArray = PackedByteArray()


## Made by the Spawner for a level's "rhythm_floor" thing.
static func make(lv: Level, entry: Dictionary, p: Vector2i, s: int, pos: Vector3) -> Node3D:
	var f := RhythmFloor.new()
	lv.add_child(f)
	f.position = pos
	f.setup(lv, entry, p, s)
	return f


func setup(lv: Level, entry: Dictionary, p: Vector2i, s: int) -> void:
	level = lv
	e = entry
	name_id = str(e["rhythm_floor"])
	cell0 = p
	storey = s
	var sz: Array = e.get("size", [1, 1])
	size = Vector2i(int(sz[0]), int(sz[1]))
	lv.rhythm_floors[name_id] = self
	_build()
	_lit_now = lit_at(beat_n)
	var offs: Array = e["off"] if e.get("off") is Array else ([e["off"]] if e.has("off") else [])
	for f in offs:
		if Game.has_flag(f):
			set_enabled(false)


## The plates: one box each, coloured per instance (lit, dark, the beat's flash), and a light over the middle.
func _build() -> void:
	_mm = MultiMesh.new()
	_mm.transform_format = MultiMesh.TRANSFORM_3D
	_mm.use_colors = true
	var bm := BoxMesh.new()
	bm.size = Vector3(level.C - 0.25, 0.06, level.C - 0.25)
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.vertex_color_use_as_albedo = true
	bm.material = mat
	_mm.mesh = bm
	_mm.instance_count = size.x * size.y
	for i in _mm.instance_count:
		var c := Vector2i(cell0.x + i % size.x, cell0.y + i / size.x)
		_mm.set_instance_transform(i, Transform3D(Basis(), level.center(c, storey * level.H) - position + Vector3(0, 0.04, 0)))
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = _mm
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mmi)
	_light = OmniLight3D.new()
	var mid := level.center(cell0 + Vector2i(size.x / 2, size.y / 2), storey * level.H) - position
	_light.position = mid + Vector3(0, 2.6, 0)
	_light.omni_range = maxf(size.x, size.y) * level.C * 0.7
	_light.light_energy = 1.2
	add_child(_light)


## Started or stopped by the story ("enable", "disable" on its tag; its flag; the level's memory).
func set_enabled(on: bool) -> void:
	playing = on
	_still.clear()
	_last.clear()
	_judged.clear()


func remember() -> Dictionary:
	return {} if playing else {"off": true}


func recall(r: Dictionary) -> void:
	if r.get("off", false):
		set_enabled(false)


# ------------------------------------------------------------------ the beat
func beat_secs() -> float:
	return maxf(0.1, float(e.get("beat", 0.6)))


func beats_in_song() -> int:
	return maxi(1, roundi(float(e.get("song", 90.0)) / beat_secs()))


func _physics_process(dt: float) -> void:
	if not playing:
		return
	_t += dt
	_since += dt
	_watch_still(dt)
	for b in _judged.keys():
		_judged[b] = float(_judged[b]) + dt
	if _t >= beat_secs():
		_t -= beat_secs()
		_on_beat()


func _on_beat() -> void:
	_judge()
	beat_n += 1
	_since = 0.0
	_lit_now = lit_at(beat_n)
	var sounds: Dictionary = e.get("sounds", {})
	var mid := level.center(cell0 + Vector2i(size.x / 2, size.y / 2), storey * level.H)
	var bar := maxi(1, int(e.get("bar", 4)))
	LM.sound(str(sounds.get("bar" if beat_n % bar == 0 and sounds.has("bar") else "beat", "")), mid)
	if beat_n % beats_in_song() == 0:
		level.notify("song", name_id)              # the song's last beat: the level's "song" triggers for it


# ------------------------------------------------------------------ the routine
## The plates lit between beat `n` and the next: a byte a plate, 1 lit.
func lit_at(n: int) -> PackedByteArray:
	var out := PackedByteArray()
	out.resize(size.x * size.y)
	var st := _step_at(n)
	for i in out.size():
		out[i] = 1 if RhythmFloor.lit(st["step"], i % size.x, i / size.x, size, int(st["into"])) else 0
	return out


## The routine's step that beat `n` of the song falls in, and how many beats into it.
func _step_at(n: int) -> Dictionary:
	var routine: Array = e.get("routine", [{"kind": "wave"}])
	var total := 0
	for st in routine:
		total += maxi(1, int(st.get("beats", 16)))
	var k := n % beats_in_song() % maxi(1, total)
	for st in routine:
		var b := maxi(1, int(st.get("beats", 16)))
		if k < b:
			return {"step": st, "into": k}
		k -= b
	return {"step": routine[0], "into": 0}


## Is plate (x, y) of a floor `sz` lit `into` beats into routine step `st`?
static func lit(st: Dictionary, x: int, y: int, sz: Vector2i, into: int) -> bool:
	match str(st.get("kind", "wave")):
		"checker":
			return (x + y + into / maxi(1, int(st.get("every", 2)))) % 2 == 0
		_:
			var across := y if str(st.get("along", "x")) == "y" else x
			var n := sz.y if str(st.get("along", "x")) == "y" else sz.x
			var period := int(st.get("period", n))
			var pos := floori(float(st.get("advance", 1.0)) * into + float(st.get("from", 0.0)))
			return posmod(across - pos, period) < int(st.get("width", 3))


## Is cell `c` a plate of this floor lit now?
func lit_cell(c: Vector2i) -> bool:
	var x := c.x - cell0.x
	var y := c.y - cell0.y
	return playing and x >= 0 and y >= 0 and x < size.x and y < size.y and _lit_now[y * size.x + x] == 1


## Is `pos` on this floor (its plates, its storey, at its height)?
func on_floor(pos: Vector3) -> bool:
	var c := level.cell_of(pos)
	var x := c.x - cell0.x
	var y := c.y - cell0.y
	return x >= 0 and y >= 0 and x < size.x and y < size.y and absf(pos.y - storey * level.H) < 0.9


# ------------------------------------------------------------------ judging
func _bodies() -> Array:
	var out: Array = []
	var pl: Player = Game.player as Player
	if pl != null and is_instance_valid(pl) and not pl.dead and on_floor(pl.global_position):
		out.append(pl)
	for a in level.actors:
		if is_instance_valid(a) and not a.dead and not a.fixed and on_floor(a.global_position):
			out.append(a)
	return out


func _watch_still(dt: float) -> void:
	var here := _bodies()
	for b in _still.keys():
		if not here.has(b):
			_still.erase(b)
			_last.erase(b)
	for b in here:
		var was: Vector3 = _last.get(b, b.global_position)
		var went := Vector2(b.global_position.x - was.x, b.global_position.z - was.z).length()
		_last[b] = b.global_position
		var moving := went >= STILL_SPEED * dt or (b is Actor and (b as Actor).attacking())
		_still[b] = 0.0 if moving else float(_still.get(b, 0.0)) + dt


## The beat falls: who on the floor is out of step.
func _judge() -> void:
	var still := float(e.get("still", 1.0))
	for b in _bodies():
		var why := ""
		if float(_still.get(b, 0.0)) >= still:
			why = "still"
		elif b is Player and not lit_cell(level.cell_of(b.global_position)):
			why = "unlit"
		if why == "":
			continue
		_judged[b] = 0.0
		missed.emit(b, why)
		if b is Player:
			Game.say(str(LM.game.get("words", {}).get("rhythm_" + why, "Out of step.")), "warn")
		Events.emit("rhythm.missed", {"floor": name_id, "who": "player" if b is Player else level.key_of(b), "why": why})


## Was `body` judged out of step within the last `secs` seconds?
func judged(body: Node, secs: float) -> bool:
	return playing and _judged.has(body) and float(_judged[body]) <= secs


# ------------------------------------------------------------------ the look
func _process(_dt: float) -> void:
	var lit_c := LM.col(e.get("lit"), Color(1.0, 0.3, 0.8))
	var dark_c := LM.col(e.get("dark"), Color(0.08, 0.06, 0.1))
	var flash := 1.0 + 1.4 * exp(-_since * FLASH)
	for i in _mm.instance_count:
		var on := playing and i < _lit_now.size() and _lit_now[i] == 1
		_mm.set_instance_color(i, Color(lit_c.r * flash, lit_c.g * flash, lit_c.b * flash) if on else dark_c)
	_light.visible = playing
	_light.light_color = lit_c
	_light.light_energy = 0.8 + 1.6 * exp(-_since * FLASH)
