extends RefCounted
## PlayerMelee - a weapon swung, not fired (Eric, 15 Dec: "add melee combat and add a hand to hand weapon ... that can
## be used silently to allow fighting without drawing the swarm"). A weapon whose def has `melee`
## (`{"arc": 50, "sneak": 3}`) strikes, as its trigger and `rate` allow, the nearest thing that can be hurt within its
## `range` (metres from the eye) across `arc` degrees in front: rays fanned across the arc at the eye's height and a
## little below. The blow does the weapon's `damage` of its `kind` ("melee"), `sneak` times as much to a monster that
## is not awake (asleep, unaware, or deep asleep). It makes the weapon's `noise` (a few metres) as a "blow", which
## nothing deep asleep wakes to (ActorSenses.LOUD), and says so on the bus (`player.fired`, not loud). The hand chops
## down and across and back (pose()). SPEC 5.6.
class_name PlayerMelee

const RAYS := 7                  # across the arc, at each of two heights
const SWEEP := 0.3               # seconds the hand takes to chop and come back
const QUIET := 8.0               # metres: a weapon whose noise carries no further is not loud (player.fired)

var pl: Player
var _t := 0.0                    # what is left of the sweep


func _init(player: Player) -> void:
	pl = player


## Swing `w` (its damage times `mul`, a charged or doubled shot's). True: it was swung, hit or not.
func swing(w: Dictionary, wid: String, mul: float) -> bool:
	_t = SWEEP
	var hit := _aim(float(w.get("range", 2.2)), deg_to_rad(float(w["melee"].get("arc", 50.0))))
	LM.sound(str(w.get("sound", "swing")), null, -4.0, pl.rng.randf_range(0.92, 1.08))
	if not hit.is_empty():
		var col: Object = hit["collider"]
		if col != null and col.has_method("hurt"):
			var dmg: float = float(w.get("damage", 20.0)) * Game.deal_scale() * mul
			if col is Actor and not (col as Actor).awake:
				dmg *= float(w["melee"].get("sneak", 1.0))
			col.hurt(dmg, {"type": w.get("kind", "melee"), "from": pl.global_position, "by": pl, "point": hit["position"]})
			LM.sound("hit", hit["position"], -2.0)
		else:
			LM.sound("clang", hit["position"], -8.0)
			Fx.sparks(pl.level, hit["position"], Color(1.0, 0.8, 0.5), 4, 2.0, 0.2, 0.03)
	pl.level.perception.noise(pl.global_position + Vector3(0, 1.4, 0), float(w.get("noise", 2.0)), "blow", pl)
	Events.emit("player.fired", {"weapon": wid, "loud": float(w.get("noise", 2.0)) > QUIET})
	Game.changed.emit()
	return true


## The best thing the blow meets: something that can be hurt before anything that cannot, the nearest of each.
func _aim(reach: float, arc: float) -> Dictionary:
	var cam := pl.cam
	var from := cam.global_position
	var fwd := -cam.global_transform.basis.z
	var best: Dictionary = {}
	var score := INF
	for drop in [0.0, 0.45]:                          # the eye's height, and lower (something small at the feet)
		for i in RAYS:
			var dir := fwd.rotated(cam.global_transform.basis.y, lerpf(-arc, arc, float(i) / (RAYS - 1)) / 2.0)
			dir = (dir - Vector3.UP * drop).normalized()
			var q := PhysicsRayQueryParameters3D.create(from, from + dir * reach, 1 | 4 | Level.GLASS)
			q.exclude = [pl.get_rid()]
			var hit := pl.get_world_3d().direct_space_state.intersect_ray(q)
			if hit.is_empty():
				continue
			var col: Object = hit["collider"]
			var s := from.distance_to(hit["position"]) - (100.0 if col != null and col.has_method("hurt") else 0.0)
			if s < score:
				score = s
				best = hit
	return best


## How far the hand is turned this frame by the swing (radians, x y z), counting the swing down.
func pose(dt: float) -> Vector3:
	_t = maxf(0.0, _t - dt)
	if _t <= 0.0:
		return Vector3.ZERO
	var s := sin((1.0 - _t / SWEEP) * PI)
	return Vector3(-1.2 * s, 0.7 * s, -0.5 * s)
