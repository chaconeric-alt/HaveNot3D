extends Control
## PropFeedDial - a feed's round screen, drawn (Eric, 15 Dec, of the Insult Composer's board: "make it a circular screen
## ABOVE the composer on the roof. Make it BIG ... make the graphic complex"). On a square picture, clear outside its
## circle: round the rim a ring of ticks turning, the line running round inside it; then a ring for each audience,
## filling clockwise from the top to its share of the vote, its name at its start; in the middle the title, the line
## typed out, the approval, the votes and the verdict, stamped; and LIVE blinking at the top. PropFeed tells it what to
## show (show()) and how far into the line it is (time), and asks it to draw again each frame it is near.
class_name PropFeedDial

const SIZE := 1024
const ARCS := [430.0, 392.0, 354.0, 316.0, 278.0]     # each audience's ring, out to in
const COLORS := [Color(1.0, 0.55, 0.12), Color(0.35, 0.85, 1.0), Color(1.0, 0.25, 0.35), Color(0.6, 1.0, 0.35),
	Color(0.85, 0.5, 1.0)]

var words: Dictionary = {}         # the feed's words: title, now, audiences, approval, votes, halted
var line := ""
var shares: Array = []
var approval := 0
var votes := ""
var verdict := ""
var halted := false
var time := 0.0                    # seconds into the line
var type_time := 1.6               # the line typed out in this
var fill_time := 1.4               # and the rings filled in this, after it
var _font: Font


func _init() -> void:
	size = Vector2(SIZE, SIZE)
	_font = ThemeDB.fallback_font


func show_line(text: String, vote_shares: Array, approve: int, vote_count: String, verdict_word: String, stopped: bool) -> void:
	line = text
	shares = vote_shares
	approval = approve
	votes = vote_count
	verdict = verdict_word
	halted = stopped
	time = 0.0
	queue_redraw()


func _draw() -> void:
	var c := Vector2(SIZE, SIZE) / 2.0
	draw_circle(c, 508.0, Color(0.03, 0.02, 0.08))
	draw_arc(c, 500.0, 0.0, TAU, 128, Color(1.0, 0.72, 0.2), 10.0)
	draw_arc(c, 470.0, 0.0, TAU, 128, Color(0.5, 0.2, 0.6), 3.0)
	_ticks(c)
	_rim_text(c)
	if not halted:
		_rings(c)
	draw_circle(c, 236.0, Color(0.07, 0.04, 0.14))
	draw_arc(c, 236.0, 0.0, TAU, 96, Color(1.0, 0.72, 0.2, 0.8), 4.0)
	_middle(c)


## The ticks round the rim, turning; every sixth long and lit.
func _ticks(c: Vector2) -> void:
	var turn := time * 0.25
	for i in 120:
		var a := turn + TAU * i / 120.0
		var long := i % 6 == 0
		var r0 := 474.0
		var r1 := 492.0 if long else 482.0
		var col := Color(1.0, 0.85, 0.3) if long else Color(0.6, 0.45, 0.8, 0.7)
		draw_line(c + Vector2(cos(a), sin(a)) * r0, c + Vector2(cos(a), sin(a)) * r1, col, 3.0 if long else 1.5)


## The line running round inside the rim, clockwise, letter by letter.
func _rim_text(c: Vector2) -> void:
	var text := (str(words.get("halted", "")) + "   ...   " + line) if halted else line
	text = "  *  " + text.to_upper()
	var fs := 34
	var r := 448.0
	var a := -PI / 2 - time * 0.12
	for ch in text:
		var w := _font.get_char_size(ch.unicode_at(0), fs).x
		a += w / r / 2.0
		draw_set_transform(c + Vector2(cos(a), sin(a)) * r, a + PI / 2, Vector2.ONE)
		draw_string(_font, Vector2(-w / 2.0, fs * 0.35), ch, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, Color(1.0, 0.82, 0.3))
		a += w / r / 2.0
		if a > -PI / 2 - time * 0.12 + TAU - 0.05:
			break
	draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


## A ring for each audience, filling clockwise from the top to its share, its name at its start.
func _rings(c: Vector2) -> void:
	var k := clampf((time - type_time) / fill_time, 0.0, 1.0)
	k = 1.0 - pow(1.0 - k, 3.0)
	var aud: Array = words.get("audiences", [])
	for i in mini(ARCS.size(), aud.size()):
		var r: float = ARCS[i]
		var col: Color = COLORS[i]
		draw_arc(c, r, 0.0, TAU, 128, Color(col, 0.16), 26.0)
		var share := float(shares[i]) / 100.0 if i < shares.size() else 0.0
		if share * k > 0.0:
			draw_arc(c, r, -PI / 2, -PI / 2 + TAU * share * k, 128, col, 26.0)
			var end := -PI / 2 + TAU * share * k
			draw_circle(c + Vector2(cos(end), sin(end)) * r, 15.0, Color(1, 1, 1))
		draw_string(_font, c + Vector2(-238, -r + 8), "%s  %d%%" % [str(aud[i]), roundi(share * 100.0 * k)],
			HORIZONTAL_ALIGNMENT_RIGHT, 220, 20, Color(col, 0.95))      # (its name just short of where it starts)


## The middle: the title, the line typed out, the approval, the votes, the verdict; LIVE at the top, blinking.
func _middle(c: Vector2) -> void:
	_centred(str(words.get("title", "")), c + Vector2(0, -186), 28, Color(1.0, 0.72, 0.2))
	_centred(str(words.get("now", "")), c + Vector2(0, -150), 20, Color(0.45, 0.9, 1.0))
	var shown := line.substr(0, int(float(line.length()) * clampf(time / type_time, 0.0, 1.0)))
	draw_multiline_string(_font, c + Vector2(-196, -108), shown, HORIZONTAL_ALIGNMENT_CENTER, 392, 30, 6, Color(1, 1, 1))
	if halted:
		return
	var k := clampf((time - type_time) / fill_time, 0.0, 1.0)
	if k >= 1.0:
		_centred(str(words.get("approval", "%d")) % approval, c + Vector2(0, 118), 40, Color(1.0, 0.85, 0.25))
		_centred(votes, c + Vector2(0, 152), 22, Color(0.8, 0.8, 0.88))
		draw_set_transform(c + Vector2(0, 196), -0.12, Vector2.ONE)
		draw_rect(Rect2(-130, -26, 260, 50), Color(0.78, 0.05, 0.1))
		draw_rect(Rect2(-130, -26, 260, 50), Color(1, 1, 1), false, 3.0)
		draw_string(_font, Vector2(-130, 12), verdict, HORIZONTAL_ALIGNMENT_CENTER, 260, 32, Color(1, 1, 1))
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if fmod(time, 1.0) < 0.6:
		draw_circle(c + Vector2(-34, -470), 10.0, Color(1.0, 0.15, 0.1))
		draw_string(_font, c + Vector2(-18, -460), str(words.get("live", "")), HORIZONTAL_ALIGNMENT_LEFT, -1, 26, Color(1.0, 0.3, 0.25))


func _centred(text: String, at: Vector2, fs: int, col: Color) -> void:
	draw_string(_font, at + Vector2(-300, fs * 0.35), text, HORIZONTAL_ALIGNMENT_CENTER, 600, fs, col)
