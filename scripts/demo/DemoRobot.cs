using System;
using System.Collections.Generic;
using Godot;
using static Godot.Mathf;

/// <summary>Procedural, posed explorer robots in metres, facing +Z.</summary>
public static class DemoRobot
{
	private enum Role { Shell, Accent, Joint, Visor, Light, Metal, Trim }

	private static readonly Vector2 VisorCenter = new(0f, 1.67f);

	public static void Build(Node3D root, int variant)
	{
		ArgumentNullException.ThrowIfNull(root);
		if (variant < 0 || variant > 2)
			throw new ArgumentOutOfRangeException(nameof(variant));

		var model = new Geometry();
		BuildHead(model, variant);
		BuildBody(model, variant);
		foreach (int side in new[] { -1, 1 })
		{
			BuildLeg(model, variant, side);
			BuildArm(model, variant, side);
		}

		foreach ((Role role, Batch batch) in model.Parts)
		{
			string name = role.ToString();
			var piece = new MeshInstance3D { Name = name, Mesh = batch.MakeMesh(DemoPalette.Material(variant, name)) };
			if (role == Role.Light)
				piece.CastShadow = GeometryInstance3D.ShadowCastingSetting.Off;
			root.AddChild(piece);
		}
	}

	private static void BuildHead(Geometry g, int variant)
	{
		float width = variant switch { 0 => .81f, 1 => .91f, _ => .85f };
		float height = variant switch { 0 => .60f, 1 => .63f, _ => .58f };
		g.Box(Role.Shell, new(0, 1.665f, -.025f), new(width, height, .605f), .137f, detailed: true);
		g.Box(Role.Accent, new(0, 1.654f, -.279f), new(width * .85f, .344f, .154f), .066f);
		g.Box(Role.Joint, new(0, 1.647f, -.355f), new(.272f, .163f, .043f), .021f);
		for (int slot = -1; slot <= 1; slot++)
			g.Box(Role.Trim, new(slot * .063f, 1.647f, -.378f), new(.025f, .083f, .012f), .005f);

		// The visor and its nested seals follow the same curved surface. Their
		// back walls extend into the helmet to keep the mounts closed in profile.
		Vector2 lens = new(width * .425f, height * .313f);
		float Depth(Vector2 point)
		{
			Vector2 uv = (point - VisorCenter) / lens;
			return .22f + .192f - .054f * uv.X * uv.X - .044f * uv.Y * uv.Y;
		}
		Vector3 Normal(Vector2 point)
		{
			Vector2 uv = (point - VisorCenter) / lens;
			return new Vector3(.108f * uv.X / lens.X, .088f * uv.Y / lens.Y, 1f).Normalized();
		}

		g.Lens(Role.Joint, VisorCenter, lens + new Vector2(.032f, .033f), .121f, Depth, Normal, -.024f, .178f);
		g.Lens(Role.Accent, VisorCenter, lens + new Vector2(.019f, .020f), .111f, Depth, Normal, -.011f, .197f);
		g.Lens(Role.Visor, VisorCenter, lens, .100f, Depth, Normal, 0f, .217f);

		float eyeSpacing = variant == 0 ? .120f : .134f;
		float eyeY = variant == 1 ? 1.699f : 1.693f;
		for (int side = -1; side <= 1; side += 2)
		{
			if (variant == 2 && side == 1)
			{
				g.Arc(Role.Light, new(eyeSpacing, eyeY - .022f), .062f, .046f, .013f, Depth, Normal);
			}
			else
			{
				Vector2 eye = new(side * eyeSpacing, eyeY);
				Vector2 size = variant switch { 0 => new(.070f, .039f), 1 => new(.056f, .074f), _ => new(.061f, .061f) };
				g.Decal(Role.Light, eye, size, size.X < size.Y ? .039f : .029f, -side * .135f, Depth, Normal, .0065f);
				g.Decal(Role.Trim, eye + new Vector2(-.016f, size.Y * .42f), new(.015f, .009f),
					.007f, -.30f, Depth, Normal, .0085f);
			}

			// Small cheek indicators sit on the visor, below the main expression.
			Vector2 cheek = new(side * (eyeSpacing + .077f), 1.600f);
			for (int indicator = 0; indicator < 2; indicator++)
				g.Decal(Role.Trim, cheek + new Vector2(indicator * .019f, 0), new(.0055f, .011f),
					.004f, -.35f, Depth, Normal, .007f);
		}

		g.Arc(Role.Light, new(0, variant == 1 ? 1.599f : 1.612f),
			variant == 1 ? .061f : .047f, -.028f, .0085f, Depth, Normal);

		g.Box(Role.Accent, new(0, 1.420f, .239f), new(.284f, .056f, .084f), .020f);
		g.Box(Role.Trim, new(0, 1.417f, .283f), new(.117f, .018f, .012f), .005f);

		if (variant == 0)
		{
			Temple(g, -1, .370f, .105f);
			Temple(g, 1, .370f, .077f);
			g.Box(Role.Accent, new(-.258f, 1.940f, -.118f), new(.181f, .079f, .165f), .033f);
			Vector3 basePoint = new(-.292f, 1.965f, -.120f);
			Vector3 upper = new(-.365f, 2.016f, -.127f);
			g.Pin(Role.Metal, basePoint, upper, .020f, 12);
			g.Box(Role.Light, upper, new(.050f, .047f, .047f), .017f);
		}
		else if (variant == 1)
		{
			Temple(g, -1, .426f, .111f);
			Temple(g, 1, .426f, .111f);
			g.Box(Role.Accent, new(0, 1.944f, .030f), new(.276f, .114f, .325f), .051f, detailed: true);
			g.Box(Role.Joint, new(0, 2.004f, .007f), new(.151f, .047f, .161f), .021f);
			for (int bar = -1; bar <= 1; bar++)
				g.Box(Role.Trim, new(bar * .034f, 2.027f, .006f), new(.012f, .018f, .083f), .005f);
		}
		else
		{
			for (int side = -1; side <= 1; side += 2)
			{
				Temple(g, side, .390f, .087f);
				Basis lean = new(Vector3.Back, -side * .38f);
				Vector3 ear = new(side * .472f, 1.894f, -.055f);
				g.Box(Role.Joint, ear - lean.Y * .051f, new(.124f, .168f, .125f), .038f, lean);
				g.Box(Role.Accent, ear, new(.155f, .242f, .157f), .053f, lean, detailed: true);
				g.Box(Role.Trim, ear + lean.Y * .038f + Vector3.Back * .078f,
					new(.083f, .110f, .023f), .010f, lean);
				g.Box(Role.Light, ear + lean.Y * .074f + Vector3.Back * .090f,
					new(.047f, .022f, .012f), .005f, lean);
			}
		}
	}

	private static void Temple(Geometry g, int side, float x, float radius)
	{
		Vector3 origin = new(side * x, 1.665f, -.055f);
		Vector3 outward = Vector3.Right * side;
		g.Pin(Role.Joint, origin - outward * .042f, origin + outward * .036f, radius + .021f);
		g.Pin(Role.Accent, origin + outward * .023f, origin + outward * .073f, radius);
		g.Pin(Role.Metal, origin + outward * .062f, origin + outward * .079f, radius * .69f);
		g.Pin(Role.Joint, origin + outward * .074f, origin + outward * .088f, radius * .48f);
		g.Pin(Role.Light, origin + outward * .084f, origin + outward * .094f, radius * .24f, 12);
	}

	private static void BuildBody(Geometry g, int variant)
	{
		float chestWidth = variant switch { 0 => .482f, 1 => .582f, _ => .518f };
		g.Box(Role.Joint, new(0, .677f, -.018f), new(.418f, .222f, .328f), .069f);
		g.Pin(Role.Joint, new(0, .726f, 0), new(0, .929f, 0), .138f);
		g.Pin(Role.Metal, new(0, .762f, 0), new(0, .794f, 0), .147f);
		g.Box(Role.Accent, new(0, .688f, .121f), new(.392f, .118f, .117f), .038f);
		g.Box(Role.Trim, new(0, .686f, .185f), new(.143f, .044f, .027f), .010f);
		g.Box(Role.Joint, new(0, .981f, -.028f), new(chestWidth * .92f, .428f, .405f), .095f);
		g.Box(Role.Shell, new(0, 1.015f, .029f), new(chestWidth, .421f, .401f), .098f, detailed: true);
		g.Pin(Role.Joint, new(0, 1.190f, -.008f), new(0, 1.369f, -.008f), .117f);
		g.Pin(Role.Accent, new(0, 1.206f, -.008f), new(0, 1.279f, -.008f), .174f);
		g.Pin(Role.Metal, new(0, 1.244f, -.008f), new(0, 1.276f, -.008f), .135f);

		g.Box(Role.Joint, new(0, 1.012f, .217f), new(chestWidth * .81f, .246f, .058f), .024f);
		g.Box(Role.Accent, new(0, 1.012f, .247f), new(chestWidth * .73f, .200f, .057f), .023f);
		Vector3 badge = new(0, 1.032f, .272f);
		if (variant == 1)
		{
			// An eight-sided medallion with a compass needle and four marks.
			g.Pin(Role.Metal, badge, badge + Vector3.Back * .023f, .085f, 8);
			g.Pin(Role.Joint, badge + Vector3.Back * .018f, badge + Vector3.Back * .032f, .066f);
			g.Box(Role.Light, badge + Vector3.Back * .036f, new(.054f, .054f, .018f), .008f,
				new Basis(Vector3.Back, Pi * .25f));
			foreach (Vector2 direction in new[] { Vector2.Up, Vector2.Down, Vector2.Left, Vector2.Right })
			{
				Vector3 mark = badge + new Vector3(direction.X * .053f, direction.Y * .053f, .035f);
				Vector3 size = new(.012f + Abs(direction.X) * .009f, .012f + Abs(direction.Y) * .009f, .011f);
				g.Box(Role.Trim, mark, size, .004f);
			}
		}
		else
		{
			g.Box(Role.Joint, badge, new(.171f, .096f, .043f), .018f);
			int bars = variant == 0 ? 3 : 2;
			for (int bar = 0; bar < bars; bar++)
			{
				Vector3 mark = badge + new Vector3((bar - (bars - 1) * .5f) * .038f, 0, .023f);
				g.Box(Role.Light, mark, new(.016f, .043f + bar * .006f, .014f), .006f,
					new Basis(Vector3.Back, -.27f));
			}
		}

		foreach (int side in new[] { -1, 1 })
		{
			Vector3 lamp = new(side * chestWidth * .29f, 1.044f, .281f);
			g.Box(Role.Trim, lamp, new(.048f, .020f, .013f), .005f);
			g.Box(Role.Joint, lamp + new Vector3(0, -.039f, -.001f), new(.042f, .011f, .011f), .004f);
		}

		float packDepth = variant == 0 ? .218f : .160f;
		g.Box(Role.Joint, new(0, 1.008f, -.218f), new(.367f, .356f, packDepth), .061f);
		g.Box(Role.Accent, new(0, 1.034f, -.246f - packDepth * .42f),
			new(.295f, .236f, .109f), .046f);
		g.Box(Role.Shell, new(0, 1.032f, -.302f - packDepth * .43f),
			new(.205f, .158f, .046f), .020f);
		for (int fin = -1; fin <= 1; fin++)
			g.Box(Role.Joint, new(fin * .047f, 1.033f, -.327f - packDepth * .43f),
				new(.018f, .085f, .012f), .005f);
	}

	private static void BuildLeg(Geometry g, int variant, int side)
	{
		float stance = variant switch { 0 => .193f, 1 => .244f, _ => .215f };
		float stride = variant switch { 0 => -.038f, 1 => .021f, _ => .064f };
		float z = stride * side;
		Vector3 hip = new(side * .146f, .642f, -.016f);
		Vector3 knee = new(side * (stance - .013f), .439f, z + .037f);
		Vector3 ankle = new(side * stance, .218f, z - .028f);
		g.Pin(Role.Joint, hip, knee, .077f);
		g.Pin(Role.Joint, knee, ankle, .073f);
		Basis shin = Along(knee - ankle);
		g.Box(Role.Shell, ankle.Lerp(knee, .48f) + shin.Z * .027f,
			new(.177f, .179f, .173f), .045f, shin);
		g.Box(Role.Accent, knee + new Vector3(0, -.009f, .079f), new(.187f, .126f, .086f), .034f);
		g.Box(Role.Trim, knee + new Vector3(0, -.009f, .123f), new(.089f, .036f, .014f), .006f);
		Vector3 pivot = knee + Vector3.Right * (side * .049f);
		Vector3 outward = Vector3.Right * side;
		g.Pin(Role.Joint, pivot, pivot + outward * .054f, .062f);
		g.Pin(Role.Metal, pivot + outward * .048f, pivot + outward * .063f, .039f, 12);

		Basis foot = new(Vector3.Up, side * (variant == 1 ? .16f : .22f));
		Vector3 floor = new(side * stance, 0, z + .035f);
		g.Box(Role.Joint, floor + Vector3.Up * .051f, new(.312f, .102f, .429f), .038f, foot);
		g.Box(Role.Accent, floor + Vector3.Up * .099f, new(.300f, .068f, .419f), .028f, foot);
		g.Box(Role.Shell, floor + new Vector3(0, .156f, 0), new(.276f, .169f, .374f), .061f, foot, detailed: true);
		g.Box(Role.Accent, floor + foot * new Vector3(0, .116f, .149f),
			new(.245f, .082f, .141f), .032f, foot);
		g.Box(Role.Trim, floor + foot * new Vector3(0, .122f, .214f),
			new(.139f, .024f, .020f), .008f, foot);
		g.Box(Role.Joint, floor + foot * new Vector3(0, .228f, -.058f),
			new(.137f, .069f, .147f), .028f, foot);
	}

	private static void BuildArm(Geometry g, int variant, int side)
	{
		Vector3 shoulder = new(side * (variant == 1 ? .357f : .319f), 1.165f, -.014f);
		(Vector3 elbow, Vector3 wrist) = (variant, side) switch
		{
			(0, -1) => (new Vector3(-.442f, .993f, -.015f), new Vector3(-.470f, .798f, .017f)),
			(0, _) => (new Vector3(.438f, .992f, .030f), new Vector3(.443f, .949f, .233f)),
			(1, -1) => (new Vector3(-.478f, 1.000f, -.023f), new Vector3(-.483f, .808f, .050f)),
			(1, _) => (new Vector3(.478f, .998f, .015f), new Vector3(.463f, .817f, .107f)),
			(2, -1) => (new Vector3(-.442f, 1.019f, .011f), new Vector3(-.461f, .854f, -.031f)),
			_ => (new Vector3(.489f, 1.021f, .011f), new Vector3(.498f, 1.217f, .105f)),
		};
		bool waving = variant == 2 && side == 1;
		float width = variant == 1 ? .235f : .209f;
		Basis pauldron = new(Vector3.Back, side * .21f);
		Vector3 outward = Vector3.Right * side;

		g.Pin(Role.Joint, shoulder - outward * .084f, shoulder + outward * .034f, .086f);
		g.Pin(Role.Joint, shoulder, elbow, .071f);
		g.Box(Role.Accent, shoulder + new Vector3(side * .032f, .027f, .010f),
			new(width, .206f, .232f), .064f, pauldron, detailed: true);
		g.Box(Role.Shell, shoulder + new Vector3(side * .030f, .040f, .087f),
			new(width * .84f, .161f, .115f), .045f, pauldron);
		g.Box(Role.Trim, shoulder + new Vector3(side * .047f, .052f, .143f),
			new(.083f, .020f, .014f), .006f, pauldron);
		g.Pin(Role.Joint, elbow - outward * .057f, elbow + outward * .072f, .070f);
		g.Pin(Role.Metal, elbow + outward * .066f, elbow + outward * .084f, .045f, 12);

		Basis hand = Along(wrist - elbow);
		Vector3 cuff = elbow.Lerp(wrist, .60f);
		g.Pin(Role.Joint, elbow, wrist, .059f);
		g.Box(Role.Shell, cuff, new(.151f, .143f, .152f), .045f, hand);
		g.Box(Role.Accent, cuff + hand.Z * .059f, new(.117f, .091f, .062f), .027f, hand);
		g.Box(Role.Light, cuff + hand.Z * .090f, new(.065f, .014f, .010f), .004f, hand);
		g.Pin(Role.Metal, wrist - hand.Y * .023f, wrist + hand.Y * .019f, .062f, 12);
		BuildHand(g, wrist, hand, side, waving);
	}

	private static void BuildHand(Geometry g, Vector3 wrist, Basis hand, int side, bool waving)
	{
		g.Box(Role.Joint, wrist + hand.Y * .048f, new(.128f, .110f, .092f), .030f, hand);
		g.Box(Role.Shell, wrist + hand * new Vector3(0, .053f, .028f),
			new(.116f, .088f, .064f), .025f, hand);
		for (int finger = -1; finger <= 1; finger++)
		{
			float tilt = finger * (waving ? -.21f : -.07f);
			float extension = waving ? .124f : .109f;
			float length = waving ? .080f : .057f;
			Basis bone = hand * new Basis(Vector3.Back, tilt);
			Vector3 tip = wrist + hand * new Vector3(finger * .041f, extension - Abs(finger) * .006f, waving ? 0f : .012f);
			g.Box(Role.Joint, tip - bone.Y * .022f, new(.034f, length, .049f), .015f, bone);
			g.Box(Role.Accent, tip + bone * new Vector3(0, .004f, .014f),
				new(.034f, length * .68f, .031f), .012f, bone);
		}

		// With the hand down, its local X axis is reversed relative to the model.
		float thumbSide = hand.X.X <= 0 ? side : -side;
		Vector3 thumb = wrist + hand * new Vector3(thumbSide * .067f, .067f, .009f);
		Basis thumbBasis = hand * new Basis(Vector3.Back, thumbSide * -.42f);
		g.Box(Role.Joint, thumb, new(.043f, .066f, .059f), .019f, thumbBasis);
		g.Box(Role.Shell, thumb + thumbBasis.Y * .022f, new(.038f, .040f, .049f), .016f, thumbBasis);
	}

	private static Basis Along(Vector3 direction)
	{
		Vector3 y = direction.Normalized();
		Vector3 reference = Abs(y.Z) > .95f ? Vector3.Up : Vector3.Back;
		Vector3 x = y.Cross(reference).Normalized();
		return new Basis(x, y, x.Cross(y));
	}

	private sealed class Geometry
	{
		public Dictionary<Role, Batch> Parts { get; } = new();

		private Batch Get(Role role)
		{
			if (!Parts.TryGetValue(role, out Batch batch))
			{
				batch = new Batch();
				Parts.Add(role, batch);
			}
			return batch;
		}

		// Sample six rounded cube faces. Project the bevel onto a sphere around
		// the nearest point of the inner box, leaving the broad panels flat.
		public void Box(Role role, Vector3 center, Vector3 size, float radius, Basis? rotation = null, bool detailed = false)
		{
			Batch batch = Get(role);
			Basis basis = rotation ?? Basis.Identity;
			Vector3 half = size * .5f;
			Vector3 inner = half - Vector3.One * radius;

			for (int axis = 0; axis < 3; axis++)
			{
				int u = (axis + 1) % 3;
				int v = (axis + 2) % 3;
				float[] columns = BevelSamples(half[u], inner[u], detailed);
				float[] rows = BevelSamples(half[v], inner[v], detailed);
				for (int side = -1; side <= 1; side += 2)
				{
					int first = batch.Count;
					for (int row = 0; row < rows.Length; row++)
					{
						for (int column = 0; column < columns.Length; column++)
						{
							Vector3 sample = default;
							sample[axis] = side * half[axis];
							sample[u] = columns[column];
							sample[v] = rows[row];
							Vector3 inset = sample.Clamp(-inner, inner);
							Vector3 normal = (sample - inset).Normalized();
							batch.Vertex(center + basis * (inset + normal * radius), basis * normal,
								new Vector2((columns[column] + half[u]) / size[u], (rows[row] + half[v]) / size[v]));
						}
					}

					for (int row = 0; row < rows.Length - 1; row++)
					{
						for (int column = 0; column < columns.Length - 1; column++)
						{
							int a = first + row * columns.Length + column;
							batch.Quad(a, a + 1, a + columns.Length + 1, a + columns.Length);
						}
					}
				}
			}
		}

		private static float[] BevelSamples(float half, float inner, bool detailed)
		{
			if (!detailed)
				return new[] { -half, -inner, inner, half };

			float bevel = Lerp(inner, half, .414214f);
			return new[] { -half, -bevel, -inner, inner, bevel, half };
		}

		public void Pin(Role role, Vector3 from, Vector3 to, float radius, int sides = 16)
		{
			Batch batch = Get(role);
			Vector3 span = to - from;
			Basis basis = Along(span);
			float length = span.Length();
			float bevel = Min(radius * .26f, length * .28f);
			var profile = new (float Y, float Radius, float NormalY)[]
			{
				(0, radius - bevel, -1f),
				(bevel * .32f, radius - bevel * .26f, -.707f),
				(bevel, radius, 0),
				(length - bevel, radius, 0),
				(length - bevel * .32f, radius - bevel * .26f, .707f),
				(length, radius - bevel, 1f),
			};

			int previous = -1;
			foreach ((float y, float r, float normalY) in profile)
			{
				int ring = batch.Count;
				for (int i = 0; i < sides; i++)
				{
					float angle = Tau * i / sides;
					Vector3 radial = basis.X * Cos(angle) + basis.Z * Sin(angle);
					Vector3 normal = radial * Sqrt(1f - normalY * normalY) + basis.Y * normalY;
					batch.Vertex(from + basis.Y * y + radial * r, normal, new Vector2((float)i / sides, y / length));
				}
				if (previous >= 0)
					batch.Connect(previous, ring, sides);
				previous = ring;
			}

			int front = batch.Vertex(to, basis.Y, Vector2.One * .5f);
			int back = batch.Vertex(from, -basis.Y, Vector2.One * .5f);
			int lastRing = front - sides;
			int firstRing = front - sides * profile.Length;
			batch.Fan(front, lastRing, sides);
			batch.Fan(back, firstRing, sides);
		}

		public void Lens(Role role, Vector2 center, Vector2 half, float radius, Func<Vector2, float> depth,
			Func<Vector2, Vector3> normal, float offset, float backDepth)
		{
			Batch batch = Get(role);
			Vector2[] contour = RoundedContour(half, radius);
			int previous = ProjectedFace(batch, contour, center, depth, normal, offset, 0f);
			int edge = batch.Count;
			foreach (Vector2 point in contour)
			{
				Vector2 xy = center + point;
				Vector3 radial = new Vector3(point.X / half.X, point.Y / half.Y, 0).Normalized();
				batch.Vertex(new Vector3(xy.X, xy.Y, depth(xy) + offset - .009f),
					(radial + normal(xy) * .27f).Normalized(), ProjectUV(point, half));
			}
			batch.Connect(previous, edge, contour.Length);

			int wall = batch.Count;
			foreach (Vector2 point in contour)
			{
				Vector2 xy = center + point * .95f;
				Vector3 radial = new Vector3(point.X / half.X, point.Y / half.Y, -.24f).Normalized();
				batch.Vertex(new Vector3(xy.X, xy.Y, backDepth), radial, ProjectUV(point, half));
			}
			batch.Connect(edge, wall, contour.Length);

			int back = batch.Count;
			foreach (Vector2 point in contour)
			{
				Vector2 xy = center + point * .95f;
				batch.Vertex(new Vector3(xy.X, xy.Y, backDepth), Vector3.Forward, ProjectUV(point, half));
			}
			int midpoint = batch.Vertex(new Vector3(center.X, center.Y, backDepth), Vector3.Forward, Vector2.One * .5f);
			batch.Fan(midpoint, back, contour.Length);
		}

		public void Decal(Role role, Vector2 center, Vector2 half, float radius, float tilt,
			Func<Vector2, float> depth, Func<Vector2, Vector3> normal, float offset)
		{
			ProjectedFace(Get(role), RoundedContour(half, radius), center, depth, normal, offset, tilt, 1f);
		}

		public void Arc(Role role, Vector2 center, float halfWidth, float height, float halfStroke,
			Func<Vector2, float> depth, Func<Vector2, Vector3> normal)
		{
			Batch batch = Get(role);
			int first = batch.Count;
			const int segments = 14;
			for (int i = 0; i <= segments; i++)
			{
				float t = (float)i / segments;
				float x = 2f * t - 1f;
				Vector2 p = center + new Vector2(x * halfWidth, height * (1f - x * x));
				Vector2 perpendicular = new Vector2(2f * height * x, halfWidth).Normalized();
				float stroke = halfStroke * (.19f + .81f * Sqrt(Max(0f, Sin(Pi * t))));
				Project(batch, p - perpendicular * stroke, new Vector2(t, 0), depth, normal, .0065f);
				Project(batch, p + perpendicular * stroke, new Vector2(t, 1), depth, normal, .0065f);
			}

			for (int i = 0; i < segments; i++)
			{
				int a = first + i * 2;
				batch.Quad(a, a + 2, a + 3, a + 1);
			}
		}

		private static int ProjectedFace(Batch batch, Vector2[] outline, Vector2 center, Func<Vector2, float> depth,
			Func<Vector2, Vector3> normal, float offset, float tilt, float extent = .983f)
		{
			int midpoint = Project(batch, center, Vector2.One * .5f, depth, normal, offset);
			int previous = -1;
			foreach (float scale in new[] { .37f, .70f, extent })
			{
				int ring = batch.Count;
				foreach (Vector2 point in outline)
				{
					Vector2 xy = center + (point * scale).Rotated(tilt);
					Project(batch, xy, ProjectUV(point * scale, Vector2.One), depth, normal, offset);
				}
				if (previous < 0)
					batch.Fan(midpoint, ring, outline.Length);
				else
					batch.Connect(previous, ring, outline.Length);
				previous = ring;
			}
			return previous;
		}

		private static int Project(Batch batch, Vector2 point, Vector2 uv, Func<Vector2, float> depth,
			Func<Vector2, Vector3> normal, float offset)
		{
			return batch.Vertex(new Vector3(point.X, point.Y, depth(point) + offset), normal(point), uv);
		}

		private static Vector2 ProjectUV(Vector2 point, Vector2 half) =>
			new(.5f + .5f * point.X / half.X, .5f - .5f * point.Y / half.Y);

		private static Vector2[] RoundedContour(Vector2 half, float radius)
		{
			const int steps = 6;
			var contour = new Vector2[4 * (steps + 1)];
			Vector2 inset = half - Vector2.One * radius;
			for (int corner = 0; corner < 4; corner++)
			{
				Vector2 center = new(corner is 0 or 3 ? inset.X : -inset.X, corner < 2 ? inset.Y : -inset.Y);
				for (int i = 0; i <= steps; i++)
				{
					float angle = (corner + (float)i / steps) * Pi * .5f;
					contour[corner * (steps + 1) + i] = center + new Vector2(Cos(angle), Sin(angle)) * radius;
				}
			}
			return contour;
		}
	}

	private sealed class Batch
	{
		private readonly List<Vector3> _positions = new();
		private readonly List<Vector3> _normals = new();
		private readonly List<Vector2> _uvs = new();
		private readonly List<int> _indices = new();

		public int Count => _positions.Count;

		public int Vertex(Vector3 point, Vector3 normal, Vector2 uv)
		{
			int index = Count;
			_positions.Add(point);
			_normals.Add(normal);
			_uvs.Add(uv);
			return index;
		}

		private void Triangle(int a, int b, int c)
		{
			// Godot uses clockwise winding for front faces.
			Vector3 geometric = (_positions[c] - _positions[a]).Cross(_positions[b] - _positions[a]);
			bool outward = geometric.Dot(_normals[a] + _normals[b] + _normals[c]) > 0f;
			_indices.Add(a);
			_indices.Add(outward ? b : c);
			_indices.Add(outward ? c : b);
		}

		public void Quad(int a, int b, int c, int d)
		{
			Triangle(a, b, c);
			Triangle(a, c, d);
		}

		public void Connect(int a, int b, int count)
		{
			for (int i = 0; i < count; i++)
			{
				int next = (i + 1) % count;
				Quad(a + i, a + next, b + next, b + i);
			}
		}

		public void Fan(int center, int ring, int count)
		{
			for (int i = 0; i < count; i++)
				Triangle(center, ring + i, ring + (i + 1) % count);
		}

		public ArrayMesh MakeMesh(StandardMaterial3D material)
		{
			using var arrays = new Godot.Collections.Array();
			arrays.Resize((int)Mesh.ArrayType.Max);
			arrays[(int)Mesh.ArrayType.Vertex] = _positions.ToArray();
			arrays[(int)Mesh.ArrayType.Normal] = _normals.ToArray();
			arrays[(int)Mesh.ArrayType.TexUV] = _uvs.ToArray();
			arrays[(int)Mesh.ArrayType.Index] = _indices.ToArray();

			var mesh = new ArrayMesh();
			mesh.AddSurfaceFromArrays(Mesh.PrimitiveType.Triangles, arrays);
			mesh.SurfaceSetMaterial(0, material);
			return mesh;
		}
	}
}
