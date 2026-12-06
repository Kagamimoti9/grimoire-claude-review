extends Node3D
## Attach to a parent with the imported lamp at origin and scale 1.
## Optional engine light; disable in daylight for mobile performance.
@export var lit: bool = true
@export var energy: float = 0.8
@export var radius: float = 4.0
var lamp: OmniLight3D
func _ready() -> void:
	lamp = OmniLight3D.new()
	lamp.name = "WarmLampLight"
	add_child(lamp)
	lamp.position = Vector3(0.0, 2.88, 0.0)
	lamp.light_color = Color(1.0, 0.70, 0.34)
	lamp.light_energy = energy
	lamp.omni_range = radius
	lamp.shadow_enabled = false
	lamp.visible = lit
func set_lit(value: bool) -> void:
	lit = value
	if is_instance_valid(lamp):
		lamp.visible = value
