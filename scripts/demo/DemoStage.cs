using Godot;
using Framing = LookdevSweep.Framing;

/// <summary>Fit the same metre-scale robot into each of the three import coordinate systems.</summary>
internal static class DemoStage
{
	public static void Attach(LocalCharacterModel model, int variant)
	{
		var character = model.GetParent<Node3D>();
		float scale = 1f / character.Scale.X;
		var robot = new Node3D { Name = "Robot", Scale = Vector3.One * scale };
		DemoRobot.Build(robot, variant);
		model.AddChild(robot);
		if (Engine.IsEditorHint()) return;

		var look = DemoPalette.Look(variant);
		((ApplyCharacterLook)character).Look = look;
		character.SetMeta("demo_name", look.DisplayName);
		character.SetMeta("framing_bounds", new Aabb(new Vector3(-0.6f, 0, -0.4f) * scale,
			new Vector3(1.2f, 2.1f, 0.8f) * scale));
		character.SetMeta("parallel_soles", true);
		character.GetNode<Marker3D>("HeadAxes").Transform = new Transform3D(Basis.Identity, Vector3.Up * (1.67f * scale));
		var focus = character.GetNodeOrNull<Marker3D>("FaceFocus");
		if (focus == null)
		{
			focus = new Marker3D { Name = "FaceFocus" };
			model.AddChild(focus);
		}
		focus.Position = new Vector3(0, 1.67f, 0.22f) * scale;
		GD.Print($"{character.Name}: demo / {look.DisplayName}");
		ArrangeLineup(character.GetParent());
	}

	private static void ArrangeLineup(Node group)
	{
		// The final robot can centre the trio. Keep the original spacing in mixed scenes.
		if (group is not Node3D || group.GetChildCount() != 3) return;
		foreach (Node child in group.GetChildren())
			if (!child.HasMeta("demo_name")) return;
		foreach (Node3D child in group.GetChildren())
		{
			int index = child.GetNode<LocalCharacterModel>("Model").DemoVariant;
			child.Position = Vector3.Right * ((index - 1) * 1.65f);
		}
		group.SetMeta("framing_bounds", new Aabb(-2.25f, -0.17f, -0.4f, 4.5f, 2.1f, 0.8f));
	}

	public static bool HasRobot(Node characters)
	{
		foreach (Node child in characters.GetChildren())
			if (child.HasMeta("demo_name")) return true;
		return false;
	}

	// Keep existing shortcuts and sweep keys, framing the corresponding robot part.
	public static Framing View(Framing view)
	{
		string name = view.Name;
		if (view.Target.StartsWith("face:")) return view with { FocusRadius = 0.45f };
		if (name.EndsWith("_full") || name.EndsWith("_rear") || name.EndsWith("_standing"))
			return view with { FocusHeightFraction = 0.5f, FocusRadius = 1.24f, Isolate = true };
		if (name.Contains("_eyes"))
			return view with { FocusHeightFraction = 0.795f, FocusRadius = 0.21f,
				FocusOffset = new(0, 0, 0.27f), YawDegrees = view.YawDegrees - RaidenStudio.RestHeadYaw };
		if (name.EndsWith("_palm")) return Detail(0.37f, 0.27f, -0.46f, -32f);
		if (name.EndsWith("_sword")) return Detail(0.49f, 0.57f, -0.28f, -72f);
		if (name.EndsWith("_guard")) return Detail(0.57f, 0.26f, -0.41f, -35f);
		if (name.EndsWith("_braid")) return Detail(0.56f, 0.64f, 0, 164f);
		if (name.EndsWith("_profile")) return Detail(0.795f, 0.5f, 0, 90f);
		if (name.EndsWith("_obi") || name.EndsWith("_chest")) return Detail(0.52f, 0.34f, 0, 15f);
		if (name.EndsWith("_feet")) return Detail(0.11f, 0.34f, 0, 25f);
		if (view.FocusHeightFraction > 0.85f) return view with { FocusHeightFraction = 0.795f, FocusRadius = 0.48f };
		if (view.FocusHeightFraction > 0.7f) return view with { FocusHeightFraction = 0.72f, FocusRadius = 0.69f };
		return view;

		Framing Detail(float y, float radius, float x, float yaw) => view with
		{
			FocusHeightFraction = y, FocusRadius = radius, FocusOffset = new(x, 0, 0), YawDegrees = yaw
		};
	}
}
