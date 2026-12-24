// Turns the parts of a model into something that is put on, grows, or unfolds.
shader_type spatial;

#include "surface.gdshaderinc"
#include "part.gdshaderinc"

uniform vec4 glow : source_color = vec4(1.0);
uniform int way = 0; // Entrance.WAYS: armoury, infest, ritual, warrior, rider, become, unfold
uniform vec2 times[15]; // begin and length per kind of part, as a share of the progress
uniform float progress = 0.0; // 0 nothing there, 1 the last part arrives, 1.4 cooled down
uniform float height = 2.0;
uniform float reach = 1.0; // half the width of the model, 1 for a single square
uniform float flash = 0.0;
uniform mat4 mount = mat4(1.0); // where the riding dragon is
uniform float swim = 0.0; // how much it winds in flight

const int BASE = 0;
const int BODY = 1;
const int LEGS = 2;
const int TORSO = 3;
const int SHOULDER = 4;
const int ARM = 5;
const int HEAD = 6;
const int GEAR = 7;
const int WEAPON = 8;
const int MOUNT = 9;
const int WHEEL = 10;
const int WING = 11;
const int CLOTH = 12;
const int SPIKE = 13;
const int SAC = 14;

varying float heat;
varying vec3 spot;
// Where two parts are sculpted from one skin, the triangles between them would be drawn out
// long while the parts are apart: they are left out until both have arrived.
varying float apart;
varying vec3 owner;
varying flat vec3 one_owner;

void vertex() {
	vec3 centre = CENTRE;
	vec3 joint = JOINT;
	int kind = min(KIND, SAC);
	float luck = LUCK;
	float dir = luck * 6.2832;
	float up = clamp(centre.y / height, 0.0, 1.0);
	// Parts of one kind follow each other from the ground up, a little out of step.
	float order = 0.6 * up + 0.4 * luck;
	vec2 when = times[kind];
	float late = 0.4; // how much of its time a kind spends on waiting for its turn
	if (way == 5) { // growth travels outwards from the heart
		vec3 far = (centre - vec3(0.0, height * 0.36, 0.0)) / vec3(reach, height * 0.6, reach);
		order = clamp(length(far) * 0.62, 0.0, 1.0);
		late = 0.65;
	}
	if (kind == WING && way != 6) order = 0.5; // a wing opens as a whole
	float due = when.x + when.y * (order * late + 1.0 - late);
	float k = clamp(1.0 - (due - progress) / (when.y * (1.0 - late)), 0.0, 1.0);
	float after = clamp((progress - due) / 0.30, 0.0, 1.0);

	vec3 p = VERTEX;
	vec3 pivot = centre;  // the part turns and grows around this point of the finished model
	vec3 shift = vec3(0.0);
	mat3 spin = mat3(1.0);
	vec3 size = vec3(k > 0.0 ? 1.0 : 0.0);
	heat = k < 1.0 ? 1.0 : 1.0 - after;
	vec2 flat_out = centre.xz + vec2(0.0, 0.0001);
	vec2 side_way = length(flat_out) > 0.10 ? normalize(flat_out) : vec2(cos(dir), sin(dir));

	if (kind == WING && way != 6) {
		// Wings unfold from the back, whatever else happens.
		float e = way == 5 ? smoothstep(0.0, 1.0, k) + 0.10 * sin(k * 9.42) * (1.0 - k) : spring(k);
		float s = joint.x < 0.0 ? -1.0 : 1.0;
		pivot = joint;
		spin = turn(vec3(0.0, 0.0, 1.0), -s * (1.0 - e) * 2.0) * turn(vec3(0.0, 1.0, 0.0), s * (1.0 - e) * 0.9);
		size *= mix(0.15, 1.0, smoothstep(0.0, 0.5, k));
	} else if (kind == CLOTH && way != 1) {
		// Cloth rolls down from the shoulders and swings.
		float e = smoothstep(0.0, 1.0, k);
		pivot = joint;
		size *= vec3(mix(0.7, 1.0, e), mix(0.05, 1.0, e), mix(0.5, 1.0, e));
		shift.z -= sin(k * 6.0 + p.y * 3.0) * 0.18 * (1.0 - e) * step(0.001, k);
	} else if (way == 0) {
		if (kind == BODY || kind == ARM) {
			// White-hot metal pushes out of the piece.
			float e = 1.0 - pow(1.0 - k, 3.0);
			pivot = joint;
			size *= e;
		} else {
			// Armour: flies in, waits in front of its place, slams home. Breastplate from the
			// front, backplate from behind.
			vec3 out_way = normalize(vec3(side_way.x, 0.10, side_way.y));
			if (kind == TORSO && reach < 1.1) out_way = vec3(0.0, 0.06, centre.z > -0.02 ? 1.0 : -1.0);
			if (kind == HEAD) out_way = normalize(vec3(side_way.x * 0.10, 1.0, 0.10));
			if (kind == GEAR) out_way = normalize(vec3(side_way.x * 0.5, 0.25, -0.8));
			if (kind == WEAPON) out_way = normalize(vec3(side_way.x * 1.2, 0.35, 0.65));
			if (kind == BASE) out_way = vec3(0.0, -0.4, 0.0);
			// Big plates would fill the picture if they came past the camera.
			if (reach > 1.1 && kind != BASE) out_way = normalize(vec3(out_way.x + 0.3 * sign(centre.x + 0.01), out_way.y + 0.3, min(out_way.z, 0.15)));
			float fly = 1.0 - pow(1.0 - ramp(0.0, 0.42, k), 2.6);
			float slam = pow(ramp(0.84, 1.0, k), 2.2);
			float wait = (0.55 + 0.20 * luck) * (0.6 + 0.4 * reach) * (kind == WEAPON ? 1.5 : 1.0);
			vec3 far = out_way * (4.6 + 2.0 * luck) * mix(1.0, reach, 0.4) + vec3(0.0, 1.0 + 1.6 * luck, 0.0) * (kind == BASE ? 0.0 : 1.0);
			shift = mix(mix(far, out_way * wait, fly), vec3(0.0), slam);
			shift.y += 0.05 * sin(k * 18.0 + dir) * fly * (1.0 - slam);
			vec3 axis = kind == WEAPON ? vec3(1.0, 0.15, 0.0) : normalize(vec3(cos(dir), 0.6, sin(dir)));
			float loose = kind == WEAPON ? 9.42 : 1.9;
			spin = turn(axis, (1.0 - fly) * loose + 0.16 * (1.0 - slam) * step(k, 0.999));
			size *= 1.0 + 0.10 * sin(after * 3.1416) * (1.0 - after);
			heat = k < 0.84 ? 0.0 : 1.0 - after;
		}
	} else if (way == 1) {
		// From the inside out.
		vec3 core = vec3(centre.x * 0.12, centre.y * 0.62 + 0.15, centre.z * 0.12);
		vec3 out_way = normalize(centre - core + vec3(0.0, 0.05, 0.0));
		float e = kind == SPIKE || kind == ARM || kind == LEGS ? spring(k) : spring(k * 0.8);
		if (k >= 1.0) e = 1.0;
		shift = (core - centre) * (1.0 - e);
		size *= max(e, 0.0);
		// Whatever breaks through is drawn out long and thin at first.
		vec3 q = p - centre;
		float along = dot(q, out_way);
		p += out_way * along * (kind == SPIKE ? 0.9 : 0.35) * (1.0 - k);
		p += normalize(q + vec3(0.0001)) * 0.05 * sin(progress * 60.0 + p.y * 9.0 + dir) * (1.0 - after) * step(0.001, k);
		if (kind == SAC) size *= 1.0 + 0.25 * sin(after * 14.0) * (1.0 - after);
	} else if (way == 2) {
		// Called up from below: the model rises as one, still winding. The scene moves it.
		size = vec3(progress > 0.48 ? 1.0 : 0.0);
		float wind = 1.0 - smoothstep(0.50, 0.97, progress);
		pivot = vec3(0.0);
		spin = turn(vec3(0.0, 1.0, 0.0), wind * (1.2 + p.y * 0.5));
		p.xz *= 1.0 + 0.10 * wind * sin(p.y * 7.0 + progress * 26.0);
	} else if (way == 3 || way == 4) {
		if (kind == MOUNT) {
			size = vec3(progress > 0.0 ? 1.0 : 0.0);
			pivot = vec3(0.0);
			p.x += swim * sin(p.z * 1.5 - progress * 34.0) * 0.34;
			p.y += swim * sin(p.z * 1.9 - progress * 34.0 + 1.0) * 0.20;
			spin = mat3(mount);
			shift = mount[3].xyz;
			heat = swim * 0.5;
		} else if (kind == BODY || kind == ARM) {
			float e = 1.0 - pow(1.0 - k, 3.0);
			pivot = joint;
			size *= e;
		} else if (kind != BASE) {
			// Armour rides in the wake of the dragon, once around and home.
			float e = 1.0 - pow(1.0 - k, 2.2);
			float a = (1.0 - e) * (4.4 + luck * 1.6);
			spin = turn(vec3(0.0, 1.0, 0.0), a);
			vec3 wide = vec3(side_way.x, 0.0, side_way.y) * (1.0 - e) * (1.5 + (kind == WEAPON ? 1.4 : 0.5 * luck)) * mix(1.0, reach, 0.6);
			vec3 goal = spin * (centre * vec3(1.0, 0.0, 1.0) + wide);
			shift = goal - centre * vec3(1.0, 0.0, 1.0);
			shift.y = (1.0 - e) * (kind == HEAD || kind == WEAPON ? 1.7 : -0.5 + 0.6 * luck);
			size *= smoothstep(0.0, 0.25, k);
			if (kind == WEAPON) spin = spin * turn(vec3(1.0, 0.0, 0.0), (1.0 - e) * 5.0);
			size *= 1.0 + 0.12 * sin(after * 3.1416) * (1.0 - after);
		} else {
			size *= smoothstep(0.0, 1.0, k);
		}
	} else if (way == 5) {
		// Growing: every limb pushes out of the one before it, slowly and with weight.
		float e = smoothstep(0.0, 1.0, k) + 0.12 * sin(k * 3.1416) * k;
		vec3 heart = vec3(centre.x * 0.35, mix(height * 0.34, centre.y, 0.45), centre.z * 0.35);
		pivot = centre;
		shift = (heart - centre) * (1.0 - e);
		size *= max(e, 0.0);
		spin = turn(vec3(side_way.y, 0.0, -side_way.x), (1.0 - e) * 0.9);
		// A shiver runs through the scales once they are out.
		p += NORMAL * 0.05 * sin(after * 12.0) * (1.0 - after) * step(1.0, k);
		if (kind == BASE) { shift = vec3(0.0); spin = mat3(1.0); }
	} else {
		// Machine: every part turns out of its joint, first on one axis, then on the other.
		float a = servo(ramp(0.0, 0.48, k));
		float b = servo(ramp(0.52, 1.0, k));
		float s = centre.x < -0.02 ? -1.0 : 1.0;
		pivot = joint;
		if (kind == ARM || kind == SHOULDER || kind == WING) {
			spin = turn(vec3(1.0, 0.0, 0.0), (1.0 - a) * 3.1416) * turn(vec3(0.0, 0.0, 1.0), s * (1.0 - b) * 1.5708);
		} else if (kind == LEGS || kind == WHEEL || kind == MOUNT) {
			spin = turn(vec3(0.0, 1.0, 0.0), s * (1.0 - a) * 1.5708) * turn(vec3(1.0, 0.0, 0.0), -(1.0 - b) * 2.4);
		} else if (kind == HEAD) {
			spin = turn(vec3(0.0, 1.0, 0.0), (1.0 - a) * 3.1416 + (1.0 - b) * 3.1416);
			shift.y = -(1.0 - b) * 0.42 - (1.0 - a) * 0.25;
		} else if (kind == GEAR) {
			spin = turn(vec3(1.0, 0.0, 0.0), -(1.0 - a) * 1.5708 - (1.0 - b) * 1.5708);
		} else if (kind == WEAPON) {
			spin = turn(vec3(1.0, 0.0, 0.0), (1.0 - a) * 3.1416) * turn(vec3(0.0, 1.0, 0.0), s * (1.0 - b) * 3.1416);
		} else if (kind != BASE) {
			spin = turn(vec3(0.0, 1.0, 0.0), (1.0 - a) * 1.5708 * (luck > 0.5 ? 1.0 : -1.0)) * turn(vec3(1.0, 0.0, 0.0), (1.0 - b) * 3.1416);
		}
		// Folded up inside the piece until its turn comes, then full size at once.
		size *= mix(0.30, 1.0, smoothstep(0.0, 0.40, k));
		shift += (vec3(0.0, height * 0.40, 0.0) - joint) * vec3(0.75, 0.5, 0.75) * (1.0 - a) * (kind == BASE ? 0.0 : 1.0);
		// The body crouches until the legs have locked.
		if (kind != BASE && kind != LEGS && kind != WHEEL) {
			shift.y -= 0.24 * height * (1.0 - servo(ramp(times[LEGS].x, times[LEGS].x + times[LEGS].y, progress))) * step(0.3, up);
		}
		heat = k < 1.0 ? 0.45 : (1.0 - after) * 0.8;
	}
	if (progress >= 1.4) heat = 0.0;
	owner = way == 1 || way == 2 || way == 5 || kind == MOUNT ? vec3(0.0) : centre;
	one_owner = owner;
	apart = 1.0 - k;
	spot = p;
	VERTEX = pivot + shift + spin * ((p - pivot) * size);
	if (way == 5 && kind != BASE) { // and all of it keeps growing until the last scale is out
		VERTEX = vec3(0.0, 0.2, 0.0) + (VERTEX - vec3(0.0, 0.2, 0.0)) * mix(0.45, 1.0, smoothstep(0.12, 0.98, progress));
	}
	TURN(spin)
}

void fragment() {
	if (apart > 0.0 && distance(owner, one_owner) > 0.002) discard;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.5);
	Surface s = surface(UV);
	vec3 color = s.color;
	vec3 light = glow.rgb * (heat * heat * (0.30 + 1.5 * rim) + flash * (0.10 + 1.3 * rim));
	ROUGHNESS = s.rough;
	if (way == 0) {
		// Fresh from the forge: orange with a white edge.
		light = mix(glow.rgb, vec3(1.0, 0.86, 0.55), 0.35 * heat) * (heat * heat * (0.55 + 1.2 * rim)) + glow.rgb * flash * (0.08 + 1.2 * rim);
	} else if (way == 1) {
		// Wet and still pulsing.
		light = glow.rgb * (heat * (0.10 + 0.9 * rim) + heat * heat * veins(spot, 0.10) * 0.9 + flash * (0.06 + 1.0 * rim));
		ROUGHNESS = mix(s.rough, 0.08, heat);
	} else if (way == 2) {
		// Black slime runs off, from the top down.
		float dry = smoothstep(0.55, 1.15, progress) * (height + 1.2) - 0.6;
		float wet = smoothstep(-0.25, 0.25, (height - dry) - spot.y + 0.22 * (noise(vec3(spot.xz * 9.0, 1.0)) - 0.5) * 3.0);
		if (progress >= 1.3) wet = 0.0;
		color = mix(color, vec3(0.012, 0.018, 0.014), wet);
		ROUGHNESS = mix(s.rough, 0.05, wet);
		light = glow.rgb * (wet * rim * 0.55 + wet * veins(spot * 0.8, 0.045) * 0.8 + flash * (0.06 + 1.0 * rim));
	}
	ALBEDO = color;
	METALLIC = s.metal;
	AO = s.shade;
	AO_LIGHT_AFFECT = 0.55;
	NORMAL_MAP = s.bump;
	EMISSION = s.light + light;
}
