extends SceneTree
## Freeze the validated rigid assembly and its look before ApplyCharacterLook runs.
const Pose := preload("res://tools/godot/check_raiden_pose.gd")
const OUTPUT := Pose.BASE + "r8/"


func _initialize() -> void:
	var character := load("res://scenes/raiden-shogun.tscn").instantiate() as Node3D
	var ok := build(character)
	character.free()
	quit(0 if ok else 1)


func build(character: Node3D) -> bool:
	if not Pose.assemble(character, "al1", 7):
		return false
	var look := character.get("Look") as Resource
	if ResourceSaver.save(look, OUTPUT + "Raiden.res") != OK:
		return false
	# Keep only geometry, material overrides and pose markers. Ownership must
	# include the lossless face/body overrides on the imported mesh children.
	character.get_node("SpinY").free()
	character.set_script(null)
	character.scene_file_path = ""
	for node in character.find_children("*", "", true, false):
		node.scene_file_path = ""
		node.owner = character
	var packed := PackedScene.new()
	if packed.pack(character) != OK or ResourceSaver.save(packed, OUTPUT + "Raiden.scn") != OK:
		return false
	var files := PackedStringArray([OUTPUT + "Raiden.scn", OUTPUT + "Raiden.res"])
	for path in [files[0], files[1]]:
		for dependency in ResourceLoader.get_dependencies(path):
			var file := dependency.get_slice("::", dependency.get_slice_count("::") - 1)
			if file.begins_with(Pose.BASE) and file not in files:
				files.append(file)
	if files.size() != 33: # scene, look, seven albedos and 24 control maps
		push_error("Missing local texture dependencies")
		return false
	var manifest := FileAccess.open(OUTPUT + "ready.txt", FileAccess.WRITE)
	if not manifest:
		return false
	files.push_back(files[1])
	files.remove_at(1)
	manifest.store_line("\n".join(files))
	manifest.close()
	return true
