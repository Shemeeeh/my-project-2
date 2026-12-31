package niskowoda.client.hero.krynia;

import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Mat;
import niskowoda.client.world.World;
import niskowoda.core.Unit;
import niskowoda.hero.krynia.Rock;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/** Water and embers as everybody knows them from the game, in Krynia's colours: a stream on the ground and a pour through the air. */
final class Liquid {
	static final int WATER = 0xE08FDCD2, WATER_DEEP = 0xD04E9C9A, EMBER = 0xFFFF8A66, EMBER_DARK = 0xFFC2453C, FOAM = 0xE8E9FBF2, CRUST = 0xFF8A7F88;
	private static final Identifier FLOW = Identifier.withDefaultNamespace("textures/block/water_flow.png"), LAVA = Identifier.withDefaultNamespace("textures/block/lava_flow.png"),
		SNOW = Identifier.withDefaultNamespace("textures/block/snow.png"), STONE = Identifier.withDefaultNamespace("textures/block/smooth_basalt.png");
	private static final int ACROSS = 4;
	private static final float CELL = 0.5f;

	final boolean ember; final Vec3 start, f, r; final float length, width, middle; private final int n;
	private final float[] floor; private int sampled = -99;

	Liquid(boolean ember, Vec3 start, float yaw, float length, float width, float middle) {
		this.ember = ember; this.start = start; this.length = length; this.width = width; this.middle = middle; f = Unit.dir(yaw, 0); r = Unit.dir(yaw + 90, 0); n = Math.max(1, Mth.ceil(length / CELL)); floor = new float[n * ACROSS];
	}

	Vec3 at(double along, double side, double y) { return new Vec3(start.x + f.x * along + r.x * side, y, start.z + f.z * along + r.z * side); }

	/** Floor height at a point of the stream, NaN over a gap. */
	float floorAt(double along, double side) { return floor[Math.clamp((int) (along / CELL), 0, n - 1) * ACROSS + Math.clamp((int) ((side / width + 0.5) * ACROSS), 0, ACROSS - 1)]; }

	/** The floor changes when a wall rises on it, so it is looked up again now and then. */
	private void sample(Draw d) {
		if (World.tick - sampled < 4) return; sampled = World.tick; int m = Math.clamp((int) (middle / CELL), 0, n - 1); float y = (float) start.y;
		for (int i = m; i < n; i++) y = row(d, i, y); y = (float) start.y; for (int i = m; i >= 0; i--) y = row(d, i, y);
	}

	private float row(Draw d, int i, float y) {
		float next = Float.NaN; for (int j = 0; j < ACROSS; j++) { Vec3 p = at((i + 0.5) * CELL, ((j + 0.5) / ACROSS - 0.5) * width, y); float h = (float) d.floor(Mth.floor(p.x), y, Mth.floor(p.z)); floor[i * ACROSS + j] = h; if (!Float.isNaN(h) && (j == 1 || Float.isNaN(next))) next = h; }
		return Float.isNaN(next) || Math.abs(next - y) > 3.5f ? y : next;
	}

	/** @param age ticks, for how far it has run; @param fade 1 = fresh, 0 = gone or cold */
	void draw(Draw d, float age, float fade) {
		sample(d); float k = Rock.run(ember, age), lo = Math.max(0, middle - k), hi = Math.min(length, middle + k);
		if (hi - lo < 0.05f) return;
		int frame = (int) (World.tick / (ember ? 3 : 1)) % (ember ? 16 : 32), frames = ember ? 16 : 32; float heat = fade * fade, w = width / 2 * (0.65f + 0.35f * Math.min(1, fade * 2)), lift = 0.03f + (float) Math.min(0.05, d.cam.distanceTo(start) * 0.0008);
		int top = ember ? Draw.mix(0xFF4A2A30, EMBER, heat) : Draw.alpha(WATER, Math.min(1, fade * 1.6f)), rim = ember ? Draw.mix(0xFF35252C, EMBER_DARK, heat) : Draw.alpha(WATER_DEEP, Math.min(1, fade * 1.6f)); if (ember && fade < 0.25f) { top = Draw.alpha(top, fade * 4); rim = Draw.alpha(rim, fade * 4); }
		for (int i = Math.max(0, (int) (lo / CELL)); i < n && i * CELL < hi; i++) {
			float a0 = Math.max(lo, i * CELL), a1 = Math.min(hi, (i + 1) * CELL); if (a1 - a0 < 0.01f) continue; boolean back = ember && (i + 0.5f) * CELL < middle; float v0 = (i % 4 + (a0 / CELL - i)) / 4, v1 = (i % 4 + (a1 / CELL - i)) / 4; if (back) { v0 = 1 - v0; v1 = 1 - v1; } v0 = (frame + v0) / frames; v1 = (frame + v1) / frames;
			for (int j = 0; j < ACROSS; j++) {
				float y = floor[i * ACROSS + j]; if (Float.isNaN(y)) continue; float s0 = border(i, j, w), s1 = border(i, j + 1, w), y0 = y + lift + bulge(j), y1 = y + lift + bulge(j + 1), wave = ember ? 0 : 0.02f * Mth.sin(i * 1.1f - (World.tick + d.pt) * 0.35f);
				Vec3 a = at(a0, s0, y0 + wave), b = at(a1, s0, y0 + wave), c = at(a1, s1, y1 + wave), e = at(a0, s1, y1 + wave); boolean outer = j == 0 || j == ACROSS - 1;
				tile(d, a, b, c, e, j / 4f, (j + 1) / 4f, v0, v1, j == 0 ? rim : top, j == ACROSS - 1 ? rim : top);
				if (outer) edge(d, i, j == 0 ? -1 : 1, a0, a1, w, y + lift, fade);
				if (i + 1 < n && !Float.isNaN(floor[(i + 1) * ACROSS + j]) && a1 >= (i + 1) * CELL - 0.01f) { float dy = floor[(i + 1) * ACROSS + j] - y; if (Math.abs(dy) > 0.3f) tile(d, b, b.add(0, dy, 0), c.add(0, dy, 0), c, j / 4f, (j + 1) / 4f, v0, v0 + Math.min(0.9f, Math.abs(dy) / 2) / frames, top, top); }
			}
		}
	}

	private void tile(Draw d, Vec3 a, Vec3 b, Vec3 c, Vec3 e, float u0, float u1, float v0, float v1, int c0, int c1) { d.quad(ember ? Mat.GLOW : Mat.SOFT, ember ? LAVA : FLOW, a, b, c, e, u0, v0, u1, v1, c0, c1); }

	private static float bulge(int j) { return j == 0 || j == ACROSS ? 0 : j == ACROSS / 2 ? 0.09f : 0.07f; }

	/** Side coordinate of the line between two columns; the outer ones are ragged in whole pixels. */
	private float border(int i, int j, float w) { if (j > 0 && j < ACROSS) return (j / (float) ACROSS - 0.5f) * 2 * w; return (j == 0 ? -1 : 1) * (w - Rock.hash(i, j) % 4 / 16f); }

	/** Foam along water, a crust of small cooled lumps along embers. */
	private void edge(Draw d, int i, int side, float a0, float a1, float w, float y, float fade) {
		float s = side * (w - Rock.hash(i, side < 0 ? 0 : ACROSS) % 4 / 16f); int h = Rock.hash(i * 7 + side, 3);
		if (!ember) { float in = (1 + (h + World.tick / 3) % 3) / 16f; d.quad(Mat.SOFT, SNOW, at(a0, s, y + 0.02), at(a1, s, y + 0.02), at(a1, s - side * in, y + 0.035), at(a0, s - side * in, y + 0.035), 0, 0, 1, 0.2f, Draw.alpha(FOAM, fade * 0.9f), Draw.alpha(FOAM, fade * 0.9f)); return; }
		float t = (2 + h % 4) / 16f, out = s + side * (2 + h / 4 % 3) / 16f, in = s - side * (1 + h / 16 % 2) / 16f, k = Math.min(1, fade * 4); int c = Draw.alpha(CRUST, k), dark = Draw.alpha(0xFF5A5058, k); float u = h % 8 / 16f, v = h / 8 % 8 / 16f;
		Vec3 p = at(a0, in, y + t), q = at(a1, in, y + t), m = at(a1, out, y + t), o = at(a0, out, y + t);
		d.quad(Mat.CUTOUT, STONE, p, q, m, o, u, v, u + 0.5f, v + 0.25f, c, c); d.quad(Mat.CUTOUT, STONE, o, m, m.add(0, -t, 0), o.add(0, -t, 0), u, v, u + 0.5f, v + t, dark, dark); d.quad(Mat.CUTOUT, STONE, p, q, q.add(0, -t, 0), p.add(0, -t, 0), u, v, u + 0.5f, v + t, dark, dark);
	}

	/** Both liquids run into a round pool from the caster's side, water on her left. @param flow share of the way done */
	static void pool(Draw d, Vec3 at, float yaw, float radius, float flow) {
		Vec3 f = Unit.dir(yaw, 0), r = Unit.dir(yaw + 90, 0); int k = Mth.ceil(radius / CELL), x0 = Mth.floor(at.x - radius - 1), z0 = Mth.floor(at.z - radius - 1), size = Mth.ceil(radius) * 2 + 4; float[] ys = new float[size * size]; boolean[] known = new boolean[ys.length];
		for (int i = -k; i < k; i++) for (int j = -k; j < k; j++) {
			float a = (i + 0.5f) * CELL, s = (j + 0.5f) * CELL, rough = Rock.hash(i, j) % 5 * 0.16f; if (a * a + s * s > radius * radius - rough * 2 || radius - a > flow * (2 * radius + 1) - rough) continue;
			Vec3 mid = at.add(f.scale(a)).add(r.scale(s)); int c = (Mth.floor(mid.x) - x0) * size + Mth.floor(mid.z) - z0; if (!known[c]) { known[c] = true; ys[c] = (float) d.floor(Mth.floor(mid.x), at.y, Mth.floor(mid.z)); } if (Float.isNaN(ys[c])) continue;
			boolean hot = s < 0; int frames = hot ? 16 : 32, frame = World.tick / (hot ? 3 : 1) % frames; float y = ys[c] + 0.05f, h = CELL / 2, u = (j & 3) / 4f, v = (frame + (3 - (i & 3)) / 4f) / frames; Vec3 p = new Vec3(mid.x, y, mid.z), fx = f.scale(h), rx = r.scale(h); int col = Math.abs(s) < 0.4f ? hot ? CRUST : FOAM : hot ? EMBER : WATER;
			d.quad(hot ? Mat.GLOW : Mat.SOFT, hot ? LAVA : FLOW, p.add(fx).subtract(rx), p.subtract(fx).subtract(rx), p.subtract(fx).add(rx), p.add(fx).add(rx), u, v, u + 0.25f, v + 0.25f / frames, col, col);
		}
	}

	/** A tumbling lump of water. */
	static void lump(Draw d, Vec3 at, Quaternionf turn, float size, int color) {
		Vector3f v = new Vector3f(); Vec3[] c = new Vec3[8]; for (int i = 0; i < 8; i++) { v.set((i & 1) - 0.5f, (i >> 1 & 1) - 0.5f, (i >> 2) - 0.5f).mul(size); turn.transform(v); c[i] = at.add(v.x, v.y, v.z); }
		int frame = World.tick % 32; float v0 = frame / 32f, v1 = v0 + 0.25f / 32;
		for (int[] q : SIDES) d.quad(Mat.SOFT, FLOW, c[q[0]], c[q[1]], c[q[2]], c[q[3]], 0.25f, v0, 0.5f, v1, color, color);
	}
	private static final int[][] SIDES = {{2, 0, 1, 3}, {6, 4, 5, 7}, {2, 0, 4, 6}, {3, 1, 5, 7}, {2, 3, 7, 6}, {0, 1, 5, 4}};

	/** A pour flying from a to b in an arc; only the part between the shares from and to exists yet. */
	static void pour(Draw d, boolean ember, Vec3 a, Vec3 b, double high, float width, float from, float to, float alpha) {
		from = Math.max(0, from); to = Math.min(1, to); if (to - from < 0.02f) return; int parts = 16, frames = ember ? 16 : 32, frame = (int) (World.tick / (ember ? 3 : 1)) % frames; Vec3 last = null, lastSide = null;
		for (int i = 0; i <= parts; i++) {
			float t = from + (to - from) * i / parts; Vec3 p = arc(a, b, high, t), q = arc(a, b, high, t + 0.02f), s = q.subtract(p).cross(d.cam.subtract(p)); if (s.lengthSqr() < 1e-9) continue; float k = 0.55f + 0.45f * Mth.sin(t * 9 - World.tick * 0.8f - d.pt * 0.8f) * 0.4f + 0.2f; s = s.normalize().scale(width / 2 * k * (i == parts && to < 1 ? 0.35f : 1));
			if (last != null) { float v = i % 4 / 4f; int c = ember ? Draw.alpha(EMBER, alpha) : Draw.alpha(WATER, alpha); d.quad(ember ? Mat.GLOW : Mat.SOFT, ember ? LAVA : FLOW, last.add(lastSide), p.add(s), p.subtract(s), last.subtract(lastSide), 0.1f, (frame + v) / frames, 0.4f, (frame + v + 0.24f) / frames, c, c); }
			last = p; lastSide = s;
		}
	}

	private static Vec3 arc(Vec3 a, Vec3 b, double high, float t) { return a.lerp(b, t).add(0, high * 4 * t * (1 - t), 0); }
}
