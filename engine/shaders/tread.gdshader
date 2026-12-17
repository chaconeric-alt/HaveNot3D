// The belt of a tread (ActorTreads, engine/actor/treads.gd): rubber blocks with a groove between each and one down the
// middle, rolled along the belt by how far that side has run (`roll`, in links, one per tread), so a running tread reads
// as running and a stopped one as stopped. Its UV: x along the belt in links (a block and its groove to a unit), y
// across it from 0 to 1 (its edges a little beyond).
shader_type spatial;
render_mode cull_disabled;

instance uniform float roll = 0.0;
uniform vec4 rubber : source_color = vec4(0.15, 0.15, 0.16, 1.0);
uniform vec4 groove : source_color = vec4(0.035, 0.035, 0.04, 1.0);

void fragment() {
	float u = fract(UV.x - roll);
	float block = smoothstep(0.0, 0.07, u) * (1.0 - smoothstep(0.68, 0.75, u));
	float across = abs(UV.y - 0.5);
	block *= smoothstep(0.025, 0.05, across) * (1.0 - smoothstep(0.47, 0.5, across));
	ALBEDO = mix(groove.rgb, rubber.rgb, block);
	ROUGHNESS = mix(0.95, 0.72, block);
}
