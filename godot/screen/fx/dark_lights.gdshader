shader_type canvas_item;
// The area's darkness with soft holes where a light moves (dark_lights.gd). Same sum as the web game's light stamps:
// near the light the night colour fades by (falloff squared) x 0.9 / night, never below nothing.
uniform vec4 lights[14];
uniform int count = 0;
uniform float night = 0.6;

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	vec2 at = floor(UV / TEXTURE_PIXEL_SIZE);
	for (int i = 0; i < count; i++) {
		vec2 d = (at - lights[i].xy) * vec2(1.0, 1.15);
		float v = max(0.0, 1.0 - length(d) / lights[i].z);
		c.a *= 1.0 - min(1.0, v * v * 0.9 / night);
	}
	COLOR = c;
}
