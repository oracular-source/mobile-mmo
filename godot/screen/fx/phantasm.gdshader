shader_type canvas_item;
// The Enchanter's double (phantasm.gd): his picture see-through, with violet laid over it. js/anim.js ghostTint: dark stays dark
// so the outline still reads, light goes pale violet. numbers: a body sheet of colour numbers (hero_body.gdshader), else colours.
uniform sampler2D palette : filter_nearest, repeat_disable;
uniform bool numbers = false;
uniform float seen = 0.45;
uniform float violet = 0.0;

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	if (numbers) {
		float n = floor(c.r * 255.0 + 0.5);
		c = n < 0.5 ? vec4(0.0) : texture(palette, vec2((n + 0.5) / float(textureSize(palette, 0).x), 0.5));
	}
	float l = min(1.0, dot(c.rgb, vec3(0.35, 0.4, 0.25)) * 1.5) * 2.0;
	vec3 mid = vec3(150.0, 112.0, 214.0) / 255.0;
	vec3 v = l < 1.0 ? mix(vec3(42.0, 26.0, 74.0) / 255.0, mid, l) : mix(mid, vec3(246.0, 238.0, 255.0) / 255.0, l - 1.0);
	float a = violet + seen * (1.0 - violet);
	COLOR = vec4(mix(c.rgb, v, a > 0.0 ? violet / a : 0.0), a * c.a);
}
