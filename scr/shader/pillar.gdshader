// Column of light, fading out towards the top.
shader_type spatial;
render_mode unshaded, blend_add, depth_draw_never, shadows_disabled, cull_disabled;

uniform vec4 glow : source_color = vec4(1.0);
uniform float power = 0.0;
uniform float run = 0.0;

void fragment() {
	float streak = 0.55 + 0.45 * sin(UV.x * 44.0 + sin(UV.x * 13.0) * 3.0) * sin(UV.x * 81.0 + run * 5.0);
	float rise = 0.6 + 0.4 * sin(UV.y * 26.0 + run * 34.0 + UV.x * 12.0);
	float edge = pow(clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 1.4);
	ALBEDO = glow.rgb * streak * rise * edge * power * smoothstep(0.0, 0.9, UV.y);
}
