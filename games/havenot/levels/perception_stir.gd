extends RefCounted
## What the Listening Post's test asks of sleepers that stir (ActorStir, a level's `stir`; Concourse A's playtest,
## 16 Dec: killing sleeping monsters "seemed unsporting ... if you walk near to a sleeping monster, it should have a good
## chance (75%) of waking up and attacking. If you get within melee striking distance it should wake up 80% of the
## time"). The hall is given Concourse A's rule for the while; one roach at a time is made deep asleep on its floor (and still,
## as Concourse A's first leg has them), the player
## put down at a distance from it, and whether it woke counted, then it is killed. Measured as a spread over many:
##   - out past `near` (5 m), none wakes;
##   - inside `near` but out of reach (3.3 m), about three in four do (`near_chance`), and those that do not, the player
##     standing there, do not wake later (the roll is made once as they come in);
##   - in striking distance (1.6 m: both rolls), about nineteen in twenty.
## Then the hall's rule is taken away again.

const RULE := {"near": 4.0, "near_chance": 0.75, "close": 2.5, "close_chance": 0.8}
const CELLS := [Vector2i(2, 5), Vector2i(4, 5), Vector2i(6, 5), Vector2i(8, 5), Vector2i(7, 8)]     # in turn: not on the last
	# one's body, and the player put down east of each clear of the crate (5, 7), which would push them off

var t: SelfTestPart


func _init(part: SelfTestPart) -> void:
	t = part


func run() -> void:
	t.level.data["stir"] = RULE
	var far := await _band(5.0, 10)
	var near := await _band(3.3, 40, true)
	var close := await _band(1.6, 40)
	t.level.data.erase("stir")
	t.say(far[0] == 0, "a sleeper out past `near` (5 m) does not stir (%d of %d woke)" % [far[0], far[1]])
	t.say(near[0] >= 22 and near[0] <= 37 and near[2], "within `near` (3.3 m), about three in four stir (%d of %d), and the rest do not wake later as the player stands there (%s)" % [near[0], near[1], near[2]])
	t.say(close[0] >= 33, "in striking distance (1.6 m), about nineteen in twenty (%d of %d)" % [close[0], close[1]])


## n sleepers in turn, the player put down `dist` metres from each one's eye: [how many woke, n, none woke later].
func _band(dist: float, n: int, stay := false) -> Array:
	var woke := 0
	var later := true
	for i in n:
		var m := t.level.spawn_thing({"actor": "roach", "asleep": true, "still": true, "perch": "floor", "face": "w"}, CELLS[i % CELLS.size()]) as Actor
		await t.frames(20)                           # (settled on the floor first: it is made a little above it)
		if m == null:
			return [-1, n, false]
		var eye := m.eye()
		var dz := eye.y - (m.global_position.y + ActorStir.MIDDLE)
		var h := sqrt(maxf(0.0, dist * dist - dz * dz))
		t.pl.global_position = Vector3(eye.x + h, m.global_position.y + 0.05, eye.z)
		t.pl.velocity = Vector3.ZERO
		await t.frames(3)
		if m.awake:
			woke += 1
		elif stay:
			await t.frames(30)
			later = later and not m.awake
		m.hurt(m.hp * 10.0 + 10000.0, {"type": "physical"})
		t.pl.global_position = t.level.center(Vector2i(9, 9), 0) + Vector3(0, 0.05, 0)       # well away before the next
		t.pl.hp = t.pl.max_hp
		await t.frames(8)
	return [woke, n, later]
