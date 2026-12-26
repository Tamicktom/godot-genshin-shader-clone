extends SceneTree
## Isolated R4–R7. Assemble the posed body and the R2 sword before applying the look.

const Finish := preload("res://tools/godot/check_raiden_finish.gd")
const Eyes := preload("res://tools/godot/check_raiden_eyes.gd")
const BASE := "res://assets/raiden-shogun/official/"
const WRIST := Vector3(-6.758949, 17.097679, -0.032136)
const GRIP := Vector3(-0.17, 0, -1.9)
const SOCKET := Vector3(-1.44, 0, -0.428)
const BLADE := Basis(Vector3.LEFT, Vector3.FORWARD, Vector3.DOWN) * 0.81
const HEAD := Transform3D(Basis(Vector3.RIGHT, Vector3(0, 0.995064, 0.099231),
		Vector3(0, -0.099231, 0.995064)), Vector3(0, 19.30639, 1.438287))


func _initialize() -> void:
	run.call_deferred()


func run() -> void:
	var args := OS.get_cmdline_user_args()
	var stage := "studio" if "--studio" in args else "outdoor" if "--outdoor" in args else "main"
	var mode := "bare" if "--no-sword" in args else "blade" if "--no-al1" in args else "al1"
	var path := "main" if stage == "main" else "raiden_" + stage
	var scene := load("res://scenes/" + path + ".tscn").instantiate() as Node3D
	if stage == "main":
		scene.set("Enabled", false)
	var characters := scene.get_node("Characters")
	var raiden := characters.get_node("RaidenShogun") as Node3D
	var revision := 4
	for candidate in [5, 6, 7]:
		if "--raiden-r%d" % candidate in args:
			revision = candidate
	if revision == 4:
		for other in characters.get_children():
			if other != raiden:
				other.free()
	var hand := assemble(raiden, mode, revision, "--baseline" not in args)
	if not hand:
		scene.free()
		quit(1)
		return
	var sweep := scene.get_node("LookdevSweep")
	if revision == 4:
		sweep.set_meta("raiden_r4", stage)
	else:
		sweep.set_meta("raiden_r%d" % revision, true)
		if revision == 5 and "--baseline" in args:
			sweep.set_meta("baseline", true)
	sweep.set_meta("weapon_case", mode)
	root.add_child(scene)
	current_scene = scene
	var passed := verify(raiden, hand, mode, revision) and (revision < 6 or Eyes.verify(raiden))
	print("Raiden R%d %s/%s: %s" % [revision, stage, mode, "PASS" if passed else "FAIL"])
	if not passed or "--lookdev" not in args:
		quit(0 if passed else 1)


static func assemble(raiden: Node3D, mode: String, revision: int, blend := true) -> Marker3D:
	var model := load(BASE + ("r7/Raiden.glb" if revision >= 7 else "r4/Raiden.glb")) as PackedScene
	var look := load(BASE + "r3/Raiden.tres") as Resource
	var weapon := load(BASE + "r2/Sword.glb") as PackedScene
	if not model or not look or not weapon:
		push_error("Prepare and import R2, R3 and R4 first")
		return null
	raiden.get_node("Model").free()
	raiden.get_node("HeadAxes").transform = HEAD
	raiden.set_meta("parallel_soles", true)
	raiden.set_meta("framing_bounds", AABB(Vector3(-10, 0, -8.1), Vector3(20, 21.73409, 16.2)))
	raiden.add_child(model.instantiate())
	look = look.duplicate(true)
	if revision >= 5:
		# Use lossless copies of the two touching atlases without mutating R3 materials.
		for node in raiden.find_children("*", "MeshInstance3D", true, false):
			var source := node.get_active_material(0) as BaseMaterial3D
			var atlas := source.albedo_texture.resource_path.get_file()
			if atlas in ["Raiden_Face.png", "Raiden_Body.png"]:
				var local := source.duplicate() as BaseMaterial3D
				local.albedo_texture = load(BASE + "r5/albedo/" + atlas)
				if not local.albedo_texture or local.albedo_texture.get_size() != Vector2(2048, 2048):
					push_error("Missing or invalid R5 albedo: " + atlas)
					return null
				node.set_surface_override_material(0, local)
		var maps := BASE + "r5/raiden_"
		var face = look.Slots[0]
		face.FaceShadowTex = load(maps + "face_shadow.png")
		face.Detail = 1
		face.DetailTex = load(maps + "face.png")
		# The independent baseline never binds the projection on this character.
		if blend:
			var neck := load(maps + "neck_blend.png") as Texture2D
			if not neck:
				return null
			for receiver in [look.Slots[1], look.Slots[7]]: # Skin and Body
				receiver.FaceShadowTex = face.FaceShadowTex
				receiver.FaceNeckBlendTex = neck
		look.FaceLightTex = load(maps + "face_light.png")
		look.FaceReliefTex = load(maps + "face_relief.png")
		if not (face.FaceShadowTex and face.DetailTex and look.FaceLightTex and look.FaceReliefTex):
			push_error("Prepare R5 maps first")
			return null
		for control in [face.DetailTex, look.FaceLightTex, look.FaceReliefTex, face.FaceShadowTex]:
			if control.get_size() != Vector2(1024, 1024):
				push_error("Unexpected face control size: " + control.resource_path)
				return null
		look.FlipFaceControlV = true
		look.FaceBands = true
		look.AngularFaceShadow = true
		look.HeadShadowStrength = 1.0
		var focus := Marker3D.new()
		focus.name = "FaceFocus"
		focus.position = Vector3(0, 18.9, 0.8)
		raiden.add_child(focus)
	if revision >= 6 and not Eyes.configure(look):
		return null
	var slot = load("res://scripts/resources/LookSlot.cs").new()
	slot.SlotName = "Weapon"
	slot.NamePatterns = PackedStringArray(["材质1", "AL1", "AL2", "AL3"])
	slot.Preset = load("res://materials/presets/weapon.tres")
	slot.DoubleSided = true
	slot.EnableOutline = false
	look.Slots.append(slot)
	if revision >= 7 and not Finish.configure(look):
		return null
	raiden.set("Look", look)
	var hand := Marker3D.new()
	hand.name = "RightWrist"
	hand.position = WRIST
	raiden.add_child(hand)
	if mode != "bare":
		var sword := weapon.instantiate() as Node3D
		sword.transform = Transform3D(BLADE, SOCKET - BLADE * GRIP)
		if mode == "blade":
			sword.get_node("AL1").free()
		hand.add_child(sword)
	return hand


static func verify(raiden: Node3D, hand: Node3D, mode: String, revision: int) -> bool:
	var passed := raiden.global_basis.get_scale().is_equal_approx(Vector3.ONE * 0.1)
	var body := PackedVector3Array()
	var hair := PackedVector3Array()
	var sleeve := PackedVector3Array()
	var blade := PackedVector3Array()
	var layer := PackedVector3Array()
	for child in raiden.find_children("*", "MeshInstance3D", true, false):
		var node := child as MeshInstance3D
		var material := node.get_active_material(0) as ShaderMaterial
		var is_weapon := hand.is_ancestor_of(node)
		var atlas := material.get_shader_parameter("albedo_texture") as Texture2D if material else null
		var expected := "r2/Sword_" if is_weapon else "r3/Raiden_"
		if revision >= 5 and not is_weapon and atlas and atlas.resource_path.get_file() != "Raiden_Hair.png":
			expected = "r5/albedo/Raiden_"
		if not atlas or not atlas.resource_path.begins_with(BASE + expected) or \
				(int(material.get_shader_parameter("debug_slot_id")) in [9, 10]) != is_weapon:
			push_error("Unexpected material: " + str(node.name))
			passed = false
			continue
		var faces := (raiden.global_transform.affine_inverse() * node.global_transform) * node.mesh.get_faces()
		if node.name in [&"发", &"BraidAccessory"]:
			hair.append_array(faces)
		if node.name == &"左袖":
			sleeve = faces
		if node.name == &"AL1":
			if revision < 7:
				material.set_shader_parameter("use_alpha_scissor", true)
			elif not material.get_shader_parameter("use_alpha_scissor"):
				push_error("Missing cutout on AL1")
				return false
			layer.append_array(faces)
		elif is_weapon:
			blade.append_array(faces)
		else:
			body.append_array(faces)
	if body.size() != 21306 * 3 or blade.size() != (0 if mode == "bare" else 1808 * 3) \
			or layer.size() != (42 * 3 if mode == "al1" else 0):
		push_error("Unexpected triangle counts")
		return false
	if revision >= 7:
		var braid := TriangleMesh.new()
		if not braid.create_from_faces(hair) or sleeve.is_empty() or intersects(hair, braid, sleeve):
			push_error("Braid intersects the left sleeve")
			return false
	var feet := [INF, INF]
	for point in body:
		var side := int(point.x > 0)
		feet[side] = minf(feet[side], point.y)
	if absf(feet[0]) > 0.0001 or absf(feet[1] - 0.005993) > 0.0001:
		push_error("Unexpected sole heights")
		passed = false
	if mode != "bare":
		var surface := TriangleMesh.new()
		surface.create_from_faces(body)
		if intersects(body, surface, blade) or (not layer.is_empty() and intersects(body, surface, layer)):
			push_error("Sword intersects the body or clothing")
			passed = false
		# Moving the handle 0.3 mm towards the fingers must reach the surface.
		var shifted := Transform3D(Basis.IDENTITY, Vector3.BACK * 0.003) * blade
		if not intersects(body, surface, shifted):
			push_error("Handle separated from hand")
			passed = false
		var tip := INF
		for point in blade:
			tip = minf(tip, point.y)
		print("Soles and blade above floor (m): ", feet[0] * 0.1, ", ", feet[1] * 0.1, ", ", tip * 0.1)
		var sword := hand.get_child(0) as Node3D
		var head := raiden.get_node("HeadAxes") as Node3D
		var rest := raiden.transform
		for yaw in [0, 60, 180]:
			raiden.rotation_degrees = Vector3(0, yaw, 0)
			var forward := head.global_basis.z.normalized()
			if raiden.to_local(sword.to_global(GRIP)).distance_to(WRIST + SOCKET) > 0.0001 or \
					forward.distance_to(HEAD.basis.z.rotated(Vector3.UP, deg_to_rad(yaw))) > 0.0001:
				push_error("Wrist or head drift at %d degrees" % yaw)
				passed = false
		raiden.transform = rest
		if tip < 0.95 or tip > 0.97:
			passed = false
	return passed


# Test both directions. A small triangle can pierce the interior of a larger one.
static func intersects(body: PackedVector3Array, surface: TriangleMesh, part: PackedVector3Array) -> bool:
	var weapon := TriangleMesh.new()
	weapon.create_from_faces(part)
	return crosses(part, surface) or crosses(body, weapon)


static func crosses(faces: PackedVector3Array, target: TriangleMesh) -> bool:
	for i in range(0, faces.size(), 3):
		for j in 3:
			if not target.intersect_segment(faces[i + j], faces[i + (j + 1) % 3]).is_empty():
				return true
	return false
