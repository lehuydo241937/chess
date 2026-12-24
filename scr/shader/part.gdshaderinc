// Shared by the shaders of the transformation scenes. The Blender scripts store with every
// vertex the centre of the part it belongs to, a random number per part, the joint the part
// turns around and what it is (in the order of ModelParts.KINDS; 15 is the inside of a shard).
#define CENTRE vec3(UV2, CUSTOM0.x)
#define LUCK CUSTOM0.y
#define JOINT vec3(CUSTOM0.zw, CUSTOM1.x)
#define KIND int(CUSTOM1.y + 0.5)
#define TURN(m) NORMAL = (m) * NORMAL; TANGENT = (m) * TANGENT; BINORMAL = (m) * BINORMAL;

mat3 turn(vec3 axis, float a) {
	vec3 n = normalize(axis);
	float c = cos(a);
	float s = sin(a);
	float t = 1.0 - c;
	return mat3(
		vec3(t * n.x * n.x + c, t * n.x * n.y + s * n.z, t * n.x * n.z - s * n.y),
		vec3(t * n.x * n.y - s * n.z, t * n.y * n.y + c, t * n.y * n.z + s * n.x),
		vec3(t * n.x * n.z + s * n.y, t * n.y * n.z - s * n.x, t * n.z * n.z + c));
}

float ramp(float from, float to, float x) {
	return clamp((x - from) / (to - from), 0.0, 1.0);
}

// A motor: starts softly, runs a little too far and comes back.
float servo(float x) {
	float e = smoothstep(0.0, 1.0, x);
	return e + 0.55 * x * x * (1.0 - x) * step(0.4, x) * (x - 0.4);
}

// Something grown shoots out too far and swings back.
float spring(float x) {
	return x <= 0.0 ? 0.0 : (x >= 1.0 ? 1.0 : 1.0 - pow(2.0, -8.0 * x) * cos(x * 10.5));
}

float hash(vec3 p) {
	p = fract(p * vec3(0.1031, 0.1030, 0.0973));
	p += dot(p, p.yxz + 33.33);
	return fract((p.x + p.y) * p.z);
}

float noise(vec3 p) {
	vec3 i = floor(p);
	vec3 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(
		mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

// Thin branching lines: 1 on a vein, 0 beside it.
float veins(vec3 p, float wide) {
	float a = abs(noise(p * 3.1) - 0.5) + 0.35 * abs(noise(p * 7.3 + 4.0) - 0.5);
	return smoothstep(wide, 0.0, a);
}
