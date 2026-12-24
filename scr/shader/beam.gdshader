// The time that is left, as a ray of light: it leaves the turn at the right edge of the
// picture, thins outward and ends in a point.
shader_type canvas_item;
render_mode blend_premul_alpha, unshaded;

uniform vec4 color : source_color = vec4(1.0, 0.82, 0.25, 1.0);
uniform vec2 size = vec2(700.0, 90.0);  // of the picture, in pixels
uniform float rim = 60.0;     // where the light comes out, counted from the right
uniform float len = 600.0;    // how far it reaches from there
uniform float wide = 8.0;     // half its width where it comes out
uniform float strength = 1.0;
uniform float clock = 0.0;
uniform vec2 beads[10];  // what is threaded on the ray: middle and radius

float hash(vec2 p) {
	return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5453);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y);
}

void fragment() {
	vec2 p = UV * size;
	float far = size.x - rim - p.x;  // from the rim outward
	float y = p.y - size.y * 0.5;
	float d = clamp(far / max(len, 1.0), 0.0, 1.0);
	float left = 1.0 - d;
	float w = wide * left;
	float past = max(far - len, 0.0);
	// Light runs outward in fine streaks.
	float run = noise(vec2(p.x * 0.018 + clock * 1.6, y * 0.55)) * 0.6 + noise(vec2(p.x * 0.06 + clock * 3.4, y * 0.9 + 7.0)) * 0.4;
	float core = smoothstep(w + 0.9, w * 0.30, abs(y)) * step(past, 0.0) * smoothstep(0.0, 0.02, left);
	float hot = smoothstep(w * 0.62 + 0.6, 0.0, abs(y)) * step(past, 0.0) * smoothstep(0.0, 0.05, left);
	float veil = exp(-abs(y) / (w * 1.5 + 2.5)) * sqrt(left) * exp(-past * 0.12);
	// The point it ends in glints.
	vec2 tip = vec2(far - len, y);
	float glint = exp(-length(tip * vec2(0.55, 1.0)) / 3.2) * 0.9 + exp(-abs(tip.x) / 1.4 - abs(tip.y) / 7.0) * 0.5;
	// Around the rim the light bursts like the sun behind a hill.
	vec2 o = vec2(size.x - p.x, y);
	float r = length(o);
	float a = atan(o.y, o.x);
	float burst = smoothstep(0.50, 0.95, noise(vec2(a * 15.0, clock * 0.35))) + 0.35 * noise(vec2(a * 34.0 + 5.0, clock * 0.6));
	burst *= exp(-max(r - rim, 0.0) / 26.0) * smoothstep(size.y * 0.5, size.y * 0.22, abs(y)) * smoothstep(0.0, 60.0, len);
	// The ray passes behind the beads and lights up their edges as far as it reaches.
	float open = 1.0;
	float edge = 0.0;
	for (int i = 0; i < 10; i++) {
		float away = length(vec2(p.x - beads[i].x, y)) - beads[i].y;
		float lit = smoothstep(-4.0, 10.0, len - (size.x - rim - beads[i].x));
		open = min(open, smoothstep(-1.5, 0.5, away));
		edge = max(edge, exp(-max(away, 0.0) / (2.0 + beads[i].y * 0.16)) * lit * min(beads[i].y / 14.0, 1.0));
	}
	core *= open;
	hot *= open;
	veil = max(veil, edge * (0.62 + 0.3 * run)) * open;
	burst *= open;
	glint *= open;
	// The body of the ray covers what is behind it, or a blue sky would turn red into pink.
	// Its heart is a paler shade of the same colour, never white.
	vec3 heart = mix(color.rgb, vec3(1.0, 0.97, 0.80), 0.12 + 0.62 * color.g);
	float body = core * (0.80 + 0.20 * run);
	vec3 light = mix(color.rgb, heart, hot * (0.35 + 0.65 * run)) * body;
	light += color.rgb * (veil * (0.34 + 0.20 * run) + burst * 0.62 + glint * 0.9) * (1.0 - body);
	float cover = clamp(body + (veil * 0.30 + burst * 0.45 + glint * 0.5) * (1.0 - body), 0.0, 1.0);
	COLOR = vec4(light * strength, cover * min(strength, 1.0));
}
