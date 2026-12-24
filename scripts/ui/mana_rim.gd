## The mana of one side, set into the edge of its plate: a bolt, a slime egg, a dragon scale or
## a spark bulb for every point. Spent ones leave an empty socket behind.
class_name ManaRim
extends Control

var faction := ""
var full := 0
var total := 0

var _level: Array[float] = []  ## 1 is there, 0 is gone, between is on its way
var _time := 0.0
var _light := Control.new()

func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_PASS
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	var shine := CanvasItemMaterial.new()
	shine.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	_light.material = shine
	_light.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_light.set_anchors_preset(Control.PRESET_FULL_RECT)
	_light.draw.connect(_draw_light)
	add_child(_light)

func show_mana(of: String, n: int, out_of: int) -> void:
	if of != faction:
		_level.clear()
	faction = of
	full = n
	total = maxi(n, out_of)
	while _level.size() < total:
		_level.append(1.0 if _level.size() < n and (_level.is_empty() or Session.instant) else 0.0)
	_level.resize(total)
	queue_redraw()

## One after the other: the last goes first, the first comes first.
func _process(delta: float) -> void:
	if not is_visible_in_tree() or DisplayServer.get_name() == "headless":
		return
	_time += delta
	var going := 0
	for i in range(total - 1, -1, -1):
		if i >= full and _level[i] > 0.0 and going < 2:
			_level[i] = move_toward(_level[i], 0.0, delta * 2.4)
			going += 1
	var coming := 0
	for i in total:
		if i < full and _level[i] < 1.0 and coming < 2:
			_level[i] = move_toward(_level[i], 1.0, delta * 4.0)
			coming += 1
	queue_redraw()
	_light.queue_redraw()

func _step() -> float:
	return minf(34.0, size.x / maxf(1.0, total))

func _spot(i: int) -> Vector2:
	return Vector2(size.x / 2.0 + (i - (total - 1) / 2.0) * _step(), size.y / 2.0)

func _wide() -> float:
	return clampf(_step() * 1.22, 18.0, 40.0)

func _draw() -> void:
	if faction == "":
		return
	var there := Dress.picture(faction, "mana")
	var gone := Dress.picture(faction, "empty")
	var w := _wide()
	for i in total:
		var at := _spot(i)
		var p := _level[i]
		if p < 1.0:
			_put(gone, at, w, Vector2.ONE, 0.0, 1.0)
		if p <= 0.0:
			continue
		var q := 1.0 - p
		var leaving := i >= full
		match faction:
			"Iron Sovereignty":  # unscrewed
				_put(there, at + Vector2(0, -16.0 * q), w, Vector2.ONE * (1.0 + 0.35 * q), -q * TAU * 1.5, minf(1.0, p * 2.0))
			"Eldritch Pact":  # it swells and bursts
				var breath := 1.0 + 0.035 * sin(_time * 2.2 + i * 1.7)
				_put(there, at, w, Vector2(breath, 2.0 - breath) * (1.0 + (0.8 * q if leaving else -0.6 * q)), sin(_time * 1.3 + i) * 0.05, minf(1.0, p * 1.6))
			"Dragon Soul":  # it turns over and falls off
				_put(there, at + Vector2(0, 26.0 * q * q if leaving else -20.0 * q), w, Vector2(cos(q * PI * 2.5), 1.0), q * 0.8, minf(1.0, p * 2.0))
			"Aether-Mech":  # a last flicker
				_put(there, at, w, Vector2.ONE, 0.0, 1.0 if p >= 1.0 or fposmod(p * 9.0, 1.0) > 0.45 else 0.15)
			_:
				_put(there, at, w, Vector2.ONE * (1.0 - 0.5 * q), 0.0, p)

func _put(picture: Texture2D, at: Vector2, wide: float, grow: Vector2, angle: float, alpha: float) -> void:
	draw_set_transform(at, angle, grow)
	draw_texture_rect(picture, Rect2(-wide / 2.0, -wide / 2.0, wide, wide), false, Color(1, 1, 1, alpha))
	draw_set_transform(Vector2.ZERO)

func _draw_light() -> void:
	if faction == "":
		return
	var w := _wide()
	var glow := Dress.glow(faction)
	for i in total:
		var p := _level[i]
		if p <= 0.0:
			continue
		var beat := 0.0
		match faction:
			"Eldritch Pact": beat = 0.20 + 0.10 * sin(_time * 2.2 + i * 1.7)
			"Aether-Mech": beat = 0.34 + 0.05 * sin(_time * 9.0 + i * 2.1)
			_: beat = 0.24 + 0.04 * sin(_time * 1.6)  # the same for all, or one would seem to be the only one left
		var r := w * (1.5 + 2.2 * (1.0 - p))
		_light.draw_texture_rect(Dress.halo(), Rect2(_spot(i) - Vector2.ONE * r / 2.0, Vector2.ONE * r), false, Color(glow, beat + 0.8 * (p - p * p) * 4.0 * 0.5))
