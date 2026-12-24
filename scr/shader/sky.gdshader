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
	vec3 mid = vec3(0.105, 0.105, 0.195);
	vec3 glow = vec3(0.50, 0.27, 0.24);
	vec3 deep = vec3(0.048, 0.047, 0.086);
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
	if (AT_CUBEMAP_PASS) {
		// What metal and varnish mirror: a night sky would leave them black, so they see a hall
		// with a warm window on the side of the sun and a cool one across from it.
		col = mix(vec3(0.16, 0.14, 0.16), vec3(0.42, 0.47, 0.62), smoothstep(-0.35, 0.85, h));
		col += vec3(0.80, 0.58, 0.42) * exp(-abs(h - 0.10) * 6.0);
		col += vec3(2.6, 2.2, 1.7) * smoothstep(0.82, 0.96, dot(EYEDIR, normalize(vec3(-0.41, 0.71, 0.58))));
		col += vec3(0.9, 1.1, 1.5) * smoothstep(0.80, 0.95, dot(EYEDIR, normalize(vec3(0.62, 0.45, -0.64))));
	}
	COLOR = col;
}
