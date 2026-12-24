// The piece that is being transformed, while something else takes its place.
shader_type spatial;
render_mode cull_disabled;

#include "surface.gdshaderinc"
#include "part.gdshaderinc"

uniform vec4 glow : source_color = vec4(1.0);
uniform int way = 0;
uniform float wake = 0.0; // 0 to 1 before it begins
uniform float progress = 0.0;
uniform float height = 2.0;
uniform float line = 0.0; // what is below this height is covered or burnt
uniform float thin = 1.0;
uniform vec3 targets[10]; // the plates of the robot that the panels turn into

varying float heat;
varying flat int core; // the inside of a shard
varying vec3 spot;
// Parts of an egg or a hero are sculpted from one skin. What is between two of them would be
// drawn out long as soon as they fly apart, so it is left out from then on.
varying float apart;
varying vec3 owner;
varying flat vec3 one_owner;

void vertex() {
	vec3 centre = CENTRE;
	float luck = LUCK;
	core = KIND == 15 ? 1 : 0;
	float dir = luck * 6.2832;
	vec3 p = VERTEX;
	spot = p;
	heat = 0.0;
	apart = 0.0;
	owner = centre;
	vec2 flat_out = centre.xz + vec2(0.0, 0.0001);
	vec2 away = length(flat_out) > 0.04 ? normalize(flat_out) : vec2(cos(dir), sin(dir));
	if (way == 0) {
		// The body gives way under the armour; the head stays as it is until the helmet drops.
		p.xz *= mix(1.0, thin, smoothstep(0.2, 0.5, p.y) * (1.0 - smoothstep(0.55 * height, 0.68 * height, p.y)));
	} else if (way == 1 || way == 5) {
		// Something inside wants out: lumps wander under the surface, then the shell bursts.
		float swell = 0.035 * wake + (way == 1 ? 0.17 : 0.10) * smoothstep(-0.05, 0.38, progress);
		float lump = noise(vec3(p.x * 2.6, p.y * 2.6 - progress * 7.0, p.z * 2.6) + 3.0);
		p += normalize(vec3(p.x, 0.15, p.z) + 0.0001) * swell * (0.25 + 1.5 * lump * lump) * smoothstep(0.1, 0.5, p.y);
		float burst = way == 1 ? 0.36 + 0.10 * luck : 0.20 + 0.18 * (1.0 - centre.y / height) + 0.06 * luck;
		float t = max(progress - burst, 0.0) * 1.9;
		if (t > 0.0) {
			float speed = (way == 1 ? 2.6 : 1.7) + 1.6 * fract(luck * 7.0);
			vec3 fly = vec3(away.x * speed, (way == 1 ? 1.6 : 2.6) + 1.6 * fract(luck * 13.0), away.y * speed) * t;
			fly.y -= (way == 1 ? 7.0 : 3.0) * t * t;
			mat3 tumble = turn(vec3(away.y, 0.3, -away.x), t * (5.0 + 6.0 * luck));
			float left = 1.0 - smoothstep(0.30, 0.70, t);
			p = centre + fly + tumble * (p - centre) * left;
			p.y = max(p.y, 0.03);
			TURN(tumble)
			heat = left;
			apart = 1.0;
		}
	} else if (way == 6) {
		// A lock clicks round, half a turn in all. Then the big panels move on their hinges: the
		// crown opens in six petals, the stem in two doors, the foot splits in two. They fold
		// again and disappear into the plates of the robot.
		float open = smoothstep(0.2, 1.0, wake);
		float storey = centre.y > 0.60 * height ? 2.0 : (centre.y > 0.24 * height ? 1.0 : 0.0);
		float clicks = servo(ramp(-0.13, -0.05, progress)) + servo(ramp(-0.02, 0.06, progress)) + servo(ramp(0.09, 0.17, progress));
		mat3 lock = turn(vec3(0.0, 1.0, 0.0), (storey == 1.0 ? -1.0 : 1.0) * clicks * 1.0472);
		p = lock * (centre + vec3(away.x, 0.0, away.y) * 0.035 * open + (p - centre) * mix(1.0, 0.95, open));
		// Where the panel is once the lock has stopped, and which one it belongs to.
		float s = centre.x > 0.0 ? -1.0 : 1.0;
		float petal = floor((atan(-centre.z, -centre.x) / 6.2832 + 1.0) * 6.0 + 0.5);
		float at = petal * 1.0472;
		int group = storey == 2.0 ? int(mod(petal, 6.0)) : (storey == 1.0 ? 6 : 8) + (s > 0.0 ? 1 : 0);
		float start = storey == 2.0 ? 0.17 + 0.012 * mod(petal, 6.0) : (storey == 1.0 ? 0.25 : 0.32);
		float first = servo(ramp(start, start + 0.12, progress));
		float second = servo(ramp(start + 0.13, start + 0.25, progress));
		float travel = smoothstep(start + 0.22, start + 0.42, progress);
		vec3 out_way = storey == 2.0 ? vec3(cos(at), 0.0, sin(at)) : vec3(s, 0.0, 0.0);
		vec3 hinge = vec3(0.0, 0.60 * height, 0.0) + out_way * 0.20;
		vec3 middle = out_way * 0.22 + vec3(0.0, 0.80 * height, 0.0);
		vec3 slide = vec3(0.0);
		mat3 fold = turn(vec3(out_way.z, 0.0, -out_way.x), first * 1.5 + second * 0.9);
		if (storey == 1.0) {
			hinge = vec3(s * 0.12, 0.42 * height, -0.30);
			middle = vec3(s * 0.20, 0.42 * height, 0.0);
			slide = out_way * 0.16 * first;
			fold = turn(vec3(0.0, 1.0, 0.0), s * (first * 1.5708 + second * 0.5)) * turn(vec3(0.0, 0.0, 1.0), -s * second * 1.5708);
		} else if (storey == 0.0) {
			hinge = vec3(s * 0.34, 0.12 * height, 0.0);
			middle = hinge;
			slide = out_way * 0.42 * first + vec3(0.0, 0.10 * second, 0.0);
			fold = turn(vec3(0.0, 1.0, 0.0), s * first * 1.5708) * turn(vec3(0.0, 0.0, 1.0), s * second * 1.5708);
		}
		mat3 roll = turn(out_way + vec3(0.0, 0.4, 0.0), travel * 3.1416);
		vec3 reached = hinge + slide + fold * (middle - hinge);
		vec3 place = mix(reached, targets[group], travel) + out_way * sin(travel * 3.1416) * 0.30;
		vec3 turned = hinge + slide + fold * (p - hinge);
		owner = vec3(float(group));
		if (progress > start) {
			apart = 1.0;
			p = place + roll * (turned - reached) * (1.0 - smoothstep(0.25, 1.0, travel));
			TURN(roll * fold * lock)
		} else {
			TURN(lock)
		}
		// Light in the seams while it is closed; bare metal once the panels move.
		heat = open * (1.0 - 0.85 * ramp(start, start + 0.10, progress));
	}
	one_owner = owner;
	VERTEX = p;
}

void fragment() {
	if (apart > 0.0 && distance(owner, one_owner) > 0.002) discard;
	float rim = pow(1.0 - clamp(abs(dot(NORMAL, VIEW)), 0.0, 1.0), 2.5);
	Surface s = surface(UV);
	vec3 color = s.color;
	vec3 light = vec3(0.0);
	ROUGHNESS = s.rough;
	METALLIC = s.metal;
	if (way == 0) {
		if (spot.y < line) discard;
		float hot = wake * 0.30 + smoothstep(0.75, 0.0, spot.y - line) * smoothstep(0.0, 0.10, progress) * 0.9;
		light = mix(glow.rgb, vec3(1.0, 0.85, 0.5), 0.4 * hot) * hot * (0.55 + rim) + vec3(1.0, 0.8, 0.45) * smoothstep(0.06, 0.0, spot.y - line) * step(0.001, line) * 2.0;
	} else if (way == 1) {
		float v = veins(spot, 0.01 + 0.06 * wake * smoothstep(height * 1.2 * wake + 0.3, 0.0, spot.y) + 0.03 * smoothstep(0.0, 0.3, progress)) * (1.0 - 0.8 * heat);
		color = mix(color, vec3(0.20, 0.06, 0.22), 0.85 * smoothstep(-0.10, 0.30, progress) * smoothstep(0.35, 0.65, noise(spot * 3.0) * 0.6 + 0.6 * smoothstep(0.0, 0.35, progress)));
		light = glow.rgb * v * (0.7 + 0.5 * sin(progress * 50.0)) * max(wake, 0.0) * 1.7;
		ROUGHNESS = mix(s.rough, 0.15, wake);
		if (core == 1) { color = vec3(0.42, 0.10, 0.20) * (0.5 + s.color.g); light = glow.rgb * 0.35 * (1.0 - heat); ROUGHNESS = 0.1; }
	} else if (way == 2) {
		float rise = (wake * 0.55 + smoothstep(-0.05, 0.22, progress) * 0.75) * height;
		float edge = rise + 0.35 * (noise(vec3(spot.x * 5.0, 2.0, spot.z * 5.0)) - 0.5) - spot.y;
		float wet = smoothstep(0.0, 0.08, edge);
		color = mix(color, vec3(0.012, 0.018, 0.014), wet);
		ROUGHNESS = mix(s.rough, 0.05, wet);
		light = glow.rgb * (smoothstep(0.10, 0.0, abs(edge)) * 1.4 * step(0.01, wake) + wet * rim * 0.5 + wet * veins(spot * 0.8, 0.045) * 0.8);
	} else if (way == 3 || way == 4) {
		// Fire winds up around it.
		float a = atan(spot.z, spot.x) / 6.2832 + 0.5;
		float edge = spot.y + a * 0.55 + 0.16 * (noise(spot * 8.0) - 0.5) - line;
		if (edge < 0.0 && line > 0.0) discard;
		light = vec3(1.0, 0.75, 0.30) * smoothstep(0.07, 0.0, edge) * step(0.001, line) * 3.0 + glow.rgb * smoothstep(0.45, 0.0, edge) * step(0.001, line) * 1.1 + glow.rgb * rim * wake * 0.5;
		color = mix(color, vec3(0.03), smoothstep(0.30, 0.0, edge) * step(0.001, line) * 0.85);
	} else if (way == 5) {
		// Scales show through, glowing at the seams.
		vec2 q = vec2(atan(spot.z, spot.x) * 3.2, spot.y * 5.5);
		q.x += mod(floor(q.y), 2.0) * 0.5;
		vec2 f = fract(q) - vec2(0.5, 1.0);
		float seam = smoothstep(0.10, 0.0, abs(length(f * vec2(1.0, 0.9)) - 0.52));
		float grown = smoothstep(height * 1.3 * max(wake, 0.0), height * 1.3 * max(wake, 0.0) - 0.4, spot.y);
		color = mix(color, glow.rgb * 0.35, 0.6 * grown * smoothstep(-0.1, 0.2, progress));
		light = glow.rgb * seam * grown * 1.8 + glow.rgb * smoothstep(0.0, 0.3, progress) * 0.35;
		if (core == 1) { color = vec3(0.10, 0.03, 0.02); light = vec3(1.0, 0.55, 0.15) * 2.0; }
	} else {
		if (core == 1) { color = vec3(0.16, 0.12, 0.09); METALLIC = 0.8; ROUGHNESS = 0.35; light = glow.rgb * heat; }
		light += glow.rgb * rim * heat * 0.10;
	}
	ALBEDO = color;
	AO = core == 1 ? 1.0 : s.shade;
	AO_LIGHT_AFFECT = 0.55;
	NORMAL_MAP = s.bump;
	EMISSION = (core == 1 ? vec3(0.0) : s.light) + light;
}
