// The ground under an Eldritch transformation: living creep, or a circle with an eye.
shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled, cull_disabled;

#include "part.gdshaderinc"

uniform vec4 glow : source_color = vec4(1.0);
uniform bool ritual = false;
uniform float open = 0.0;
uniform float turned = 0.0;
uniform float lid = 0.0; // how far the eye is open

float band(float r, float at, float wide) {
	return smoothstep(wide, wide * 0.4, abs(r - at));
}

void fragment() {
	vec2 p = (UV - 0.5) * 2.0;
	float r = length(p);
	float a = atan(p.y, p.x);
	vec3 color;
	float alpha;
	if (!ritual) {
		float edge = open * (0.66 + 0.30 * noise(vec3(cos(a) * 2.6, sin(a) * 2.6, turned * 0.4)) + 0.06 * sin(a * 13.0 + turned * 2.0));
		alpha = smoothstep(0.0, 0.08, edge - r);
		float v = veins(vec3(p * 1.5, turned * 0.12), 0.10);
		color = mix(vec3(0.085, 0.022, 0.095), vec3(0.20, 0.055, 0.17), noise(vec3(p * 7.0, turned * 0.5)));
		color += glow.rgb * v * (0.35 + 0.25 * sin(turned * 7.0 - r * 9.0));
		color += glow.rgb * smoothstep(0.10, 0.0, edge - r) * 0.5;
	} else {
		r /= max(open, 0.001);
		// Two rings with signs between them, turning against each other.
		float cell = (a / 6.2832 + 0.5) * 18.0 + turned * 1.2;
		vec2 q = vec2(fract(cell) - 0.5, (r - 0.855) / 0.105);
		float id = floor(mod(cell, 18.0));
		float sign_ = smoothstep(0.16, 0.06, abs(q.x + 0.25 * sin(q.y * 3.0 + id * 2.1))) * step(abs(q.y), 0.72);
		sign_ = max(sign_, smoothstep(0.20, 0.08, abs(q.y - 0.6 * sin(id * 1.7))) * step(abs(q.x), 0.33));
		float v = band(r, 0.97, 0.022) + band(r, 0.74, 0.018) + sign_ * step(abs(r - 0.855), 0.09);
		float b = a - turned * 0.5;
		float s = 1.2566;
		float star = r * cos(mod(b, s) - s * 0.5);
		v += band(star, 0.52, 0.016) + band(r * cos(mod(b * 1.0 + 0.6283, s) - s * 0.5), 0.36, 0.014);
		// The way down, and what looks up from it.
		float hole = smoothstep(0.66, 0.50, r);
		float swirl = 0.5 + 0.5 * sin(a * 4.0 + r * 16.0 - turned * 9.0);
		float eye = smoothstep(0.03, -0.03, abs(p.y / max(open, 0.001)) - 0.40 * lid * (1.0 - pow(abs(p.x / max(open, 0.001)) / 0.56, 2.0)));
		eye *= step(abs(p.x), 0.56 * open) * step(0.02, lid);
		float iris = band(r, 0.22, 0.10) + 0.4 * smoothstep(0.34, 0.1, r) * (0.6 + 0.4 * sin(a * 22.0));
		float slit = smoothstep(0.055, 0.03, abs(p.x) / max(open, 0.001) + r * 0.05);
		color = glow.rgb * v * 1.5 + mix(vec3(0.0), glow.rgb * 0.22 * swirl * smoothstep(0.1, 0.6, r), hole);
		color = mix(color, mix(vec3(0.30, 0.33, 0.13), glow.rgb * 0.75, clamp(iris, 0.0, 1.0)) * (1.0 - slit), eye * hole);
		alpha = max(clamp(v, 0.0, 1.0), max(hole, 0.45 * smoothstep(1.0, 0.9, r))) * step(r, 1.0);
	}
	ALBEDO = color;
	ALPHA = alpha * clamp(open * 3.0, 0.0, 1.0);
}
