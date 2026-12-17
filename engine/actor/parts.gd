extends RefCounted
## ActorParts - which components an actor gets, as it is set up: each only if its def (or its entry) asks for it (Looks
## for any of its keys). The order is the order they were made in before the split, so the random choices they make (a
## face's first line, a tail's sway) come out the same. Moved out of ActorCore (6 Dec) to keep it in its budget.
class_name ActorParts


static func add_all(a: ActorCore) -> void:
	a.senses = a.add_part(ActorSenses.new())
	a.aware = a.add_part(ActorAware.new())
	a.move = a.add_part(ActorLocomotion.new())
	if a.d.has("aim"):
		a.aim = a.add_part(ActorAimRig.new())
	if ActorLooks.wanted(a.d):
		a.looks = a.add_part(ActorLooks.new())
	if a.d.has("climb"):
		a.climb = a.add_part(ActorClimb.new())
	if a.d.has("attacks") or a.d.has("touch"):
		a.attacks = a.add_part(ActorAttacks.new())
	if a.d.has("lounge"):
		a.lounge = a.add_part(ActorLounge.new())
	if a.d.get("fly", false) or a.d.has("climb"):
		a.wary = a.add_part(ActorWary.new())
	if ActorFoes.wanted(a):
		a.foes = a.add_part(ActorFoes.new())
	if a.e.has("patrol"):
		a.patrol = a.add_part(ActorPatrol.new())
	if ActorWounds.wanted(a.d):
		a.wounds = a.add_part(ActorWounds.new())
	if ActorMoves.wanted(a.d):
		a.moves = a.add_part(ActorMoves.new())
	if a.d.has("makes") or a.d.get("seals_doors", false):
		a.brood = a.add_part(ActorBrood.new())
	if a.d.has("cloak"):
		a.cloak = a.add_part(ActorCloak.new())
	if a.e.has("hail"):
		a.hail = a.add_part(ActorHail.new())
	if a.d.has("regen") or a.d.has("rises"):
		a.mending = a.add_part(ActorMending.new())
	if a.d.get("steals") is Dictionary:
		a.steal = a.add_part(ActorSteal.new())
	if a.d.get("aloof") is Dictionary:
		a.aloof = a.add_part(ActorAloof.new())
	if a.d.has("drains"):                            # it drains a machine dark, clinging to it (its entry's "on")
		a.drain = a.add_part(ActorDrain.new())
	if a.d.get("field") is Dictionary:              # a power field that takes hits before its health (16 Dec)
		a.field = a.add_part(ActorField.new())
	if a.d.get("spots") is Dictionary:              # a searchlight: what it sees, its side knows (16 Dec)
		a.spotter = a.add_part(ActorSpotter.new())
	if a.d.get("catches") is Dictionary:            # it catches shots and sends them back (16 Dec)
		a.add_part(ActorCatcher.new())
	if a.e.get("rides") is Dictionary:              # a part of something bigger that it rides on (16 Dec)
		a.add_part(ActorRider.new())
	if a.e.get("watches", a.d.get("watches")) is Dictionary:      # it fires only at the out of step on its floor (16 Dec)
		a.watcher = a.add_part(ActorWatcher.new())
	var fv: Variant = a.e.get("follow")
	if fv is Dictionary or fv is bool and fv:        # an ally that follows the player (16 Dec)
		ActorFollow.make(a, fv, true)
	if ActorStir.wanted(a):                         # its level stirs sleepers as the player comes near (16 Dec)
		a.add_part(ActorStir.new())
	if a.d.get("spine") is Dictionary:              # a long body that follows its front (a skeleton modifier)
		a.spine = ActorSpine.attach(a, LM.find_type(a.vis, "Skeleton3D") as Skeleton3D, a.d["spine"])
	if a.d.get("treads") is Dictionary:             # tracks that run as it goes, round a stopped one as it turns (17 Dec)
		a.treads = ActorTreads.attach(a, LM.find_type(a.vis, "Skeleton3D") as Skeleton3D, a.d["treads"])
