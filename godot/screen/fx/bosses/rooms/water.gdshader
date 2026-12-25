shader_type canvas_item;
// Water coming in over a floor, or going (js/render.js floodPrep, floodDraw): the picture of the end state fades in 4 px at a time as
// the edge gets there, with a thin broken line riding the edge. One rectangle, drawn only while the water moves (water.gd).
uniform sampler2D times : filter_nearest, repeat_disable;   // one px a tile: rg = when it turns (s, see TIME_*), b = 1 turns, 0.5 was wet before, 0 neither
uniform float t = 0.0;
uniform float beat = 0.0;
uniform vec2 origin;                                        // the box's corner on the map, px
uniform vec3 foam_a;
uniform vec3 foam_b;
const float FADE = 0.35;
varying vec2 at;

void vertex() {
	at = VERTEX;
}

vec2 tile(ivec2 q) {                                        // when, and what kind
	ivec2 s = textureSize(times, 0);
	if (q.x < 0 || q.y < 0 || q.x >= s.x || q.y >= s.y) return vec2(0.0);
	vec3 c = texelFetch(times, q, 0).rgb;
	return vec2((c.r * 255.0 * 256.0 + c.g * 255.0) / 65535.0 * 16.0 - 1.0, c.b);
}

float when(ivec2 q, float own) {
	vec2 v = tile(q);
	return v.y > 0.25 ? v.x : own;
}

float spread(vec2 uv, float own) {
	vec2 a = floor(uv), f = uv - a;
	ivec2 q = ivec2(a);
	return mix(mix(when(q, own), when(q + ivec2(1, 0), own), f.x), mix(when(q + ivec2(0, 1), own), when(q + ivec2(1, 1), own), f.x), f.y);
}

float hash(uvec2 p) {
	uint n = p.x * 374761393u + p.y * 668265263u + 1505129703u;
	n = (n ^ (n >> 13u)) * 1274126177u;
	return float((n ^ (n >> 16u)) & 65535u) / 65536.0;
}

void fragment() {
	vec2 p = floor(at);
	ivec2 q = ivec2(floor(p / 16.0));
	vec2 me = tile(q);
	if (me.y < 0.75) discard;
	float own = me.x;
	vec2 sq = floor(p / 4.0);                               // its 4 px square
	vec2 uv = (sq + 0.5) / 4.0 - 0.5;
	float step_ = max(0.05, max(max(abs(when(q + ivec2(1, 0), own) - own), abs(when(q - ivec2(1, 0), own) - own)),
		max(abs(when(q + ivec2(0, 1), own) - own), abs(when(q - ivec2(0, 1), own) - own))));
	float s = spread(uv, own) + (hash(uvec2(sq + origin / 4.0)) - 0.5) * 0.5 * step_;
	float k = clamp((t - s + FADE) / FADE, 0.0, 1.0);
	if (k <= 0.0) discard;
	vec4 c = vec4(texture(TEXTURE, UV).rgb, k);
	if (k < 0.45) {                                         // only the squares just starting, so the line stays thin
		vec2 in_ = p - sq * 4.0, w = sq * 4.0 + origin;
		float r = spread(uv + vec2(0.25, 0.0), own), d = spread(uv + vec2(0.0, 0.25), own);
		float l = spread(uv - vec2(0.25, 0.0), own), u = spread(uv - vec2(0.0, 0.25), own);
		float top = max(max(r, d), max(l, u));
		float m = -1.0;
		if (r == top) { if (in_.x == 3.0) m = in_.y; }
		else if (d == top) { if (in_.y == 3.0) m = in_.x; }
		else if (l == top) { if (in_.x == 0.0) m = in_.y; }
		else if (in_.y == 0.0) m = in_.x;
		if (m >= 0.0 && mod(w.x + w.y + m + beat, 5.0) >= 0.5) {
			float a = sin(3.14159 * k / 0.45) * 0.85;
			float sum = a + k * (1.0 - a);
			c = vec4((mix(foam_a, foam_b, step(0.5, 1.0 - min(1.0, mod(w.x + m + beat, 3.0)))) * a + c.rgb * k * (1.0 - a)) / sum, sum);
		}
	}
	COLOR = c;
}
