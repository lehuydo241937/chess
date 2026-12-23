// The glow on a square. shape: 0 step here, 1 attack, 2 target, 3 selected, 4 last move, 5 pointer
shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, shadows_disabled, depth_draw_never;

instance uniform vec4 tint : source_color = vec4(1.0);
instance uniform float shape = 0.0;

void fragment() {
	vec2 p = abs(UV - 0.5) * 2.0;
	float edge = max(p.x, p.y);
	float r = length(UV - 0.5) * 2.0;
	float beat = 0.5 + 0.5 * sin(TIME * 3.2);
	float frame = smoothstep(0.80, 0.84, edge) * (1.0 - smoothstep(0.95, 0.98, edge));
	float corners = frame * step(0.52, min(p.x, p.y));
	float soft = smoothstep(0.35, 1.0, edge) * (1.0 - smoothstep(0.96, 0.99, edge));
	float a = 0.0;
	if (shape < 0.5) {
		a = (1.0 - smoothstep(0.24, 0.29, r)) * 0.95 + soft * 0.30;
	} else if (shape < 1.5) {
		a = max(frame, soft * (0.45 + 0.30 * beat));
	} else if (shape < 2.5) {
		float ring = smoothstep(0.46, 0.50, r) * (1.0 - smoothstep(0.58, 0.62, r));
		a = max(max(corners, ring * 0.9), soft * (0.25 + 0.25 * beat));
	} else if (shape < 3.5) {
		a = max(frame, soft * 0.5);
	} else if (shape < 4.5) {
		a = soft * 0.45;
	} else {
		a = corners;
	}
	ALBEDO = tint.rgb * (1.25 + 0.35 * beat);
	ALPHA = clamp(a * tint.a, 0.0, 1.0);
}
