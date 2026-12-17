extends Node
## ActorStir - a sleeping monster that may wake as the player comes near (a level's `stir`, SPEC.md 5.24; Concourse A's
## playtest, 16 Dec: killing sleeping monsters "seemed unsporting ... if you walk near to a sleeping monster, it should
## have a good chance (75%) of waking up and attacking. If you get within melee striking distance it should wake up 80%
## of the time"). While it is asleep and of a side at war with the player: as they come within `near` metres of it, it
## wakes with the chance `near_chance`; as they come within `close` (striking distance), with `close_chance`. Each roll
## is made once as they come in, and made again only after they have gone off past `near` + AWAY. Woken so it knows
## where they are and comes for them (ActorCore.alert, "woken"), deep asleep (`asleep`) or not. One in a station, off
## duty or powered down is not stirred: its station, its break or the level's power wakes it. The rolls are the level's
## own stream ("stir"), not the actor's, so what it does once awake is as it would have been.
class_name ActorStir

const AWAY := 2.0                # metres past `near` they must go before it rolls again as they come back
const MIDDLE := 0.9              # the player's middle, above where they stand

var a: Actor
var near := 4.0
var near_chance := 0.75
var close := 2.5
var close_chance := 0.8
var _rolled_near := false
var _rolled_close := false


## Does this one get a part: its level stirs its sleepers.
static func wanted(actor: Actor) -> bool:
	return actor.level != null and actor.level.data.get("stir") is Dictionary


func setup(actor: Actor) -> void:
	a = actor
	var s: Dictionary = actor.level.data["stir"]
	near = float(s.get("near", near))
	near_chance = float(s.get("near_chance", near_chance))
	close = float(s.get("close", close))
	close_chance = float(s.get("close_chance", close_chance))


func _physics_process(_dt: float) -> void:
	var p: Node3D = Game.player
	if p == null or not is_instance_valid(p) or a.dead:
		return
	var dist := a.eye().distance_to(p.global_position + Vector3(0, MIDDLE, 0))
	if dist > near + AWAY:                           # gone off: next time they come, it rolls again
		_rolled_near = false
		_rolled_close = false
		return
	if not sleeping():
		return
	if dist <= near and not _rolled_near:
		_rolled_near = true
		if _roll(near_chance, p):
			return
	if dist <= close and not _rolled_close:
		_rolled_close = true
		_roll(close_chance, p)


## Asleep, where the player coming near might wake it: not in a station, off duty or powered down, and at war with them.
func sleeping() -> bool:
	return not a.awake and a.dock == null and not a.off_duty and not a.powered_down \
		and Factions.hostile(Factions.of(a), Factions.PLAYER)


func _roll(chance: float, p: Node3D) -> bool:
	if a.level.dice("stir").randf() >= chance:
		return false
	a.alert("woken", p.global_position)
	return true
