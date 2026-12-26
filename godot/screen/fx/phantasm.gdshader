shader_type canvas_item;
// The Enchanter's double (phantasm.gd): his picture see-through, with violet laid over it. js/anim.js ghostTint: dark stays dark
// so the outline still reads, light goes pale violet. numbers: a body sheet of colour numbers (hero_body.gdshader), else colours.
// A blink's shape is the same in pale blue, cut to a narrowing strip (spells/self_looks.gd).
uniform sampler2D palette : filter_nearest, repeat_disable;
uniform bool numbers = false;
uniform float seen = 0.45;
uniform float violet = 0.0;
uniform vec3 dark = vec3(0.164706, 0.101961, 0.290196);
uniform vec3 middle = vec3(0.588235, 0.439216, 0.839216);
uniform vec3 light = vec3(0.964706, 0.933333, 1.0);
uniform float mid_x = 0.0;           // the figure's middle, in this picture's own pixels
uniform float half_width = 1000.0;   // how many pixels either side of it show
varying float across;

void vertex() {
	across = VERTEX.x - mid_x;
}

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	if (numbers) {
		float n = floor(c.r * 255.0 + 0.5);
		c = n < 0.5 ? vec4(0.0) : texture(palette, vec2((n + 0.5) / float(textureSize(palette, 0).x), 0.5));
	}
	float l = min(1.0, dot(c.rgb, vec3(0.35, 0.4, 0.25)) * 1.5) * 2.0;
	vec3 v = l < 1.0 ? mix(dark, middle, l) : mix(middle, light, l - 1.0);
	float a = violet + seen * (1.0 - violet);
	COLOR = vec4(mix(c.rgb, v, a > 0.0 ? violet / a : 0.0), abs(across - 0.5) < half_width + 0.5 ? a * c.a : 0.0);
}
