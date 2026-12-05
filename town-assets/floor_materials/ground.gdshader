shader_type spatial;

uniform sampler2D cobblestone : source_color, filter_nearest, repeat_enable;
uniform sampler2D grass : source_color, filter_nearest, repeat_enable;
uniform bool textured = true;
varying vec2 ground_position;

float round_rect(vec2 position, vec2 half_extent, float corner) {
	vec2 distance_to_edge = abs(position) - half_extent + vec2(corner);
	return length(max(distance_to_edge, vec2(0.0))) + min(max(distance_to_edge.x, distance_to_edge.y), 0.0) - corner;
}

void vertex() {
	ground_position = VERTEX.xz;
}

void fragment() {
	if (textured) {
		vec2 point = ground_position;
		float street = abs(point.y + 3.6 - 0.6*sin(point.x*0.52)) - 1.05;
		float foreground = abs(point.x - (0.8 + 2.1*sin((point.y+5.0)*0.44))) - 1.2;
		float path = min(street, max(foreground,point.y+3.6));
		for(int i=0;i<3;i++){
			float x = i==0 ? -1.9 : (i==1 ? 3.85 : -6.3);
			float lane = abs(point.x-x-0.15*sin(point.y)) - 0.78;
			path=min(path,max(lane,-point.y-3.9));
		}
		vec2 cell = floor(point * 32.0);
		float edge_offset = fract(sin(dot(cell, vec2(31.7, 83.3))) * 43758.5453) * 0.11 - 0.04;
		float paving = step(path + edge_offset, 0.0);
		vec3 stone = texture(cobblestone, point / 2.65).rgb;
		vec3 turf = texture(grass, point / 2.8).rgb;
		ALBEDO = mix(turf * 0.75, stone * 0.58, paving);
		SPECULAR = 0.0;
	} else {
		ALBEDO = vec3(0.2502, 0.2232, 0.1946);
	}
	ROUGHNESS = 1.0;
}
