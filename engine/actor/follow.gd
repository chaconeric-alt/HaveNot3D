extends Node
## ActorFollow - an ally that follows the player (an actor entry's "follow", or the "follow" effect in play; the design
## doc's "4-5 Landing Zone 2 and Concourse B", section 15: the Spa's eight freed Virtuous):
##   "follow": {"keep": 3.0, "leash": 14, "lost": 2.0, "says": {"open": [..], "come": [..], "wait": [..], "stuck": [..]}}
## Following, it keeps to a place of its own in a ring behind the player (the level's followers share the ring out in
## the order they were made, the nearer places first), walking when near and running when it has fallen behind; at
## its place it stands and faces the way the player faces, and moves again only once its place has moved off. It
## fights the player's enemies and its own side's (ActorFoes), but none farther than `leash` metres from the player,
## and it lets go of one it has not seen for `lost` seconds: it never wanders off to search, it comes back. Told to
## wait (E opens its panel), it stands where it was told and fights what comes within `leash` of that spot. One that
## cannot get any nearer to the player for STALL seconds stops where it is, says so ("stuck") and waits.
## One with no attacks (a pet) fights nothing; it only follows. It never fights the player or another follower; the player's shots and blasts do it no harm, and the player walks
## through it. Travel leaves it behind: the level remembers it where it stood, following or waiting (Actor.remember),
## and one that was following comes to find the player when they are back. On the map it is a green dot.
## "actor.following" ({"key", "on"}) goes on the bus when it starts following or is told to wait. SPEC.md 5.20.
class_name ActorFollow

const SETTLE := 1.0               # metres from its place: there
const DRIFT := 2.2                # metres its place must move off before it moves again
const RUN_PAST := 5.0             # metres past `keep` from the player: it runs
const WALK := 0.7                 # of its speed, catching up a little; running: all of it
const STALL := 10.0               # seconds getting no nearer to a player far off before it gives up and waits
const ANGLES := [0.0, -32.0, 32.0, -64.0, 64.0, -96.0, 96.0, 180.0]      # degrees off straight behind, the nearer first

var a: Actor
var f: Dictionary
var following := true
var wait_at := Vector3.ZERO
var wait_face := 0.0
var _settled := false
var _best := INF                  # the nearest it has been to the player lately (stuck: STALL)
var _stall := 0.0
var _with: Node = null            # the player it lets walk through it


## Make `actor` a follower (or tell one already following): `spec` its entry's "follow" (or true), `on` following now.
static func make(actor: Actor, spec: Variant, on := true) -> ActorFollow:
	if actor.dead:
		return null
	if actor.follower == null:
		var fl := ActorFollow.new()
		fl.f = spec if spec is Dictionary else {}
		actor.follower = actor.add_part(fl)
	if on:
		actor.follower.follow_me(false)
	else:
		actor.follower.wait_here(false)
	return actor.follower


func setup(actor: Actor) -> void:
	a = actor
	if a.off_duty and a.od != null:                # off duty, it was about its own doings: now it is about the player
		a.off_duty = false
		a.od.stop()
	wait_at = a.global_position
	a.add_to_group("usable")                      # E: its panel
	Factions.note_ally()                           # the player's enemies fight it too (ActorFoes)
	ActorFoes.ensure(a)
	ActorFoes.refresh.call_deferred(a.level)


## No longer a follower (the "follow" effect's "stop"): it goes about its own business again.
func stop() -> void:
	_pass_through(false)
	a.follower = null
	if a.talker == null and not a.off_duty:
		a.remove_from_group("usable")
	Events.emit("actor.following", {"key": a.level.key_of(a), "on": false, "stop": true})
	queue_free()


## The player walks through it (and it through the player): eight of them do not box the player into a corridor.
func _pass_through(on: bool) -> void:
	var pl: Node = Game.player
	if pl == null or not is_instance_valid(pl) or not pl is PhysicsBody3D:
		return
	if on:
		a.add_collision_exception_with(pl)
		(pl as PhysicsBody3D).add_collision_exception_with(a)
		_with = pl
	else:
		a.remove_collision_exception_with(pl)
		(pl as PhysicsBody3D).remove_collision_exception_with(a)


func follow_me(say := true) -> void:
	following = true
	_settled = false
	_reset_stall()
	if say:
		_say("come")
	Events.emit("actor.following", {"key": a.level.key_of(a), "on": true})


func wait_here(say := true) -> void:
	following = false
	_settled = false
	wait_at = a.global_position
	wait_face = a.rotation.y
	if say:
		_say("wait")
	Events.emit("actor.following", {"key": a.level.key_of(a), "on": false})


## On its way somewhere, not stood at its place.
func moving() -> bool:
	return not _settled


## Where it fights from: the player while following, its spot while waiting.
func anchor() -> Vector3:
	var pl: Node3D = Game.player as Node3D
	return pl.global_position if following and pl != null and is_instance_valid(pl) else wait_at


## May it take on `o`? Only what is within its leash of where it fights from.
func may_fight(o: Node3D) -> bool:
	return o.global_position.distance_to(anchor()) <= float(f.get("leash", 14.0))


func lost_after() -> float:
	return float(f.get("lost", 2.0))


# ------------------------------------------------------------------ each tick (ActorActivities "following")
func tick(dt: float) -> void:
	var pl: Player = Game.player as Player
	if pl != _with and pl != null and is_instance_valid(pl):
		_pass_through(true)                          # (a player made again: a save come back to, travel)
	if not following or pl == null or not is_instance_valid(pl) or pl.dead:
		_to_place(dt, wait_at, wait_face, 0.6)
		return
	var place := ActorFollow.place(a, pl, float(f.get("keep", 3.0)))
	var from_pl := Vector2(pl.global_position.x - a.global_position.x, pl.global_position.z - a.global_position.z).length()
	_watch_stall(dt, from_pl)
	var pace := 1.0 if from_pl > float(f.get("keep", 3.0)) + RUN_PAST else WALK
	_to_place(dt, place, pl.rotation.y, pace)


func _to_place(dt: float, place: Vector3, face: float, pace: float) -> void:
	var off := Vector2(place.x - a.global_position.x, place.z - a.global_position.z).length()
	if _settled and off > DRIFT:
		_settled = false
	elif not _settled and off < SETTLE:
		_settled = true
	if _settled:
		a.move.stand(dt)
		a.rotation.y = lerp_angle(a.rotation.y, face, clampf(dt * 3.0, 0.0, 1.0))
		a.play("idle")
		return
	a.move.go(dt, place, pace)


## Getting no nearer to a player far off for STALL seconds: it stops, says so, and waits there.
func _watch_stall(dt: float, from_pl: float) -> void:
	if from_pl < float(f.get("keep", 3.0)) + RUN_PAST * 2.0:
		_reset_stall()                               # near: nothing to get nearer to
		return
	if from_pl < _best - 1.0:
		_best = from_pl                              # nearer than it has been: the clock starts again
		_stall = 0.0
		return
	_stall += dt
	if _stall > STALL:
		wait_here(false)
		_say("stuck")


func _reset_stall() -> void:
	_best = INF
	_stall = 0.0


## Its place in the ring behind `pl`: its turn among the level's followers that are following says which; a place
## behind a wall from the player, or not open to stand in, is drawn in toward the player until it is.
static func place(actor: Actor, pl: Player, keep: float) -> Vector3:
	var lv: Level = actor.level
	var k := 0
	for o in lv.actors:
		if o == actor:
			break
		if is_instance_valid(o) and not o.dead and o.follower != null and o.follower.following:
			k += 1
	var back := pl.global_transform.basis.z
	back = Vector3(back.x, 0, back.z).normalized() if Vector3(back.x, 0, back.z).length() > 0.01 else Vector3(0, 0, 1)
	var dir := back.rotated(Vector3.UP, deg_to_rad(float(ANGLES[k % ANGLES.size()])))
	var r := keep + 1.4 * floorf(float(k) / ANGLES.size())
	var eye := pl.global_position + Vector3(0, 1.0, 0)
	for i in 4:
		var p: Vector3 = pl.global_position + dir * r
		var c := lv.cell_of(p)
		if lv.open_s(c.x, c.y, lv.floor_of(pl.global_position)) and lv.los(eye, p + Vector3(0, 1.0, 0)):
			return p
		r *= 0.55
	return pl.global_position + back * 0.8


# ------------------------------------------------------------------ talking to it (E)
func prompt() -> String:
	return ActorFollow.word("follow_prompt", "Talk to %s") % a.display_name()


func talk() -> void:
	var lines: Variant = Words.fill(f.get("says", {}).get("open", []))
	var text: String = Words.text(lines[a.rng.randi() % lines.size()]) if lines is Array and not lines.is_empty() \
		else ActorFollow.word("follow_open", "It looks to you for what to do.")
	var opts: Array = []
	if following:
		opts.append({"label": ActorFollow.word("follow_wait", "Wait here"), "call": "wait_here", "close": true})
	else:
		opts.append({"label": ActorFollow.word("follow_come", "Follow me"), "call": "follow_me", "close": true})
	opts.append({"label": ActorFollow.word("follow_all_wait", "Everyone: wait here"), "call": "all_wait", "close": true})
	opts.append({"label": ActorFollow.word("follow_all_come", "Everyone: follow me"), "call": "all_follow", "close": true})
	var kick := ActorFollow.word("follow_kicker_on" if following else "follow_kicker_wait", "FOLLOWING" if following else "WAITING")
	Game.interaction.forget_used(a)
	Game.hud.open_panel(a, {"kicker": kick, "title": a.display_name(), "text": text, "options": opts})


## Every follower in the level (alive) follows, or waits where it stands.
static func everyone(lv: Level, on: bool) -> void:
	for o in lv.actors:
		if is_instance_valid(o) and not o.dead and o.follower != null:
			if on:
				o.follower.follow_me(false)
			else:
				o.follower.wait_here(false)


func _say(kind: String) -> void:
	var lines: Variant = Words.fill(f.get("says", {}).get(kind, []))
	if lines is Array and not lines.is_empty():
		a.speak(Words.text(lines[a.rng.randi() % lines.size()]), Color(0.6, 1.0, 0.7), 2.2)


## The game's words for it (game.json "words"), else these.
static func word(key: String, fallback: String) -> String:
	return str(LM.game.get("words", {}).get(key, fallback))


# ------------------------------------------------------------------ the level's memory (Actor.remember, recall)
func remember() -> Dictionary:
	return {"spec": f, "on": following, "at": [wait_at.x, wait_at.y, wait_at.z], "face": wait_face}


static func recall(actor: Actor, r: Dictionary) -> void:
	var fl := ActorFollow.make(actor, r.get("spec", {}), bool(r.get("on", true)))
	if fl != null and not fl.following:
		var at: Array = r.get("at", [])
		if at.size() == 3:
			fl.wait_at = Vector3(float(at[0]), float(at[1]), float(at[2]))
		fl.wait_face = float(r.get("face", 0.0))
