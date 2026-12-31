package niskowoda.client.hero.bolko;

import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Fx;
import niskowoda.client.fx.Mat;
import niskowoda.client.fx.ZoneLook;
import niskowoda.client.model.Pose;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import niskowoda.client.world.ZoneView;

/** The glass dome of the ultimate. z.a = unit that holds its health. */
final class Aquarium implements ZoneLook {
	private static final int AROUND = 24, RINGS = 6, SHUT = 6;
	private static final String[] PARTS = {"ring0", "ring1", "ring2", "ring3", "ring4", "galka"};
	private static final int[] FISH = {0xFFF0A868, 0xFFE8D9A0, 0xFFD98A7E, 0xFF9CC8E0, 0xFFF0C890};

	@Override public void tick(ZoneView z) {
		Vec3 p = z.pos.add(Fx.flat(z.radius * 0.9 * Math.sqrt(Fx.random.nextDouble())));
		Fx.p("bubble").at(p.add(0, 0.1, 0)).vel(0, 0.09, 0).jitter(0.01).size(0.14f, 0.3f).glow().color(0xB0E8FFF6).fade(0.1f, 0.15f).life(30, 24).spawn();
		// the last second: the dome groans
		if (z.ticks - z.age < 22 && z.age % 3 == 0) { Vec3 v = skin(z, Fx.random.nextDouble() * Math.PI * 2, Fx.random.nextDouble() * 1.2, z.radius); Fx.p("glint").at(v).size(0.8f, 0.2f).glow().color(0xFFFFFFFF).life(6).spawn(); Fx.p("dot").mesh("bolko_odlamek").at(v).gravity(0.04).collide().size(0.9f).spin(20).life(20, 8).spawn(); }
	}

	@Override public void start(ZoneView z) { z.state = new Glass.Blown(); }

	@Override public void draw(ZoneView z, Draw d, float pt) {
		float t = z.time(pt), left = z.ticks - t, r = z.radius; if (left <= 0) return; boolean up = t < 14, shut = left < SHUT;
		UnitView wall = World.unit((int) z.a); float hp = wall == null ? 1 : wall.hp / wall.maxHp, hit = wall == null ? 0 : Math.max(0, wall.flash / 0.12f), alarm = left < 24 ? 0.5f + 0.5f * (float) Math.sin(t * 1.3) : 0, rattle = Math.max(hit, left < 24 ? 1 - left / 24 : 0);
		int rim = z.enemy() ? Draw.mix(Glass.LIGHT, Glass.WARM_RIM, 0.6f) : Glass.LIGHT;
		Glass.Blown g = (Glass.Blown) z.state; Pose p = g.pose("bolko_kopula", up ? "spawn" : shut ? "death" : "idle", (up ? t : shut ? SHUT - left : t) / 20);
		if (p != null) {
			if (rattle > 0) for (int k = 0; k < PARTS.length; k++) p.addRot(PARTS[k], 0.35f * rattle * (float) Math.sin(t * 5.1 + k * 2), 0.8f * rattle * (float) Math.sin(t * 3.7 + k * 1.7), 0);
			g.submit(d, z.pos, r, 1, 1, z.id * 37, 0, Draw.mix(0xFFFFFFFF, rim, 0.5f * rattle), d.light(z.pos.add(0, 1.5, 0)));
		}
		float whole = up ? Math.max(0, t / 5 - 1.4f) : shut ? 0 : 1; if (whole > 0) shell(d, z.pos, r, z.id * 37, whole * 0.8f, Math.max(hit, alarm * 0.6f), rim, false);
		// water stands inside: a net of light on the floor, weed at the edge, fish that mind their own business
		float in = Math.min(1, t / 9) * (shut ? left / SHUT : 1), fl = r * 0.97f * (shut ? 0.3f + 0.7f * left / SHUT : 1);
		d.ground(Mat.GLOW, "bolko_swiatlo", z.pos, fl, t * 0.5f, Draw.alpha(rim, in * (0.30f + 0.08f * (float) Math.sin(t * 0.13)))); d.ground(Mat.GLOW, "bolko_swiatlo", z.pos, fl * 0.96f, 70 - t * 0.37f, Draw.alpha(Glass.SEA, in * (0.26f - 0.08f * (float) Math.sin(t * 0.13)))); d.ground(Mat.GLOW, "ring", z.pos, r, 0, Draw.alpha(rim, in * (0.65f + 0.35f * alarm)));
		if (!up && !shut) for (int i = 0; i < FISH.length; i++) fish(d, z.pos, r, t, i);
		cracks(z, d, r, 1 - hp);
	}

	private static Vec3 skin(ZoneView z, double a, double up, double r) { return at(z.pos, a, up, r); }
	private static Vec3 at(Vec3 c, double a, double up, double r) { double f = Math.cos(up) * r; return c.add(Math.cos(a) * f, Math.sin(up) * r, Math.sin(a) * f); }

	/** Panes that light up where they are seen from the side, like real glass; with seams when nothing else draws them. */
	static void shell(Draw d, Vec3 c, float r, float turn, float alpha, float hot, int rim, boolean seams) {
		double step = Math.PI * 2 / AROUND, tilt = Math.PI / 2 / RINGS, a0 = Math.toRadians(turn); boolean in = d.cam.distanceTo(c) < r; if (!seams) r *= in ? 0.985f : 1.012f;
		Vec3[] low = new Vec3[AROUND + 1], high = new Vec3[AROUND + 1]; for (int i = 0; i <= AROUND; i++) low[i] = at(c, a0 + i * step, 0, r);
		for (int k = 0; k < RINGS; k++) {
			for (int i = 0; i <= AROUND; i++) high[i] = at(c, a0 + i * step, (k + 1) * tilt, r);
			for (int i = 0; i < AROUND; i++) {
				Vec3 mid = low[i].add(high[i + 1]).scale(0.5), n = mid.subtract(c).normalize(), v = mid.subtract(d.cam).normalize(); float f = 1 - (float) Math.abs(n.dot(v)); f = f * f * f;
				float glint = ((i * 7 + k * 5) % 11 == 0 ? 0.10f : 0) + ((i + k * 3) % 8 == 0 ? 0.05f : 0);
				Glass.pane(d, Mat.GLOW, high[i], low[i], low[i + 1], high[i + 1], Draw.alpha(Draw.mix(Glass.SEA, rim, f + hot), alpha * ((in ? 0.05f : 0.075f) + glint + 0.42f * f + 0.22f * hot)));
				if (seams && k % 2 == 0) d.beam(Mat.GLOW, "streak", low[i], low[i + 1], 0.07f, 1, 0, Draw.alpha(rim, alpha * (0.22f + 0.5f * f + 0.25f * hot)));
				if (seams && i % 3 == 0) d.beam(Mat.GLOW, "streak", low[i], high[i], 0.07f, 1, 0, Draw.alpha(rim, alpha * (0.22f + 0.5f * f + 0.25f * hot)));
			}
			Vec3[] s = low; low = high; high = s;
		}
	}

	/** More of the dome is cracked the less health it has left. */
	private static void cracks(ZoneView z, Draw d, float r, float lost) {
		for (int i = 0; i < 9; i++) {
			if (lost < 0.06f + i * 0.1f) break; double a = i * 2.4 + z.id, up = 0.25 + (i * 0.37) % 0.8; Vec3 c = at(z.pos, a, up, r * 1.004), n = c.subtract(z.pos).normalize(), s = new Vec3(-Math.sin(a), 0, Math.cos(a)), u = s.cross(n); double q = 1.5 + (i % 3) * 0.4;
			d.quad(Mat.GLOW, "crack", c.subtract(s.scale(q)).add(u.scale(q)), c.subtract(s.scale(q)).subtract(u.scale(q)), c.add(s.scale(q)).subtract(u.scale(q)), c.add(s.scale(q)).add(u.scale(q)), 0, 0, 1, 1, 0xD0F4FFFA);
		}
	}

	/** A flat little fish of six patches swimming in a circle; the tail beats. */
	private static void fish(Draw d, Vec3 c, float r, float t, int i) {
		double way = i % 2 == 0 ? 1 : -1, a = way * t * (0.022 + i * 0.004) + i * 1.9, ring = r * (0.42 + 0.09 * (i * 3 % 5)), y = 2.0 + (i * 1.3) % 3 + Math.sin(t * 0.05 + i) * 0.35; if (ring * ring + y * y > r * r * 0.86) ring = Math.sqrt(Math.max(1, r * r * 0.86 - y * y));
		Vec3 at = c.add(Math.cos(a) * ring, y, Math.sin(a) * ring), f = new Vec3(-Math.sin(a) * way, 0, Math.cos(a) * way), side = new Vec3(f.z, 0, -f.x); double s = 0.13 + 0.03 * (i % 3), beat = Math.sin(t * 0.55 + i * 2) * 1.6;
		int body = Draw.alpha(FISH[i], 0.88f), dark = Draw.alpha(Draw.mix(FISH[i], 0xFF7A4A50, 0.45f), 0.88f);
		Patch p = (x0, y0, x1, y1, bend, col) -> { Vec3 q = at.add(f.scale(x0 * s)).add(side.scale(bend * s)), w = at.add(f.scale(x1 * s)); Glass.pane(d, Mat.GLOW, q.add(0, y1 * s, 0), q.add(0, y0 * s, 0), w.add(0, y0 * s, 0), w.add(0, y1 * s, 0), col); };
		p.put(-2, -1.5, 2, 1.5, 0, body); p.put(2, -1, 3, 1, 0, body); p.put(-3, -0.5, -2, 0.5, beat * 0.4, body); p.put(-5, -1.6, -3, 1.6, beat, dark); p.put(-1, 1.5, 1.2, 2.4, 0, dark); p.put(-0.2, -1.5, 0.6, 1.5, 0, dark);
		d.sprite(Mat.GLOW, "dot", at.add(f.scale(2.1 * s)).add(0, 0.4 * s, 0), (float) s * 1.1f, 0, 0xFF2A2436);
	}
	private interface Patch { void put(double x0, double y0, double x1, double y1, double bend, int color); }

	/** Warning before it stands: the dome is being blown up from the floor. */
	static final ZoneLook OMEN = new ZoneLook() {
		@Override public void draw(ZoneView z, Draw d, float pt) {
			float t = z.progress(pt), r = z.radius * Glass.ease(t); Vec3 at = z.at(pt); int rim = z.enemy() ? Glass.WARM_RIM : Glass.LIGHT; if (t >= 1) return;
			d.ground(Mat.GLOW, "ring", at, z.radius, 0, Draw.alpha(rim, 0.9f)); d.ground(Mat.GLOW, "circle", at, r, z.time(pt) * 3, Draw.alpha(rim, 0.5f)); shell(d, at, Math.max(0.3f, r), z.time(pt) * 3, 0.35f, 0.2f * t, Draw.mix(Glass.HOT, rim, t), true);
		}
		@Override public void tick(ZoneView z) { Fx.p("bubble").at(z.pos.add(Fx.flat(z.radius * Math.sqrt(Fx.random.nextDouble())))).vel(0, 0.14, 0).size(0.2f, 0.34f).glow().color(0xC0E8FFF6).life(14, 6).spawn(2); }
	};

	static void rise(Vec3 at, float r) { Fx.ring("ring_double", at, r * 0.7f, r * 1.15f, 10, 0xE0E4FBF0); Fx.shake(at, 0.4f); for (int i = 0; i < 20; i++) { Vec3 f = Fx.flat(r); Fx.p("drop").at(at.add(f).add(0, 0.2, 0)).vel(f.scale(0.012).add(0, 0.22, 0)).jitter(0.05).gravity(0.035).size(0.3f, 0.2f).color(0xE0D8F8EC).life(16, 6).spawn(); } }

	/** Shot to pieces: the panes come down like a curtain and hurt nobody. */
	static void breaks(Vec3 at, float r) {
		Fx.shake(at, 0.6f); Fx.paint(7, (d, t) -> shell(d, at, r * (1 + t * 0.12f), 0, 0.9f * (1 - t), 1 - t, Glass.LIGHT, true)); Fx.ring("ring", at, r * 0.8f, r * 1.3f, 12, 0xD0E4FBF0);
		for (int i = 0; i < 44; i++) { Vec3 v = at(at, Fx.random.nextDouble() * 7, Fx.random.nextDouble() * 1.4, r); Fx.p("dot").mesh("bolko_odlamek").at(v).vel(v.subtract(at).scale(0.012)).jitter(0.05).gravity(0.045).collide().size(1.5f).sizeVar(0.5f).spin(16).life(34, 16).spawn(); }
		Fx.p("glint").at(at.add(0, r * 0.4, 0)).spread(r).vel(0, -0.03, 0).size(0.4f, 0.05f).glow().color(0xE0FFFFFF).fade(0.1f, 0.5f).life(22, 16).spawn(16);
	}

	/** It has closed: everything it held comes out in one point. */
	static void implode(Vec3 at, float r) {
		Vec3 c = at.add(0, 1, 0); Fx.shake(at, 1); Fx.p("flash").at(c).size(4, 9).color(0xF0F2FFFA).add().life(5).spawn();
		Fx.p("splash").frames(4).at(at.add(0, 1.3, 0)).size(5, 6.5f).glow().color(0xD0D8F8EE).life(10).spawn(); Fx.ring("ring_double", at, 0.6f, r, 13, 0xF0E4FBF0); Fx.ring("ring", at, 0.3f, r * 0.7f, 9, 0xC0FFFFFF); Fx.mark("crack", at, r * 0.55f, Fx.random.nextFloat() * 360, 90, 0xB0E8FFF6);
		Fx.p("dot").mesh("bolko_odlamek").at(c).spread(0.8).vel(0, 0.28, 0).jitter(0.42).gravity(0.045).collide().size(1.5f).sizeVar(0.5f).spin(24).life(34, 18).spawn(34); Fx.p("drop").at(c).vel(0, 0.4, 0).jitter(0.3).gravity(0.04).size(0.34f, 0.2f).color(0xF0D8F8EE).life(22, 10).spawn(18);
		for (int i = 0; i < 18; i++) { Vec3 v = Fx.flat(0.75); Fx.p("spark").at(c).vel(v.x, Fx.random.nextDouble() * 0.3, v.z).drag(0.14).stretch(1.6f).size(0.36f, 0.05f).glow().color(0xFFFFFFFF, Glass.SEA).life(9, 5).spawn(); }
	}
}
