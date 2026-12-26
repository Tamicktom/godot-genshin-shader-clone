extends SceneTree
## Verify the imported Ganyu after the runtime look is applied. A fallback cannot pass as PMX.

# Atlas, then mesh names, in slot order. The iris shares the hair image.
const LOCAL := [
	["Hair", "目"],
	["Face", "面1", "面2", "睫", "二重", "眉", "目星", "口舌", "齿", "白目"],
	["Hair", "发", "角"],
	["Body", "神之眼"],
	["Body", "服"],
	["Body", "新規", "腰饰", "裙摆"],
]
const LEGACY := [
	["Face", "Brow_0", "Face_0", "Face_Eye_0"],
	["Hair", "Body_0"],
	["Body", "Body_1", "Body_2"],
]
const FOLDER := "res://assets/ganyu/official/"


func _initialize() -> void:
	call_deferred("check")


func has_map(material: ShaderMaterial, param: String, file: String) -> bool:
	var tex := material.get_shader_parameter(param) as Texture2D
	return tex != null and tex.resource_path == file


func check() -> void:
	var legacy := "--ganyu-legacy" in OS.get_cmdline_user_args()
	var slots := LEGACY if legacy else LOCAL
	var prefix := "res://assets/ganyu/source/Avatar_Girl_Bow_Ganyu_Tex_" if legacy else FOLDER + "Ganyu_"
	var expected := {}
	for slot in slots.size():
		for part in slots[slot].slice(1):
			expected[part] = slot

	var ganyu := load("res://scenes/ganyu.tscn").instantiate() as Node3D
	root.add_child(ganyu)
	var triangles := 0
	var passed := true
	for node in ganyu.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		var key := str(mesh.name)
		if legacy and mesh.mesh == null:
			continue  # The FBX also imports five empty parent nodes.
		if not expected.has(key) or not mesh.is_visible_in_tree() or mesh.mesh == null or mesh.mesh.get_surface_count() != 1:
			push_error("Unexpected Ganyu mesh: " + key)
			passed = false
			continue
		var slot: int = expected[key]
		expected.erase(key)
		var material := mesh.get_active_material(0) as ShaderMaterial
		var atlas: String = slots[slot][0]
		var indices: int = mesh.mesh.surface_get_array_index_len(0)
		var count: int = (indices if indices > 0 else mesh.mesh.surface_get_array_len(0)) / 3
		triangles += count
		if not material or material.get_shader_parameter("debug_slot_id") != slot \
				or not has_map(material, "albedo_texture", prefix + atlas + "_Diffuse.png"):
			push_error("%s expected slot %d on %s" % [key, slot, atlas])
			passed = false
			continue

		var glow := slot == 2 if legacy else key == "神之眼"
		var neck := slot == 2 if legacy else key == "服"
		if material.get_shader_parameter("emission_source") != int(glow) \
				or material.get_shader_parameter("use_face_neck_blend") != neck \
				or (glow and material.get_shader_parameter("emission_strength") != 3.0) \
				or (not legacy and glow and count != 20):
			push_error("Unexpected emission or neck projection on " + key)
			passed = false
		if legacy:
			continue
		if (neck and not has_map(material, "face_neck_blend_tex", FOLDER + "ganyu_neck_blend.png")) \
				or ((neck or slot == 1) and not has_map(material, "face_shadow_tex", FOLDER + "ganyu_face_shadow.png")) \
				or (slot >= 2 and not has_map(material, "material_id_tex", FOLDER + "ganyu_" + atlas.to_lower() + ".png")):
			push_error("Missing local data map on " + key)
			passed = false

	if not expected.is_empty() or triangles != (20011 if legacy else 19965):
		push_error("Missing meshes %s, found %d triangles" % [expected.keys(), triangles])
		passed = false
	print("Ganyu %s, %d slots, %d triangles: %s" % [
		"legacy" if legacy else "PMX", slots.size(), triangles, "PASS" if passed else "FAIL"])
	quit(0 if passed else 2)
