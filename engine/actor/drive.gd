extends RefCounted
## ActorDrive - how a monster moves its own body over the floor or through the air: the one mover (the monster AI
## review, 12 Dec, recommendation 1). Whatever it is doing says only which way it means to go and how fast: hunting
## (ActorLocomotion.hunt, the way from ActorWay), going somewhere or following a route (ActorLocomotion.go and follow:
## a search, a beat, a thief, a bait, keeping aloof, off duty), pottering near home, dancing, standing. This does the
## rest, in the same order every time:
##   1. out of its station by the front first (a station has walls);
##   2. round furniture in its way (ActorSteer), on foot;
##   3. its speed: slower in water, or its own swimming speed; in darts with dead stops between if it scuttles ("gait"),
##      weaving too when hunting;
##   4. its velocity eased toward that as a whole, at its "accel". (It was eased one axis at a time, which from still
##      set it off along a diagonal whatever way it meant: Staff Only's drone, 12 Dec, looked for traps that way.)
##   5. traps (ActorWary): a flyer goes over, under or round one that would hurt it, or waits; a climber on the floor
##      goes round one, or, hunting, up the wall beside it and over on the ceiling (Eric, 12 Dec: "It has the ability to
##      go around / over them, and should use it"); a walker that is calm, at home, knows where its traps are and does
##      not step into one. A walker hunting or searching does not see one coming;
##   6. falling, or a flyer keeping its height over the floor under it (or rising to `over`: a target on a floor above);
##   7. the slide (ActorPace.slide: as far as the time since it last thought), and whether that got it anywhere
##      (ActorSteer.track);
##   8. facing: the way it is going, or `face` (its target, a partner), or `rest` when it is standing; and its clip:
##      walking or running at its pace, or standing.
## Before, each of these had a mover of its own, and only the hunt's looked for traps: a flyer walking its beat,
## searching or going to a bait flew into a laser with no way round it every time (the Proving Ground, 12 Dec).
## Leaps, charges, latches, walls and ceilings move the body their own ways (ActorAttacks, ActorMoves, ActorClimb);
## they ease their speed with ease_to() too.
class_name ActorDrive

const STEER := 1                   # round furniture (on foot)
const WEAVE := 2                   # a scuttler weaves (hunting, not yet close)
const HUNT := 4                    # hunting: a climber may take to the walls to get over a trap
const CLIP_WALK := 0               # walking or running at its pace, standing when it is not moving
const CLIP_IDLE := 1               # its idle clip whatever it does (a dance)
const CLIP_KEEP := 2               # leave its clip alone (an attack has it)
const MOVING := 0.4                # m/s: slower than this it is standing (it faces `rest`, it plays idle)
const HOVER_RATE := 3.0            # metres a second a flyer rises or sinks to keep over the floor under it

var a: Actor
var d: Dictionary


func _init(actor: Actor) -> void:
	a = actor
	d = actor.d


## One step of moving: `want` the way it means to go (its length is ignored; zero to stop), at `speed` m/s, its
## velocity eased toward that at `accel` m/s². `how` says which of STEER, WEAVE and HUNT apply. `face`: always face
## that way; `rest`: face that way when standing; else it faces the way it goes, turning at `turn`.
func toward(dt: float, want: Vector3, speed: float, accel: float, how: int, face := Vector3.ZERO, rest := Vector3.ZERO,
		turn := 6.0, clip := CLIP_WALK, over := -INF) -> void:
	var mv := a.move
	var dir := mv.out_of_station(Vector3(want.x, 0, want.z))
	dir = dir.normalized() if dir.length() > 0.01 else Vector3.ZERO
	if how & STEER:
		dir = mv.steer.steer(dir, dt)
	var sp := _speed(dt, speed, dir)
	if how & WEAVE and d.has("gait") and dir != Vector3.ZERO:
		var wv: float = d["gait"].get("weave", 0.0)
		dir = dir.rotated(Vector3.UP, sin(mv.gait_phase() * d["gait"].get("weave_rate", 9.0)) * wv)
	ease_to(a, dir * sp, accel, dt)
	_traps(dir, sp, how)
	mv.fall(dt)
	if mv.fly:
		a.velocity.y = hover_vy(over)
	a.pace.slide()
	mv.steer.track(dt, 0.0 if clip == CLIP_KEEP else (sp if dir != Vector3.ZERO else 0.0))
	_show(dt, face, rest, turn, clip)


## Slowing to a stop where it is, at `rate`, and standing (`move`: falling and sliding while it does).
func halt(dt: float, rate := 30.0, move := true, clip := CLIP_WALK) -> void:
	ease_to(a, Vector3.ZERO, rate, dt)
	if move:
		a.move.fall(dt)
		if a.move.fly:
			a.velocity.y = hover_vy()
		a.pace.slide()
	if clip == CLIP_WALK:
		a.play("idle")


## Its speed along the ground eased toward `to` (its y ignored) by `rate` m/s² over `dt`: as a whole, so it turns
## and starts the way it means to. Every mover of the body eases with this.
static func ease_to(who: CharacterBody3D, to: Vector3, rate: float, dt: float) -> void:
	var h := Vector2(who.velocity.x, who.velocity.z).move_toward(Vector2(to.x, to.z), rate * dt)
	who.velocity.x = h.x
	who.velocity.z = h.y


## Its speed this step: in water slower (or its "swim" speed), in darts if it scuttles.
func _speed(dt: float, speed: float, dir: Vector3) -> float:
	var sp := speed
	if a.move.wet:
		sp = float(d["swim"].get("speed", speed)) * (speed / maxf(0.01, float(d.get("speed", 4.0)))) if d.has("swim") else speed * 0.6
	if dir != Vector3.ZERO:
		sp *= a.move.gait_factor(dt)
	return sp


## A trap ahead (step 5): ActorWary for a flyer or a climber on the floor; a calm walker stops short of one.
func _traps(dir: Vector3, speed: float, how: int) -> void:
	if a.wary != null:
		if a.move.fly:
			a.wary.fly(dir, speed)
		elif a.surf == 0:
			a.wary.walk(dir, speed, how & HUNT != 0)
	elif not a.awake and a.move.into_trap(dir):
		a.velocity.x = 0.0
		a.velocity.z = 0.0


## A flyer keeps its hover over whatever floor is under it: off a balcony's edge it sinks to the floor below, up a ramp
## it rises with it, at no more than HOVER_RATE metres a second; going up through the air to a target on a floor
## above (ActorWay.air_height), it rises to `over`. (Its body rides at "center" above its origin, so the origin is where
## its floor is; ActorWary's lift raises it over a trap.)
func hover_vy(over := -INF) -> float:
	var ground: float = maxf(a.level.floor_y(a.global_position), over) + (a.wary.lift if a.wary else 0.0)
	var gap: float = ground - a.global_position.y
	if absf(gap) < 0.02:
		return 0.0
	return clampf(gap * 4.0, -HOVER_RATE, HOVER_RATE)


## Facing and its clip (step 8).
func _show(dt: float, face: Vector3, rest: Vector3, turn: float, clip: int) -> void:
	var hv := Vector3(a.velocity.x, 0, a.velocity.z)
	if face != Vector3.ZERO:
		a.move.turn_to(face, dt, turn)
	elif hv.length() > MOVING:
		a.move.turn_to(hv, dt, turn)
	elif rest != Vector3.ZERO:
		a.move.turn_to(rest, dt, turn * 0.75)
	if clip == CLIP_IDLE:
		a.play("idle")
	elif clip == CLIP_WALK:
		if hv.length() > MOVING:
			walk_clip(hv)
		else:
			a.play("idle")


## Walking: the walk clip at the pace it is going, and its feet if they are heavy; going faster than its "run"'s
## `above` (m/s), its run clip, at `rate` (SPEC 3.2).
func walk_clip(hv: Vector3) -> void:
	var rn: Dictionary = d.get("run", {})
	if not rn.is_empty() and hv.length() > float(rn.get("above", 3.0)) \
			and a.play("run", hv.length() / max(0.1, d.get("speed", 4.0)) * float(rn.get("rate", 1.0))):
		return
	a.play("walk", clamp(hv.length() / max(0.1, d.get("speed", 4.0)), 0.5, 1.5) * d.get("walk_rate", 1.0))
	if a.looks:
		a.looks.footfall()
