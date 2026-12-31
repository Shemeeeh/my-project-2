package niskowoda.client.hero.sirkiel;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Mat;
import niskowoda.hero.sirkiel.SirkielKit;

/** Technical drawing on the floor of the world: strokes, squared paper, the blocky circle. */
final class Paper {
	static final int BONE = 0xFFF6EFD8, SHEET = 0xFFEFE4C6, LEAD = 0xFF27252E, LEAD_LIGHT = 0xFF6B6A75, BRASS = 0xFFE6CD8A, TICK = 0xFFD6FFF2, GRID = 0xFF4F8C80, WARM = 0xFFFFA878;

	private Paper() {}

	/** Plain colour: samples the solid middle of a texture. */
	static void fill(Draw d, Mat m, Vec3 a, Vec3 b, Vec3 c, Vec3 e, int color, int color2) { d.quad(m, Draw.tex("dot"), a, b, c, e, 0.5f, 0.5f, 0.5f, 0.5f, color, color2); }

	/** Straight flat line on the floor; a step between the two ends is drawn as a step. */
	static void line(Draw d, Mat m, Vec3 a, Vec3 b, double width, double lift, int color) { stroke(d, m, null, a, b, width, lift, 0, color, color); }

	/** Like line, with the grainy pencil texture. */
	static void pencil(Draw d, Vec3 a, Vec3 b, double width, double lift, float seed, int color) { stroke(d, Mat.SOFT, "chalk_line", a, b, width, lift, seed, color, color); }

	/** A pale line on the floor with a dark rim on both sides. They lie side by side: which of two see-through things is drawn first is not certain. */
	static void inked(Draw d, Vec3 a, Vec3 b, double core, double rim, double lift, int color, int dark) {
		double dx = b.x - a.x, dz = b.z - a.z, len = Math.hypot(dx, dz); if (len < 1e-4) return; double o = (core + rim) / 2 / len; Vec3 side = new Vec3(-dz * o, 0, dx * o);
		line(d, Mat.GLOW, a, b, core, lift, color); line(d, Mat.GLOW, a.add(side), b.add(side), rim, lift, dark); line(d, Mat.GLOW, a.subtract(side), b.subtract(side), rim, lift, dark);
	}

	/** The same line in the air, turned to the camera. */
	static void rope(Draw d, Vec3 a, Vec3 b, double core, double rim, int color, int dark) {
		Vec3 side = b.subtract(a).cross(d.cam.subtract(a.lerp(b, 0.5))); if (side.lengthSqr() < 1e-9) return; side = side.normalize(); Vec3 i = side.scale(core / 2), o = side.scale(core / 2 + rim);
		fill(d, Mat.GLOW, a.add(i), a.subtract(i), b.subtract(i), b.add(i), color, color); fill(d, Mat.GLOW, a.add(o), a.add(i), b.add(i), b.add(o), dark, dark); fill(d, Mat.GLOW, a.subtract(i), a.subtract(o), b.subtract(o), b.subtract(i), dark, dark);
	}

	/** Upright strip over the line ab, from one height above it to another. Lines on the floor vanish from far away, this does not. */
	static void wall(Draw d, Vec3 a, Vec3 b, double y0, double y1, int low, int high) { fill(d, Mat.GLOW, a.add(0, y0, 0), b.add(0, y0, 0), b.add(0, y1, 0), a.add(0, y1, 0), low, high); }

	private static void stroke(Draw d, Mat m, String tex, Vec3 a, Vec3 b, double width, double lift, float seed, int c0, int c1) {
		double dx = b.x - a.x, dz = b.z - a.z, len = Math.hypot(dx, dz); if (len < 1e-4) return; Vec3 side = new Vec3(-dz / len * width / 2, 0, dx / len * width / 2); a = a.add(0, lift, 0); b = b.add(0, lift, 0);
		if (Math.abs(a.y - b.y) > 0.2) { Vec3 mid = a.lerp(b, 0.5), lo = new Vec3(mid.x, a.y, mid.z), hi = new Vec3(mid.x, b.y, mid.z); piece(d, m, tex, a, lo, side, len / 2, seed, c0, c0); piece(d, m, tex, lo, hi, side, Math.abs(a.y - b.y), seed, c0, c1); piece(d, m, tex, hi, b, side, len / 2, seed, c1, c1); }
		else piece(d, m, tex, a, b, side, len, seed, c0, c1);
	}

	private static void piece(Draw d, Mat m, String tex, Vec3 a, Vec3 b, Vec3 side, double len, float seed, int c0, int c1) {
		if (tex == null) { fill(d, m, a.add(side), a.subtract(side), b.subtract(side), b.add(side), c0, c1); return; }
		float w = (float) Math.min(1, len / 4), u = (seed * 0.37f % 1) * (1 - w); d.quad(m, Draw.tex(tex), a.add(side), a.subtract(side), b.subtract(side), b.add(side), u, 0, u + w, 1, c0, c1);
	}

	/** Point on a circle around the feet, on the floor. Remembers the last height where there is no floor. */
	static final class Walker {
		private final Draw d; private double y;
		Walker(Draw d, double y) { this.d = d; this.y = y; }
		Vec3 at(double x, double z) { double f = d.floor((int) Math.floor(x), y, (int) Math.floor(z)); if (!Double.isNaN(f)) y = f; return new Vec3(x, y, z); }
	}

	// ---------------------------------------------------------------- a closed figure

	/** Squared paper cut to the shape of a polygon. Built once, because it follows the floor. */
	static final class Figure {
		private record Strip(Vec3 a, Vec3 b, double w, float far) {}
		final List<Vec3> edge; final Vec3 mid; double size = 1; private List<Strip> sheet, grid;

		Figure(List<Vec3> edge) { this.edge = edge; Vec3 c = Vec3.ZERO; for (Vec3 p : edge) c = c.add(p); mid = c.scale(1.0 / edge.size()); for (Vec3 p : edge) size = Math.max(size, Math.hypot(p.x - mid.x, p.z - mid.z)); }

		private void build(Draw d) {
			sheet = new ArrayList<>(); grid = new ArrayList<>(); double x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (Vec3 p : edge) { x0 = Math.min(x0, p.x); x1 = Math.max(x1, p.x); z0 = Math.min(z0, p.z); z1 = Math.max(z1, p.z); }
			for (double z = Math.floor(z0 * 4) / 4; z < z1; z += 0.25) spans(d, sheet, z + 0.125, false, 0.25);
			for (double z = Math.ceil(z0); z < z1; z++) spans(d, grid, z, false, 0.055); for (double x = Math.ceil(x0); x < x1; x++) spans(d, grid, x, true, 0.055);
		}

		/** Parts of the line z = at (or x = at) inside the polygon, cut at block borders. */
		private void spans(Draw d, List<Strip> out, double at, boolean alongZ, double w) {
			List<Double> cuts = new ArrayList<>();
			for (int i = 0, j = edge.size() - 1; i < edge.size(); j = i++) { Vec3 p = edge.get(i), q = edge.get(j); double ps = alongZ ? p.x : p.z, qs = alongZ ? q.x : q.z, pl = alongZ ? p.z : p.x, ql = alongZ ? q.z : q.x; if (ps > at != qs > at) cuts.add(pl + (ql - pl) * (at - ps) / (qs - ps)); }
			cuts.sort(Comparator.naturalOrder());
			for (int i = 0; i + 1 < cuts.size(); i += 2) for (double s = cuts.get(i), e = cuts.get(i + 1); s < e - 1e-3; ) {
				double n = Math.min(e, Math.floor(s + 1e-6) + 1), c = (s + n) / 2; double y = d.floor((int) Math.floor(alongZ ? at : c), mid.y, (int) Math.floor(alongZ ? c : at));
				if (!Double.isNaN(y)) { Vec3 a = alongZ ? new Vec3(at, y, s) : new Vec3(s, y, at), b = alongZ ? new Vec3(at, y, n) : new Vec3(n, y, at); out.add(new Strip(a, b, w, (float) (a.lerp(b, 0.5).subtract(mid).horizontalDistance() / size))); } s = n;
			}
		}

		/** open 0..1 lets the sheet appear from the edge inwards. */
		void draw(Draw d, float open, float alpha, int rim) {
			if (sheet == null) build(d); float from = 1 - open;
			for (Strip s : sheet) if (s.far >= from) line(d, Mat.SOFT, s.a, s.b, s.w, 0.03, Draw.alpha(SHEET, alpha * 0.62f)); for (Strip s : grid) if (s.far >= from) line(d, Mat.SOFT, s.a, s.b, s.w, 0.042, Draw.alpha(GRID, alpha * 0.62f));
			for (int i = 0, j = edge.size() - 1; i < edge.size(); j = i++) { Vec3 a = edge.get(j), b = edge.get(i); pencil(d, a, b, 0.95, 0.055, i, Draw.alpha(LEAD, alpha)); line(d, Mat.SOFT, a, b, 0.09, 0.075, Draw.alpha(rim, alpha)); wall(d, a, b, 0.09, 0.55, Draw.alpha(rim, alpha * 0.55f), Draw.alpha(rim, 0)); }
		}
	}

	// ---------------------------------------------------------------- the circle made of blocks

	record Edge(Vec3 a, Vec3 b, float angle) {}

	/** Outline of the block circle, sorted by the angle around the middle (0..1, starting at a yaw). */
	static List<Edge> circle(Draw d, Vec3 c, float yaw) {
		List<Edge> l = new ArrayList<>(); int cx = (int) Math.floor(c.x), cz = (int) Math.floor(c.z), n = 11;
		for (int x = -n; x <= n; x++) for (int z = -n; z <= n; z++) {
			if (!in(c, cx + x, cz + z)) continue; double y = d.floor(cx + x, c.y, cz + z); if (Double.isNaN(y)) y = c.y; double px = cx + x, pz = cz + z;
			if (!in(c, cx + x + 1, cz + z)) l.add(edge(c, yaw, px + 1, pz, px + 1, pz + 1, y)); if (!in(c, cx + x - 1, cz + z)) l.add(edge(c, yaw, px, pz, px, pz + 1, y)); if (!in(c, cx + x, cz + z + 1)) l.add(edge(c, yaw, px, pz + 1, px + 1, pz + 1, y)); if (!in(c, cx + x, cz + z - 1)) l.add(edge(c, yaw, px, pz, px + 1, pz, y));
		}
		l.sort(Comparator.comparingDouble(Edge::angle)); return l;
	}

	/** The heavy pencil line of the circle with a thin bright one inside it, and light rising from it. */
	static void rim(Draw d, Vec3 c, Edge e, double high, int color, float alpha, float light) {
		boolean alongX = e.a.z == e.b.z; double in = 0.24; Vec3 n = alongX ? new Vec3(0, 0, c.z > e.a.z ? in : -in) : new Vec3(c.x > e.a.x ? in : -in, 0, 0);
		pencil(d, e.a, e.b, 1.15, 0.05, e.angle * 40, Draw.alpha(LEAD, alpha)); line(d, Mat.GLOW, e.a.add(n), e.b.add(n), 0.14, 0.06, Draw.alpha(color, alpha)); wall(d, e.a.add(n), e.b.add(n), 0.08, high, Draw.alpha(color, alpha * light), Draw.alpha(color, 0));
	}

	private static boolean in(Vec3 c, int x, int z) { return SirkielKit.inCircle(c, x + 0.5, z + 0.5); }
	private static Edge edge(Vec3 c, float yaw, double x0, double z0, double x1, double z1, double y) { double a = Math.toDegrees(Math.atan2(-((x0 + x1) / 2 - c.x), (z0 + z1) / 2 - c.z)) - yaw; a = (a % 360 + 360) % 360; return new Edge(new Vec3(x0, y, z0), new Vec3(x1, y, z1), (float) (a / 360)); }
}
