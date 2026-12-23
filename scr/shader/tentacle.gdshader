// Bends the straight tentacle. It leans towards its local +z.
shader_type spatial;

#include "part.gdshaderinc"

uniform vec4 albedo : source_color = vec4(1.0);
uniform float metallic = 0.0;
uniform float roughness = 0.6;
uniform vec4 emission : source_color = vec4(0.0, 0.0, 0.0, 1.0);
uniform float emission_power = 0.0;
uniform vec4 glow : source_color = vec4(1.0);
instance uniform float rise = 0.0; // 0 under the ground, 1 all the way out
instance uniform float curl = 0.0; // total bend in radians
instance uniform float wave = 0.0; // running time plus a phase

const float TALL = 3.0;

void vertex() {
	float s = clamp(VERTEX.y / TALL, 0.0, 1.0);
	float bend = abs(curl) < 0.01 ? 0.01 : curl;
	float a = bend * s;
	vec3 mid = vec3(0.0, sin(a) / bend * TALL, (1.0 - cos(a)) / bend * TALL);
	mid.x += sin(wave * 4.0 + s * 5.0) * 0.28 * s * s;
	mid.z += cos(wave * 3.3 + s * 4.0) * 0.16 * s * s;
	mat3 lean = turn(vec3(1.0, 0.0, 0.0), a);
	VERTEX = mid + lean * vec3(VERTEX.x, 0.0, VERTEX.z);
	VERTEX.y -= (1.0 - rise) * (TALL + 0.1);
	NORMAL = lean * NORMAL;
}

void fragment() {
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.4);
	ALBEDO = albedo.rgb * COLOR.rgb;
	METALLIC = metallic;
	ROUGHNESS = 0.18;
	EMISSION = emission.rgb * emission_power * 0.35 + glow.rgb * rim * 0.45;
}
