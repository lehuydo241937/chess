// Dusk sky with thin cloud bands and stars.
shader_type sky;

float hash(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

float cloud(vec2 p) {
	return noise(p) * 0.5 + noise(p * 2.1) * 0.27 + noise(p * 4.3) * 0.15 + noise(p * 8.7) * 0.08;
}

void sky() {
	float h = EYEDIR.y;
	vec3 top = vec3(0.030, 0.045, 0.105);
	vec3 mid = vec3(0.090, 0.100, 0.200);
	vec3 glow = vec3(0.50, 0.27, 0.24);
	vec3 deep = vec3(0.012, 0.017, 0.040);
	vec3 col = mix(mid, top, smoothstep(0.0, 0.55, h));
	col = mix(col, glow, exp(-abs(h - 0.02) * 8.0) * 0.80);
	col = mix(col, deep, smoothstep(0.0, -0.40, h));
	vec2 dir = normalize(EYEDIR.xz + vec2(0.0001));
	float around = atan(dir.y, dir.x);
	float c = cloud(vec2(around * 4.0, h * 14.0));
	col += vec3(0.30, 0.20, 0.26) * smoothstep(0.52, 0.80, c) * exp(-abs(h) * 5.0) * 0.6;
	vec2 grid = EYEDIR.xz / max(abs(h), 0.08) * 26.0;
	float star = step(0.9965, hash(floor(grid))) * smoothstep(0.12, 0.45, h);
	col += vec3(0.85, 0.90, 1.0) * star * (0.3 + 0.7 * hash(floor(grid) + 3.0));
	COLOR = col;
}
