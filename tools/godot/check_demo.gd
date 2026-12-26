extends SceneTree
## Exercise the actual loaders. Run without flags in a stripped copy, with --demo in a full checkout.

const ROLES := ["Shell", "Accent", "Joint", "Visor", "Light", "Metal", "Trim"]
const ROWS := [2, 5, 3, 6, 8, 4, 9]


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var passed := true
	for stage in ["main", "raiden_studio", "raiden_outdoor"]:
		var scene := load("res://scenes/%s.tscn" % stage).instantiate() as Node3D
		if stage == "main":
			scene.set("Enabled", false)
		root.add_child(scene)
		current_scene = scene
		await process_frame
		var names := {}
		for character in scene.get_node("Characters").get_children():
			if not check_robot(character):
				push_error("Invalid demo model or shader on %s/%s" % [stage, character.name])
				passed = false
			if character.has_meta("demo_name"):
				names[character.get_meta("demo_name")] = true
		if names.size() != (3 if stage == "main" else 1):
			passed = false
		var camera := scene.get_node("Camera3D") as Camera3D
		if stage != "main":
			for i in 12:
				scene.call("SelectView", i)
				if not camera.transform.is_finite() or camera.get("FocusRadius") <= 0:
					push_error("Invalid camera %s/%d" % [stage, i])
					passed = false
		print("Demo ", stage, " ", names.keys())
		scene.queue_free()
		await process_frame
	print("Demo: ", "PASS" if passed else "FAIL")
	quit(0 if passed else 1)


func check_robot(character: Node3D) -> bool:
	var robot := character.get_node_or_null("Model/Robot") as Node3D
	if not robot or not robot.global_basis.get_scale().is_equal_approx(Vector3.ONE):
		return false
	if not character.find_child("FaceFocus", true, false):
		return false
	var slots := {}
	for node in robot.find_children("*", "MeshInstance3D", true, false):
		var mesh := node as MeshInstance3D
		if not mesh.mesh or not mesh.mesh.resource_path.is_empty():
			return false
		for surface in mesh.mesh.get_surface_count():
			var material := mesh.get_active_material(surface) as ShaderMaterial
			if not material or material.shader.resource_path != "res://shaders/genshin_toon.gdshader":
				return false
			var slot := int(material.get_shader_parameter("debug_slot_id"))
			if slot < 0 or slot >= ROLES.size() or not str(mesh.name).begins_with(ROLES[slot]):
				return false
			if material.get_shader_parameter("ramp_row") != ROWS[slot]:
				return false
			var ramp := material.get_shader_parameter("shadow_ramp_tex") as Texture2D
			if not ramp or not ramp.resource_path.is_empty() or ramp.get_height() != 10:
				return false
			if ROLES[slot] == "Light":
				if material.next_pass or not material.get_shader_parameter("emission_mask_tex"):
					return false
			elif not material.next_pass or material.next_pass.shader.resource_path != "res://shaders/genshin_outline.gdshader":
				return false
			slots[slot] = true
	return slots.size() == ROLES.size()
