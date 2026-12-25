shader_type canvas_item;
render_mode blend_add;
// The area's firelight (glow.png) less what the fires that have gone out gave it (fires.gd).
uniform sampler2D fires : filter_linear, repeat_disable;
uniform vec4 box;
uniform vec3 lit_a;
uniform vec3 lit_b;
const vec3 WARM = vec3(1.0, 0.588, 0.235);

void fragment() {
	vec3 c = texture(TEXTURE, UV).rgb;
	vec2 in_ = floor(UV / TEXTURE_PIXEL_SIZE) + 0.5 - box.xy;
	if (in_.x > 0.0 && in_.y > 0.0 && in_.x < box.z && in_.y < box.w) {
		vec2 s = vec2(textureSize(fires, 0));
		vec2 q = vec2(in_.x * 0.5, clamp(in_.y * 0.5, 0.5, s.y / 5.0 - 0.5)) / s;
		float gone = dot(texture(fires, q + vec2(0.0, 0.6)).rgb, 1.0 - lit_a) + dot(texture(fires, q + vec2(0.0, 0.8)).rgb, 1.0 - lit_b);
		c = max(vec3(0.0), c - WARM * gone);
	}
	COLOR = vec4(c, 1.0);
}
