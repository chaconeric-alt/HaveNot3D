extends RefCounted
## Concourse A's third round (Eric's playtesters, 15 Dec), checked by robotorium_a_test.gd:
##   - the refuges (robotorium_a_refuge.py): a lock beside every door of every back room, on the room's side, naming a
##     door that is there; pressed, its door is sealed, its prompt turns to unlock and its lamp to the door's red;
##     pressed again, the seal is off and a flag the door had is kept;
##   - a refuge played: the player in Heavy Fuel's kitchen with both its doors locked, a Monoid in the Court told where
##     they are: it never gets in, gives up, and walks back to where it was put (its "home"); unlocked, the player
##     walks out;
##   - the Composer's feed (PropFeed): its crawl round the spire and its round screen in the Court's ceiling, 16 m
##     across; looked up at from the Court's floor, the line is written in the air in front of the player, and in the
##     log under the Composer's name, once; a run of lines, about two in five put together from parts (none with a part
##     left unfilled), the hand-written ones all different until every one has been shown, each voted on by five
##     audiences, its verdict the one for its approval; and halted, its halted line, once the Factory is stopped
##     (after_play).
## And the overturned cart says what it is.

const KITCHEN := Rect2i(30, 1, 5, 5)
const HOME := Vector2i(33, 10)

var t: SelfTestPart
var pl: Player


func _init(test: SelfTestPart) -> void:
	t = test
	pl = test.pl


func run() -> void:
	_cart()
	await _locks()
	await _refuge()
	await _looked_up()
	_feed()


func _cart() -> void:
	var cart := t.thing("forklift") as Prop
	var says := cart.prompt() if cart != null else ""
	t.say(says.to_lower().contains("cart") and not says.to_lower().contains("forklift"),
		"the overturned cart says what it is (%s)" % says)


## Every refuge lock: in a back room, beside a door it names; one tried both ways.
func _locks() -> void:
	var locks: Array = t.level.things_by_tag.get("refuge_lock", [])
	var named := 0
	for l in locks:
		if PropUse.door_of(l) != null:
			named += 1
	var lk: Prop = _lock_for(Vector2i(32, 6))
	var d := t.door(32, 6)
	var open_says := lk.prompt() if lk != null else ""
	t.go(Vector2i(32, 4))
	await t.frames(3)
	if lk != null:
		lk.use(pl)
	await t.frames(3)
	var sealed: bool = d != null and d.sealed and d.is_locked()
	var shut_says := lk.prompt() if lk != null else ""
	var red: bool = lk != null and PropUse.lamp(lk).is_equal_approx(d.lamp()) and d.lamp().r > 0.9 and d.lamp().g < 0.2
	if lk != null:
		lk.use(pl)
	await t.frames(3)
	var flagged := t.door(3, 25)                      # A5's back door: locked from the shop side by its flag
	var hot := _lock_for(Vector2i(3, 25))
	var flag_was: Variant = flagged.flag if flagged != null else null
	if hot != null:
		hot.use(pl)
		hot.use(pl)
	var kept: bool = flagged != null and not flagged.sealed and flagged.flag == flag_was and flag_was != null
	t.say(locks.size() >= 30 and named == locks.size() and lk != null and open_says != shut_says and sealed and red
		and not d.sealed and kept,
		"%d refuge locks, each naming its door; pressed, the kitchen's door seals (%s), the prompt turns (%s / %s), its lamp the door's red (%s); pressed again it opens, and A5's back door keeps its flag (%s)" % [
			locks.size(), sealed, open_says, shut_says, red, kept])


## The lock for `door` on the kitchen's side.
func _lock_for(door: Vector2i) -> Prop:
	for l in t.level.things_by_tag.get("refuge_lock", []):
		var at: Variant = (l as Prop).e.get("use", {}).get("door")
		if at is Array and Vector2i(int(at[0]), int(at[1])) == door:
			var put: Array = (l as Prop).e.get("at", [0, 0])                 # (its own cell: a wall piece stands on
			if door.y > 20 or KITCHEN.has_point(Vector2i(int(put[0]), int(put[1]))):       # the wall's edge)
				return l
	return null


## Locked in the kitchen, a Monoid after them gives up and goes home; unlocked, out they go.
func _refuge() -> void:
	var gave: Array = []
	var listen := func(p: Dictionary) -> void:
		gave.append(str(p.get("key", "")))
	Events.on("actor.gave_up", listen)
	t.go(Vector2i(32, 4))
	await t.frames(5)
	for door in [Vector2i(32, 6), Vector2i(29, 2)]:
		var lk := _lock_for(door)
		if lk != null:
			lk.use(pl)
	var m := t.level.spawn_thing({"actor": "monoid", "home": true}, HOME) as Actor
	await t.frames(5)
	var key := t.level.key_of(m)
	var home: Vector3 = m.home
	m.alert()
	var got_in := false
	var gave_up := -1.0
	var n := 0
	while n < 90 * 60:
		await t.frames(6)
		n += 6
		if not is_instance_valid(m) or m.dead:
			break
		if KITCHEN.has_point(t.level.cell_of(m.global_position)):
			got_in = true
		if gave_up < 0.0 and gave.has(key):
			gave_up = n / 60.0
		if gave_up >= 0.0 and Vector2(m.global_position.x - home.x, m.global_position.z - home.z).length() < 2.0:
			break
	var back := Vector2(m.global_position.x - home.x, m.global_position.z - home.z).length() if is_instance_valid(m) else INF
	Events.off("actor.gave_up", listen)
	for door in [Vector2i(32, 6), Vector2i(29, 2)]:
		var lk := _lock_for(door)
		if lk != null:
			lk.use(pl)
	var open: bool = not t.door(32, 6).sealed and not t.door(29, 2).sealed
	t.say(not got_in and gave_up > 0.0 and back < 2.0 and open,
		"locked in the kitchen, the Monoid after them never got in (%s), gave up at %.0f s, and went back where it was put (%.1f m off, at %.0f s); unlocked, the doors open (%s)" % [
			got_in, gave_up, back, n / 60.0, open])
	if is_instance_valid(m) and not m.dead:
		m.hurt(1.0e9, {"type": "test"})
	await t.frames(20)


func _feed() -> void:
	var f := PropFeed.of(t.thing("composer"))
	var dome: Node3D = f.pr.inst.get_node_or_null("Dome") if f != null else null
	var big: bool = dome != null and float(f.pr.meta["dome"].get("radius", 0.0)) >= 8.0 and dome.global_position.y > 11.0
	var band: bool = f != null and f.pr.inst.has_node("Band")
	if f == null:
		t.say(false, "the Composer has its feed")
		return
	for i in f.lines.size() * 4:                     # (on to the end of the round it is in: a fresh one next)
		if f.left() == 0 and not f.composed:
			break
		f.next_line()
	var written: Array = []
	var made := 0
	var bad: Array = []
	for i in 200:
		f.next_line()
		if f.composed:
			made += 1
			if f.line.contains("{") or f.line.strip_edges() == "":
				bad.append(f.line)
		elif written.size() < f.lines.size():
			written.append(f.line)
		var vs: Array = f.words.get("verdicts", [])
		var want := str(vs[clampi((f.approval - 30) * vs.size() / 70, 0, vs.size() - 1)])
		if f.approval < 30 or f.approval > 99 or f.shares.size() != 5 or f.verdict != want or f.votes < 900:
			bad.append("%s %d %s" % [f.line, f.approval, f.verdict])
	var distinct := {}
	for l in written:
		distinct[l] = true
	t.say(big and band and f.lines.size() >= 100 and made > 50 and made < 110 and bad.is_empty()
		and distinct.size() == written.size() and written.size() == f.lines.size(),
		"the Composer's crawl (%s) and its round screen in the ceiling (%s); of 200 lines, %d put together from parts, the %d written ones all different before any came again; each voted on by five audiences, its verdict its approval's (%s)" % [
			band, big, made, distinct.size(), bad])


## From the Court's floor east of the Composer's gallery, the player looks up at the round screen: the line is written in
## the air in front of them and in the log under the Composer's name; looking away and back, not again.
func _looked_up() -> void:
	var f := PropFeed.of(t.thing("composer"))
	if f == null:
		t.say(false, "the Composer has its feed")
		return
	t.go(Vector2i(39, 15))
	pl.rotation.y = deg_to_rad(90.0)                 # facing west, at the Composer
	pl.pitch = 0.0
	await t.frames(10)
	var down: bool = not f.looked_at()
	var before: int = f.spoken
	var logged: int = Game.run_log.entries.size()
	var dome := (f.pr.inst.get_node("Dome") as Node3D).global_position
	var eye: Vector3 = pl.cam.global_position
	pl.pitch = atan2(dome.y - eye.y, Vector2(dome.x - eye.x, dome.z - eye.z).length())
	await t.frames(6)
	var up: bool = f.looked_at()
	var air := f.in_the_air()
	var said: Array = Game.run_log.entries.slice(logged).filter(func(en: Dictionary) -> bool: return str(en.get("kind", "")) == "said")
	var named: bool = said.size() == 1 and str(said[0].get("text", "")) == f.line and str(said[0].get("who", "")) == str(f.words.get("speaker", "-"))
	pl.pitch = 0.0
	await t.frames(6)
	pl.pitch = atan2(dome.y - eye.y, Vector2(dome.x - eye.x, dome.z - eye.z).length())
	await t.frames(6)
	var once: bool = f.spoken == before + 1
	pl.pitch = 0.0
	t.say(down and up and air == f.line and air != "" and named and once,
		"looked up at, the Composer's round screen writes its line in the air (%s) and in the log under its name (%s), once (%s): %s" % [
			air != "", named, once, f.line])


## The Factory stopped (robotorium_a_play.gd): the feed is halted.
func after_play() -> void:
	var f := PropFeed.of(t.thing("composer"))
	await t.frames(3)
	t.say(f != null and Game.has_flag("rt_a_factory_stopped") and f.halted() and f.line == str(f.words.get("halted_line", "-")),
		"the Factory stopped, the Composer's feed is halted and says so (%s)" % (f.line if f != null else "no feed"))
