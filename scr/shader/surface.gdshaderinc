// What every model of the game is made of. tools/blender/paint.py bakes the pictures:
//   albedo  colour; alpha: where the colour of the side goes
//   normal  the shape of the sculpt
//   orm     ambient occlusion, roughness, metal; alpha: where it glows
// The ring in the plinth is marked with both masks.

uniform sampler2D albedo_map : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D orm_map : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float glow_power = 2.2;
instance uniform vec4 side_color : source_color = vec4(0.90, 0.86, 0.78, 1.0);
instance uniform vec4 ring_color : source_color = vec4(0.22, 0.71, 1.0, 1.0);
instance uniform float ring_power = 2.2;

struct Surface {
	vec3 color;
	float shade; // ambient occlusion
	float rough;
	float metal;
	vec3 light;
	vec3 bump;
};

// Masks are stored from 0.1 on, because WebP forgets colours where alpha is 0.
float mask(float a) {
	return clamp((a - 0.1) / 0.9, 0.0, 1.0);
}

Surface surface(vec2 uv) {
	vec4 a = texture(albedo_map, uv);
	vec4 o = texture(orm_map, uv);
	float side = mask(a.a);
	float lit = mask(o.a);
	float ring = side * lit;
	Surface s;
	s.color = mix(a.rgb, min(a.rgb * side_color.rgb * 1.22, vec3(1.0)), side * (1.0 - lit));
	s.color = mix(s.color, ring_color.rgb * 0.25, ring);
	s.shade = o.r;
	s.rough = o.g;
	s.metal = o.b;
	s.light = mix(a.rgb * a.rgb * glow_power, ring_color.rgb * ring_power, side) * lit;
	s.bump = texture(normal_map, uv).rgb;
	return s;
}
