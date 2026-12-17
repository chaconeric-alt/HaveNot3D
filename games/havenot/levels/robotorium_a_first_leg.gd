extends RefCounted
## Concourse A's first leg, from Landing Zone 1's door to the Court, quiet (robotorium_a_quiet.py; Eric, 15 Dec: "the
## first leg of concourse A -- to the central plaza -- be deserted of active monsters ... Shooting activates everyone --
## but if the player walks, then they can collect treasure and move through the area without being attacked"), checked
## by robotorium_a_round2.gd before anything else is played:
##   - walked from end to end down the arcade's middle, past some sleepers and under others: since the playtest of 16 Dec
##     the level's sleepers stir as the player comes near (its `stir`, ActorStir), so what woke is only what the walk
##     came within `near` of, and everything it kept further from sleeps on; the first leg's two vents stay shut, the
##     first two waves' pods shut on their sleeping robots, and the roaches the walk kept away from hang on the ceiling;
##   - a blow with the Loss Prevention baton rouses nobody (nobody asleep as it is swung is awake after);
##   - one shot, and the first leg wakes at once: the roaches drop from the ceiling, the pods open and their robots come
##     out, the vents are flung up and what lay under them comes out.
## What woke is put down after, for the rest of the floor's checks.

var t: SelfTestPart
var pl: Player


func _init(test: SelfTestPart) -> void:
	t = test
	pl = test.pl


func run() -> void:
	var tags := _wake_tags()
	var sleepers := _of(tags)
	var vents: Array = ["floor_vent_1", "floor_vent_2"].map(func(v: String) -> Prop: return t.thing(v) as Prop)
	var pods: Array = t.level.get_children().filter(func(n: Node) -> bool: return n is Station and str((n as Station).e.get("tag", "")) in ["pods_w1", "pods_w2"])
	var up := _of(["customers_w", "mart_roaches"])
	var near := float(t.level.data.get("stir", {}).get("near", 0.0))
	var closest := {}                                # each sleeper: the nearest the walk came to it
	for x in range(4, 30, 2):                        # walked down the arcade to the Court's edge
		t.go(Vector2i(x, 15))
		for f in 8:
			await t.frames(1)
			_nearest(sleepers, closest)
	await t.frames(40)
	var awake: Array = sleepers.filter(func(a: Actor) -> bool: return a.awake)
	var came_near: Array = sleepers.filter(func(a: Actor) -> bool: return float(closest.get(a, INF)) <= near)
	var stirred_right: bool = awake.all(func(a: Actor) -> bool: return came_near.has(a))
	var shut: bool = vents.all(func(v: Prop) -> bool: return v != null and not v.remember().get("open", false)) \
		and _of(["floor_vent_1_out", "floor_vent_2_out"]).is_empty()
	var pods_shut: bool = pods.size() == 4 and pods.all(func(s: Station) -> bool: return s.open_amount() < 0.1 and s.bot != null and not s.bot.awake)
	var hung: bool = up.size() >= 4 and up.filter(func(a: Actor) -> bool: return not came_near.has(a)).all(func(a: Actor) -> bool: return a.surf == 2)
	t.say(sleepers.size() > 20 and near > 0.0 and stirred_right and awake.size() < sleepers.size() - 15 and shut and pods_shut and hung,
		"Concourse A's first leg, walked down the middle to the Court: of %d sleepers the walk came within %.0f m of %d, and %d woke, all of those (%s); the rest sleep on, its vents shut (%s), its four pods shut (%s), the roaches it kept from on the ceiling (%s)" % [
			sleepers.size(), near, came_near.size(), awake.size(), stirred_right, shut, pods_shut, hung])
	pl.give_weapon("rt_baton")
	pl.equip(pl.weapons.find("rt_baton"))
	t.go(Vector2i(10, 15))
	await t.frames(20)
	var asleep_then: Array = sleepers.filter(func(a: Actor) -> bool: return is_instance_valid(a) and not a.dead and not a.awake)
	pl.fire()
	await t.frames(60)
	var blow_quiet: bool = not Game.has_flag("rt_a_roused") and asleep_then.size() > 15 \
		and asleep_then.all(func(a: Actor) -> bool: return not is_instance_valid(a) or a.dead or not a.awake)
	pl.equip(pl.weapons.find("handgun"))
	await t.frames(10)
	t.look_at(pl.global_position + Vector3(0, 30, 0.1))
	pl.fire()
	await t.frames(150)
	var live: Array = sleepers.filter(func(a: Actor) -> bool: return is_instance_valid(a) and not a.dead)
	var still_asleep: Array = live.filter(func(a: Actor) -> bool: return not a.awake).map(func(a: Actor) -> String: return str(a.e.get("tag", "")))
	var opened: bool = pods.all(func(s: Station) -> bool: return s.open_amount() > 0.9)
	var flung: bool = vents.all(func(v: Prop) -> bool: return v.remember().get("open", false))
	var out := _of(["floor_vent_1_out", "floor_vent_2_out"])
	var down: bool = _off_ceiling(up)
	var waited := 0
	while not down and waited < 300:                 # one after a robot across the ceiling takes a little longer (the
		await t.frames(30)                           # machines and the creatures at war, Eric, 15 Dec)
		waited += 30
		down = _off_ceiling(up)
	t.say(blow_quiet and Game.has_flag("rt_a_roused") and still_asleep.is_empty() and opened and flung and out.size() == 5 and down,
		"a baton's blow rouses nobody (%s); one shot and the first leg wakes: none asleep (%s), its pods open (%s), its vents flung up and %d out of them, the roaches off the ceiling (%s)" % [
			blow_quiet, still_asleep, opened, out.size(), "%s, %.1f s" % [down, (150 + waited) / 60.0]])
	for a in _of(tags + ["floor_vent_1_out", "floor_vent_2_out"]):
		a.hurt(1.0e9, {"type": "test"})
	await t.frames(30)
	pl.hp = pl.max_hp


## Each sleeper's nearest yet to the player (as ActorStir measures it: its eye, their middle).
func _nearest(sleepers: Array, closest: Dictionary) -> void:
	var p := pl.global_position + Vector3(0, ActorStir.MIDDLE, 0)
	for a in sleepers:
		if is_instance_valid(a) and not (a as Actor).dead:
			closest[a] = minf(float(closest.get(a, INF)), (a as Actor).eye().distance_to(p))


## The tags the first loud shot wakes (its trigger in the level's data).
func _wake_tags() -> Array:
	for tr in t.level.data.get("triggers", []):
		if tr.get("on", {}).get("name", "") == "player.fired":
			return tr.get("do", []).filter(func(e: Dictionary) -> bool: return e.get("type") == "wake").map(func(e: Dictionary) -> String: return str(e["tag"]))
	return []


## The live monsters with these tags (the pods' robots among them).
func _of(tags: Array) -> Array:
	var out: Array = []
	for tag in tags:
		for n in t.level.things_by_tag.get(tag, []):
			if n is Station and (n as Station).bot != null:
				n = (n as Station).bot
			if n is Actor and is_instance_valid(n) and not (n as Actor).dead and not out.has(n):
				out.append(n)
	return out


## Every roach that was on the ceiling and is still alive is off it.
func _off_ceiling(up: Array) -> bool:
	return up.filter(func(a: Actor) -> bool: return is_instance_valid(a) and not a.dead).all(func(a: Actor) -> bool: return a.surf != 2)
