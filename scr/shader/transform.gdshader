// Puts a model together from its parts. The Blender scripts store the centre of the part a
// vertex belongs to in UV and UV2.x, and a random number per part in UV2.y.
shader_type spatial;

uniform vec4 albedo : source_color = vec4(1.0);
uniform float metallic = 0.0;
uniform float roughness = 0.6;
uniform vec4 emission : source_color = vec4(0.0, 0.0, 0.0, 1.0);
uniform float emission_power = 0.0;
uniform vec4 glow : source_color = vec4(1.0);
uniform int style = 0; // 0 Iron, 1 Eldritch, 2 Dragon, 3 Aether
uniform float progress = 0.0; // 0 nothing there, 1 the last part arrives, 1.3 cooled down
uniform float height = 2.0;
uniform float flash = 0.0;

varying float heat;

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

void vertex() {
	vec3 centre = vec3(UV, UV2.x);
	float luck = UV2.y;
	float dir = luck * 6.2832;
	// From the ground up, a little out of step.
	float begin = (clamp(centre.y / height, 0.0, 1.0) * 0.72 + luck * 0.28) * 0.62;
	float k = clamp((progress - begin) / 0.38, 0.0, 1.0);
	float after = clamp((progress - begin - 0.38) / 0.28, 0.0, 1.0);
	vec3 at = centre;
	mat3 spin = mat3(1.0);
	float size = 1.0;
	heat = k < 1.0 ? 1.0 : 1.0 - after;
	if (style == 0) {
		// Plates fly in, slam home and cool down.
		vec3 out_way = normalize(vec3(centre.x, 0.0, centre.z) + vec3(cos(dir), 0.0, sin(dir)) * 0.4);
		vec3 from = centre + out_way * (2.0 + 2.6 * luck) + vec3(0.0, 1.2 + 2.0 * fract(luck * 7.0), 0.0);
		at = mix(from, centre, pow(k, 2.4));
		spin = turn(vec3(cos(dir * 3.0), 0.4, sin(dir * 3.0)), (1.0 - k) * 5.0);
		size = smoothstep(0.0, 0.22, k) * (1.0 + 0.25 * sin(after * 3.1416) * (1.0 - after));
	} else if (style == 1) {
		// Flesh swells out of the ground.
		float e = 1.0 - pow(2.0, -8.0 * k) * cos(k * 11.0);
		size = k <= 0.0 ? 0.0 : mix(e, 1.0, step(1.0, k)) * (1.0 + 0.10 * sin(after * 9.0) * (1.0 - after));
		at = mix(vec3(centre.x * 0.3, -0.15, centre.z * 0.3), centre, smoothstep(0.0, 0.85, k));
		at.xz += vec2(sin(k * 9.0 + dir), cos(k * 9.0 + dir)) * 0.22 * sin(k * 3.1416);
	} else if (style == 2) {
		// Scales ride a whirl of fire inwards.
		float e = 1.0 - pow(1.0 - k, 3.0);
		float a = (1.0 - e) * (5.0 + luck * 2.5);
		vec2 flat_at = centre.xz * (1.0 + (1.0 - e) * 1.2) + vec2(cos(dir), sin(dir)) * (1.0 - e) * 1.5;
		spin = turn(vec3(0.0, 1.0, 0.0), a);
		at = spin * vec3(flat_at.x, 0.0, flat_at.y);
		at.y = mix(-0.2 + luck * 0.6, centre.y, e) + sin(e * 3.1416) * 0.7;
		size = smoothstep(0.0, 0.35, k);
	} else {
		// Parts unfold from the core, one axis at a time.
		float up = smoothstep(0.05, 0.28, k);
		float side = smoothstep(0.36, 0.60, k);
		float deep = smoothstep(0.68, 0.92, k);
		at = vec3(centre.x * side, mix(height * 0.42, centre.y, up), centre.z * deep);
		spin = turn(vec3(0.0, 1.0, 0.0), (1.0 - side) * 1.5708) * turn(vec3(1.0, 0.0, 0.0), (1.0 - deep) * 1.5708);
		size = k <= 0.0 ? 0.0 : 0.25 + 0.45 * side + 0.30 * deep;
	}
	VERTEX = at + spin * (VERTEX - centre) * size;
	NORMAL = spin * NORMAL;
}

void fragment() {
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.5);
	ALBEDO = albedo.rgb * COLOR.rgb;
	METALLIC = metallic;
	ROUGHNESS = roughness;
	EMISSION = emission.rgb * emission_power + glow.rgb * (heat * heat * (0.30 + 1.5 * rim) + flash * (0.25 + 1.8 * rim));
}
