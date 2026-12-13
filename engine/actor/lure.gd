extends Node
## ActorLure - a monster drawn to a bait (Bait, E11 of the Robotorium's program spec: roaches to the cookies). It drops
## off its wall or ceiling, goes to the bait and feeds at it, taking no notice of the player, until the bait is eaten
## or gone, or it is hurt, or it gets no nearer to it for STALL seconds (a trap in its way it cannot pass: it waits
## short of one, ActorDrive); then it is itself again. Added the first time a bait lures it (Actor.lure); asked each
## tick before it hunts.
class_name ActorLure

const AT := 1.1                    # metres from the bait it feeds at
const STALL := 8.0                 # seconds getting no nearer to the bait before it gives it up

var a: Actor
var bait: Bait = null
var _best := INF                   # the nearest it has been to the bait
var _stall := 0.0


func setup(actor: Actor) -> void:
	a = actor


func set_bait(b: Bait) -> void:
	bait = b
	_best = INF
	_stall = 0.0
	a.awake = true
	if a.clinging():
		a.knock_off()


func busy() -> bool:
	return bait != null and is_instance_valid(bait) and not bait.is_queued_for_deletion() \
		and not (bait.get_parent() as Node).is_queued_for_deletion()


## Is it busy with the bait? Then it has the tick (true). On a wall, falling or stunned it is not, yet.
func holds(dt: float) -> bool:
	if not busy():
		bait = null
		return false
	if a.surf != 0 or a.stun > 0.0 or a.fixed:
		return false
	var at := bait.spot()
	var flat := Vector3(at.x - a.global_position.x, 0, at.z - a.global_position.z)
	a.state = ActorCore.State.ALERT
	if flat.length() > AT:
		if flat.length() < _best - 0.5:
			_best = flat.length()
			_stall = 0.0
		else:
			_stall += dt
			if _stall > STALL:                        # it cannot get to it: it gives it up
				bait = null
				return false
		a.move.go(dt, at, 1.0)
		return true
	a.move.stand(dt)
	if flat.length() > 0.05:
		a.move.turn_to(flat, dt, 6.0)
	bait.fed(dt)
	return true


## Hurt: it forgets the bait.
func hurt() -> void:
	bait = null
