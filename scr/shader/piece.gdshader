// A model that stands on the board.
shader_type spatial;

#include "surface.gdshaderinc"

void fragment() {
	Surface s = surface(UV);
	ALBEDO = s.color;
	ROUGHNESS = s.rough;
	METALLIC = s.metal;
	AO = s.shade;
	AO_LIGHT_AFFECT = 0.55;
	NORMAL_MAP = s.bump;
	EMISSION = s.light;
}
