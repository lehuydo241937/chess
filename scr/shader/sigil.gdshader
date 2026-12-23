// The mark that burns on the ground under a transformation, one per faction.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, cull_disabled;

uniform vec4 glow : source_color = vec4(1.0);
uniform int style = 0;
uniform float open = 0.0; // 0 closed, 1 fully drawn
uniform float turned = 0.0;

float band(float r, float at, float wide) {
	return smoothstep(wide, wide * 0.4, abs(r - at));
}

void fragment() {
	vec2 p = (UV - 0.5) * 2.0;
	float r = length(p) / max(open, 0.001);
	float a = atan(p.y, p.x);
	float v = 0.0;
	if (style == 0) { // gear
		float tooth = step(0.0, sin((a + turned) * 12.0)) * 0.07;
		v = band(r, 0.84 + tooth, 0.045) + band(r, 0.62, 0.02);
		v += step(0.55, sin((a - turned * 2.0) * 24.0)) * band(r, 0.72, 0.05) * 0.8;
		v += band(r, 0.30, 0.03) + step(0.94, cos((a - turned) * 3.0)) * step(0.30, r) * step(r, 0.62);
	} else if (style == 1) { // tentacles around an eye
		float w = 0.08 * sin(a * 5.0 + turned * 6.0) + 0.04 * sin(a * 11.0 - turned * 9.0);
		v = band(r, 0.80 + w, 0.06) + band(r, 0.58 - w, 0.03);
		v += smoothstep(0.80, 1.0, sin(a * 9.0 + r * 9.0 - turned * 5.0)) * step(r, 0.95) * step(0.35, r) * 0.8;
		v += band(length(vec2(p.x, p.y * 1.9)) / max(open, 0.001), 0.34, 0.04) + step(r, 0.10);
	} else if (style == 2) { // whirl of flames
		float f = sin(a * 7.0 + r * 11.0 - turned * 8.0);
		v = smoothstep(0.35, 0.95, f) * smoothstep(1.0, 0.72, r) * smoothstep(0.30, 0.55, r);
		v += band(r, 0.93, 0.025) + band(r, 0.33, 0.03);
	} else { // hexagon circuit
		float s = 1.0472;
		float h = r * cos(mod(a + turned, s) - s * 0.5);
		float h2 = r * cos(mod(a - turned * 1.5, s) - s * 0.5);
		v = band(h, 0.80, 0.03) + band(h2, 0.58, 0.02) + band(h, 0.30, 0.025);
		v += step(0.965, cos((a + turned) * 6.0)) * step(0.30, r) * step(r, 0.90) * step(0.3, fract(r * 9.0 - turned * 6.0));
	}
	float soft = smoothstep(1.0, 0.0, r) * 0.16;
	ALBEDO = glow.rgb * (clamp(v, 0.0, 1.4) * 1.6 + soft) * step(r, 1.0);
	ALPHA = clamp(open, 0.0, 1.0);
}
