extends CharacterBody3D
## Player - the body you play: health and armour, being grabbed or frozen, and what is in front of you to use.
## The rest is in components, children of this node made in setup (engine/player/):
##   PlayerControls  the mouse and keys: looking, switching weapons, E, the lamp; what is held down each frame
##   PlayerMovement  walking, wading, the dash, jumping, falling, footsteps
##   PlayerCamera    the eye: head, camera, lamp, sniper zoom, shake and the slump when you die
##   PlayerWeapons   what you carry, ammo, the gun in hand and firing it
## This node calls them in a fixed order every physics frame (the order the one script had), so the controls
## and the feel are what they were.
class_name Player

const EYE := 1.62
const BASE_ARMOR := 100.0         # the most armour without armour worn: a vest's points (items of kind "armor")
var level: Level
var rng := Dice.stream("player")  # the player's own random numbers (Dice): a gun's spread
var cfg: Dictionary = {}
var hp := 100.0
var max_hp := 100.0
var armor := 0.0
var max_armor: float:                # the vest's 100, and what armour worn adds (Carrying.armour, SPEC.md 5.17)
	get:
		return BASE_ARMOR + float(Carrying.armour(gear).get("points", 0.0))
var gear: Array = []             # item ids worn (a backpack, a sling): more hands and a bigger pack (Carrying)
var speed_mul := 1.0             # the character's Speed (CharacterSheet): PlayerMovement runs this much faster
var natural_armor := 0.0         # a fraction off every hit, before armour (a mutation's chitin)
var dead := false
var held_by: Node = null         # the monster that has grabbed you, if one has
var shape: CollisionShape3D      # the body (PlayerUnstick asks whether it fits somewhere)
var unstick: PlayerUnstick       # gets them out of a place they cannot move out of
var frozen := false
var focus: Node = null           # the usable thing in front of you: E works it
var last_seen: Dictionary = {}    # easy mode: what E last named (Identify.look), for P's image prompt
var last_hit_dir := Vector3.ZERO
var hurt_flash := 0.0
var _grace_t := 0.0             # seconds left in which a monster's next blow does not land (_graced)
var afflictions: Afflictions      # burning, poisoned, stunned (engine/afflictions.gd): added the first time
var controls: PlayerControls
var movement: PlayerMovement
var eye: PlayerCamera
var arms: PlayerWeapons
var meds: PlayerMeds             # the med packs carried, and using one (H)
var doses: PlayerDoses           # the doses carried (chemicals), taken from the inventory screen
var sights: PlayerSights         # drift, a laser scope, a smart sight's lock (T)
# the eye's nodes, here as well because the HUD, the self-test and the actors look through them
var head: Node3D
var cam: Camera3D
var lamp: SpotLight3D
var hold: Node3D

# what the rest of the game reads, where it was before the split
var weapons: Array:
	get:
		return arms.weapons
var ammo: Dictionary:
	get:
		return arms.ammo
var current: int:
	get:
		return arms.current
var recoil: float:
	get:
		return arms.recoil
var zoom: float:                 # 0..1, how far into sniper mode
	get:
		return eye.zoom
var zooming: bool:
	get:
		return eye.zooming
var pitch: float:                # looking up (+) or down (-), in radians
	get:
		return eye.pitch
	set(v):
		eye.pitch = v


func setup(lv: Level, config: Dictionary) -> void:
	level = lv
	cfg = config
	max_hp = cfg.get("hp", 100.0)
	hp = max_hp
	armor = cfg.get("armor", 0.0)
	gear = cfg.get("gear", []).duplicate()
	collision_layer = 2
	collision_mask = 1 | 4 | Level.GLASS
	var cs := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.4
	cap.height = 1.8
	cs.shape = cap
	cs.position.y = 0.9
	add_child(cs)
	shape = cs
	eye = PlayerCamera.new()
	eye.name = "Head"
	add_child(eye)
	eye.setup(self)
	head = eye
	cam = eye.cam
	lamp = eye.lamp
	hold = eye.hold
	movement = PlayerMovement.new()
	movement.name = "Movement"
	add_child(movement)
	movement.setup(self)
	arms = PlayerWeapons.new()
	arms.name = "Weapons"
	add_child(arms)
	arms.setup(self)
	meds = PlayerMeds.new(self, config.get("meds", []))
	doses = PlayerDoses.new(self, config.get("doses", []))
	sights = PlayerSights.new()
	sights.name = "Sights"
	add_child(sights)
	sights.setup(self)
	apply_character(CharacterSheet.current())
	controls = PlayerControls.new()
	controls.name = "Controls"
	add_child(controls)
	controls.setup(self)
	unstick = PlayerUnstick.new()
	unstick.name = "Unstick"
	add_child(unstick)
	unstick.setup(self)


func weapon() -> Dictionary:
	return arms.weapon()


func equip(i: int) -> void:
	arms.equip(i)


func give_weapon(id: String) -> void:
	arms.give_weapon(id)


func add_ammo(kind: String, n: int) -> bool:
	return arms.add_ammo(kind, n)


## Up to `n` of one kind of ammunition taken out of what is carried (not out of a loaded magazine): a Charge Leech
## draining the cells. How many it got.
func drain_ammo(kind: String, n: int) -> int:
	var took: int = mini(n, int(ammo.get(kind, 0)))
	if took > 0:
		ammo[kind] = int(ammo[kind]) - took
		Game.changed.emit()
	return took


## The gun in hand has cooled down from its last shot.
func ready_to_fire() -> bool:
	return arms.cooled()


## Fire the gun in hand once, as if the trigger were pulled (the self-test's range).
func fire() -> void:
	arms.fire(arms.weapon())


func muzzle_pos() -> Vector3:
	return arms.muzzle_pos()


## Heals n, and what Medicine adds (CharacterSheet "heal"); says how much that came to.
func heal(n: float) -> float:
	n *= 1.0 + CharacterSheet.gives(CharacterSheet.current(), "heal")
	hp = min(max_hp, hp + n)
	Game.changed.emit()
	return n


## The character as this body: health from Physical, speed, natural armour, the lamp's reach (SPEC.md 5.22). Made at
## setup from the character being played; a save brought back puts its own health over this.
func apply_character(c: Dictionary) -> void:
	max_hp = maxf(1.0, cfg.get("hp", 100.0) + CharacterSheet.gives(c, "hp"))
	hp = max_hp
	speed_mul = maxf(0.2, 1.0 + CharacterSheet.gives(c, "move"))
	natural_armor = clampf(CharacterSheet.gives(c, "armor"), 0.0, 0.9)
	lamp.spot_range = eye.lamp_reach() * (1.0 + CharacterSheet.gives(c, "lamp"))


## A safe place (a level's player `safe`: the bunker): the guns carried are not fired, med packs are not used.
func safe() -> bool:
	return bool(cfg.get("safe", false))


## Dressed again as those settings say (the bunker's rack or its counters changed): the weapons in hand, the gear worn,
## the armour, the ammunition and the med packs. Health stays as it is.
func put_on(c: Dictionary) -> void:
	gear = c.get("gear", []).duplicate()
	armor = float(c.get("armor", 0.0))
	arms.carry(c.get("weapons", []), c.get("ammo", {}))
	meds.packs = c.get("meds", []).duplicate()
	doses.carried = c.get("doses", []).duplicate()
	Game.changed.emit()


func shake(s: float) -> void:
	eye.shake(s)


func hurt(amount: float, info: Dictionary = {}) -> void:
	if dead or movement.dashing() and DamageTypes.canon(str(info.get("type", ""))) != "explosive":       # a dash outruns all but a blast
		return
	if Detention.spares(self, info):                 # just taken in: the captors' last blows and shots do nothing
		return
	if _graced(info):                                # a blow just landed: this one, so soon after, does not
		return
	var let_through := Carrying.resist(gear, str(info.get("type", "")))      # worn gear's "resist" (a gas mask: no poison)
	if let_through <= 0.0:
		return
	amount *= Game.take_scale() * Threat.here("damage", global_position) * (1.0 - natural_armor) * let_through
	if armor > 0.0:                               # armour soaks its share of the hit (worn armour's "soak", else 0.6)
		var soak: float = min(armor, amount * float(Carrying.armour(gear).get("soak", 0.6)))
		armor -= soak
		amount -= soak
	hp -= amount
	Afflictions.on_hurt(self, info)
	hurt_flash = min(1.0, hurt_flash + 0.35 + amount / 40.0)
	shake(min(0.5, amount / 40.0))
	if info.has("from"):
		last_hit_dir = (info["from"] - global_position).normalized()
		var k: Vector3 = global_position - info["from"]
		k.y = 0
		velocity += k.normalized() * info.get("knock", 2.0) * Conditions.mul(self, "knock")
		velocity.y += float(info.get("lift", 0.0))     # a blast's (SPEC.md 5.21): thrown up as well as back
	LM.sound("hurt")
	Game.changed.emit()
	if Detention.takes(self, info):                  # taken in rather than killed, or brought low (a level's "detention")
		return
	if hp <= 0.0:
		hp = 0.0
		dead = true
		Game.finish({"dead": true, "by": info})


## A monster's blow or shot within the grace after the last one that landed (the game's player "grace", seconds;
## Eric, 15 Dec: "For about a quarter of a second after the player is hit, further hits don't land"): it does not land,
## so a crowd's blows at once do one blow's harm. What hurts steadily ("steady": a grip's squeeze, burning skin, acid
## underfoot) is not a blow, nor is anything no monster does (a trap, a fall, a cloud, burning).
func _graced(info: Dictionary) -> bool:
	var by: Variant = info.get("by")
	if info.get("steady", false) or not is_instance_valid(by) or not by is ActorCore:
		return false
	if _grace_t > 0.0:
		return true
	_grace_t = float(LM.game.get("player", {}).get("grace", 0.0))
	return false


## Over the edge of open sky and too far down to live (LevelDrops): dead, whatever armour or health is left. The end
## screen says so: the level's "fall_text", else the game's word "fell".
func fell() -> void:
	if dead:
		return
	hp = 0.0
	dead = true
	LM.sound("hurt")
	Game.changed.emit()
	var words: Dictionary = LM.game.get("words", {})
	Game.finish({"dead": true, "by": {"type": "plunge"}, "text": str(level.data.get("fall_text", words.get("fell", "You fell.")))})


## E: in easy mode first say what you are looking at, then use what is in front of you.
func use_focus() -> void:
	if Game.easy:
		var seen := Identify.look(self)
		if not seen.is_empty():
			print("IDENT  %s  |  %s" % [seen["title"], seen["detail"]])
			Game.identified.emit(seen["title"], seen["detail"] + ("\nP: image prompt for this" if seen.has("ref") else ""))
			last_seen = seen
	if focus and is_instance_valid(focus):
		focus.use(self)


## P, in easy mode: an image prompt for what E last named, or for what is under the crosshair if E has named nothing.
func image_prompt() -> void:
	if last_seen.is_empty():
		last_seen = Identify.look(self)
	var p := ImagePrompt.make(last_seen, level)
	Game.identified.emit("Image prompt: %s" % p.get("title", "?"), ImagePrompt.deliver(p))


func _physics_process(dt: float) -> void:
	if dead:
		eye.slump(dt)
		movement.fall_dead(dt)
		return
	if held_by != null and (not is_instance_valid(held_by) or held_by.dead):
		held_by = null
	var held := held_by != null                      # something has hold of you: look and shoot, but it decides where you are
	var stunned := afflictions != null and afflictions.stunned()      # stunned: neither moving nor shooting
	var free := not frozen and not held and not stunned
	var inp := controls.move_vector() if free else Vector2.ZERO
	eye.update_zoom(dt, free and controls.zoom_held() and not movement.dashing() and arms.aim_zooms())
	arms.steadying = free and controls.zoom_held() and not arms.aim_zooms()
	movement.step(dt, inp, free, held)
	if level and global_position.y < level.ld.drops.kill_y():
		fell()
		return
	unstick.step(dt, free)
	eye.settle(dt)
	arms.settle(dt)
	meds.tick(dt)
	hurt_flash = move_toward(hurt_flash, 0.0, dt * 1.4)
	_grace_t = maxf(0.0, _grace_t - dt)
	eye.step(dt, inp.x, movement.bob, arms.view_kick(), movement.dashing())
	arms.step(dt, eye.zoom, movement.bob, not frozen and not stunned and controls.fire_held())
	sights.step()
	_find_focus()


func _find_focus() -> void:
	var best: Node = null
	var best_score := 0.55
	var from := cam.global_position
	var fwd := -cam.global_transform.basis.z
	for n in get_tree().get_nodes_in_group("usable"):
		if not is_instance_valid(n) or n.prompt() == "":
			continue
		var at: Vector3 = n.focus_point() if n.has_method("focus_point") else n.global_position + Vector3(0, 1.2, 0)
		var to := at - from
		var dist := to.length()
		if dist > 3.6:
			continue
		var score := fwd.dot(to.normalized()) - dist * 0.05
		if score > best_score:
			best_score = score
			best = n
	focus = best
