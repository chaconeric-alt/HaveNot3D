extends Node
## ActorField - a power field round it that takes hits before its health does (def "field"; SPEC.md 3.3; the design
## doc's "4-5 Landing Zone 2 and Concourse B", section 15: the re-education drones, the Overseer):
##   "field": {"points": 40, "back": 4.0, "rate": 20, "takes": {"shock": 3.0, "energy": 2.0}, "color": [0.6, 0.9, 1.0]}
##   points  what it holds when full
##   back    seconds without a hit before it starts to come back
##   rate    points a second it comes back at
##   takes   how much faster it falls to a kind of hurt (a shock hit of 10 takes 30 points); 1 for any other
##   color   its shimmer's colour
## A hit goes into the field first, at its kind's rate; what the field has not got the points for goes on to the actor's
## armour and health as any hit does. The field is seen as a shell round it that brightens when hit and thins as it
## falls; broken, it sparks and is gone until it comes back. The "field" effect ({"tag", "down": seconds}) drops it for
## that long (a taunted Overseer).
class_name ActorField

const FLASH := 0.15

var a: Actor
var f: Dictionary
var left := 0.0                   # points it has now
var _since := 99.0                # seconds since it was last hit
var _down := 0.0                  # seconds it stays down (the "field" effect)
var _flash := 0.0
var _shell: MeshInstance3D
var _mat: StandardMaterial3D


func setup(actor: Actor) -> void:
	a = actor
	f = a.d["field"]
	left = full()
	_mat = StandardMaterial3D.new()
	_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	_mat.albedo_color = _colour(0.0)
	var sphere := SphereMesh.new()
	var r := float(a.d.get("radius", 0.5)) + 0.35
	var h := float(a.d.get("height", 1.6)) + 0.4
	sphere.radius = 1.0
	sphere.height = 2.0
	_shell = MeshInstance3D.new()
	_shell.mesh = sphere
	_shell.material_override = _mat
	_shell.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_shell.scale = Vector3(r, h * 0.5, r)
	_shell.position = Vector3(0, float(a.d.get("center", h * 0.45)), 0)
	a.add_child(_shell)


func full() -> float:
	return float(f.get("points", 40.0))


func up() -> bool:
	return left > 0.0 and _down <= 0.0


## A hit of `amount` and kind `kind`: what is left of it once the field has taken what it can.
func soak(amount: float, kind: String) -> float:
	_since = 0.0
	if not up() or amount <= 0.0:
		return amount
	var k := maxf(0.01, DamageTypes.taken(f.get("takes", {}), kind))
	var drain := amount * k
	_flash = FLASH
	if drain < left:
		left -= drain
		return 0.0
	var through := amount - left / k
	left = 0.0
	_broke()
	return through


## Dropped for `secs` seconds (the "field" effect).
func drop(secs: float) -> void:
	if left > 0.0:
		_broke()
	left = 0.0
	_down = maxf(_down, secs)


func _broke() -> void:
	LM.sound("zap", a.global_position)
	Fx.sparks(a.level, a.global_position + Vector3(0, _shell.position.y, 0), LM.col(f.get("color"), Color(0.6, 0.9, 1.0)), 18, 6.0)


func _process(dt: float) -> void:
	if a.dead:
		_shell.visible = false
		return
	_since += dt
	_flash = maxf(0.0, _flash - dt)
	if _down > 0.0:
		_down -= dt
	elif _since >= float(f.get("back", 4.0)) and left < full():
		left = minf(full(), left + float(f.get("rate", 20.0)) * dt)
	var share := left / maxf(1.0, full())
	_shell.visible = left > 0.0 and _down <= 0.0
	_mat.albedo_color = _colour(0.06 + 0.12 * share + (0.4 if _flash > 0.0 else 0.0))


func _colour(alpha: float) -> Color:
	var c := LM.col(f.get("color"), Color(0.6, 0.9, 1.0))
	return Color(c.r, c.g, c.b, alpha)
