extends SceneTree
## Verify the selected model after ApplyCharacterLook, including the iris on the hair atlas.
## A missing local conversion must fail this check even if the demo can fall back.

# Each row follows looks/ayaka.tres slot order and lists its atlas and visible meshes.
const SLOTS := [
	["发", "目"],
	["面", "面1", "面2", "睫", "二重", "眉", "白目", "齒", "口舌", "星目"],
	["发", "髮饰"],
	["发", "髮", "前髮"],
	["服", "神之眼"],
	["肌", "肌"],
	["服", "服", "配飾", "帶", "帶內", "褲", "結1", "蝴蝶結", "裙"],
]


func _initialize() -> void:
	call_deferred("check")


func check() -> void:
	var legacy := "--ayaka-legacy" in OS.get_cmdline_user_args()
	var folder := "source" if legacy else "official"
	var expected := {}
	for slot in SLOTS.size():
		for part in SLOTS[slot].slice(1):
			expected[part] = slot

	var ayaka := load("res://scenes/ayaka.tscn").instantiate() as Node3D
	root.add_child(ayaka)
	var triangles := 0
	var passed := true
	for node in ayaka.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		if not mesh.is_visible_in_tree():
			continue
		var key := str(mesh.name)
		if not expected.has(key) or mesh.mesh == null or mesh.mesh.get_surface_count() != 1:
			push_error("Unexpected Ayaka mesh: " + key)
			passed = false
			continue
		var slot: int = expected[key]
		expected.erase(key)
		var material := mesh.get_active_material(0) as ShaderMaterial
		var texture := material.get_shader_parameter("albedo_texture") as Texture2D if material else null
		var path := "res://assets/ayaka/%s/Ayaka_%s.png" % [folder, SLOTS[slot][0]]
		if texture == null or texture.resource_path != path or material.get_shader_parameter("debug_slot_id") != slot:
			push_error("%s expected slot %d with %s" % [key, slot, path])
			passed = false
		var indices: int = mesh.mesh.surface_get_array_index_len(0)
		triangles += (indices if indices > 0 else mesh.mesh.surface_get_array_len(0)) / 3

	if not expected.is_empty() or triangles != 23388:
		push_error("Missing meshes %s, found %d triangles" % [expected.keys(), triangles])
		passed = false
	print("Ayaka %s, 23 visible meshes, 7 slots, 4 atlases, %d triangles: %s" % [
		folder, triangles, "PASS" if passed else "FAIL"])
	quit(0 if passed else 2)
