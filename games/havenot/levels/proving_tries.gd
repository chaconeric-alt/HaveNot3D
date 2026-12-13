extends RefCounted
## One situation of the Proving Ground played many times (proving_test.gd): how many frames each try took, or that it
## failed, and what else a try noted (metres, health lost). A spread, not one number: the fastest, the middle and the
## slowest of those that came off, and how many did not; a check says how slow is too slow and how many failures are
## too many, so a change shows up as a shift in the spread, not only as a pass turning into a fail.

var took: Array[int] = []          # frames per try that came off
var failed := 0
var notes: Array[float] = []       # a number a try noted (health lost, metres short), one per try


func add(frames: int, ok: bool, note := 0.0) -> void:
	if ok:
		took.append(frames)
	else:
		failed += 1
	notes.append(note)


func tries() -> int:
	return took.size() + failed


func slowest() -> int:
	return took.max() if not took.is_empty() else -1


func middle() -> int:
	if took.is_empty():
		return -1
	var s := took.duplicate()
	s.sort()
	return s[s.size() / 2]


## The most any try noted.
func most() -> float:
	return notes.max() if not notes.is_empty() else 0.0


## How many tries noted more than `above`.
func noted(above := 0.0) -> int:
	return notes.filter(func(n: float) -> bool: return n > above).size()


## "12 tries: 198 / 401 / 775 frames, 0 failed" (fastest / middle / slowest of those that came off).
func spread() -> String:
	if took.is_empty():
		return "%d tries, all failed" % tries()
	return "%d tries: %d / %d / %d frames, %d failed" % [tries(), took.min(), middle(), slowest(), failed]


## Within `limit` frames every time, and no more than `may_fail` failures.
func within(limit: int, may_fail := 0) -> bool:
	return failed <= may_fail and not took.is_empty() and slowest() <= limit
