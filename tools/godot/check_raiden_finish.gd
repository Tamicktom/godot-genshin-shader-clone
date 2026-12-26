extends RefCounted
## R7 uses native PMX UVs for all surface controls, including the R2 sword.

const FOLDER := "res://assets/raiden-shogun/official/r7/"


static func configure(look: Resource) -> bool:
	var maps := {}
	for key in ["body_id", "fabric_id", "ao_fabric", "dress_id", "legs_id", "hair_id", "weapon_id", "body", "head",
			"weapon", "body_emission", "weapon_emission", "hair_highlight", "hair_light",
			"ao_body", "ao_metal", "ao_dress", "cloth_shadow"]:
		var texture := load(FOLDER + key + ".png") as Texture2D
		if not texture:
			push_error("Missing R7 map: " + key)
			return false
		maps[key] = texture
	look.UseLineStyle = true
	var slots = look.Slots
	for index in [2, 3, 5]:
		var slot = slots[index]
		slot.MaterialIdTex = maps.hair_id
		slot.Detail = 3
		slot.DetailTex = maps.head
		slot.RefinedReflections = true
		if index != 5:
			slot.Finish = 2
		if index != 3:
			slot.HairHighlightTex = maps.hair_highlight
	slots[5].HairLightTex = maps.hair_light
	slots[3].OutfitAoTex = maps.ao_metal
	for index in [6, 7]:
		slots[index].Detail = 3
		slots[index].DetailTex = maps.body
		slots[index].Finish = 1
	slots[6].MaterialIdTex = maps.dress_id
	slots[6].OutfitAoTex = maps.ao_dress
	slots[7].MaterialIdTex = maps.body_id
	slots[7].OutfitAoTex = maps.ao_body
	slots[7].ClothShadowTex = maps.cloth_shadow
	slots[7].EmissionSource = 2
	slots[7].EmissionMaskTex = maps.body_emission
	slots[7].EmissionColor = Color(0.85, 0.6, 1)
	slots[7].EmissionStrength = 3.0
	slots[8].MaterialIdTex = maps.legs_id

	# AL1 is the only overlay with a separate atlas and meaningful alpha.
	var weapon = slots[9]
	var overlay = weapon.duplicate()
	overlay.NamePatterns = PackedStringArray(["AL1"])
	overlay.SlotName = "WeaponAccent"
	overlay.AlphaScissor = true
	overlay.EmissionSource = 1
	overlay.EmissionColor = Color(0.73, 0.51, 1)
	overlay.EmissionStrength = 0.85
	slots.append(overlay)
	weapon.NamePatterns = PackedStringArray(["材质1", "AL2", "AL3"])
	weapon.Detail = 3
	weapon.DetailTex = maps.weapon
	weapon.MaterialIdTex = maps.weapon_id
	weapon.EmissionSource = 2
	weapon.EmissionMaskTex = maps.weapon_emission
	weapon.EmissionColor = overlay.EmissionColor
	weapon.EmissionStrength = 1.15

	# Sleeve and bow UVs overlap the body atlas. Keep the fold controls,
	# but give the fabric its own contact map, no metal and no emission.
	var fabric = slots[7].duplicate()
	slots[7].NamePatterns = PackedStringArray(["体"])
	fabric.NamePatterns = PackedStringArray(["左袖", "右袖", "蝴蝶结"])
	fabric.SlotName = "Fabric"
	fabric.MaterialIdTex = maps.fabric_id
	fabric.OutfitAoTex = maps.ao_fabric
	fabric.FaceShadowTex = null
	fabric.FaceNeckBlendTex = null
	fabric.EmissionSource = 0
	fabric.EmissionMaskTex = null
	slots.append(fabric)
	return true
