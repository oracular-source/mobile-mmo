shader_type canvas_item;
// A hero's body sheet holds colour numbers (0 = nothing); this paints them with his palette (hero_set.gd).
uniform sampler2D palette : filter_nearest, repeat_disable;
varying vec4 tint;

void vertex() {
	tint = COLOR;
}

void fragment() {
	float n = floor(texture(TEXTURE, UV).r * 255.0 + 0.5);
	COLOR = n < 0.5 ? vec4(0.0) : texture(palette, vec2((n + 0.5) / float(textureSize(palette, 0).x), 0.5)) * tint;
}
