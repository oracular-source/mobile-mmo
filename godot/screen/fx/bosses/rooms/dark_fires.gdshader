shader_type canvas_item;
// The darkness of dark_lights.gdshader in a room whose fires can go out (fires.gd): inside the box it is worked out again from what
// each fire lights by itself, so any of them can be dimmed. The moving lights are the same sum as there (same uniforms).
uniform vec4 lights[14];
uniform int count = 0;
uniform float night = 0.6;
uniform sampler2D fires : filter_linear, repeat_disable;   // 5 pictures under each other (tools/godot_export_rooms.py)
uniform vec4 box;                                          // where they lie, ground px
uniform vec3 night_col;
uniform vec3 lit_a;                                        // how much fires 0-2 and 3-5 burn, 0-1
uniform vec3 lit_b;

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	vec2 at = floor(UV / TEXTURE_PIXEL_SIZE);
	vec2 in_ = at + 0.5 - box.xy;
	if (in_.x > 0.0 && in_.y > 0.0 && in_.x < box.z && in_.y < box.w) {
		vec2 s = vec2(textureSize(fires, 0));
		vec2 q = vec2(in_.x * 0.5, clamp(in_.y * 0.5, 0.5, s.y / 5.0 - 0.5)) / s;
		vec3 a = 1.0 - texture(fires, q + vec2(0.0, 0.2)).rgb * lit_a;
		vec3 b = 1.0 - texture(fires, q + vec2(0.0, 0.4)).rgb * lit_b;
		c = vec4(night_col, night * (1.0 - texture(fires, q).r) * a.x * a.y * a.z * b.x * b.y * b.z);
	}
	for (int i = 0; i < count; i++) {
		vec2 d = (at - lights[i].xy) * vec2(1.0, 1.15);
		float v = max(0.0, 1.0 - length(d) / lights[i].z);
		c.a *= 1.0 - min(1.0, v * v * 0.9 / night);
	}
	COLOR = c;
}
