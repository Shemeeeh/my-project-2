package niskowoda.client.model;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.mojang.blaze3d.platform.NativeImage;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.resources.Identifier;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/**
 * One loaded model: bones, faces, clips and rig extras. Shared by all instances and never changed after loading.
 * Space: kit axes (16 units = 1 block, model faces -Z, +X is its right hand). Mirrors tools/nk/runtime.py.
 */
public final class NkModel {
	public static final class Bone {
		public String name; public int parent, index; public float px, py, pz, rx, ry, rz;
		/** Range of faces in the arrays below. */
		public int from, to;
		public boolean hidden, translucent, cloth;
	}

	public static final class Spring { int bone; float k, c, gravity, drag, max, inertia, dx, dy, dz, len; }
	public static final class Look { int bone; float yaw, pitch; }
	public static final class Socket { public int bone; public float x, y, z; }

	public final String id; public final Identifier texture, glowTexture;
	public Bone[] bones; public final Map<String, Integer> index = new HashMap<>();
	/** Per face: 12 position floats (counter-clockwise from outside), 8 uv floats, 3 normal floats, flags. */
	public float[] pos, uv, nrm; public byte[] flag; public int faces;
	public static final byte TWO_SIDED = 1, GLOW = 2;
	public final Map<String, Clip> clips = new HashMap<>();
	public Spring[] springs = {}; public Look[] looks = {}; public final Map<String, Socket> sockets = new HashMap<>(); public int[] aimBones = {};
	public float scale = 1, stride = 1.6f; public boolean hasGlow, hasTranslucent;
	/** Rough size of the resting model in blocks, for culling and the UI. */
	public float radius = 1, height = 1;

	NkModel(String id) { this.id = id; texture = Identifier.fromNamespaceAndPath("niskowoda", "textures/entity/" + id + ".png"); glowTexture = Identifier.fromNamespaceAndPath("niskowoda", "textures/entity/" + id + "_glow.png"); }

	public int bone(String name) { Integer i = index.get(name); return i == null ? -1 : i; }

	private static float[] vec(JsonObject o, String k, float d) { if (!o.has(k)) return new float[]{d, d, d}; return vec(o.get(k)); }
	private static float[] vec(JsonElement e) { if (!e.isJsonArray()) { float f = e.getAsFloat(); return new float[]{f, f, f}; } JsonArray a = e.getAsJsonArray(); return new float[]{a.get(0).getAsFloat(), a.get(1).getAsFloat(), a.get(2).getAsFloat()}; }
	private static float num(JsonObject o, String k, float d) { return o.has(k) ? o.get(k).getAsFloat() : d; }

	// face name: normal, u direction, v direction
	private static final String[] FACES = {"north", "south", "east", "west", "up", "down"};
	private static final float[][] FN = {{0, 0, -1}, {0, 0, 1}, {1, 0, 0}, {-1, 0, 0}, {0, 1, 0}, {0, -1, 0}}, FU = {{-1, 0, 0}, {1, 0, 0}, {0, 0, -1}, {0, 0, 1}, {1, 0, 0}, {1, 0, 0}}, FV = {{0, -1, 0}, {0, -1, 0}, {0, -1, 0}, {0, -1, 0}, {0, 0, 1}, {0, 0, -1}};

	void geometry(JsonObject root, NativeImage tex, NativeImage glow) {
		JsonObject g = root.getAsJsonArray("minecraft:geometry").get(0).getAsJsonObject(), d = g.getAsJsonObject("description"); float tw = d.get("texture_width").getAsFloat(), th = d.get("texture_height").getAsFloat();
		List<Bone> bl = new ArrayList<>(); FloatList P = new FloatList(), T = new FloatList(), N = new FloatList(); List<Byte> F = new ArrayList<>(); Matrix4f m = new Matrix4f(); Vector3f v = new Vector3f(); float far = 0, top = 0;
		for (JsonElement be : g.getAsJsonArray("bones")) {
			JsonObject b = be.getAsJsonObject(); Bone bone = new Bone(); bone.name = b.get("name").getAsString(); bone.cloth = bone.name.startsWith("team_cloth"); bone.index = bl.size(); bone.parent = b.has("parent") ? index.getOrDefault(b.get("parent").getAsString(), -1) : -1; index.put(bone.name, bone.index); bl.add(bone);
			float[] q = vec(b, "pivot", 0); bone.px = -q[0]; bone.py = q[1]; bone.pz = q[2]; q = vec(b, "rotation", 0); bone.rx = -q[0]; bone.ry = -q[1]; bone.rz = q[2]; bone.from = F.size();
			if (b.has("cubes")) for (JsonElement ce : b.getAsJsonArray("cubes")) {
				JsonObject c = ce.getAsJsonObject(); float[] s = vec(c, "size", 0), o = vec(c, "origin", 0); float inf = num(c, "inflate", 0); float[] lo = {-o[0] - s[0] - inf, o[1] - inf, o[2] - inf}, hi = {-o[0] + inf, o[1] + s[1] + inf, o[2] + s[2] + inf}; m.identity();
				if (c.has("rotation")) { float[] r = vec(c, "rotation", 0), pv = vec(c, "pivot", 0); m.translate(-pv[0], pv[1], pv[2]).rotateZYX((float) Math.toRadians(r[2]), (float) Math.toRadians(-r[1]), (float) Math.toRadians(-r[0])).translate(pv[0], -pv[1], -pv[2]); }
				JsonObject uvs = c.getAsJsonObject("uv"); boolean flat = Math.min(hi[0] - lo[0], Math.min(hi[1] - lo[1], hi[2] - lo[2])) < 0.01f, holes = false; int first = F.size();
				for (int f = 0; f < 6; f++) {
					if (!uvs.has(FACES[f])) continue; JsonObject e = uvs.getAsJsonObject(FACES[f]); JsonArray a = e.getAsJsonArray("uv"), z = e.getAsJsonArray("uv_size"); float u0 = a.get(0).getAsFloat(), v0 = a.get(1).getAsFloat(), w = z.get(0).getAsFloat(), h = z.get(1).getAsFloat(); if (f >= 4) { u0 += w; v0 += h; w = -w; h = -h; }
					int alpha = alpha(tex, u0, v0, w, h); if (alpha == 0) continue; if (alpha == 1) holes = true;
					float[] n = FN[f], fu = FU[f], fv = FV[f]; float[] org = new float[3], su = new float[3], sv = new float[3]; for (int i = 0; i < 3; i++) { float len = hi[i] - lo[i], mid = lo[i] + len / 2; su[i] = fu[i] * len; sv[i] = fv[i] * len; org[i] = mid + n[i] * len / 2 - su[i] / 2 - sv[i] / 2; }
					// pull the uv in by a hair so neighbouring texels never bleed
					float ku = 0.01f * Math.signum(w), kv = 0.01f * Math.signum(h); float ua = (u0 + ku) / tw, ub = (u0 + w - ku) / tw, va = (v0 + kv) / th, vb = (v0 + h - kv) / th;
					int[][] corner = {{0, 0}, {0, 1}, {1, 1}, {1, 0}}; for (int[] k : corner) { v.set(org[0] + su[0] * k[0] + sv[0] * k[1], org[1] + su[1] * k[0] + sv[1] * k[1], org[2] + su[2] * k[0] + sv[2] * k[1]); m.transformPosition(v); P.add(v.x); P.add(v.y); P.add(v.z); T.add(k[0] == 0 ? ua : ub); T.add(k[1] == 0 ? va : vb); far = Math.max(far, v.x * v.x + v.z * v.z); top = Math.max(top, v.y); }
					v.set(n[0], n[1], n[2]); m.transformDirection(v); v.normalize(); N.add(v.x); N.add(v.y); N.add(v.z); F.add((byte) (glow != null && alpha(glow, u0 * glow.getWidth() / tw, v0 * glow.getHeight() / th, w * glow.getWidth() / tw, h * glow.getHeight() / th) > 0 ? GLOW : 0));
				}
				if (holes || flat) for (int i = first; i < F.size(); i++) F.set(i, (byte) (F.get(i) | TWO_SIDED));
			}
			bone.to = F.size();
		}
		bones = bl.toArray(new Bone[0]); pos = P.array(); uv = T.array(); nrm = N.array(); faces = F.size(); flag = new byte[faces]; for (int i = 0; i < faces; i++) { flag[i] = F.get(i); if ((flag[i] & GLOW) != 0) hasGlow = true; } radius = (float) Math.sqrt(far) / 16; height = top / 16;
	}

	/** 0 = nothing visible, 1 = some holes, 2 = solid. */
	private static int alpha(NativeImage t, float u, float v, float w, float h) {
		if (t == null) return 2; int x0 = (int) Math.floor(Math.min(u, u + w) + 1e-3), x1 = (int) Math.ceil(Math.max(u, u + w) - 1e-3), y0 = (int) Math.floor(Math.min(v, v + h) + 1e-3), y1 = (int) Math.ceil(Math.max(v, v + h) - 1e-3); boolean any = false, hole = false;
		for (int y = Math.max(0, y0); y < Math.min(t.getHeight(), Math.max(y1, y0 + 1)); y++) for (int x = Math.max(0, x0); x < Math.min(t.getWidth(), Math.max(x1, x0 + 1)); x++) { int a = t.getPixel(x, y) >>> 24; if (a > 8) any = true; if (a < 250) hole = true; }
		return !any ? 0 : hole ? 1 : 2;
	}

	void rig(JsonObject r) {
		scale = num(r, "scale", 1); stride = num(r, "stride", 1.6f); mark(r, "hidden", true); mark(r, "translucent_bones", false);
		if (r.has("look")) { List<Look> l = new ArrayList<>(); for (JsonElement e : r.getAsJsonArray("look")) { JsonObject o = e.getAsJsonObject(); int b = bone(o.get("bone").getAsString()); if (b < 0) continue; Look k = new Look(); k.bone = b; k.yaw = num(o, "yaw", 0); k.pitch = num(o, "pitch", 0); l.add(k); } looks = l.toArray(new Look[0]); }
		if (r.has("aim_bones")) aimBones = r.getAsJsonArray("aim_bones").asList().stream().mapToInt(e -> bone(e.getAsString())).filter(i -> i >= 0).toArray();
		if (r.has("springs")) { List<Spring> l = new ArrayList<>(); for (JsonElement e : r.getAsJsonArray("springs")) { JsonObject o = e.getAsJsonObject(); int b = bone(o.get("bone").getAsString()); if (b < 0) continue; Spring s = new Spring(); s.bone = b; s.k = num(o, "stiffness", 60); s.c = num(o, "damping", 7); s.gravity = num(o, "gravity", 0.2f); s.drag = num(o, "drag", 1); s.max = (float) Math.toRadians(num(o, "max", 45)); s.inertia = num(o, "inertia", 1); float[] d = o.has("dir") ? vec(o.get("dir")) : new float[]{0, -1, 0}; s.dx = d[0]; s.dy = d[1]; s.dz = d[2]; s.len = num(o, "len", 4); l.add(s); } springs = l.toArray(new Spring[0]); }
		if (r.has("sockets")) for (var e : r.getAsJsonObject("sockets").entrySet()) { JsonObject o = e.getValue().getAsJsonObject(); Socket s = new Socket(); s.bone = bone(o.get("bone").getAsString()); if (s.bone < 0) continue; float[] p = vec(o, "pos", 0); s.x = p[0]; s.y = p[1]; s.z = p[2]; sockets.put(e.getKey(), s); }
	}

	private void mark(JsonObject r, String key, boolean hidden) {
		if (!r.has(key)) return; for (JsonElement e : r.getAsJsonArray(key)) { int b = bone(e.getAsString()); if (b >= 0) { if (hidden) bones[b].hidden = true; else { bones[b].translucent = true; hasTranslucent = true; } } }
		if (!hidden) for (Bone b : bones) if (b.parent >= 0 && bones[b.parent].translucent) b.translucent = true;
	}

	void animations(JsonObject root) {
		if (!root.has("animations")) return;
		for (var e : root.getAsJsonObject("animations").entrySet()) { String n = e.getKey().substring(e.getKey().lastIndexOf('.') + 1); clips.put(n, new Clip(this, n, e.getValue().getAsJsonObject())); }
	}

	/** Keyframes of one animation. Channel: 0 rotation, 1 position, 2 scale. */
	public static final class Clip {
		public final String name; public final float length; public final boolean loop, hold;
		/** Tracks: bone index, channel, times, values (3 per key), catmull flags. */
		final Track[] tracks; public final List<Map.Entry<Float, String>> events = new ArrayList<>();

		static final class Track { int bone, channel; float[] t, v; boolean[] cm; boolean smooth; }

		Clip(NkModel m, String name, JsonObject o) {
			this.name = name; length = num(o, "animation_length", 0); JsonElement l = o.get("loop"); loop = l != null && l.isJsonPrimitive() && l.getAsJsonPrimitive().isBoolean() && l.getAsBoolean(); hold = l != null && l.isJsonPrimitive() && l.getAsJsonPrimitive().isString(); List<Track> tr = new ArrayList<>();
			if (o.has("bones")) for (var be : o.getAsJsonObject("bones").entrySet()) {
				int b = m.bone(be.getKey()); if (b < 0) continue;
				for (var ce : be.getValue().getAsJsonObject().entrySet()) {
					int ch = switch (ce.getKey()) { case "rotation" -> 0; case "position" -> 1; case "scale" -> 2; default -> -1; }; if (ch < 0) continue; float sx = ch == 2 ? 1 : -1, sy = ch == 0 ? -1 : 1; Track t = new Track(); t.bone = b; t.channel = ch;
					if (!ce.getValue().isJsonObject() || ce.getValue().getAsJsonObject().has("post")) { t.t = new float[]{0}; float[] v = vec(ce.getValue().isJsonObject() ? ce.getValue().getAsJsonObject().get("post") : ce.getValue()); t.v = new float[]{v[0] * sx, v[1] * sy, v[2]}; t.cm = new boolean[1]; }
					else { List<Map.Entry<String, JsonElement>> ks = new ArrayList<>(ce.getValue().getAsJsonObject().entrySet()); ks.sort((a, c) -> Float.compare(Float.parseFloat(a.getKey()), Float.parseFloat(c.getKey()))); int n = ks.size(); t.t = new float[n]; t.v = new float[n * 3]; t.cm = new boolean[n]; for (int i = 0; i < n; i++) { JsonElement k = ks.get(i).getValue(); t.t[i] = Float.parseFloat(ks.get(i).getKey()); if (k.isJsonObject()) { t.cm[i] = k.getAsJsonObject().has("lerp_mode") && k.getAsJsonObject().get("lerp_mode").getAsString().equals("catmullrom"); k = k.getAsJsonObject().has("post") ? k.getAsJsonObject().get("post") : k.getAsJsonObject().get("pre"); } if (t.cm[i]) t.smooth = true; float[] v = vec(k); t.v[i * 3] = v[0] * sx; t.v[i * 3 + 1] = v[1] * sy; t.v[i * 3 + 2] = v[2]; } }
					if (t.t.length > 0) tr.add(t);
				}
			}
			if (o.has("timeline")) for (var e : o.getAsJsonObject("timeline").entrySet()) { float at = Float.parseFloat(e.getKey()); if (e.getValue().isJsonArray()) for (JsonElement w : e.getValue().getAsJsonArray()) events.add(Map.entry(at, w.getAsString())); else events.add(Map.entry(at, e.getValue().getAsString())); }
			tracks = tr.toArray(new Track[0]);
		}

		public float wrap(float t) { if (length <= 0) return 0; return loop ? ((t % length) + length) % length : Math.max(0, Math.min(length, t)); }

		static void sample(Track k, float t, float[] out) {
			int n = k.t.length; if (n == 1 || t <= k.t[0]) { out[0] = k.v[0]; out[1] = k.v[1]; out[2] = k.v[2]; return; } int e = (n - 1) * 3; if (t >= k.t[n - 1]) { out[0] = k.v[e]; out[1] = k.v[e + 1]; out[2] = k.v[e + 2]; return; }
			int j = Arrays.binarySearch(k.t, t); if (j < 0) j = -j - 2; else while (j + 1 < n && k.t[j + 1] <= t) j++; if (j >= n - 1) j = n - 2; float x = (t - k.t[j]) / Math.max(1e-6f, k.t[j + 1] - k.t[j]); int b = j * 3, c = b + 3;
			if (!k.smooth || !(k.cm[j] || k.cm[j + 1])) { for (int i = 0; i < 3; i++) out[i] = k.v[b + i] + (k.v[c + i] - k.v[b + i]) * x; return; }
			int a = Math.max(j - 1, 0) * 3, d = Math.min(j + 2, n - 1) * 3; float x2 = x * x, x3 = x2 * x;
			for (int i = 0; i < 3; i++) { float A = k.v[a + i], B = k.v[b + i], C = k.v[c + i], D = k.v[d + i]; out[i] = 0.5f * (2 * B + (C - A) * x + (2 * A - 5 * B + 4 * C - D) * x2 + (3 * B - A - 3 * C + D) * x3); }
		}
	}

	private static final class FloatList { float[] a = new float[4096]; int n; void add(float f) { if (n == a.length) a = Arrays.copyOf(a, n * 2); a[n++] = f; } float[] array() { return Arrays.copyOf(a, n); } }
}
