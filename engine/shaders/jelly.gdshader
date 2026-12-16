shader_type spatial;
// Soft, wet and lit from inside: for creatures that should look like they would not hold their shape if poked.
// Keeps the model's own textures (or, on a part with none, its own colour: albedo_col); adds a slow wobble of the
// surface and a glow that breathes.
// With bubbles (cells to a model unit; 0, none), bubbles swell on the skin and pop, over and over (the Velvet Creeper's
// goo, and the puddle it leaves): each cell of space holds one, at a place and a time of its own, bubble_size of the
// cell across at its biggest, every 1 / bubble_rate seconds; where one is, the skin bulges (its light turns as on a
// dome), shines, and its rim catches the glow. With bubble_light, only where the map is lighter than that (0 to 1): the
// Fizz Mite's pale sac fizzes, its dark legs do not.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap;
uniform sampler2D orm_tex : filter_linear_mipmap;
uniform bool has_normal = false;
uniform bool has_albedo = true;
uniform vec4 albedo_col : source_color = vec4(1.0);
uniform bool has_orm = false;
uniform float amp = 0.02;
uniform float speed = 2.4;
uniform float freq = 7.0;
uniform vec3 glow : source_color = vec3(0.8, 0.3, 1.0);
uniform float glow_energy = 0.6;
uniform float pulse = 0.5;
uniform float wet = 0.75;
uniform float bubbles = 0.0;
uniform float bubble_size = 0.28;
uniform float bubble_rate = 0.5;
uniform float bubble_light = 0.0;

varying vec3 obj;

void vertex() {
	obj = VERTEX;
	float w = sin(TIME * speed + VERTEX.y * freq) + 0.6 * sin(TIME * speed * 1.7 + VERTEX.x * freq * 1.3 + VERTEX.z * freq * 0.7);
	VERTEX += NORMAL * amp * w;
}

vec3 hash3(vec3 p) {
	p = vec3(dot(p, vec3(127.1, 311.7, 74.7)), dot(p, vec3(269.5, 183.3, 246.1)), dot(p, vec3(113.5, 271.9, 124.6)));
	return fract(sin(p) * 43758.5453);
}

// The bubble of this point's cell: x, how far up its dome (0 at the rim or outside, 1 on top); yzw, the way from its
// middle to the point, in the model's space. A bubble keeps inside its cell, so the one cell is all there is to look at.
vec4 bubble(vec3 p) {
	vec3 c = p * bubbles;
	vec3 cell = floor(c);
	vec3 h = hash3(cell);
	float r = clamp(bubble_size, 0.05, 0.3);
	vec3 mid = cell + r + h * (1.0 - 2.0 * r);
	float life = fract(TIME * bubble_rate + h.x * 7.31 + h.z * 3.17);
	float rad = r * smoothstep(0.0, 0.85, life) * step(life, 0.94);
	vec3 off = c - mid;
	float dist = length(off);
	if (rad < 0.01 || dist >= rad) {
		return vec4(0.0);
	}
	return vec4(sqrt(1.0 - (dist * dist) / (rad * rad)), off / rad);
}

void fragment() {
	vec4 a = (has_albedo ? texture(albedo_tex, UV) : vec4(1.0)) * albedo_col;
	ALBEDO = a.rgb;
	if (has_normal) {
		NORMAL_MAP = texture(normal_tex, UV).rgb;
	}
	float rough = has_orm ? texture(orm_tex, UV).g : 0.5;
	ROUGHNESS = mix(rough, 0.08, wet);
	METALLIC = 0.0;
	SPECULAR = 0.7;
	float beat = 0.5 + 0.5 * sin(TIME * 1.9 + UV.y * 9.0 + UV.x * 5.0);
	float rim = pow(1.0 - clamp(dot(normalize(NORMAL), normalize(VIEW)), 0.0, 1.0), 2.5);
	vec3 lit = (a.rgb * glow) * glow_energy * (1.0 - pulse + pulse * beat) + glow * rim * 0.35;
	if (bubbles > 0.0 && dot(a.rgb, vec3(0.3333)) >= bubble_light) {
		vec4 b = bubble(obj);
		if (b.x > 0.0) {
			vec3 tilt = (VIEW_MATRIX * MODEL_MATRIX * vec4(b.yzw, 0.0)).xyz;
			tilt -= NORMAL * dot(tilt, NORMAL);
			float s = clamp(length(b.yzw), 0.0, 0.95);
			NORMAL = normalize(NORMAL * sqrt(1.0 - s * s) + normalize(tilt + vec3(1e-5)) * s);
			ROUGHNESS = 0.03;
			ALBEDO = mix(a.rgb, a.rgb * 1.6 + vec3(0.12), b.x);
			float ring = smoothstep(0.4, 0.0, b.x);          // its thin edge, where the film is seen side on
			lit += mix(glow, vec3(1.0), 0.6) * ring * 0.9;
		}
	}
	EMISSION = lit;
}
