extends SceneTree
## Exercise the real scene loader. Never replace the model in a validation run.
const Pose := preload("res://tools/godot/check_raiden_pose.gd")


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var args := OS.get_cmdline_user_args()
	var stage := "studio" if "--studio" in args else "outdoor" if "--outdoor" in args else "main"
	var file := "main" if stage == "main" else "raiden_" + stage
	var scene := load("res://scenes/" + file + ".tscn").instantiate() as Node3D
	if stage == "main":
		scene.set("Enabled", false)
	var raiden := scene.get_node("Characters/RaidenShogun") as Node3D
	var previous_head: Transform3D = raiden.get_node("HeadAxes").transform
	var sweep := scene.get_node("LookdevSweep")
	sweep.set_meta("raiden_r8", true)
	if "--control" in args:
		sweep.set_meta("r8_control", "legacy" if "--raiden-legacy" in args else "control")
	if "--baseline" in args:
		sweep.set_meta("baseline", true)
		raiden.get_node("Model").ready.connect(func():
			var baseline = raiden.get("Look").duplicate(true)
			for slot in baseline.Slots:
				if slot.FaceNeckBlendTex:
					slot.FaceNeckBlendTex = null
					slot.FaceShadowTex = null
			raiden.set("Look", baseline)
		)
	root.add_child(scene)
	current_scene = scene
	var hand := raiden.find_child("RightWrist", true, false) as Node3D
	var legacy := "--raiden-legacy" in args or "--expect-legacy" in args
	var passed := false
	var look = raiden.get("Look")
	if legacy:
		passed = look != null and look.resource_path == "res://looks/raiden_shogun.tres" and not hand \
				and raiden.get_node("HeadAxes").transform == previous_head \
				and not raiden.has_meta("parallel_soles") and not raiden.has_meta("framing_bounds") \
				and not raiden.find_children("*", "MeshInstance3D", true, false).is_empty()
	elif hand and look and ("--baseline" in args or look.resource_path == Pose.BASE + "r8/Raiden.res"):
		passed = Pose.verify(raiden, hand, "al1", 8) and Pose.Eyes.verify(raiden)
	if passed and stage != "main" and "--lookdev" not in args:
		passed = check_shortcuts(scene, legacy)
	print("Raiden R8 ", stage, " legacy=", legacy, ": ", "PASS" if passed else "FAIL")
	if not passed or "--lookdev" not in args:
		quit(0 if passed else 1)


func check_shortcuts(scene: Node3D, legacy: bool) -> bool:
	var camera := scene.get_node("Camera3D") as Camera3D
	# Keys 5, 6, 7, 8, 9, 0, X and / share the studio and garden cameras.
	var yaws := [-115.0, 20.0, -51.0, 164.0, 101.0, 15.0, 62.0, 31.34] if legacy else [
			-135.0, 8.0, -29.0, 172.0, 90.0, 15.0, 40.0, 0.0]
	for index in yaws.size():
		scene.call("SelectView", index + 4)
		if not is_equal_approx(camera.get("YawDegrees"), yaws[index]) or not camera.transform.is_finite():
			push_error("Wrong camera for detail %d" % index)
			return false
	return true
