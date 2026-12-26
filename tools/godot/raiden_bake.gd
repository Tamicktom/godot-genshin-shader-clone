extends RefCounted
## Both AO bakes operate in decimetres, +Y up, with the floor at the origin.
## No flags selects the legacy model and paths. R7 requires an explicit output folder.

var source := "res://assets/raiden-shogun/source/raiden_shogun 2.glb"
var destination := "res://looks/details"
var metres_per_unit := 0.1
var head_up := Vector3(-0.01646, 0.98055, 0.19558)
var hair := ["material_7", "material_1", "Hair_Accs.002"]
var outfit := {"Body.002": "body", "Accs.002": "metal", "Dress.002": "dress"}
var blockers := ["material_12"]
var by_node := false


func instantiate() -> Node3D:
	var args := OS.get_cmdline_user_args()
	var index := args.find("--raiden-r7")
	if index >= 0:
		if index + 1 >= args.size() or not DirAccess.dir_exists_absolute(args[index + 1]):
			push_error("Pass an existing output directory after --raiden-r7")
			return null
		destination = args[index + 1]
		source = "res://assets/raiden-shogun/official/r7/Raiden.glb"
		head_up = preload("res://tools/godot/check_raiden_pose.gd").HEAD.basis.y
		by_node = true
		hair = ["发", "发饰", "BraidAccessory", "发饰2"]
		outfit = {"体": "body", "蝴蝶结": "fabric", "左袖": "fabric", "右袖": "fabric",
				"饰品2": "metal", "Dress": "dress", "花": "dress"}
		blockers = ["肌", "下身", "指甲"]
	var packed := load(source) as PackedScene
	if not packed:
		return null
	var model := packed.instantiate() as Node3D
	if metres_per_unit != 0.1:
		model.scale *= metres_per_unit / 0.1
	return model


func key(node: MeshInstance3D) -> String:
	return str(node.name) if by_node else node.mesh.surface_get_material(0).resource_name
