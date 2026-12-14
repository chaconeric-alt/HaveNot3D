class_name Afflictions
extends Node3D
## Afflictions - what a hit leaves behind: burning, lingering poison, being stunned (SPEC.md 5.23). A hit whose info
## carries "afflict" ({"burn": 3, "stun": 1.0}: kinds and seconds) gives whoever it hurt those afflictions, each for
## the longer of what it had left and what this gives. The kinds are the game's ("afflictions" in game.json):
##   {"burn": {"name": "Burning", "dps": 5, "kind": "fire", "color": [1.0, 0.5, 0.1], "text": "You're on fire!"},
##    "stun": {"name": "Stunned", "stun": true, "color": [1.0, 0.9, 0.4], "text": "Stunned!"}}
## One with "dps" hurts that much a second, of its "kind" (a body that takes none of that kind is not afflicted by it);
## one with "stun" stops a monster acting (its stun) and the player moving and shooting while it lasts; one with "slow"
## (0.4) holds the player's walking to that share of its speed while it lasts. Each shows on
## the body as sparks of its colour; the player is told its "text" when it starts. Added to a body the first time it
## is afflicted (engine/player.gd, engine/actor/actor_core.gd call on_hurt).
## A kind may also change things while it lasts, take a slot, lock it, end when hurt, set a flag and leave another
## behind: Port Liberty's chemicals (Conditions, engine/conditions.gd). Nothing counts down in a safe place (the bunker).

const TICK := 0.25

var who: Node3D
var left: Dictionary = {}         # kind -> seconds left
var _t := 0.0
var _fx: Dictionary = {}          # kind -> CPUParticles3D
var _locks: Dictionary = {}       # slot -> seconds before another of it can be given (Conditions: a kind's "lock")


## A hit landed: what ends when its body is hurt ends ("fragile"), and the hit's afflictions (if any) are given to
## whoever it hurt.
static func on_hurt(body: Node3D, info: Dictionary) -> void:
	if not "afflictions" in body:
		return
	if body.afflictions != null:
		body.afflictions.broken()
	var af: Variant = info.get("afflict")
	if not af is Dictionary or af.is_empty():
		return
	var kinds: Dictionary = LM.game.get("afflictions", {})
	for k in af:
		if not kinds.has(k):
			continue
		var takes: Dictionary = body.d.get("takes", {}) if "d" in body and body.d is Dictionary else {}
		if kinds[k].has("kind") and DamageTypes.taken(takes, str(kinds[k]["kind"])) <= 0.0:
			continue                                 # nothing that kind of hurt touches it touches it this way either
		Afflictions.of(body).give(str(k), float(af[k]))


## The body's Afflictions node, made the first time it is asked for.
static func of(body: Node3D) -> Afflictions:
	if body.afflictions == null:
		var n := Afflictions.new()
		n.who = body
		n.name = "Afflictions"
		body.add_child(n)
		body.afflictions = n
	return body.afflictions


## That affliction, for that long (or for what it had left, if longer). A stun lasts as long as its body's conditions
## let it (their `stun`: 0, not at all).
func give(kind: String, secs: float) -> void:
	var def: Dictionary = LM.game.get("afflictions", {}).get(kind, {})
	if def.get("stun", false):
		secs *= Conditions.mul(who, "stun")
	if secs <= 0.0:
		return
	var was: float = left.get(kind, 0.0)
	left[kind] = maxf(was, secs)
	if was <= 0.0 and who == Game.player and def.has("text"):
		Game.say(str(def["text"]), "warn")
	if was <= 0.0 and def.has("flag"):
		Game.set_flag(str(def["flag"]))
	if def.get("stun", false) and who is Actor:
		(who as Actor).stun = maxf((who as Actor).stun, secs)
	if def.has("color"):
		if not _fx.has(kind):
			_fx[kind] = _sparks(LM.col(def.get("color"), Color(1, 0.6, 0.2)))
		(_fx[kind] as CPUParticles3D).emitting = true
	if who == Game.player:
		Game.changed.emit()


## It ends now: its sparks go out, its flag comes down, and (`after`) what it leaves behind (`then`) is given.
func end(kind: String, after := true) -> void:
	if left.get(kind, 0.0) <= 0.0:
		return
	left[kind] = 0.0
	var def: Dictionary = LM.game.get("afflictions", {}).get(kind, {})
	if _fx.has(kind):
		(_fx[kind] as CPUParticles3D).emitting = false
	if def.has("flag"):
		State.flags_for(str(def["flag"])).erase(str(def["flag"]))
	if def.get("stun", false) and who is Actor:
		(who as Actor).stun = 0.0
	if after and def.get("then") is Dictionary:
		for k in def["then"]:
			Conditions.give(who, str(k), float(def["then"][k]))
	if who == Game.player:
		Game.changed.emit()


## Its body was hurt: what is "fragile" ends.
func broken() -> void:
	for k in left.keys():
		if has(k) and LM.game.get("afflictions", {}).get(k, {}).get("fragile", false):
			end(k, false)


## Nothing else of that slot can be given for that long.
func lock_slot(slot: String, secs: float) -> void:
	_locks[slot] = maxf(float(_locks.get(slot, 0.0)), secs)


func locked(slot: String) -> bool:
	return float(_locks.get(slot, 0.0)) > 0.0


## Every slot free again (the `clear` effect, ending everything).
func unlock() -> void:
	_locks.clear()


func has(kind: String) -> bool:
	return left.get(kind, 0.0) > 0.0


## How fast it may move now: the least of its "slow" afflictions (0.4: at 40%, the Asylum's restraint foam), 1 with
## none, times its conditions' `speed`.
func speed_factor() -> float:
	var f := 1.0
	for k in left:
		if left[k] > 0.0:
			f = minf(f, float(LM.game.get("afflictions", {}).get(k, {}).get("slow", 1.0)))
	return f * Conditions.mul(who, "speed")


## Stunned now: it can neither move nor shoot.
func stunned() -> bool:
	for k in left:
		if left[k] > 0.0 and LM.game.get("afflictions", {}).get(k, {}).get("stun", false):
			return true
	return false


func _physics_process(dt: float) -> void:
	if not is_instance_valid(who) or who.dead:
		for k in _fx:
			(_fx[k] as CPUParticles3D).emitting = false
		return
	if who.has_method("safe") and who.safe():       # at home nothing counts down
		return
	if who == Game.player:                           # the player's own time: a slowed world (a condition's "time") does not slow it
		dt = Afflictions.slow_world(who, dt)
	_t += dt
	var due := _t >= TICK
	if due:
		_t -= TICK
	for s in _locks.keys():
		_locks[s] = maxf(0.0, float(_locks[s]) - dt)
	var kinds: Dictionary = LM.game.get("afflictions", {})
	var tick := false                                # a second gone off something the HUD counts down
	for k in left.keys():
		if left[k] <= 0.0:
			continue
		var was := ceili(left[k])
		left[k] -= dt
		tick = tick or (ceili(left[k]) != was and kinds.get(k, {}).has("mods"))
		if left[k] <= 0.0:
			left[k] = 0.001                          # so that end() sees it as still on
			end(k)
			continue
		var dps := float(kinds.get(k, {}).get("dps", 0.0))
		if due and dps > 0.0:
			who.hurt(dps * TICK, {"type": str(kinds[k].get("kind", "")), "affliction": k})
		var regen := float(kinds.get(k, {}).get("mods", {}).get("regen", 0.0))
		if regen > 0.0 and "hp" in who and "max_hp" in who:
			who.hp = minf(who.max_hp, who.hp + regen * dt)
			tick = tick or due
	if tick and who == Game.player:
		Game.changed.emit()


## A condition's "time" mod on the player slows the world (Engine.time_scale: Port Liberty's Bullet Time Blue); the
## player's own conditions count down in the player's time, so it lasts its seconds as the player lives them. The
## world comes back to its pace as the condition ends, or as the player goes (a level left, a death).
static func slow_world(pl: Node, dt: float) -> float:
	var ts := clampf(Conditions.mul(pl, "time"), 0.1, 1.0)
	if not is_equal_approx(Engine.time_scale, ts):
		Engine.time_scale = ts
	return dt / ts


func _exit_tree() -> void:
	if who == Game.player and not is_equal_approx(Engine.time_scale, 1.0):
		Engine.time_scale = 1.0


func _sparks(c: Color) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.amount = 16
	p.lifetime = 0.6
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	p.emission_sphere_radius = 0.45
	p.direction = Vector3.UP
	p.initial_velocity_min = 0.6
	p.initial_velocity_max = 1.6
	p.gravity = Vector3(0, 1.5, 0)
	var q := QuadMesh.new()
	q.size = Vector2(0.12, 0.12)
	q.material = Fx.glow_mat(c, 2.0)
	p.mesh = q
	p.position.y = 0.9
	add_child(p)
	return p
