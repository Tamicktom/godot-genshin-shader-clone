extends SceneTree
## Bake the clothing only. Leave moving hair and handheld props out of the BVH.
const UvOcclusion := preload("res://tools/godot/uv_occlusion.gd")
const REACH := 0.46 # 4.6 cm at the reference scale

var profile := preload("res://tools/godot/raiden_bake.gd").new()
var baker := UvOcclusion.new()


func _initialize() -> void:
	bake.call_deferred()


func bake() -> void:
	var model := profile.instantiate()
	if not model:
		quit(1)
		return
	root.add_child(model)
	var targets := profile.outfit
	var blockers := profile.blockers
	var surfaces := {}
	var faces := PackedVector3Array()
	for node: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var key := profile.key(node)
		if key not in targets and key not in blockers:
			continue
		if node.skin != null or surfaces.has(key) or node.mesh.get_surface_count() != 1:
			push_error("Expected one rigid surface for " + key)
			quit(1)
			return
		surfaces[key] = node
		for point in node.mesh.get_faces():
			faces.append(node.global_transform * point)
	if surfaces.size() != targets.size() + blockers.size() or not baker.setup(faces):
		push_error("Missing Raiden outfit meshes")
		quit(1)
		return
	for group in ["body", "metal", "dress", "fabric"]:
		var receivers := []
		for key in targets:
			if targets[key] == group:
				receivers.append(surfaces[key])
		if receivers.is_empty():
			continue
		var double_sided: bool = group == "dress"
		var output := baker.rasterize_group(receivers, controls.bind(double_sided))
		output.convert(Image.FORMAT_RGB8 if double_sided else Image.FORMAT_L8)
		var destination := profile.destination.path_join("raiden_ao_%s.png" % group)
		var err := output.save_png(destination)
		print(destination, " ", error_string(err))
		if err != OK:
			quit(1)
			return
	model.free()
	quit()


func controls(point: Vector3, normal: Vector3, double_sided: bool) -> Color:
	# The hair flower shares the Dress atlas with the lower panels.
	if point.y > 18.5:
		return Color.BLACK
	var weights := Vector2(0.68, 0.32)
	var front := baker.occlusion(point, normal, REACH).dot(weights)
	if not double_sided:
		return Color(front, front, front, 1.0)
	# The skirt has overlapping lining UVs. Concentrate the contact just
	# under the belt and keep the long, flat front panels light.
	var waist := smoothstep(12.55, 13.95, point.y)
	var back := baker.occlusion(point, -normal, REACH).dot(weights)
	return Color(front * waist, back * waist, 0.0, 1.0)
