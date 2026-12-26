extends SceneTree
## Bake the rigid hair in the supplied Raiden GLB. RGB = local occlusion,
## root-to-tip tint weight, broad highlight around the crown.
const UvOcclusion := preload("res://tools/godot/uv_occlusion.gd")
const REACH := 0.38 # imported units, 3.8 cm at the reference scale

var profile := preload("res://tools/godot/raiden_bake.gd").new()
var baker := UvOcclusion.new()
var crown := -INF


func _initialize() -> void:
	bake.call_deferred()


func bake() -> void:
	var model := profile.instantiate()
	if not model:
		quit(1)
		return
	root.add_child(model)
	var hair: MeshInstance3D
	var found := {}
	var faces := PackedVector3Array()
	for node: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		var material := profile.key(node)
		# Hair, scalp and head ornaments only. Do not imprint the dress or
		# shoulders onto the braid when it swings away from the body.
		if material not in profile.hair:
			continue
		if node.skin or node.mesh.get_surface_count() != 1 or found.has(material):
			push_error("Expected one rigid surface for " + material)
			quit(1)
			return
		found[material] = true
		if material == profile.hair[0]:
			hair = node
		for point in node.mesh.get_faces():
			faces.append(node.global_transform * point)
	if hair == null or found.size() != profile.hair.size() or not baker.setup(faces):
		push_error("Expected the rigid Raiden hair surface and its occluders")
		quit(1)
		return
	for point in hair.mesh.get_faces():
		crown = maxf(crown, (hair.global_transform * point).dot(profile.head_up))
	var output := baker.rasterize(hair, controls)
	model.free()
	var output_path := profile.destination.path_join("raiden_hair_light.png")
	var err := output.save_png(output_path)
	print("Raiden hair: ", output_path, " ", error_string(err))
	quit(0 if err == OK else 1)


func controls(point: Vector3, normal: Vector3) -> Color:
	var blocked := baker.occlusion(point, normal, REACH).x
	# A short gradient on the bangs and a slower one down the braid.
	var depth := crown - point.dot(profile.head_up)
	var tint := 0.48 * smoothstep(0.0, 1.9, depth) + 0.52 * smoothstep(3.0, 12.0, depth)
	var band := 1.0 - smoothstep(0.06, 0.38, absf(depth - 0.87))
	return Color(blocked, tint, band, 1.0)
