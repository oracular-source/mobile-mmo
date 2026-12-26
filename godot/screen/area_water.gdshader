shader_type canvas_item;
// The moving water's sheet holds one number a pixel; the colour and see-through it stands for are in the palette (area_water.gd).
uniform sampler2D palette : filter_nearest, repeat_disable;

void fragment() {
	COLOR = texelFetch(palette, ivec2(int(texture(TEXTURE, UV).r * 255.0 + 0.5), 0), 0);
}
