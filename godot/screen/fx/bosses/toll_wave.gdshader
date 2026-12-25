shader_type canvas_item;
// The Bellringer's Toll on the floor (js/render.js, the Toll's shockwave): one bright line rolling out with two fainter ones
// behind it, 2 px wide in whole pixels, on the floor's squashed circle (0.6 as tall as wide). Not over walls, and not past
// what stopped it in that direction (`cut`), so a gap opens behind a pillar. The front line is exactly where it hits.
uniform sampler2D cut : filter_nearest;      // how far it gets in 256 directions, px / 255
uniform sampler2D solid : filter_nearest;    // the map, a pixel a pixel: 0 = floor
uniform vec2 middle;                         // his spot, whole map px, and the bit left over
uniform vec2 off;
uniform float rad = 0.0;
uniform float end = 1.0;                     // fades out once it is as far as it goes
varying vec2 at;

void vertex() {
	at = VERTEX;
}

float dot_at(vec2 px, float r) {
	vec2 v = px - off;
	float d = length(vec2(v.x, v.y / 0.6));
	vec2 g = abs(vec2(v.x, v.y / 0.36)) / max(d, 0.001);
	if (r < 2.0 || abs(d - r) > 0.5 * max(g.x, g.y)) {
		return 0.0;
	}
	float a = fract(atan(v.y / 0.6, v.x) / 6.2831853 + 1.0);
	if (r > floor(texture(cut, vec2(a, 0.5)).r * 255.0 + 0.5)) {
		return 0.0;
	}
	return texelFetch(solid, ivec2(middle + px), 0).r > 0.0 ? 0.0 : 1.0;
}

vec4 over(vec4 c, vec2 px, float r, float a, vec3 col) {
	float n = dot_at(px, r) + dot_at(px - vec2(1.0, 0.0), r);
	float k = 1.0 - pow(1.0 - a * end, n);
	return vec4(mix(c.rgb, col, k), c.a + (1.0 - c.a) * k);
}

void fragment() {
	vec2 px = floor(at);
	float p = rad / 150.0;
	vec4 c = vec4(0.0);
	c = over(c, px, rad - 7.0, 0.25 * (1.0 - p * 0.5), vec3(0.6588, 0.5961, 0.4706));
	c = over(c, px, rad - 3.0, 0.5 * (1.0 - p * 0.5), vec3(0.9098, 0.8627, 0.7529));
	c = over(c, px, rad, 0.95 - 0.4 * p, vec3(1.0, 0.9490, 0.8));
	COLOR = vec4(c.a > 0.0 ? c.rgb / c.a : vec3(0.0), c.a);
}
