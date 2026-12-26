shader_type canvas_item;
// An area's map picture under its fog: `seen` is one pixel a tile (white = uncovered), stretched smoothly, so the edge of
// what you know is soft. Panning and zooming only move the picture; nothing is ever painted again.
uniform sampler2D seen : filter_linear, repeat_disable;
uniform vec3 fog : source_color = vec3(0.043, 0.043, 0.055);

void fragment() {
	COLOR = vec4(mix(fog, texture(TEXTURE, UV).rgb, smoothstep(0.2, 0.75, texture(seen, UV).r)), COLOR.a);
}
