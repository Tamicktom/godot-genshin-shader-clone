extends SceneTree
## R3 only. Replace the old model in memory before the scene enters the tree.
## With -- --lookdev, the existing sweep captures the same verified instance.

const FOLDER := "res://assets/raiden-shogun/official/r3/"
# Slot order, albedo, optional ID map and expected mesh names.
const SLOTS := [
	["Face", "", "面", "面2", "二重", "白目", "睫", "眉", "口舌", "齒"],
	["Body", "", "肌", "指甲"],
	["Hair", "hair", "发饰", "BraidAccessory"],
	["Hair", "hair", "饰品2"],
	["Hair", "", "目"],
	["Hair", "hair", "发"],
	["Body", "dress", "发饰2", "花", "Dress"],
	["Body", "body", "体", "蝴蝶结", "左袖", "右袖"],
	["Body", "body", "下身"],
]


# Asymmetric islands on the face, hair and body atlases, measured in the raw PMX.
const V_RANGES := {
	"眉": Vector2(0.014357, 0.036912),
	"目": Vector2(0.770029, 0.995577),
	"左袖": Vector2(0.002314, 0.132898),
	"指甲": Vector2(0.789108, 0.808722),
}


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var model := load(FOLDER + "Raiden.glb") as PackedScene
	var look := load(FOLDER + "Raiden.tres")
	if model == null or look == null:
		push_error("Run tools/prepare_raiden_materials.py and import the project first")
		quit(1)
		return
	var scene := load("res://scenes/main.tscn").instantiate() as Node3D
	scene.set("Enabled", false)
	var characters := scene.get_node("Characters")
	var raiden := characters.get_node("RaidenShogun")
	for other in characters.get_children():
		if other != raiden:
			other.free()
	raiden.get_node("Model").free()
	raiden.get_node("HeadAxes").transform = Transform3D.IDENTITY
	raiden.set("Look", look)
	raiden.add_child(model.instantiate())
	scene.get_node("LookdevSweep").set_meta("raiden_r3", true)
	root.add_child(scene)
	current_scene = scene
	var passed := verify(raiden)
	if not passed or "--lookdev" not in OS.get_cmdline_user_args():
		quit(0 if passed else 1)


func verify(raiden: Node) -> bool:
	var expected := {}
	for slot in SLOTS.size():
		for name in SLOTS[slot].slice(2):
			expected[name] = slot
	var passed := true
	var total := 0
	for child in raiden.find_children("*", "MeshInstance3D", true, false):
		var node := child as MeshInstance3D
		var name := str(node.name)
		if not expected.has(name) or not node.is_visible_in_tree() or not node.mesh or node.mesh.get_surface_count() != 1:
			push_error("Unexpected surface: " + name)
			passed = false
			continue
		var slot: int = expected[name]
		expected.erase(name)
		var material := node.get_active_material(0) as ShaderMaterial
		if not material or material.get_shader_parameter("debug_slot_id") != slot \
				or material.get_shader_parameter("eye_parallax") or material.get_shader_parameter("use_face_shadow"):
			push_error("Unexpected slot or pose-dependent shading on " + name)
			passed = false
			continue
		var atlas := material.get_shader_parameter("albedo_texture") as Texture2D
		var ids := material.get_shader_parameter("material_id_tex") as Texture2D
		var region: String = SLOTS[slot][1]
		if not atlas or atlas.resource_path != FOLDER + "Raiden_" + SLOTS[slot][0] + ".png" \
				or material.get_shader_parameter("use_material_id_tex") != (region != "") \
				or (region != "" and (not ids or ids.resource_path != FOLDER + region + "_id.png")) \
				or (slot == 1 and material.get_shader_parameter("ramp_row") != 0):
			push_error("Unexpected texture or ramp on " + name)
			passed = false
		if V_RANGES.has(name):
			var span := Vector2(1, 0)
			var uv: PackedVector2Array = node.mesh.surface_get_arrays(0)[Mesh.ARRAY_TEX_UV]
			for point in uv:
				span.x = minf(span.x, point.y)
				span.y = maxf(span.y, point.y)
			if span.distance_to(V_RANGES[name]) > 0.00001:
				push_error("Unexpected V range on %s: %s" % [name, span])
				passed = false
		total += node.mesh.surface_get_array_index_len(0) / 3
	if not expected.is_empty() or total != 21306:
		push_error("Missing meshes %s or wrong triangle count" % [expected.keys()])
		passed = false
	print("Raiden R3, %d triangles, 9 slots: %s" % [total, "PASS" if passed else "FAIL"])
	return passed
