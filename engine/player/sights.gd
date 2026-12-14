extends Node3D
## PlayerSights - what a gun's sights add to the aim (the players' requests, 13 Dec, sent by Eric):
##   - drift (`drift`, degrees): a cone a shot wanders in that never settles, so the farther the shot the more it misses;
##     the character's Firearms skill narrows it (CharacterSheet "aim": a third a rank);
##   - a laser scope (`laser`: its colour): a thin beam from the muzzle to where a shot would land, and its dot, while
##     not aiming; hip-fire spread a third tighter. Monsters within DOT_SEEN metres of the dot that can see it notice
##     it, and go to look where it comes from (Eric: "Monsters should notice the dot");
##   - a smart sight (`smart`, degrees): aiming, T locks the monster nearest the cross hairs (within LOCK_CONE degrees,
##     in sight); a shot that would pass within `smart` degrees of it is turned onto it, while it lives and is in sight.
## PlayerWeapons asks it for a shot's spread (spread_share, drift) and where a shot goes (steer).
class_name PlayerSights

const DOT_SEEN := 3.0            # metres from the laser's dot a monster notices it
const DOT_EVERY := 15            # physics frames between looks for who notices the dot
const LOCK_CONE := 8.0           # degrees off the cross hairs a lock can be taken

var pl: Player
var locked: Actor = null         # what the smart sight has locked
var dot := Vector3.ZERO          # where the laser's dot is (when it shows)
var _beam: MeshInstance3D
var _spot: MeshInstance3D
var _frame := 0


func setup(player: Player) -> void:
	pl = player
	_beam = _part(CylinderMesh.new())
	(_beam.mesh as CylinderMesh).top_radius = 0.004
	(_beam.mesh as CylinderMesh).bottom_radius = 0.004
	(_beam.mesh as CylinderMesh).height = 1.0
	_spot = _part(SphereMesh.new())
	(_spot.mesh as SphereMesh).radius = 0.035
	(_spot.mesh as SphereMesh).height = 0.07


## The gun's drift, in radians, as the character's Firearms skill leaves it.
func drift(w: Dictionary) -> float:
	return PlayerSights.drift_for(w, CharacterSheet.current()) * Conditions.mul(pl, "drift")


## A gun's drift in a character's hands: its `drift`, less a share for what they have that gives `aim` (Firearms).
static func drift_for(w: Dictionary, c: Dictionary) -> float:
	return deg_to_rad(float(w.get("drift", 0.0))) * maxf(0.0, 1.0 - CharacterSheet.gives(c, "aim"))


## A shot's spread, times this: a laser's beam makes hip-fire a third tighter.
func spread_share(w: Dictionary) -> float:
	return 0.67 if laser_on(w) else 1.0


## The laser shows: the gun has one, and they are not aiming.
func laser_on(w: Dictionary) -> bool:
	return w.get("laser") != null and pl.zoom < 0.5 and not pl.dead


## Where a shot going `dir` from `from` goes: onto the locked monster, if it passes within the sight's `smart` degrees
## of it; else as it was.
func steer(w: Dictionary, from: Vector3, dir: Vector3) -> Vector3:
	if not _lock_holds() or w.get("smart") == null:
		return dir
	var h := pl.level.perception.shot_height(from, locked)      # the best of its body a shot from here can reach
	var to: Vector3 = (locked.global_position + Vector3(0, h, 0) - from).normalized() if h >= 0.0 else (locked.eye() - from).normalized()
	return to if dir.angle_to(to) <= deg_to_rad(float(w["smart"])) else dir


## T: lock the monster nearest the cross hairs, aiming a gun with a smart sight; T again lets it go. True if locked.
func lock() -> bool:
	var w := pl.weapon()
	if w.get("smart") == null or not pl.zooming or pl.safe():
		return false
	if locked != null:
		locked = null
		Game.say(_word("lock_off", "Lock released."), "info")
		return false
	var from := pl.cam.global_position
	var fwd := -pl.cam.global_transform.basis.z
	var best := deg_to_rad(LOCK_CONE)
	for a in pl.level.actors:
		if not is_instance_valid(a) or a.dead or a.off_duty:
			continue
		var ang := fwd.angle_to(a.eye() - from)
		if ang < best and pl.level.los(from, a.eye(), true):
			best = ang
			locked = a
	if locked != null:
		LM.sound("ping")
		Game.say(_word("lock_on", "Locked: %s.") % locked.display_name(), "good")
	Game.changed.emit()
	return locked != null


## Each frame: the beam and its dot drawn (or hidden), monsters near the dot noticing it now and then, and a lock lost.
func step() -> void:
	_frame += 1
	if locked != null and not _lock_holds():
		locked = null
		Game.say(_word("lock_lost", "Lock lost."), "warn")
		Game.changed.emit()
	var w := pl.weapon()
	var on := laser_on(w)
	_beam.visible = on
	_spot.visible = on
	if not on:
		return
	var from := pl.cam.global_position
	var fwd := -pl.cam.global_transform.basis.z
	var q := PhysicsRayQueryParameters3D.create(from, from + fwd * float(w.get("range", 80.0)), 1 | 4 | Level.GLASS)
	q.exclude = [pl.get_rid()]
	var hit := pl.get_world_3d().direct_space_state.intersect_ray(q)
	dot = hit["position"] if not hit.is_empty() else from + fwd * float(w.get("range", 80.0))
	var mz := pl.arms.muzzle_pos()
	var c := LM.col(w.get("laser"), Color(1.0, 0.15, 0.1))
	for m in [_beam, _spot]:
		(m.material_override as StandardMaterial3D).albedo_color = c
	_spot.global_position = dot
	var along := dot - mz                          # the beam's mesh stands along its own Y: turn Y onto the beam
	var d := along.normalized() if along.length() > 0.01 else -pl.cam.global_transform.basis.z
	var x := d.cross(Vector3.UP if absf(d.y) < 0.99 else Vector3.RIGHT).normalized()
	_beam.global_transform = Transform3D(Basis(x, d * maxf(0.01, along.length()), x.cross(d)), (mz + dot) / 2.0)
	if _frame % DOT_EVERY == 0:
		_noticed()


## Monsters that can see the dot near them notice it, and go to look where the beam comes from.
func _noticed() -> void:
	for a in pl.level.actors.duplicate():
		if not is_instance_valid(a) or a.dead or a.off_duty or a.eye().distance_to(dot) > DOT_SEEN:
			continue
		if pl.level.los(a.eye(), dot + (a.eye() - dot).normalized() * 0.1):
			a.hear(dot, "laser", pl.global_position, pl)


func _lock_holds() -> bool:
	return locked != null and is_instance_valid(locked) and not locked.dead and pl.level.los(pl.cam.global_position, locked.eye(), true)


func _part(mesh: PrimitiveMesh) -> MeshInstance3D:
	var m := MeshInstance3D.new()
	m.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_color = Color(1.0, 0.15, 0.1)
	m.material_override = mat
	m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.visible = false
	m.top_level = true
	add_child(m)
	return m


func _word(key: String, fallback: String) -> String:
	return str(LM.game.get("words", {}).get(key, fallback))
