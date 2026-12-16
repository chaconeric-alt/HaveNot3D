extends Node
## PlayerWeapons - what the player carries and fires: the weapons (ids into defs/weapons), ammo by kind, the one in
## hand and its model in the camera's hand, its kick (recoil, and the view's climb), and firing: hitscan rays or
## projectiles, with spread, pellets and fall-off as the weapon's def says, or a blow (PlayerMelee). A gun with a
## magazine fires from it and reloads (PlayerMagazines). A shot is heard by every actor in the level. The hands can be
## empty (`current` -1: a gun put in the pack with B, PlayerStow, which also takes one out of the hands), the guns
## still ready on the wheel; `in_hand()` is the gun drawn, "" for none.
class_name PlayerWeapons

const NOISE := 30.0              # metres a shot carries, for a weapon whose def does not say (its "noise"; 0 is silent)
const MAX_CLIMB := 20.0          # degrees the view can climb with a burst: past it, the gun climbs no further
var pl: Player
var weapons: Array = []
var ammo: Dictionary = {}
var current := 0                  # the gun drawn, an index into `weapons`; -1, the hands empty
var recoil := 0.0
var climb := 0.0                  # radians the view has climbed with the last shots (a weapon's `climb`), sinking back
var mags: PlayerMagazines         # the rounds loaded in each gun with a magazine, and reloading
var fit: PlayerFittings           # box magazines fitted, guns carried as pairs: every gun is read through it
var trigger := PlayerTrigger.new()  # bursts, spinning up, a charged shot (Q)
var melee: PlayerMelee            # a weapon swung (its def's `melee`): the hand raised and brought through, the blow
var steadying := false            # the aim key held on a gun that steadies rather than zooms (`aim`: "steady")
var _shot_mul := 1.0              # the shot going: a charged shot's damage times
var _alt_cool := 0.0              # the mount's wait (`alt`), apart from the gun's
var _vm: Node3D                   # the model in hand
var _vm2: Node3D                  # and the other hand's, a pair
var _cool := 0.0
var _sway := Vector2.ZERO
var _switch := 0.0
var _fire_held := false


func setup(player: Player) -> void:
	pl = player
	for k in LM.defs.get("ammo", {}):
		ammo[k] = 0
	for k in pl.cfg.get("ammo", {}):
		ammo[k] = int(pl.cfg["ammo"][k])
	for wid in pl.cfg.get("weapons", []):
		weapons.append(wid)
	fit = PlayerFittings.new(pl.cfg.get("fitted", {}), pl.cfg.get("pairs", []))
	mags = PlayerMagazines.new(self, pl.cfg.get("mags", {}))
	melee = PlayerMelee.new(pl)
	equip(0)


## Carry these weapons, with this much of each ammunition, in place of what was carried (the bunker's rack changed):
## the magazines empty again, and the first is drawn; with none, the hand is empty.
func carry(ws: Array, am: Dictionary) -> void:
	weapons = ws.duplicate()
	for k in am:
		ammo[k] = int(am[k])
	mags.loaded = {}
	current = 0
	if weapons.is_empty():
		disarm()
	else:
		equip(0)


func weapon() -> Dictionary:
	if in_hand() == "":
		return {}
	return fit.def_of(weapons[current])


## The gun drawn, "" with the hands empty.
func in_hand() -> String:
	return str(weapons[current]) if current >= 0 and current < weapons.size() else ""


## Draw the i-th gun ready; below 0, or none ready, the hands are left empty.
func equip(i: int) -> void:
	if weapons.is_empty() or i < 0:
		disarm()
		return
	current = clampi(i, 0, weapons.size() - 1)
	mags.stop()
	trigger.stop()
	if PlayerMagazines.has_mag(weapon()):
		mags.shots(weapons[current], weapon())      # a gun drawn for the first time comes loaded
	for m in [_vm, _vm2]:
		if m:
			m.queue_free()
	var w := weapon()
	_vm = PlayerHandModel.make(pl, w, Vector3.ZERO)
	_vm2 = PlayerHandModel.make(pl, w, Vector3(-2.0 * LM.vec(w.get("hold"), Vector3(0.26, 0, 0)).x, 0, 0)) if w.get("pair", false) else null   # a pair: the other hand's
	_switch = 1.0
	Game.changed.emit()


## The hands empty (a gun put in the pack, the last one laid down): nothing drawn; the wheel or 1 to 9 draws one again.
func disarm() -> void:
	current = -1
	mags.stop()
	trigger.stop()
	for m in [_vm, _vm2]:
		if m:
			m.queue_free()
	_vm = null
	_vm2 = null
	Game.changed.emit()


## A gun taken ready (found, or out of the pack), at place `at` on the wheel (the end if -1), and drawn; `with_ammo`,
## the ammunition found with it (its def's `pickup_ammo`). One already ready gives its ammunition, or makes a pair.
func give_weapon(id: String, at := -1, with_ammo := true) -> void:
	if id == "" or weapons.has(id):
		var w := LM.get_def("weapons", id)
		if id != "" and fit.pair(id):                # the same one-handed gun again, and Two Guns: a pair
			Game.say(str(LM.game.get("words", {}).get("paired", "%s: a pair now, one in each hand.")) % str(w.get("name", id)), "key")
			if in_hand() == id:
				equip(current)
		if w.has("ammo") and w["ammo"] != null and with_ammo:
			add_ammo(w["ammo"], int(w.get("pickup_ammo", 10)))
		return
	var i := weapons.size() if at < 0 or at > weapons.size() else at
	weapons.insert(i, id)
	var w2 := LM.get_def("weapons", id)
	if w2.get("ammo") != null and with_ammo:
		add_ammo(w2["ammo"], int(w2.get("pickup_ammo", 10)))
	equip(i)


## Something takes ammunition from the gun in hand (a latcher's theft): up to n of its kind, none if it takes none.
func spend_ammo(n: int) -> void:
	var kind: Variant = weapon().get("ammo") if not weapons.is_empty() else null
	if kind != null:
		ammo[kind] = maxi(0, int(ammo.get(kind, 0)) - n)
		Game.changed.emit()


func add_ammo(kind: String, n: int) -> bool:
	var mx := Carrying.ammo_max(kind, pl.gear)
	if ammo.get(kind, 0) >= mx:
		return false
	ammo[kind] = min(mx, ammo.get(kind, 0) + n)
	Game.changed.emit()
	return true


## The rounds of each kind held: carried, and loaded in each gun's magazine. What comes home (Profile.bank_ammo).
func rounds_held() -> Dictionary:
	var out := ammo.duplicate()
	for wid in mags.loaded:
		var w := LM.get_def("weapons", wid)
		if w.get("ammo") != null:
			out[w["ammo"]] = int(out.get(w["ammo"], 0)) + int(mags.loaded[wid]) * int(w.get("per_shot", 1))
	return out


## The gun has cooled down from its last shot, and is not in the middle of a reload it cannot fire through.
func cooled() -> bool:
	if _cool > 0.0:
		return false
	var w := weapon()
	return not (PlayerMagazines.has_mag(w) and mags.reloading(in_hand()) and not mags.can_fire(in_hand(), w))


## R: reload the gun in hand, if it has a magazine with room in it and ammo to fill it.
func reload() -> bool:
	var w := weapon()
	return PlayerMagazines.has_mag(w) and mags.start(in_hand(), w)


## Shots in the magazine of the gun in hand; -1 for a gun without one.
func in_magazine() -> int:
	var w := weapon()
	return mags.shots(in_hand(), w) if PlayerMagazines.has_mag(w) else -1


## Is the gun in hand being reloaded?
func is_reloading() -> bool:
	return in_hand() != "" and mags.reloading(in_hand())


## How far the view is kicked up this frame, in radians: the last shot's kick and the climb of the shots before.
func view_kick() -> float:
	return recoil * 0.05 + climb


## The ammunition a gun uses: its own, and its mount's (`alt`); none for a gun of no ammunition.
static func ammo_kinds(wid: String) -> Array:
	var w := LM.get_def("weapons", wid)
	var out: Array = []
	for d in [w, LM.defs.get("weapons", {}).get(str(w.get("alt", "")), {})]:
		if d.get("ammo") != null and not out.has(d["ammo"]):
			out.append(d["ammo"])
	return out


## Does the aim key zoom this gun (the default), or steady it (`aim`: "steady": no zoom; the climb, recoil and kick
## held down by its `steady` share, two thirds if not said)?
func aim_zooms() -> bool:
	return str(weapon().get("aim", "zoom")) != "steady"


## Q: charge the gun in hand's next shot (`hot_shot`, PlayerTrigger). False if it cannot be.
func charge() -> bool:
	return in_hand() != "" and not pl.safe() and trigger.charge(in_hand(), weapon())


## The spread the next shot of `w` would have, in radians: wider with recoil, tighter with a laser's beam (PlayerSights);
## none but its drift for a weapon whose first shot flies true (`first_exact`, Doom's pistol) when the recoil has died
## away. Its drift (`drift`, as the character's Firearms leaves it) is always there.
func next_spread(w: Dictionary) -> float:
	var drift := pl.sights.drift(w) if pl.sights != null else 0.0        # the gun's own wander, which never settles
	if bool(w.get("first_exact", false)) and recoil < 0.05:
		return drift
	var share := pl.sights.spread_share(w) if pl.sights != null else 1.0   # a laser's beam: hip-fire tighter
	return deg_to_rad(w.get("spread", 1.0)) * (1.0 + minf(2.0, recoil + w.get("recoil", 0.5)) * 0.5) * share + drift


## The share of a hitscan shot's damage left at `d` metres: all of it to `falloff_from`, then less, down to
## 1 - `falloff` at its `range` (from the muzzle, if `falloff_from` is not given).
static func falloff_share(w: Dictionary, d: float) -> float:
	var fall: float = w.get("falloff", 0.0)
	if fall <= 0.0:
		return 1.0
	var from: float = w.get("falloff_from", 0.0)
	return 1.0 - fall * clamp((d - from) / (w.get("range", 80.0) - from), 0.0, 1.0)


## Shots a second it keeps up over a fight: its rate, less the time its reloads take. A magazine's worth of shots,
## then a reload, which starts as the last shot goes, so the last shot's wait between shots is part of it (shell by
## shell, a shell's loading for every shot).
static func sustained_rate(w: Dictionary) -> float:
	var rate: float = PlayerTrigger.held_rate(w)      # a burst's shots over the burst and its wait
	if not PlayerMagazines.has_mag(w):
		return rate
	var mag := float(w["mag"])
	var reload := float(w.get("reload", 1.5)) * (mag if bool(w.get("reload_each", false)) else 1.0)
	return mag / ((mag - 1.0) / rate + maxf(1.0 / rate, reload))


## The mouse moved: the gun lags behind the look a little.
func sway(rel: Vector2) -> void:
	_sway += rel * 0.0004


## The kick of the last shot dies away, and the view's climb sinks back, at the gun's `settle` (6 if not said: recoil
## a second, and degrees of climb a second). The camera reads them before the hand is placed.
func settle(dt: float) -> void:
	var rate: float = weapon().get("settle", 6.0)
	recoil = move_toward(recoil, 0.0, dt * rate)
	climb = move_toward(climb, 0.0, deg_to_rad(rate) * dt)


## One frame: place the gun in hand (sway, bob, the dip of switching, kick; out of the scope's view when zoomed),
## then fire if the trigger is held and the gun has cooled. Single-shot guns want the trigger let go between shots.
func step(dt: float, zoom: float, bob: float, pressing: bool) -> void:
	_sway = _sway.lerp(Vector2.ZERO, 8 * dt)
	_switch = move_toward(_switch, 0.0, dt * 4.0)
	var w := weapon()
	var hp_off := LM.vec(w.get("hold"), Vector3(0.26, -0.24, -0.5))
	if not w.is_empty():
		mags.tick(dt, in_hand(), w)
		trigger.tick(dt, in_hand(), w)
	var r := mags.pose()                             # reloading: the gun dips, tips and comes back
	pl.hold.position = melee.step(dt) + hp_off + Vector3(-_sway.x + cos(bob) * 0.012, _sway.y + abs(sin(bob)) * 0.014 - _switch * 0.4 - zoom * 0.5 - r * 0.16, recoil * 0.07)      # zoomed: the gun drops out of the scope's view
	pl.hold.visible = zoom < 0.85
	pl.hold.rotation = Vector3(0.05 + recoil * 0.22 - _switch * 0.8 - r * 0.55, 0.06 - _sway.x * 1.5, r * 0.45) + melee.turn
	_cool -= dt
	_alt_cool -= dt
	if not w.is_empty() and trigger.wants(dt, w, pressing and not pl.safe(), _fire_held, cooled()):
		fire(w)
	_fire_held = pressing


func muzzle_pos() -> Vector3:
	var w := weapon()
	var m := LM.vec(LM.model_meta(w.get("kit", pl.level.kit_id), w.get("model", "")).get("muzzle"), Vector3(0, 0.04, 0.5))
	if _vm:
		return _vm.global_transform * m
	return pl.cam.global_position


## Out of ammo: say so, and fall back to something that still fires (`change`).
func _empty(kind: String, change := true) -> void:
	LM.sound("empty")
	Game.say("Out of %s." % LM.defs.get("ammo", {}).get(kind, {}).get("name", kind), "warn")
	if not change:
		return
	_cool = 0.3
	for i in weapons.size():
		var o := fit.def_of(weapons[i])
		if o.get("ammo") == null or ammo.get(o["ammo"], 0) >= int(o.get("per_shot", 1)) or int(mags.loaded.get(weapons[i], 0)) > 0:
			equip(i)
			break


## V: fire the gun's mount (`alt`: another weapon's def, under this one: a grenade launcher), from its own ammunition,
## with a wait of its own. False if it has none, or cannot fire now.
func fire_alt() -> bool:
	var aid: Variant = weapon().get("alt")
	if aid == null or pl.safe() or _alt_cool > 0.0 or mags.reloading(in_hand()):
		return false
	var a := LM.get_def("weapons", str(aid))
	var cool := _cool
	var fired := fire(a, str(aid))
	_alt_cool = 1.0 / maxf(float(a.get("rate", 1.0)), 0.01)
	_cool = cool                                     # the gun itself is no slower for it
	return fired


func fire(w: Dictionary, wid := "") -> bool:
	if wid == "":
		wid = in_hand()
	if not _take_shot(w, wid):
		trigger.end_burst()
		return false
	var spread := next_spread(w)
	_cool = trigger.cooldown(w)
	_shot_mul = trigger.spend(wid, w)
	if w.has("melee"):                               # swung, not fired (PlayerMelee)
		return melee.swing(w, wid, _shot_mul)
	var held := 1.0 - (float(w.get("steady", 0.66)) if steadying else 0.0)       # steadied by the aim key
	recoil = min(2.0, recoil + w.get("recoil", 0.5) * held)
	climb = minf(climb + deg_to_rad(w.get("climb", 0.0)) * held, deg_to_rad(MAX_CLIMB))
	pl.shake(w.get("kick", 0.05) * held)
	var mz := muzzle_pos()
	var c := LM.col(w.get("color"), Color(1.0, 0.8, 0.4))
	Fx.flash(pl.level, mz, c, 3.0, 7.0, 0.07)
	LM.sound(w.get("sound", "shot"), null, -2.0, randf_range(0.95, 1.05))
	var cam := pl.cam
	var fwd := -cam.global_transform.basis.z
	for i in int(w.get("pellets", 1)):
		var dir := fwd.rotated(cam.global_transform.basis.y, pl.rng.randf_range(-spread, spread)).rotated(cam.global_transform.basis.x, pl.rng.randf_range(-spread, spread))
		dir = pl.sights.steer(w, cam.global_position, dir)      # a smart sight's lock
		if w.has("projectile"):
			_launch(w, mz, fwd, dir)
		else:
			_ray(w, mz, dir, c)
	pl.level.perception.noise(pl.global_position + Vector3(0, 1.4, 0), float(w.get("noise", NOISE)), "gunfire", pl)
	Events.emit("player.fired", {"weapon": wid, "loud": float(w.get("noise", NOISE)) > PlayerMelee.QUIET})
	Game.changed.emit()
	return true


## A shot's ammunition: from the magazine of a gun that has one (an empty one starts reloading instead, and a shot of a
## gun with nothing left to load says so), else from the ammo carried. False if no shot is fired.
func _take_shot(w: Dictionary, wid: String) -> bool:
	var kind: Variant = w.get("ammo")
	if PlayerMagazines.has_mag(w):
		if mags.can_fire(wid, w):
			mags.fire(wid)
			if mags.shots(wid, w) == 0:
				mags.start(wid, w)                   # the last round gone: it reloads by itself
			return true
		if not mags.start(wid, w) and not mags.reloading(wid):
			_empty(str(kind))
		return false
	var per: int = int(w.get("per_shot", 1))
	if kind != null:
		if ammo.get(kind, 0) < per:
			_empty(kind, wid == in_hand())                # a mount out of its ammunition leaves the gun in hand
			return false
		ammo[kind] -= per
	return true


func _launch(w: Dictionary, mz: Vector3, fwd: Vector3, dir: Vector3) -> void:
	# point blank, the muzzle can be inside what you're shooting: start the shot at the eye instead
	var eye := pl.cam.global_position
	var start := mz + fwd * 0.2
	var nq := PhysicsRayQueryParameters3D.create(eye, eye + fwd * 2.6, 1 | 4 | Level.GLASS)
	nq.exclude = [pl.get_rid()]
	if not pl.get_world_3d().direct_space_state.intersect_ray(nq).is_empty():
		start = eye + fwd * 0.05
	Projectile.launch(pl.level, w["projectile"], start, _aim_from_muzzle(start, dir), w.get("damage", 20.0) * Game.deal_scale() * _shot_mul, pl, true)


func _ray(w: Dictionary, mz: Vector3, dir: Vector3, c: Color) -> void:
	var from := pl.cam.global_position
	var to: Vector3 = from + dir * w.get("range", 80.0)
	var q := PhysicsRayQueryParameters3D.create(from, to, 1 | 4 | Level.GLASS)
	q.exclude = [pl.get_rid()]
	var hit := pl.get_world_3d().direct_space_state.intersect_ray(q)
	var end := to
	if not hit.is_empty():
		end = hit["position"]
		var col: Object = hit["collider"]
		if col and col.has_method("hurt"):
			var dmg: float = w.get("damage", 10.0) * Game.deal_scale() * _shot_mul
			dmg *= PlayerWeapons.falloff_share(w, from.distance_to(end))
			col.hurt(dmg, {"type": w.get("kind", "bullet"), "from": pl.global_position, "by": pl, "point": end})
		else:
			Fx.sparks(pl.level, end, Color(1.0, 0.75, 0.4), 5, 3.0, 0.3, 0.04)
	Fx.tracer(pl.level, mz, end, c, 0.015)


func _aim_from_muzzle(mz: Vector3, dir: Vector3) -> Vector3:
	# aim the shot at what the crosshair is on, not parallel to it
	var from := pl.cam.global_position
	var q := PhysicsRayQueryParameters3D.create(from, from + dir * 80.0, 1 | 4 | Level.GLASS)
	q.exclude = [pl.get_rid()]
	var hit := pl.get_world_3d().direct_space_state.intersect_ray(q)
	var target: Vector3 = hit["position"] if not hit.is_empty() else from + dir * 80.0
	return (target - mz).normalized()
