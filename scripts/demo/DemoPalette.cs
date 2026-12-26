using Godot;

public static class DemoPalette
{
	private const int ShellRow = 2;
	private const int JointRow = 3;
	private const int MetalRow = 4;
	private const int AccentRow = 5;
	private const int VisorRow = 6;
	private const int LightRow = 8;
	private const int TrimRow = 9;
	private const int RampRowCount = TrimRow + 1;

	public static StandardMaterial3D Material(int variant, string role)
	{
		uint color = role switch
		{
			"Accent" => variant switch
			{
				1 => 0xf47232ff,
				2 => 0xaa7bedff,
				_ => 0x15bfb3ff,
			},
			"Joint" => 0x25314dff,
			"Visor" => 0x142741ff,
			"Light" => variant == 1 ? 0xffecabff : 0xacf9ffff,
			"Metal" => 0xe6ad55ff,
			"Trim" => 0xfffcf8ff,
			_ => variant switch
			{
				1 => 0xfff1dbff,
				2 => 0xf3ecfaff,
				_ => 0xecf4e9ff,
			},
		};

		return new StandardMaterial3D { ResourceName = role, AlbedoColor = new Color(color) };
	}

	public static CharacterLook Look(int variant)
	{
		var enamel = (ToonPreset)GD.Load<ToonPreset>("res://materials/presets/cloth.tres").Duplicate();
		enamel.SpecularStrength = 0.09f;
		enamel.RimStrength = 0.055f;

		var visor = (ToonPreset)enamel.Duplicate();
		visor.SpecularColor = new Color(0x81b4e9ff);
		visor.SpecularSize = 68.0f;
		visor.SpecularStrength = 0.30f;
		visor.RimColor = new Color(0x6e9cd3ff);
		visor.RimPower = 3.2f;
		visor.RimStrength = 0.19f;

		var light = (ToonPreset)GD.Load<ToonPreset>("res://materials/presets/iris.tres").Duplicate();
		light.LightIntensity = 0.0f;
		light.AmbientStrength = 0.20f;
		var metal = GD.Load<ToonPreset>("res://materials/presets/metal.tres");

		var lightSlot = Slot("Light", light, LightRow, 0.0f);
		lightSlot.EnableOutline = false;
		lightSlot.IncludeInOutlineMask = false;
		lightSlot.EmissionSource = EmissionSourceKind.MaskTexture;
		lightSlot.EmissionMaskTex = CreateEmissionMask();
		lightSlot.EmissionColor = variant == 1 ? new Color(0xfff7d6ff) : new Color(0xc7fcffff);
		lightSlot.EmissionStrength = 1.85f;

		return new CharacterLook
		{
			DisplayName = variant switch { 1 => "Laranja", 2 => "Lilás", _ => "Turquesa" },
			ToonShader = GD.Load<Shader>("res://shaders/genshin_toon.gdshader"),
			OutlineShader = GD.Load<Shader>("res://shaders/genshin_outline.gdshader"),
			ShadowRampTex = CreateRamp(variant),
			RampRowCount = RampRowCount,
			MetalMatcapTex = GD.Load<Texture2D>("res://materials/textures/metal_matcap.png"),
			MetalMaterialId = MetalRow,
			MetalDarkColor = new Color(0x89624bff),
			MetalLightColor = new Color(0xffe6bcff),
			MetalLightBoost = 1.55f,
			MetalStrength = 0.78f,
			MetalSpecularStrength = 0.54f,
			UseLineStyle = true,
			SmoothOutlineNormals = false,
			OutlineTint = new Color(0xa8b9deff),
			OutlineDarken = 0.10f,
			OutlineReferenceDistance = 4.0f,
			OutlineMinScale = 0.60f,
			FallbackPreset = enamel,
			FallbackOutlineWidth = 1.15f,
			Slots =
			{
				Slot("Shell", enamel, ShellRow, 1.30f),
				Slot("Accent", enamel, AccentRow, 1.12f),
				Slot("Joint", enamel, JointRow, 0.86f),
				Slot("Visor", visor, VisorRow, 1.05f),
				lightSlot,
				Slot("Metal", metal, MetalRow, 0.95f),
				Slot("Trim", enamel, TrimRow, 0.80f),
			},
		};
	}

	private static LookSlot Slot(string role, ToonPreset preset, int row, float outlineWidth)
	{
		return new LookSlot
		{
			SlotName = role,
			NamePatterns = new[] { role + "*" },
			Preset = preset,
			RampRow = row,
			OutlineWidth = outlineWidth,
			OutlineDepthBias = -0.001f,
		};
	}

	private static ImageTexture CreateEmissionMask()
	{
		// Light meshes already define the lit area, so the shader can sample a constant mask.
		using var mask = Image.CreateEmpty(1, 1, false, Image.Format.Rgba8);
		mask.Fill(Colors.White);
		return ImageTexture.CreateFromImage(mask);
	}

	private static ImageTexture CreateRamp(int variant)
	{
		const int width = 128;
		using var image = Image.CreateEmpty(width, RampRowCount, false, Image.Format.Rgba8);
		image.Fill(Colors.White);

		// Rows 0 and 7 are treated as skin by the shared shaders. Row 1 is reserved for hair.
		(uint Deep, uint Shade, uint Edge) shell = variant switch
		{
			1 => (0x746887ff, 0x91809aff, 0xc49aa5ff),
			2 => (0x62669cff, 0x807ab6ff, 0xac91d8ff),
			_ => (0x5e7592ff, 0x7492b1ff, 0x92bac9ff),
		};
		(uint Deep, uint Shade, uint Edge) accent = variant switch
		{
			1 => (0x8c4774ff, 0xb6627dff, 0xeaa17cff),
			2 => (0x66519eff, 0x8667bdff, 0xc491eeff),
			_ => (0x527393ff, 0x64a1b3ff, 0x91d2cfff),
		};

		PaintRow(ShellRow, shell.Deep, shell.Shade, shell.Edge);
		PaintRow(AccentRow, accent.Deep, accent.Shade, accent.Edge);
		PaintRow(JointRow, 0x8593aeff, 0x9aa8c2ff, 0xb3bed1ff);
		PaintRow(VisorRow, 0x657fa2ff, 0x7a9abfff, 0x96bbdaff);
		PaintRow(MetalRow, 0x8e5876ff, 0xb87f83ff, 0xe6b48fff);
		PaintRow(TrimRow, 0x6f819bff, 0x8a9cbbff, 0xaec3daff);
		return ImageTexture.CreateFromImage(image);

		void PaintRow(int row, uint deepColor, uint shadeColor, uint edgeColor)
		{
			var deep = new Color(deepColor);
			var shade = new Color(shadeColor);
			var edge = new Color(edgeColor);
			for (int x = 0; x < width; x++)
			{
				float u = (x + 0.5f) / width;
				Color color = deep.Lerp(shade, Mathf.SmoothStep(0.08f, 0.58f, u));
				color = color.Lerp(edge, Mathf.SmoothStep(0.72f, 0.96f, u));
				image.SetPixel(x, row, color);
			}
		}
	}
}
