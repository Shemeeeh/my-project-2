package niskowoda.client.hero.hopsa;

import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Mat;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * The moon that leans in over Hopsa when she jumps at it: a crate of eight stones. Her head breaks out the nearest lower one,
 * and inside there is, of course, a smaller moon.
 */
final class BigMoon {
	private static final float EDGE = 13;
	/** The stone she hits: left, bottom, near side. In the moon's own space x is right, z is towards her back. */
	private static final Vector3f STONE = new Vector3f(-1, -1, 1);
	private static final int LIGHT = 0xFFF8F3DF, NIGHT = 0xFF4A4470;

	private final Quaternionf turn; private final Vec3 hit;

	/** @param hit where her head meets the moon */
	BigMoon(Vec3 hit, float yaw) { this.hit = hit; turn = new Quaternionf().rotateY((float) Math.toRadians(180 - yaw - 14)).rotateX(0.16f).rotateZ(0.1f); }

	/** @param age ticks since it began to lean in  @param broken ticks since the hit, negative before it */
	void draw(Draw d, float age, float broken) {
		float in = Math.min(1, age / 9), ease = 1 - (1 - in) * (1 - in) * (1 - in), alpha = Math.min(1, age / 4); double lift = 30 * (1 - ease);
		if (broken >= 0) { lift = 2.6 * Math.exp(-broken * 0.12) * Math.sin(Math.min(broken * 0.55, Math.PI)) + Math.max(0, broken - 9) * Math.max(0, broken - 9) * 0.07; alpha = Math.clamp((30 - broken) / 14, 0, 1); }
		Vec3 centre = hit.add(rotated(new Vector3f(STONE).mul(-EDGE / 4))).add(0, EDGE / 5 + lift, 0);
		d.sprite(Mat.LIGHT, "flash", centre.add(centre.subtract(d.cam).normalize().scale(EDGE)), EDGE * 4.4f, age * 0.6f, Draw.alpha(0x50C8D0FF, alpha));
		cube(d, broken >= 0 ? "hopsa_ksiezyc_pekniety" : "hopsa_ksiezyc", centre, turn, EDGE, broken >= 0, alpha);
		if (broken < 0) return;
		Vec3 hollow = centre.add(rotated(new Vector3f(STONE).mul(EDGE / 5)));
		cube(d, "hopsa_ksiezyc", hollow, new Quaternionf(turn).rotateY(broken * 0.12f), 1.9f, false, alpha); d.sprite(Mat.LIGHT, "flash", hollow, 5.5f, broken * 3, Draw.alpha(0x70FFF6C8, alpha));
	}

	private Vec3 rotated(Vector3f v) { turn.transform(v); return new Vec3(v.x, v.y, v.z); }

	/** A cube with the skin of the moon, on request without the stone. Faces turned away are left out, the rest is sorted by the renderer. */
	private static void cube(Draw d, String tex, Vec3 at, Quaternionf turn, float edge, boolean open, float alpha) {
		float h = edge / 4; Vector3f n = new Vector3f(), mid = new Vector3f(), u = new Vector3f(), v = new Vector3f();
		for (int i = 0; i < 8; i++) {
			int sx = (i & 1) * 2 - 1, sy = (i >> 1 & 1) * 2 - 1, sz = (i >> 2 & 1) * 2 - 1; boolean gone = open && sx == STONE.x && sy == STONE.y && sz == STONE.z;
			for (int axis = 0; axis < 3; axis++) face(d, tex, at, turn, h, sx, sy, sz, axis, !gone, alpha, n, mid, u, v);
		}
	}

	/** One of the three outer sides of a stone, or, where the stone is missing, the wall of its neighbour behind it. */
	private static void face(Draw d, String tex, Vec3 at, Quaternionf turn, float h, int sx, int sy, int sz, int axis, boolean outside, float alpha, Vector3f n, Vector3f mid, Vector3f u, Vector3f v) {
		int s = axis == 0 ? sx : axis == 1 ? sy : sz; mid.set(sx * h, sy * h, sz * h); n.set(axis == 0 ? s : 0, axis == 1 ? s : 0, axis == 2 ? s : 0);
		if (outside) mid.fma(h, n); else mid.fma(-h, n);
		// texture axes of this side, and the quarter of the picture this stone wears; the cracks start in the corner of the missing stone
		u.set(axis == 0 ? 0 : 1, 0, axis == 0 ? 1 : 0); v.set(0, axis == 1 ? 0 : 1, axis == 1 ? 1 : 0);
		int cu = axis == 0 ? sz : sx, cv = axis == 1 ? sz : sy; float u0 = axis == 0 ? (cu > 0 ? 0 : 0.5f) : cu > 0 ? 0.5f : 0, v0 = axis == 1 ? (cv > 0 ? 0 : 0.5f) : cv > 0 ? 0.5f : 0;
		if (axis == 0) u.negate(); if (axis == 1) v.negate();
		turn.transform(n); turn.transform(mid); turn.transform(u).mul(h); turn.transform(v).mul(h);
		Vec3 c = at.add(mid.x, mid.y, mid.z); if (c.subtract(d.cam).dot(new Vec3(n.x, n.y, n.z)) > 0) return;
		float shade = 0.80f + 0.20f * n.y + 0.07f * n.x; int col = Draw.alpha(Draw.mix(0xFF000000, outside ? LIGHT : NIGHT, shade), alpha);
		Vec3 a = new Vec3(u.x, u.y, u.z), b = new Vec3(v.x, v.y, v.z);
		d.quad(Mat.GLOW, tex, c.subtract(a).subtract(b), c.subtract(a).add(b), c.add(a).add(b), c.add(a).subtract(b), u0, v0, u0 + 0.5f, v0 + 0.5f, col);
	}
}
