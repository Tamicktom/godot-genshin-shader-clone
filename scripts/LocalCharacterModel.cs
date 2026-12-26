using System;
using Godot;

/// <summary>Load one model before the parent applies its look. Keep external resources optional even while parsing the scene.</summary>
[Tool]
public partial class LocalCharacterModel : Node3D
{
	[Export(PropertyHint.Range, "0,2")] public int DemoVariant { get; set; }
	[Export] public string LocalModel { get; set; } = "";
	[Export] public string LocalLook { get; set; } = "";
	[Export] public string LegacyModel { get; set; } = "";
	[Export] public string LegacyLook { get; set; } = "";
	[Export] public string LegacyArgument { get; set; } = "";

	[Export] public bool LoadLegacyEarly { get; set; }
	[Export] public Vector3 LegacyOffset { get; set; }
	[Export] public string LocalManifest { get; set; } = "";

	private static bool Available(string path) => FileAccess.FileExists(path) && ResourceLoader.Exists(path);

	private static bool CanLoad(string model, string look)
	{
		if (!Available(model) || !Available(look)) return false;
		// An installed model can outlive its maps, including ramps shared with other looks.
		foreach (string resource in new[] { model, look })
		{
			foreach (string dependency in ResourceLoader.GetDependencies(resource))
			{
				// Godot reports either a path or a UID followed by a fallback path.
				int start = dependency.IndexOf("res://", StringComparison.Ordinal);
				if (start < 0) continue;
				string path = dependency[start..];
				if ((path.StartsWith("res://assets/") || path.StartsWith("res://looks/")) && !Available(path))
				{
					GD.PushWarning($"Skipping {model}. Missing {path}.");
					return false;
				}
			}
		}
		return true;
	}

	private bool HasLocalModel()
	{
		if (LocalManifest.Length == 0)
			return CanLoad(LocalModel, LocalLook);
		if (!FileAccess.FileExists(LocalManifest)) return false;

		// A staged conversion is selectable only after every runtime resource was imported.
		string[] paths = FileAccess.GetFileAsString(LocalManifest).Split('\n', StringSplitOptions.RemoveEmptyEntries);
		if (paths.Length < 3 || paths[0] != LocalModel || paths[^1] != LocalLook) return false;
		foreach (string path in paths)
		{
			if (Available(path)) continue;
			GD.PushWarning($"Missing {path}. Skipping the local model.");
			return false;
		}
		return CanLoad(LocalModel, LocalLook);
	}

	private enum Source { Demo, Local, Legacy }
	private Source _source;

	public override void _EnterTree()
	{
		if (GetChildCount() != 0) return;
		string[] args = OS.GetCmdlineUserArgs();
		_source = Source.Demo;
		if (OS.HasFeature("template") || Array.IndexOf(args, "--demo") >= 0) return;

		bool legacy = Array.IndexOf(args, LegacyArgument) >= 0;
		if (!legacy && HasLocalModel()) _source = Source.Local;
		else if (CanLoad(LegacyModel, LegacyLook)) _source = Source.Legacy;
		else if (legacy) GD.PushWarning($"{LegacyArgument} unavailable. Using the demo robot.");
		// Originally an embedded scene, this model must precede the siblings'
		// _Ready loads to preserve the reference draw order in the lineup.
		if (_source == Source.Legacy && LoadLegacyEarly) AttachModel(false);
	}

	public override void _Ready()
	{
		if (GetChildCount() != 0) return;
		if (_source == Source.Demo)
		{
			DemoStage.Attach(this, DemoVariant);
			if (!Engine.IsEditorHint()) RegisterShutdown();
		}
		else if (_source == Source.Local || !LoadLegacyEarly) AttachModel(_source == Source.Local);
	}

	private void AttachModel(bool local)
	{
		string path = local ? LocalModel : LegacyModel;
		PackedScene model = ResourceLoader.Load<PackedScene>(path);
		if (model == null)
		{
			GD.PushError($"Could not load {path}. Check the package and run Godot --import.");
			return;
		}

		var character = GetParent();
		string lookPath = local ? LocalLook : LegacyLook;
		if (!Engine.IsEditorHint())
		{
			var binder = (ApplyCharacterLook)character;
			binder.Look = ResourceLoader.Load<CharacterLook>(lookPath);
			if (binder.Look == null)
			{
				GD.PushError($"Could not load {lookPath}. Check the selected model and its maps.");
				return;
			}
		}

		var instance = model.Instantiate<Node3D>();
		if (!local && LegacyOffset != Vector3.Zero)
			instance.Position = LegacyOffset;
		if (local && !Engine.IsEditorHint() && instance.GetNodeOrNull<Marker3D>("HeadAxes") is { } head)
		{
			RegisterShutdown();
			SetMeta("local_pose", true);
			character.GetNode<Marker3D>("HeadAxes").Transform = head.Transform;
			foreach (string key in new[] { "framing_bounds", "parallel_soles" })
				if (instance.HasMeta(key)) character.SetMeta(key, instance.GetMeta(key));
		}
		AddChild(instance);
		GD.Print($"{character.Name}: {path}");
	}

	private void RegisterShutdown()
	{
		// In Godot 4.7 .NET a native array finalizer can run after engine shutdown.
		// Run once as the root window exits, never on a scene change or in the editor.
		var window = GetTree().Root;
		var drain = Callable.From(DrainFinalizers);
		if (!window.IsConnected(SignalName.TreeExiting, drain))
			window.Connect(SignalName.TreeExiting, drain, (uint)ConnectFlags.OneShot);
	}

	private static void DrainFinalizers()
	{
		GC.Collect();
		GC.WaitForPendingFinalizers();
	}
}
