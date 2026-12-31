package niskowoda.client.fx;

import com.mojang.blaze3d.vertex.PoseStack;
import java.util.Arrays;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.SubmitNodeCollector;
import net.minecraft.client.renderer.rendertype.RenderTypes;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.Identifier;
import net.minecraft.util.LightCoordsUtil;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;
import niskowoda.client.model.Animator;
import niskowoda.client.model.Models;
import niskowoda.client.model.NkModel;
import niskowoda.client.model.Pose;

/**
 * Immediate drawing in world coordinates, valid for one frame. Quads with the same texture and material are sent as one batch.
 * Textures are names inside {@code textures/fx/} without the extension. Colours are 0xAARRGGBB.
 */
public final class Draw {
	private static final class Batch { float[] v = new float[1024]; int[] c = new int[256]; int n; boolean used;
		void add(float x, float y, float z, float u, float w, int col, int light, float nx, float ny, float nz) { if (n * 8 + 8 > v.length) v = Arrays.copyOf(v, v.length * 2); if (n * 2 + 2 > c.length) c = Arrays.copyOf(c, c.length * 2); int i = n * 8; v[i] = x; v[i + 1] = y; v[i + 2] = z; v[i + 3] = u; v[i + 4] = w; v[i + 5] = nx; v[i + 6] = ny; v[i + 7] = nz; c[n * 2] = col; c[n * 2 + 1] = light; n++; } }
	private record Key(Mat mat, Identifier tex) {}

	private static final Map<Key, Batch> BATCHES = new LinkedHashMap<>(); private static final Map<String, Identifier> IDS = new HashMap<>();
	private static final int FULL = 0xF000F0;
	public Vec3 cam = Vec3.ZERO, right = new Vec3(1, 0, 0), up = new Vec3(0, 1, 0), fwd = new Vec3(0, 0, 1); public float pt; ClientLevel level; SubmitNodeCollector out; PoseStack stack;

	public static Identifier tex(String name) { return IDS.computeIfAbsent(name, n -> Identifier.fromNamespaceAndPath("niskowoda", "textures/fx/" + n + ".png")); }

	public void begin(SubmitNodeCollector out, PoseStack stack, float pt) {
		this.out = out; this.stack = stack; this.pt = pt; Minecraft mc = Minecraft.getInstance(); level = mc.level; Camera c = mc.gameRenderer.mainCamera(); cam = c.position(); var q = c.rotation(); var r = new org.joml.Vector3f(1, 0, 0).rotate(q); right = new Vec3(r.x, r.y, r.z); r.set(0, 1, 0).rotate(q); up = new Vec3(r.x, r.y, r.z); r.set(0, 0, -1).rotate(q); fwd = new Vec3(r.x, r.y, r.z); for (Batch b : BATCHES.values()) b.n = 0;
	}

	public void end() {
		for (var e : BATCHES.entrySet()) { Batch b = e.getValue(); if (b.n == 0) continue; out.submitCustomGeometry(stack, e.getKey().mat.type(e.getKey().tex), (pose, vc) -> { float[] v = b.v; for (int i = 0; i < b.n; i++) { int k = i * 8; vc.addVertex(v[k], v[k + 1], v[k + 2], b.c[i * 2], v[k + 3], v[k + 4], OverlayTexture.NO_OVERLAY, b.c[i * 2 + 1], v[k + 5], v[k + 6], v[k + 7]); } }); }
	}

	private Batch batch(Mat m, Identifier t) { return BATCHES.computeIfAbsent(new Key(m, t), k -> new Batch()); }

	public int light(Vec3 p) { return level == null ? FULL : LightCoordsUtil.getLightCoords(level, BlockPos.containing(p)); }

	// ================================================================ basic shapes

	/** Four corners in order (top left, bottom left, bottom right, top right); the front always faces the camera. */
	public void quad(Mat m, String tex, Vec3 a, Vec3 b, Vec3 c, Vec3 d, float u0, float v0, float u1, float v1, int color) { quad(m, tex(tex), a, b, c, d, u0, v0, u1, v1, color, color); }

	/** Like quad, with one colour on the a-b edge and another on the c-d edge. */
	public void quad(Mat m, Identifier tex, Vec3 a, Vec3 b, Vec3 c, Vec3 d, float u0, float v0, float u1, float v1, int color, int color2) {
		if ((color >>> 24) == 0 && (color2 >>> 24) == 0) return; Batch t = batch(m, tex); boolean lit = m == Mat.CUTOUT || m == Mat.SOFT; Vec3 mid = a.add(c).scale(0.5); int l = lit ? light(mid) : FULL; Vec3 n = b.subtract(a).cross(d.subtract(a)); double len = n.length(); if (len < 1e-9) return; n = n.scale(1 / len); boolean flip = n.dot(mid.subtract(cam)) > 0; if (flip) n = n.scale(-1); float nx = (float) n.x, ny = (float) n.y, nz = (float) n.z; if (lit) { nx = 0; ny = 1; nz = 0; }
		if (flip) { put(t, d, u1, v0, color2, l, nx, ny, nz); put(t, c, u1, v1, color2, l, nx, ny, nz); put(t, b, u0, v1, color, l, nx, ny, nz); put(t, a, u0, v0, color, l, nx, ny, nz); }
		else { put(t, a, u0, v0, color, l, nx, ny, nz); put(t, b, u0, v1, color, l, nx, ny, nz); put(t, c, u1, v1, color2, l, nx, ny, nz); put(t, d, u1, v0, color2, l, nx, ny, nz); }
	}

	private void put(Batch t, Vec3 p, float u, float v, int c, int l, float nx, float ny, float nz) { t.add((float) (p.x - cam.x), (float) (p.y - cam.y), (float) (p.z - cam.z), u, v, c, l, nx, ny, nz); }

	/** Square facing the camera. Size is the full edge in blocks, roll in degrees. */
	public void sprite(Mat m, String tex, Vec3 at, float size, float roll, int color) { sprite(m, tex, at, size, size, roll, 0, 1, color); }

	/** frame of frames: textures may hold several frames stacked downwards. */
	public void sprite(Mat m, String tex, Vec3 at, float w, float h, float roll, int frame, int frames, int color) {
		double a = Math.toRadians(roll), c = Math.cos(a), s = Math.sin(a); Vec3 r = right.scale(c).add(up.scale(s)).scale(w / 2), u = up.scale(c).subtract(right.scale(s)).scale(h / 2); float v0 = frame / (float) frames, v1 = (frame + 1) / (float) frames; quad(m, tex, at.subtract(r).add(u), at.subtract(r).subtract(u), at.add(r).subtract(u), at.add(r).add(u), 0, v0, 1, v1, color);
	}

	/** Flat strip between two points, turned to the camera. The texture runs along it, {@code repeat} times, shifted by {@code scroll}. */
	public void beam(Mat m, String tex, Vec3 a, Vec3 b, float width, float repeat, float scroll, int color) { beam(m, tex, a, b, width, width, repeat, scroll, color, color); }

	public void beam(Mat m, String tex, Vec3 a, Vec3 b, float w0, float w1, float repeat, float scroll, int c0, int c1) {
		Vec3 d = b.subtract(a); if (d.lengthSqr() < 1e-6) return; Vec3 side = d.cross(cam.subtract(a.add(b).scale(0.5))); if (side.lengthSqr() < 1e-9) return; side = side.normalize(); int n = Math.max(1, (int) Math.ceil(repeat)); // one quad per repeat, because the sampler clamps
		if (repeat <= 1 && scroll == 0) { quad(m, tex(tex), a.add(side.scale(w0 / 2)), a.subtract(side.scale(w0 / 2)), b.subtract(side.scale(w1 / 2)), b.add(side.scale(w1 / 2)), 0, 0, repeat <= 0 ? 1 : 1, 1, c0, c1); return; }
		float sc = scroll - (float) Math.floor(scroll); for (int i = 0; i <= n; i++) { float t0 = (i - sc) / repeat, t1 = (i + 1 - sc) / repeat, u0 = 0, u1 = 1; if (t1 <= 0 || t0 >= 1) continue; if (t0 < 0) { u0 = -t0 * repeat; t0 = 0; } if (t1 > 1) { u1 = 1 - (t1 - 1) * repeat; t1 = 1; } Vec3 p = a.lerp(b, t0), q = a.lerp(b, t1); float wa = w0 + (w1 - w0) * t0, wb = w0 + (w1 - w0) * t1; quad(m, tex(tex), p.add(side.scale(wa / 2)), p.subtract(side.scale(wa / 2)), q.subtract(side.scale(wb / 2)), q.add(side.scale(wb / 2)), u0, 0, u1, 1, mix(c0, c1, t0), mix(c0, c1, t1)); }
	}

	/** Ribbon through points, oldest first. Width and alpha go from 0 at the oldest to full at the newest. */
	public void ribbon(Mat m, String tex, java.util.List<Vec3> p, float width, int color) { ribbon(m, tex, p, width, color & 0xFFFFFF, color); }

	public void ribbon(Mat m, String tex, java.util.List<Vec3> p, float width, int colorOld, int colorNew) {
		int n = p.size(); if (n < 2) return; Vec3 last = null, lastSide = null; Identifier t = tex(tex);
		for (int i = 0; i < n; i++) { Vec3 a = p.get(i), d = i == 0 ? p.get(1).subtract(a) : i == n - 1 ? a.subtract(p.get(i - 1)) : p.get(i + 1).subtract(p.get(i - 1)); Vec3 s = d.cross(cam.subtract(a)); s = s.lengthSqr() < 1e-9 ? new Vec3(0, 1, 0) : s.normalize(); float f = i / (float) (n - 1); s = s.scale(width * (0.15f + 0.85f * f) / 2); if (last != null) { float g = (i - 1) / (float) (n - 1); quad(m, t, last.add(lastSide), last.subtract(lastSide), a.subtract(s), a.add(s), g, 0, f, 1, mix(colorOld, colorNew, g), mix(colorOld, colorNew, f)); } last = a; lastSide = s; }
	}

	// ================================================================ on the ground

	private final BlockPos.MutableBlockPos q = new BlockPos.MutableBlockPos();

	/** Top of the floor in this column near y, or NaN. */
	public double floor(int x, double y, int z) {
		if (level == null) return Double.NaN; int top = (int) Math.floor(y + 1.6);
		for (int i = 0; i < 5; i++) { q.set(x, top - i, z); BlockState s = level.getBlockState(q); if (s.isAir()) continue; VoxelShape sh = s.getCollisionShape(level, q); if (sh.isEmpty()) continue; double h = q.getY() + sh.max(net.minecraft.core.Direction.Axis.Y); if (h > y + 1.6) continue; q.move(0, 1, 0); BlockState above = level.getBlockState(q); if (!above.isAir() && above.isSolidRender()) return Double.NaN; return h; }
		return Double.NaN;
	}

	/** Texture lying on the ground, following steps and slabs. Radius in blocks; the texture covers the full square. Its edge pixels must be transparent. */
	public void ground(Mat m, String tex, Vec3 at, float radius, float turn, int color) { ground(m, tex, at, radius, radius, turn, 0, 1, color); }

	/** Rectangle of half sizes hx (texture u) and hz (texture v), turned by degrees around Y. */
	public void ground(Mat m, String tex, Vec3 at, float hx, float hz, float turn, int frame, int frames, int color) {
		if ((color >>> 24) == 0) return; double a = Math.toRadians(turn), c = Math.cos(a), s = Math.sin(a); double ex = Math.abs(hx * c) + Math.abs(hz * s), ez = Math.abs(hx * s) + Math.abs(hz * c); int x0 = (int) Math.floor(at.x - ex), x1 = (int) Math.floor(at.x + ex), z0 = (int) Math.floor(at.z - ez), z1 = (int) Math.floor(at.z + ez); if ((long) (x1 - x0 + 1) * (z1 - z0 + 1) > 3000) return; Batch t = batch(m, tex(tex)); boolean lit = m == Mat.CUTOUT || m == Mat.SOFT; double lift = 0.02 + Math.min(0.05, cam.distanceTo(at) * 0.0008);
		for (int x = x0; x <= x1; x++) for (int z = z0; z <= z1; z++) {
			double y = floor(x, at.y, z); if (Double.isNaN(y)) continue; double xa = Math.max(x, at.x - ex), xb = Math.min(x + 1, at.x + ex), za = Math.max(z, at.z - ez), zb = Math.min(z + 1, at.z + ez); if (xa >= xb || za >= zb) continue; y += lift; int l = lit ? light(new Vec3(x + 0.5, y + 0.3, z + 0.5)) : FULL; double[][] k = {{xa, za}, {xa, zb}, {xb, zb}, {xb, za}}; boolean in = false; float[] uv = new float[8];
			for (int i = 0; i < 4; i++) { double dx = k[i][0] - at.x, dz = k[i][1] - at.z; double u = (dx * c + dz * s) / hx * 0.5 + 0.5, v = (-dx * s + dz * c) / hz * 0.5 + 0.5; uv[i * 2] = (float) u; uv[i * 2 + 1] = (float) v; }
			float umin = Math.min(Math.min(uv[0], uv[2]), Math.min(uv[4], uv[6])), umax = Math.max(Math.max(uv[0], uv[2]), Math.max(uv[4], uv[6])), vmin = Math.min(Math.min(uv[1], uv[3]), Math.min(uv[5], uv[7])), vmax = Math.max(Math.max(uv[1], uv[3]), Math.max(uv[5], uv[7])); if (umax <= 0 || umin >= 1 || vmax <= 0 || vmin >= 1) continue;
			for (int i = 0; i < 4; i++) { float v = Math.max(0, Math.min(1, uv[i * 2 + 1])); if (frames == 1) v = uv[i * 2 + 1]; else v = (frame + v) / frames; t.add((float) (k[i][0] - cam.x), (float) (y - cam.y), (float) (k[i][1] - cam.z), uv[i * 2], v, color, l, 0, 1, 0); }
		}
	}

	/** Strip on the ground from a point along a Minecraft yaw. The texture's bottom edge is at the start, its top at the far end. */
	public void strip(Mat m, String tex, Vec3 from, float yaw, float length, float width, int color) { double a = Math.toRadians(yaw); Vec3 mid = from.add(-Math.sin(a) * length / 2, 0, Math.cos(a) * length / 2); ground(m, tex, mid, width / 2, length / 2, yaw + 180, 0, 1, color); }

	// ================================================================ models

	private static final Map<String, Animator> MESHES = new HashMap<>();

	/** A model in its rest pose (or a clip at a given time), for projectiles and debris. Pitch and roll in degrees. */
	public void mesh(String model, Vec3 at, float yaw, float pitch, float roll, float scale) { mesh(model, null, 0, at, yaw, pitch, roll, scale, -1, 0); }

	public void mesh(String model, String clip, float time, Vec3 at, float yaw, float pitch, float roll, float scale, int color, int overlay) {
		NkModel m = Models.get(model); if (m == null) return; Pose p = new Pose(m); if (clip != null && m.clips.containsKey(clip)) sampleInto(p, m.clips.get(clip), time); p.build(at, yaw, pitch, roll, scale, 0); submit(p, at, color, light(at.add(0, 0.2, 0)), overlay == 0 ? OverlayTexture.NO_OVERLAY : overlay);
	}

	private static void sampleInto(Pose p, NkModel.Clip c, float t) { Animator.sampleClip(p, c, t); }

	/** Sends a built pose. */
	public void submit(Pose p, Vec3 at, int color, int light, int overlay) {
		NkModel m = p.model; float x = (float) (at.x - cam.x), y = (float) (at.y - cam.y), z = (float) (at.z - cam.z); boolean ghost = (color >>> 24) < 250;
		out.submitCustomGeometry(stack, ghost ? RenderTypes.entityTranslucent(m.texture) : RenderTypes.entityCutout(m.texture), (pose, vc) -> p.draw(vc, Pose.BASE, x, y, z, color, light, overlay));
		if (m.hasTranslucent) out.submitCustomGeometry(stack, RenderTypes.entityTranslucent(m.texture), (pose, vc) -> p.draw(vc, Pose.TRANSLUCENT, x, y, z, color, light, overlay));
		if (m.hasGlow) out.submitCustomGeometry(stack, RenderTypes.eyes(m.glowTexture), (pose, vc) -> p.draw(vc, Pose.GLOW, x, y, z, color, FULL, OverlayTexture.NO_OVERLAY));
	}

	// ================================================================ real blocks

	/** Faces of a block state, 21 numbers each: four corners around the block's centre, four uv pairs, and the side (6 = inside the block, no neighbour can hide it). */
	private static final Map<BlockState, float[]> BLOCKS = new HashMap<>(); private static Object blocksOf;
	private final org.joml.Vector3f corner = new org.joml.Vector3f(), face = new org.joml.Vector3f();

	private static float[] faces(BlockState s) {
		var set = Minecraft.getInstance().getModelManager().getBlockStateModelSet(); if (blocksOf != set) { BLOCKS.clear(); blocksOf = set; }
		return BLOCKS.computeIfAbsent(s, k -> {
			var parts = new java.util.ArrayList<net.minecraft.client.renderer.block.dispatch.BlockStateModelPart>(); set.get(k).collectParts(net.minecraft.util.RandomSource.create(42), parts); float[] f = new float[0];
			for (var part : parts) for (int side = 0; side < 7; side++) for (var q : part.getQuads(side == 6 ? null : net.minecraft.core.Direction.values()[side])) {
				int n = f.length; f = Arrays.copyOf(f, n + 21); f[n + 20] = side == 6 ? 6 + q.direction().ordinal() : side;
				for (int i = 0; i < 4; i++) { var c = q.position(i); f[n + i * 3] = c.x() - 0.5f; f[n + i * 3 + 1] = c.y() - 0.5f; f[n + i * 3 + 2] = c.z() - 0.5f; f[n + 12 + i * 2] = net.minecraft.client.model.geom.builders.UVPair.unpackU(q.packedUV(i)); f[n + 13 + i * 2] = net.minecraft.client.model.geom.builders.UVPair.unpackV(q.packedUV(i)); }
			}
			return f;
		});
	}

	/** A real block as it stands in the world, centred on a point, turned and scaled. {@code sides} has one bit per Direction ordinal for the faces that may be seen, 63 = all. Light from {@link #light}. */
	public void block(BlockState s, Vec3 at, org.joml.Quaternionfc turn, float scale, int sides, int light, int color) {
		boolean solid = (color >>> 24) > 250; Batch t = batch(solid ? Mat.CUTOUT : Mat.SOFT, net.minecraft.client.renderer.texture.TextureAtlas.LOCATION_BLOCKS); float[] f = faces(s); float ox = (float) (at.x - cam.x), oy = (float) (at.y - cam.y), oz = (float) (at.z - cam.z);
		for (int k = 0; k < f.length; k += 21) {
			int side = (int) f[k + 20]; if (side < 6 && (sides >> side & 1) == 0) continue; var n = net.minecraft.core.Direction.values()[side % 6].getUnitVec3f(); turn.transform(n.x(), n.y(), n.z(), face); corner.set(f[k], f[k + 1], f[k + 2]).mul(scale); turn.transform(corner);
			if (face.x * (ox + corner.x) + face.y * (oy + corner.y) + face.z * (oz + corner.z) > 0 && side < 6) continue; // turned away
			float shade = 0.6f * face.x * face.x + 0.8f * face.z * face.z + (face.y > 0 ? 1 : 0.5f) * face.y * face.y; int c = color & 0xFF000000 | Math.round((color >> 16 & 255) * shade) << 16 | Math.round((color >> 8 & 255) * shade) << 8 | Math.round((color & 255) * shade);
			for (int i = 0; i < 4; i++) { corner.set(f[k + i * 3], f[k + i * 3 + 1], f[k + i * 3 + 2]).mul(scale); turn.transform(corner); t.add(ox + corner.x, oy + corner.y, oz + corner.z, f[k + 12 + i * 2], f[k + 13 + i * 2], c, light, 0, 1, 0); }
		}
	}

	/** Tinted full-bright shell over a pose, for status effects. The texture is stretched over the model's own uv. */
	public void shell(Pose p, Vec3 at, Identifier texture, int color) { float x = (float) (at.x - cam.x), y = (float) (at.y - cam.y), z = (float) (at.z - cam.z); out.submitCustomGeometry(stack, RenderTypes.eyes(texture), (pose, vc) -> p.draw(vc, Pose.BASE, x, y, z, color, FULL, OverlayTexture.NO_OVERLAY)); }

	// ================================================================ colours

	public static int alpha(int color, float a) { return color & 0xFFFFFF | Math.max(0, Math.min(255, Math.round((color >>> 24) * a))) << 24; }
	public static int mix(int a, int b, float t) { t = Math.max(0, Math.min(1, t)); int r = 0; for (int s = 0; s < 32; s += 8) { int x = a >>> s & 255, y = b >>> s & 255; r |= Math.round(x + (y - x) * t) << s; } return r; }
}
