extends RefCounted
## PlayerMelee - a weapon swung, not fired (Eric, 15 Dec: "add melee combat and add a hand to hand weapon ... that can
## be used silently to allow fighting without drawing the swarm"). A weapon whose def has `melee`
## (`{"arc": 50, "sneak": 3, "swing": ["chop", "slash"]}`) is swung as its trigger and `rate` allow: the hand winds up
## (WIND), strikes (STRIKE), holds the follow-through and comes back. The blow lands most of the way through the strike,
## not on the press (the playtesters, 15 Dec: "more forceful! Swinging down from the top of the screen, or coming in
## sideways and a downward angle"): it strikes the nearest thing that can be hurt within its `range` (metres from the
## eye) across `arc` degrees in front, rays fanned across the arc at the eye's height and a little below, for the
## weapon's `damage` of its `kind` ("melee"), `sneak` times as much to a monster not awake (asleep, unaware, or deep
## asleep), and the camera jolts. It makes the weapon's `noise` (a few metres) as a "blow", which nothing deep asleep
## wakes to (ActorSenses.LOUD), and says so on the bus (`player.fired`, not loud). The swings, in turn from `swing`
## (one name, or a list taken in order): "chop", raised to the top of the screen and brought straight down; "slash",
## drawn back to the upper right and brought across and down to the lower left. Put away mid-swing, the blow is lost.
## SPEC 5.6.
class_name PlayerMelee

const RAYS := 7                  # across the arc, at each of two heights
const QUIET := 8.0               # metres: a weapon whose noise carries no further is not loud (player.fired)
const WIND := 0.08               # seconds: raised
const STRIKE := 0.1              # brought through
const HOLD := 0.05               # held at the end of the follow-through
const BACK := 0.22               # and back to the hold
const LANDS := 0.7               # how far through the strike the blow lands
## Each swing: where the hand is raised to and where it ends, as [position, rotation (Euler, radians)] added to the
## hold; the turn between two is the shortest (Quaternion.slerp), so the weapon never takes a detour. The chop: raised
## off the top of the screen, tip back, and brought straight down past the middle. The slash: drawn back past the
## right edge, the weapon across and tipped down to the left, and swept in to the lower left.
const SWINGS := {
	"chop": [[Vector3(-0.1, 0.5, 0.14), Vector3(1.9, 0.0, 0.15)], [Vector3(-0.14, -0.2, -0.16), Vector3(-1.0, 0.0, 0.1)]],
	"slash": [[Vector3(0.4, 0.38, 0.1), Vector3(-0.5, 0.85, 0.3)], [Vector3(-0.42, -0.22, -0.08), Vector3(-0.8, 1.25, 0.3)]],
}

var pl: Player
var shift := Vector3.ZERO        # the hand's place and turn this frame, added to the hold (PlayerWeapons.step)
var turn := Vector3.ZERO
var _t := -1.0                   # seconds into the swing; under 0, none
var _style := "chop"
var _n := 0                      # swings so far, for the turn of `swing`
var _blow: Dictionary = {}       # the swing's weapon, id and multiplier, until it lands
var _frozen := false             # (--swing: held at one moment, to be looked at)


func _init(player: Player) -> void:
	pl = player


## Swing `w` (its damage times `mul`, a charged or doubled shot's): the hand winds up, and the blow lands a moment later
## (step). `style`: that swing, not the weapon's next (--swing). True: it was swung.
func swing(w: Dictionary, wid: String, mul: float, style := "") -> bool:
	var kinds: Variant = w["melee"].get("swing", "chop") if style == "" else style
	var list: Array = kinds if kinds is Array else [kinds]
	_style = str(list[_n % list.size()]) if not list.is_empty() else "chop"
	if not SWINGS.has(_style):
		_style = "chop"
	_n += 1
	_t = 0.0
	_frozen = false
	_blow = {"w": w, "wid": wid, "mul": mul}
	return true


## One physics frame: the swing goes on, the blow lands when it is due (if the weapon is still in hand), and the hand's
## place and turn are worked out (`turn`); the place is returned, for the hold.
func step(dt: float) -> Vector3:
	if _t < 0.0:
		shift = Vector3.ZERO
		turn = Vector3.ZERO
		return shift
	var was := _t
	if not _frozen:
		_t += dt
	var due := WIND + STRIKE * LANDS
	if not _blow.is_empty() and was < WIND and _t >= WIND:
		LM.sound(str(_blow["w"].get("sound", "swing")), null, -4.0, pl.rng.randf_range(0.92, 1.08))
	if not _blow.is_empty() and _t >= due:
		var b := _blow
		_blow = {}
		if pl.arms.weapons.size() > pl.arms.current and pl.arms.weapons[pl.arms.current] == b["wid"]:
			_land(b["w"], b["wid"], b["mul"])
	var p := pose_at(_style, _t)
	shift = p[0]
	turn = p[1]
	if _t >= WIND + STRIKE + HOLD + BACK:
		_t = -1.0
	return shift


## The hand at `t` seconds into a swing of `style`: [position, rotation (Euler, radians)] added to the hold. Raised fast
## and easing to the top, brought through faster and faster, held, and eased back.
static func pose_at(style: String, t: float) -> Array:
	var keys: Array = SWINGS.get(style, SWINGS["chop"])
	var up: Array = keys[0]
	var down: Array = keys[1]
	var rest := [Vector3.ZERO, Vector3.ZERO]
	if t < 0.0:
		return rest
	if t < WIND:
		return _mix(rest, up, 1.0 - pow(1.0 - t / WIND, 2.0))
	if t < WIND + STRIKE:
		return _mix(up, down, pow((t - WIND) / STRIKE, 1.3))
	if t < WIND + STRIKE + HOLD:
		return down
	return _mix(down, rest, smoothstep(0.0, 1.0, minf(1.0, (t - WIND - STRIKE - HOLD) / BACK)))


## The swing going or last gone ("chop", "slash").
func style() -> String:
	return _style


## Held at that moment of a swing of `style`, the blow not landed (--swing, to look at the hand).
func hold_at(style: String, t: float) -> void:
	_style = style if SWINGS.has(style) else "chop"
	_t = t
	_frozen = true
	_blow = {}


static func _mix(a: Array, b: Array, k: float) -> Array:
	var q := Quaternion.from_euler(a[1]).slerp(Quaternion.from_euler(b[1]), k)
	return [(a[0] as Vector3).lerp(b[0], k), q.get_euler()]


## The blow lands: what it meets is hurt (or clanged off), the camera jolts, and the noise and the bus are told.
func _land(w: Dictionary, wid: String, mul: float) -> void:
	var hit := _aim(float(w.get("range", 2.2)), deg_to_rad(float(w["melee"].get("arc", 50.0))))
	var kick := float(w.get("kick", 0.02))
	if not hit.is_empty():
		var col: Object = hit["collider"]
		if col != null and col.has_method("hurt"):
			var dmg: float = float(w.get("damage", 20.0)) * Game.deal_scale() * mul
			if col is Actor and not (col as Actor).awake:
				dmg *= float(w["melee"].get("sneak", 1.0))
			col.hurt(dmg, {"type": w.get("kind", "melee"), "from": pl.global_position, "by": pl, "point": hit["position"]})
			LM.sound("hit", hit["position"], -2.0)
			pl.shake(kick * 4.0)
		else:
			LM.sound("clang", hit["position"], -8.0)
			Fx.sparks(pl.level, hit["position"], Color(1.0, 0.8, 0.5), 4, 2.0, 0.2, 0.03)
			pl.shake(kick * 2.5)
	pl.level.perception.noise(pl.global_position + Vector3(0, 1.4, 0), float(w.get("noise", 2.0)), "blow", pl)
	Events.emit("player.fired", {"weapon": wid, "loud": float(w.get("noise", 2.0)) > QUIET})
	Game.changed.emit()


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
