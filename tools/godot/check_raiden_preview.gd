extends SceneTree
## R2 imports only. Do not load the demo scene or accept its previous GLB as fallback.

const FOLDER := "res://assets/raiden-shogun/official/r2/"


func _initialize() -> void:
	var inventory = JSON.parse_string(FileAccess.get_file_as_string(FOLDER + "inventory.json"))
	if not inventory is Dictionary or not inventory.has("models"):
		push_error("Run tools/prepare_raiden.py and import the project first")
		quit(1)
		return
	var passed := check_model("Raiden", inventory.models.Raiden, 20614, 25517, 23)
	passed = check_model("Sword", inventory.models.Sword, 1566, 1850, 4) and passed
	quit(0 if passed else 1)


func check_model(prefix: String, model: Dictionary, vertices: int, triangles: int, groups: int) -> bool:
	var packed := load(FOLDER + prefix + ".glb") as PackedScene
	if packed == null or model.vertices != vertices or model.triangles != triangles or model.materials.size() != groups:
		push_error("Missing or unexpected preview: " + prefix)
		return false

	var scene := packed.instantiate()
	var remaining: Dictionary = model.materials.duplicate()
	var passed := true
	var total := 0
	for child in scene.find_children("*", "MeshInstance3D", true, false):
		var node := child as MeshInstance3D
		var key := str(node.name)
		if not remaining.has(key) or node.skin or not node.mesh or node.mesh.get_surface_count() != 1:
			push_error("Unexpected preview mesh: " + key)
			passed = false
			continue
		var part: Dictionary = remaining[key]
		remaining.erase(key)
		var texture := FOLDER + prefix + "_" + str(part.diffuse).get_file()
		var material := node.get_active_material(0) as StandardMaterial3D
		if not material or not material.albedo_texture or material.albedo_texture.resource_path != texture:
			push_error("Expected %s on %s" % [texture, key])
			passed = false
		var count: int = node.mesh.surface_get_array_index_len(0) / 3
		if not check_surface(node.mesh.surface_get_arrays(0), key):
			passed = false
		if count != part.triangles:
			push_error("%s: %d triangles, expected %d" % [key, count, part.triangles])
			passed = false
		total += count

	scene.free()
	if not remaining.is_empty() or total != triangles:
		push_error("Missing groups %s or wrong total on %s" % [remaining.keys(), prefix])
		passed = false
	print("%s: %d groups, %d triangles, rigid preview: %s" % [prefix, groups, total, "PASS" if passed else "FAIL"])
	return passed


func check_surface(arrays: Array, key: String) -> bool:
	var positions: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	if normals.size() != positions.size() or uv.size() != positions.size() or indices.size() % 3:
		push_error("Inconsistent vertex or index arrays on " + key)
		return false
	for i in positions.size():
		if not positions[i].is_finite() or not uv[i].is_finite() or not normals[i].is_normalized():
			push_error("Invalid vertex on %s at %d" % [key, i])
			return false
	for index in indices:
		if index < 0 or index >= positions.size():
			push_error("Invalid index on " + key)
			return false
	# Godot imports glTF front faces in clockwise order.
	var invalid := 0
	for i in range(0, indices.size(), 3):
		var a := indices[i]
		var b := indices[i + 1]
		var c := indices[i + 2]
		var face := (positions[c] - positions[a]).cross(positions[b] - positions[a])
		if face.dot(normals[a] + normals[b] + normals[c]) <= 0:
			invalid += 1
	if invalid:
		push_error("%s: %d degenerate or reversed triangles" % [key, invalid])
		return false
	return true
