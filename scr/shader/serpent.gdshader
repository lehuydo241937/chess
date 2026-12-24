// Bends the straight dragon along its flight: in from afar, around the piece from the feet to
// the head, over it and down into its chest. The model's z is the distance along the body.
shader_type spatial;

#include "surface.gdshaderinc"
#include "part.gdshaderinc"

uniform vec4 glow : source_color = vec4(1.0);
uniform float at = -20.0; // how far the neck has come; 0 is where the coil begins
uniform float radius = 1.15;
uniform float top = 2.0;
uniform float coil = 10.0; // length of the way around the piece
uniform float dive = 3.4;
uniform float girth = 1.0;

varying float gone;

vec3 path(float s) {
	float a = max(s, 0.0) / radius;
	if (s < 0.0) {
		return vec3(radius + 0.075 * s * s, 0.45 + 0.040 * s * s + 0.25 * sin(s * 0.9), s);
	}
	if (s < coil) {
		return vec3(radius * cos(a), 0.45 + (top - 0.45) * s / coil, radius * sin(a));
	}
	float u = clamp((s - coil) / dive, 0.0, 1.0);
	float r = radius * (1.0 - u * u);
	return vec3(r * cos(a), mix(top, top * 0.52, u * u) + 0.95 * sin(u * 3.1416), r * sin(a));
}

void vertex() {
	float s = at + VERTEX.z;
	vec3 here = path(s);
	vec3 ahead = normalize(path(s + 0.08) - path(s - 0.08) + vec3(0.0, 0.0, 0.0001));
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), ahead));
	vec3 up = cross(ahead, side);
	float u = clamp((s - coil) / dive, 0.0, 1.0);
	float size = girth * (1.0 - smoothstep(0.45, 1.0, u));
	gone = smoothstep(0.3, 0.9, u);
	VERTEX = here + (side * VERTEX.x + up * VERTEX.y) * size;
	TURN(mat3(side, up, ahead))
}

void fragment() {
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.2);
	Surface s = surface(UV);
	ALBEDO = s.color;
	METALLIC = s.metal;
	ROUGHNESS = s.rough;
	AO = s.shade;
	AO_LIGHT_AFFECT = 0.55;
	NORMAL_MAP = s.bump;
	EMISSION = s.light + s.color * 0.18 + glow.rgb * (rim * 0.8 + gone * 2.5);
}
