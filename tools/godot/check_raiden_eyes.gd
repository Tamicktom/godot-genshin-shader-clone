extends RefCounted
## R6. Check the imported mesh rather than assuming one connected component per layer.

const CONTROL := "res://assets/raiden-shogun/official/r6/raiden_head.png"
const AXIS := Vector3(0.184155, -0.150388, 0.971324)


static func configure(look: Resource) -> bool:
	var iris = look.Slots[4]
	var control := load(CONTROL) as Texture2D
	if iris.SlotName != "Iris" or not control or control.get_size() != Vector2(1024, 1024):
		push_error("Expected the R3 Iris slot and the R6 control map")
		return false
	iris.Detail = 2
	iris.DetailTex = control
	iris.EyeParallax = true
	look.MirroredIrisAxis = AXIS
	return true


# Same gaps as eye_depth in genshin_toon.gdshader, in painted control coordinates.
static func layer(uv: Vector2) -> int:
	var p := Vector2(uv.x, 1.0 - uv.y) * 1024.0
	if p.x > 982 and p.y > 181:
		return 1
	if p.x < 884 and p.y > 186:
		return 2
	if p.x < 928 and p.y > 208:
		return 3
	return 0


static func verify(raiden: Node3D) -> bool:
	var eyes: MeshInstance3D
	for node in raiden.find_children("*", "MeshInstance3D", true, false):
		var material := node.get_active_material(0) as ShaderMaterial
		var iris := node.name == &"目"
		if not material or material.get_shader_parameter("eye_parallax") != iris or \
				(material.get_shader_parameter("detail_mode") == 2) != iris:
			push_error("Unexpected iris settings on " + str(node.name))
			return false
		if not iris:
			continue
		var control := material.get_shader_parameter("detail_tex") as Texture2D
		if eyes or material.get_shader_parameter("debug_slot_id") != 4 or \
				not material.get_shader_parameter("flip_face_control_v") or \
				not material.get_shader_parameter("use_face_light") or \
				material.get_shader_parameter("mirrored_iris_axis") != AXIS or \
				not control or control.resource_path != CONTROL:
			push_error("Invalid Iris slot, control or disk normal")
			return false
		eyes = node
	if not eyes or eyes.mesh.get_surface_count() != 1:
		push_error("Expected a single 目 surface")
		return false
	var arrays := eyes.mesh.surface_get_arrays(0)
	var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var uv: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV]
	var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	var counts := [[0, 0, 0, 0], [0, 0, 0, 0]]
	var normals := [Vector3.ZERO, Vector3.ZERO]
	for i in range(0, indices.size(), 3):
		var a := points[indices[i]]
		var side := int(a.x > 0)
		var kind := layer(uv[indices[i]])
		for j in 3:
			var index := indices[i + j]
			if a.x * points[index].x <= 0 or layer(uv[index]) != kind:
				push_error("Mixed iris triangle %d" % (i / 3))
				return false
		counts[side][kind] += 1
		if kind == 0:
			# Clockwise triangles. Summing cross products weights normals by area.
			normals[side] += (points[indices[i + 2]] - a).cross(points[indices[i + 1]] - a)
	for side in 2:
		var axis: Vector3 = normals[side].normalized()
		var expected := AXIS if side else AXIS.bounce(Vector3.RIGHT)
		print("Eye ", side, " disk/pupil/white/lavender: ", counts[side], " axis: ", axis)
		if counts[side] != [60, 20, 18, 18] or axis.distance_to(expected) > 0.0001:
			push_error("Check iris UVs and disk normals before enabling parallax")
			return false
	return true
