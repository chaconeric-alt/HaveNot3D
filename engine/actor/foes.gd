extends Node
## ActorFoes - what an actor fights when that is not simply the player (SPEC.md 5.20). Added only when its faction is
## at war with another faction in the level, or is not at war with the player (an ally, or a neutral), or the level
## places allies of the player (in its data); every other actor goes on hunting the player as before, with no faction
## work at all.
## Four times a second it looks round: of everything it is at war with (the player, and the actors of hostile factions
## that are not off duty), the nearest it can see within its sight; it keeps what it is after while it can still see
## it, unless something much nearer turns up. Seeing nobody, it keeps after what it had; with nothing at all, after
## the player if it is at war with them (it knows where they are, as monsters always have), else nothing, and it
## potters. Hurt by an enemy, it turns on them; hurt by its own side, it does not. A neutral hurt by the player is
## at war with the player from then on (this one only); an ally takes the player's stray shots without turning.
## It sees as far, and as the level is drawn, by its senses (ActorSenses.sight, sees): one rule for both. Turning on
## something new, its senses look at it at once (they used to go on with the last one for up to a fifth of a second).
## An actor it could not get at, on the floor above or below (out of a blow's reach up or down, when it cannot shoot,
## fly or climb), is not one it fights: a Custodian does not stand under a roach asleep on the gallery for ever while
## the player goes by (Concourse A's machines and creatures at war, 15 Dec). The player it goes after as ever.
## A follower (ActorFollow) is the player's: the player's enemies are its own as well as its side's, and it is theirs;
## it never fights the player or another follower; it takes on nothing beyond its leash of the player (or of where it
## waits), and lets go of what it has not seen for its "lost" seconds, or that has gone beyond its leash.
## One that keeps step on a rhythm floor (its entry's or def's "keeps_step": {"floor": "studio", "grudge": 6}: a Dancer)
## goes, while the floor plays, only for those the floor has found out of step in the last `grudge` seconds, and for
## whoever hurt it in that time; else it dances (RhythmFloor).
class_name ActorFoes

const LOOK_EVERY := 0.25
const NEARER := 0.6               # something this much nearer than what it is after takes its place
const CHECK := 4                  # how many of the nearest it looks at, each time (a line of sight each)
const REACH_Y := 2.5              # how far above or below it an actor may be for a blow to reach (ActorAttacks._choose)

var a: Actor
var faction := ""
var angry := false                # a neutral the player hurt: at war with the player from now on
var _foe: Node3D = null
var _t := 0.0
var _unseen := 0.0                # a follower: seconds it has not seen what it is after
var _owed: Dictionary = {}        # one that keeps step: who hurt it -> seconds left of its grudge
var _step: Dictionary = {}        # its "keeps_step", or {}


## Does this actor need one? (Its faction is at war with others in this level, or not at war with the player; or the
## level places the player's allies, whom the player's enemies fight too.)
static func wanted(actor: Node) -> bool:
	var f := Factions.of(actor)
	var vs_player := Factions.hostile(f, Factions.PLAYER)
	return Factions.fights_others(f) or not vs_player or Factions.allies_here()


## `a` gets a foes component if the level's wars now call for one (a "war" made in play: SPEC 4.10).
static func ensure(a: Actor) -> void:
	if a.foes == null and not a.dead and ActorFoes.wanted(a):
		a.foes = a.add_part(ActorFoes.new())


## Everything in `level` that the wars now set fighting gets what it needs to (after a "war").
static func refresh(level: Level) -> void:
	for a in level.actors:
		if is_instance_valid(a):
			ActorFoes.ensure(a)


## A "peace" made in play: whoever was after something of a side it is no longer at war with lets it go at once. (It kept
## after what it had till it died: Good Fences, where a war ends with the servants in full cry.)
static func stand_down(level: Level) -> void:
	for a in level.actors:
		if is_instance_valid(a) and a.foes != null:
			a.foes.let_go()


## Forget what it is after, if it is not at war with it.
func let_go() -> void:
	if _foe == null or not is_instance_valid(_foe):
		return
	if not (at_war_with_player() if _foe == Game.player else (_foe is Actor and _hostile_to(_foe))):
		_foe = null


func setup(actor: Actor) -> void:
	a = actor
	faction = Factions.of(actor)
	var ks: Variant = a.e.get("keeps_step", a.d.get("keeps_step"))
	_step = ks if ks is Dictionary else ({"floor": str(ks)} if ks is String else {})


## It is of another side now (ActorTurned): what it was after is forgotten, and it looks round at once.
func set_side(f: String) -> void:
	faction = f
	_foe = null
	_t = 0.0


## What it is after now, or null.
func target() -> Node3D:
	return _foe if _alive(_foe) else null


func _physics_process(dt: float) -> void:
	if a.dead or a.off_duty:
		return
	for o in _owed.keys():
		_owed[o] = float(_owed[o]) - dt
		if _owed[o] <= 0.0:
			_owed.erase(o)
	_t -= dt
	if _t > 0.0:
		return
	_t = LOOK_EVERY
	_choose()


func _choose() -> void:
	if a.follower != null and a.attacks == null:
		_foe = null                                  # a follower with no attacks (a pet) only follows
		return
	if not _alive(_foe) or _foe != Game.player and not _gets_at(_foe):
		_foe = null                                  # gone, or out of its reach on another floor
	if a.follower != null and _foe != null and not _still_after(_foe):
		_foe = null                                  # a follower: beyond its leash, or lost
	if _foe != null and not _out_of_step(_foe):
		_foe = null                                  # one that keeps step: back in step, it is let be
	var sight: float = a.senses.sight()
	var near: Array = []
	for c in _enemies():
		var dist: float = c.global_position.distance_to(a.global_position)
		if dist < sight:
			near.append([dist, c])
	near.sort_custom(func(x: Array, y: Array) -> bool: return x[0] < y[0])
	var keep := _foe != null and _sees(_foe)
	var foe_d := a.global_position.distance_to(_foe.global_position) if _foe != null else INF
	for i in mini(near.size(), CHECK):
		if near[i][1] == _foe:
			break                                    # the nearest it might see is the one it is after
		if (not keep or near[i][0] < foe_d * NEARER) and _sees(near[i][1]):
			_turn_on(near[i][1])
			break
	if _foe == null and at_war_with_player() and _out_of_step(Game.player):
		_turn_on(Game.player)


## Everything it is at war with, alive and fighting.
func _enemies() -> Array:
	var out: Array = []
	if at_war_with_player() and _alive(Game.player) and _out_of_step(Game.player):
		out.append(Game.player)
	for o in a.level.actors:
		if o != a and _alive(o) and not (o as Actor).off_duty and _hostile_to(o) and _gets_at(o) and _out_of_step(o):
			if a.follower == null or a.follower.may_fight(o):
				out.append(o)
	return out


## Is it at war with `o`: their sides at war; a follower of the player's and one at war with the player either way;
## never two followers.
func _hostile_to(o: Actor) -> bool:
	if a.follower != null and o.follower != null:
		return false
	if Factions.hostile(faction, Factions.of(o)):
		return true
	if o.follower != null:
		return at_war_with_player()                  # the player's followers are the player's
	return a.follower != null and Factions.hostile(Factions.of(o), Factions.PLAYER) and not o.off_duty


## May it go for `n`? Always, unless it keeps step on a floor that is playing: then only if the floor found `n` out of
## step lately, or `n` hurt it.
func _out_of_step(n: Node3D) -> bool:
	if _step.is_empty():
		return true
	var fl: RhythmFloor = a.level.rhythm_floors.get(str(_step.get("floor", "")), null) as RhythmFloor
	if fl == null or not fl.playing:
		return true
	return _owed.has(n) or fl.judged(n, float(_step.get("grudge", 6.0)))


## A follower keeps after `n` while it is within its leash and seen lately.
func _still_after(n: Node3D) -> bool:
	if not a.follower.may_fight(n):
		return false
	if _sees(n):
		_unseen = 0.0
		return true
	_unseen += LOOK_EVERY
	return _unseen < a.follower.lost_after()


## It could get at `o`: it shoots, flies or climbs, or `o` is near enough its own height for a blow.
func _gets_at(o: Node3D) -> bool:
	if absf(o.global_position.y - a.global_position.y) <= REACH_Y:
		return true
	return a.d.get("fly", false) or a.d.has("climb") or (a.attacks != null and a.attacks.shoots())


func at_war_with_player() -> bool:
	return a.follower == null and (angry or Factions.hostile(faction, Factions.PLAYER))


## It was hurt by `by`: an enemy is turned on; its own side is not; the player makes a neutral an enemy.
func hurt_by(by: Variant) -> void:
	if not (by is Node3D) or not is_instance_valid(by) or by == a:
		return
	if not _step.is_empty():
		_owed[by] = float(_step.get("grudge", 6.0))   # one that keeps step goes for whoever hurt it
	if by == Game.player:
		if a.follower == null and faction != Factions.PLAYER and not at_war_with_player():
			angry = true
			_turn_on(Game.player)
		return
	if by is Actor and _hostile_to(by) and _alive(by):
		_turn_on(by)


func _sees(n: Node3D) -> bool:
	return a.senses.sees(n)


## After `n` now: its senses look at it at once.
func _turn_on(n: Node3D) -> void:
	if n != _foe:
		_foe = n
		_unseen = 0.0
		a.senses.reset()


func _alive(n: Variant) -> bool:
	return n != null and is_instance_valid(n) and not n.dead
