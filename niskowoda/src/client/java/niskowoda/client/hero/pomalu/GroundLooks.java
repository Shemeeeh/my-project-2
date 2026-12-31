package niskowoda.client.hero.pomalu;

import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Fx;
import niskowoda.client.fx.FxEvent;
import niskowoda.client.fx.Looks;
import niskowoda.client.fx.Mat;
import niskowoda.client.fx.ZoneLook;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import niskowoda.client.world.ZoneView;
import niskowoda.core.Unit;
import niskowoda.hero.pomalu.Ground;
import org.joml.Quaternionf;

/** The big loans: Wyrwa, Dywan and Duża pożyczka. All of them move the real blocks, remembered before the server takes them. */
final class GroundLooks {
	private GroundLooks() {}

	private static final Quaternionf FLAT = new Quaternionf(), Q = new Quaternionf();

	static void register() {
		Looks.onZone("pomalu.wyrwa.warn", new Warn(false)); Looks.onZone("pomalu.dol", new Pit()); Looks.onZone("pomalu.plat.warn", new Warn(true)); Looks.onZone("pomalu.plat", new Slab()); Looks.onZone("pomalu.dywan", new Rug());
		Looks.onFx("pomalu.oddane", GroundLooks::slam);
		Looks.onFx("pomalu.szarpie", e -> {
			Vec3 ahead = Unit.dir(e.a(), 0), side = Unit.dir(e.a() + 90, 0); Fx.shake(e.at().add(ahead.scale(4)), 0.55f);
			Fx.paint(12, (d, t) -> d.ground(Mat.GLOW, "pomalu_pazury", e.at().add(ahead.scale(1.9 - 1.2 * t)), 1.5f, 1.7f, e.a() + 180, 0, 1, Draw.alpha(LoanLooks.BONE, (1 - t) * (1 - t))));
			for (int i = 0; i < 18; i++) { double s = 2 + i / 2 * 1.05; int k = i % 2 * 2 - 1; Vec3 p = e.at().add(ahead.scale(s)).add(side.scale(k * 1.55)).add(0, 0.15, 0); Fx.p("dust").frames(4).at(p).vel(ahead.scale(-0.22).add(side.scale(k * 0.05)).add(0, 0.06, 0)).drag(0.1).size(0.5f, 0.95f).color(0xD0D8C8A8, 0x30B8A890).life(12, 6).spawn(); }
		});
	}

	private static BlockPos top(Vec3 rim) { return BlockPos.containing(rim.x, rim.y - 0.5, rim.z); }

	// ---------------------------------------------------------------- the ground starts to tremble

	/** Outline of what he is about to take; the blocks inside already rattle. */
	private static final class Warn implements ZoneLook {
		private final boolean large; Warn(boolean large) { this.large = large; }
		@Override public void start(ZoneView z) {
			Turf t = Turf.cut(large ? Ground.large(top(z.pos)) : Ground.small(top(z.pos)), z.pos); z.state = t; UnitView u = World.unit(z.owner); if (u == null) return; if (large) PomaluClient.state(u).slab = t; else PomaluClient.state(u).clod = t;
		}
		@Override public void tick(ZoneView z) {
			Turf t = (Turf) z.state; if (t.empty()) return; float r = large ? 4.5f : 1.5f, k = z.progress(0); if (large && z.age % 5 == 0) Fx.shake(z.pos, 0.18f + 0.35f * k);
			for (int i = 0; i < (large ? 3 : 1); i++) {
				double a = Fx.random.nextDouble() * 2 - 1; boolean x = Fx.random.nextBoolean(); int s = Fx.random.nextBoolean() ? 1 : -1; Vec3 p = z.pos.add(x ? s * r : a * r, 0.1, x ? a * r : s * r); BlockState b = t.any();
				Fx.p("dust").frames(4).at(p).vel(0, 0.08 + 0.12 * k, 0).jitter(0.03).size(0.4f, 0.8f).color(Turf.tint(b, 210), Turf.tint(b, 40)).life(10, 5).spawn(); if (large && z.age % 2 == 0) Turf.crumbs(b, p, Vec3.ZERO, 1, 0.05, 0.2 + 0.2 * k, 0.2f, 0.2);
			}
		}
		@Override public void draw(ZoneView z, Draw d, float pt) {
			Turf turf = (Turf) z.state; float t = z.time(pt), k = z.progress(pt); int c = LoanLooks.tone(z.enemy()); float in = Math.min(1, t / 4), beat = 0.75f + 0.25f * (float) Math.sin(t * (0.6f + k)); Vec3 at = z.at(pt);
			turf.draw(d, p -> p.y() < -1 ? null : at.add(p.x(), p.y() + 0.012 + (0.03 + 0.17 * k) * Math.abs(Math.sin(t * 1.7 + p.cell() % 7 * 1.9)), p.z()), FLAT, 1, -1); lifted(d, large ? "pomalu_plat9" : "pomalu_plat3", at, large ? 4.66f : 1.66f, 0.03 + 0.15 * k, Draw.alpha(c, in * beat));
			if (large) { lifted(d, "pomalu_plat9", at, 4.6f * (1.35f - 0.35f * k), 0.04, Draw.alpha(c, 0.5f * k)); d.ground(Mat.GLOW, "crack", at, 1.5f + 3 * k, 20, Draw.alpha(c, 0.55f * k)); }
		}
	}

	/** Flat square that floats a little above uneven ground, so that trembling blocks do not cover it. */
	private static void lifted(Draw d, String tex, Vec3 at, float r, double up, int color) { Vec3 c = at.add(0, up + 0.02 + d.cam.distanceTo(at) * 0.0012, 0); d.quad(Mat.GLOW, tex, c.add(-r, 0, -r), c.add(-r, 0, r), c.add(r, 0, r), c.add(r, 0, -r), 0, 0, 1, 1, color); }

	// ---------------------------------------------------------------- Wyrwa

	/** The open pit; its last moments show how the ground grows back. */
	private static final class Pit implements ZoneLook {
		private static final int BACK = 9;
		@Override public void start(ZoneView z) { UnitView u = World.unit(z.owner); if (u != null) z.state = PomaluClient.state(u).clod; }
		@Override public void tick(ZoneView z) { if (z.state instanceof Turf t && z.age > z.ticks - BACK && !t.empty()) Fx.p("dust").frames(4).at(z.pos.add(Fx.flat(1.6)).add(0, 0.1, 0)).vel(0, 0.08, 0).size(0.4f, 0.7f).color(Turf.tint(t.any(), 200), Turf.tint(t.any(), 40)).life(9, 4).spawn(2); }
		@Override public void draw(ZoneView z, Draw d, float pt) {
			float t = z.time(pt), left = z.ticks - t; Vec3 at = z.at(pt); lifted(d, "pomalu_plat3", at, 1.7f, 0, Draw.alpha(LoanLooks.tone(z.enemy()), left < 24 ? 0.55f + 0.35f * (float) Math.sin(t * 0.9) : 0.4f));
			if (left < BACK && z.state instanceof Turf turf) { double y = -2.1 * Math.pow(Math.max(0, left / BACK), 1.6); turf.draw(d, p -> p.y() > 0 ? null : at.add(p.x(), p.y() + y, p.z()), FLAT, 0.998f, -1); }
		}
		@Override public void end(ZoneView z) { if (z.state instanceof Turf t) { stay(t, z.pos, 3); t.crumble(z.pos.add(0, 0.1, 0), 9, 0.14, 0.16, 0.18f, 1.2); } }
	}

	/** The world needs a moment to show the returned blocks; until then these stand in for them. */
	private static void stay(Turf t, Vec3 at, int ticks) { Fx.paint(ticks, (d, k) -> t.draw(d, p -> p.y() > 0 ? null : at.add(p.x(), p.y(), p.z()), FLAT, 0.998f, -1)); }

	// ---------------------------------------------------------------- Dywan

	/** The strip slides under his paws like a rug, stays for a while and slides back. Pos = his feet, yaw = where the strip runs. */
	private static final class Rug implements ZoneLook {
		private static final int END = Ground.TELL + Ground.PULL + Ground.STAY;
		@Override public void start(ZoneView z) { z.state = Turf.cut(Ground.strip(Minecraft.getInstance().level, z.pos, z.yaw), z.pos); }
		@Override public void tick(ZoneView z) {
			Turf t = (Turf) z.state; if (t.empty()) return; boolean tell = z.age < Ground.TELL, moving = !tell && z.age < Ground.TELL + Ground.PULL || z.age >= END; if (!tell && !moving && z.age < END - 12) return;
			Vec3 ahead = Unit.dir(z.yaw, 0), side = Unit.dir(z.yaw + 90, 0); double moved = Ground.SLIDE * Ground.pulled(z.age); if (z.age == END) Fx.shake(z.pos.add(ahead.scale(4)), 0.4f);
			for (int i = 0; i < (moving ? 4 : 1); i++) { double s = Ground.NEAR + Fx.random.nextDouble() * (Ground.FAR - Ground.NEAR - moved); int k = Fx.random.nextBoolean() ? 1 : -1; Vec3 p = z.pos.add(ahead.scale(s)).add(side.scale(k * Ground.HALF)).add(0, 0.1, 0); Fx.p("dust").frames(4).at(p).vel(0, 0.07, 0).jitter(0.04).size(0.4f, 0.75f).color(Turf.tint(t.any(), 210), Turf.tint(t.any(), 40)).life(10, 5).spawn(); }
		}
		@Override public void draw(ZoneView z, Draw d, float pt) {
			Turf turf = (Turf) z.state; float t = z.time(pt); Vec3 at = z.at(pt), ahead = Unit.dir(z.yaw, 0); int c = LoanLooks.tone(z.enemy()); double pull = Ground.pulled(t), moved = Ground.SLIDE * pull, speed = Math.abs(Ground.pulled(t + 1) - pull); boolean tell = t < Ground.TELL; float tremble = tell ? t / Ground.TELL : t > END - 12 && t < END ? (t - END + 12) / 12 : 0;
			turf.draw(d, p -> {
				double s = p.x() * ahead.x + p.z() * ahead.z, now = s - moved, y = p.y(); if (tremble > 0) y += 0.012 + 0.11 * tremble * Math.abs(Math.sin(t * 1.8 + p.cell() % 7 * 1.9));
				if (!tell) { y += 0.6 * Math.min(1, speed * 5) * Math.max(0, Math.sin(now * 0.75 + t * 0.9)); y -= dive(now); if (now < Ground.NEAR - 1.6) return null; } // the wave of a shaken rug; its end dives under his paws
				return at.add(p.x() - ahead.x * moved, y, p.z() - ahead.z * moved);
			}, FLAT, tell ? 1 : 0.998f, -1);
			float far = (float) (Ground.FAR - Ground.NEAR - moved), a = tell ? Math.min(1, t / 3) * (0.75f + 0.25f * (float) Math.sin(t * 1.2)) : t > END ? 0.9f : tremble > 0 ? 0.6f + 0.4f * (float) Math.sin(t * 1.2) : 0.4f; strip(d, at.add(ahead.scale(Ground.NEAR)).add(0, 0.02 + 0.12 * tremble, 0), z.yaw, far, 1 - far / 9, Draw.alpha(c, a));
			if (tell || tremble > 0 || t > END) for (int i = 0; i < 4; i++) { double s = tell ? 10.2 - (i * 2.2 + t * 0.32) % 8.6 : 2.6 + (i * 2.2 + t * 0.32) % 8.6; d.strip(Mat.GLOW, "pomalu_slad", at.add(ahead.scale(s)).add(0, 0.1, 0), tell ? z.yaw + 180 : z.yaw, 1.5f, 1.8f, Draw.alpha(c, tell ? Math.min(1, t / 4) : 0.8f)); }
		}
		private static double dive(double s) { double k = Math.clamp((Ground.NEAR + 0.3 - s) / 1.4, 0.0, 1.0); return k * k * 1.3; }
		@Override public void end(ZoneView z) { Turf t = (Turf) z.state; if (z.age < Ground.TELL) return; stay(t, z.pos, 3); Vec3 far = z.pos.add(Unit.dir(z.yaw, 0).scale(9)); t.crumble(far.add(0, 0.1, 0), 9, 0.16, 0.18, 0.2f, 1.2); Fx.shake(far, 0.25f); }
	}

	/** Outline of the strip; the part that has gone under his paws is cut off. */
	private static void strip(Draw d, Vec3 from, float yaw, float length, float cut, int color) {
		Vec3 f = Unit.dir(yaw, 0).scale(length + 0.12), r = Unit.dir(yaw + 90, 0).scale(1.62), a = from.add(0, 0.03 + d.cam.distanceTo(from) * 0.0012, 0); d.quad(Mat.GLOW, "pomalu_dywan", a.add(f).subtract(r), a.subtract(r), a.add(r), a.add(f).add(r), 0, 0, 1, 1 - cut, color);
	}

	// ---------------------------------------------------------------- Duża pożyczka

	/** a = how high it hangs, b = 1 when it was shot to pieces */
	private static final class Slab implements ZoneLook {
		private static final class S { Turf turf; float broken = -1; }
		@Override public void start(ZoneView z) {
			S s = new S(); UnitView u = World.unit(z.owner); s.turf = u == null ? null : PomaluClient.state(u).slab; if (s.turf == null || s.turf.empty()) s.turf = Turf.cut(List.of(), z.pos); z.state = s; if (u != null) PomaluClient.state(u).slabUntil = World.tick + z.ticks - Ground.FALL;
			Fx.shake(z.pos, 1); Fx.ring("ring", z.pos, 2, 9, 12, 0xD0F6E8C0); for (int i = 0; i < 5; i++) s.turf.crumble(z.pos.add(Fx.flat(4)), 9, 0.16, 0.3, 0.28f, 1); dust(z.pos, s.turf, 5, 22, 0.24);
		}
		@Override public void tick(ZoneView z) {
			S s = (S) z.state; if (s.turf.empty()) return; if (z.b > 0 && s.broken < 0) s.broken = z.age; double y = height(z, z.age); boolean up = z.age < Ground.UP; if (y < 1) return; int left = z.ticks - z.age;
			// earth keeps falling off the underside
			for (int i = 0; i < (up ? 4 : left < 20 ? 3 : 1); i++) { Vec3 p = z.pos.add((Fx.random.nextDouble() * 2 - 1) * 4.2, y - 3.2, (Fx.random.nextDouble() * 2 - 1) * 4.2); BlockState b = s.turf.any(); if (z.age % 2 == 0) Turf.crumbs(b, p, Vec3.ZERO, 2, 0.03, 0, 0.24f, 0.4); Fx.p("dust").frames(4).at(p).vel(0, -0.12, 0).gravity(0.01).size(0.4f, 0.8f).color(Turf.tint(b, 190), Turf.tint(b, 30)).life(16, 8).spawn(); }
			if (left == Ground.FALL) { Fx.shake(z.pos, 0.5f); UnitView u = World.unit(z.owner); if (u != null && !u.dead() && u.velocity().horizontalDistance() < 0.05 && u.animator() != null && !u.animator().acting()) u.playLocal("ult_end", 1); }
		}
		/** Top of the slab above the rim of its hole. */
		private static double height(ZoneView z, float t) { double up = Math.clamp(t / Ground.UP, 0f, 1f), down = Math.clamp((t - z.ticks + Ground.FALL) / Ground.FALL, 0f, 1f); double b = 1 + 1.4 * Math.pow(up - 1, 3) + 0.4 * Math.pow(up - 1, 2); return z.a * b * (1 - down * down); }
		@Override public void draw(ZoneView z, Draw d, float pt) {
			S s = (S) z.state; float t = z.time(pt), left = z.ticks - t; Vec3 at = z.at(pt); double y = height(z, t); int c = LoanLooks.tone(z.enemy()); float late = Math.clamp(1 - (left - Ground.FALL) / 24, 0, 1), shake = 0.03f + 0.1f * late; boolean up = t < Ground.UP;
			lifted(d, "pomalu_plat9", at, 4.68f, 0, Draw.alpha(c, 0.55f + 0.45f * (float) Math.sin(t * (0.3f + late)))); // the rim says when it comes back
			for (int i = 0; i < 2; i++) { float k = ((left / 14f + i * 0.5f) % 1 + 1) % 1; lifted(d, "pomalu_plat9", at.add(0, -2.94, 0), 4.4f * k, 0, Draw.alpha(c, (1 - k) * (0.25f + 0.6f * late))); }
			Vec3 o = at.add(Math.sin(t * 2.3) * shake, y + Math.sin(t * 0.15) * 0.08, Math.cos(t * 2.9) * shake); Q.identity().rotateZ((float) Math.sin(t * 0.11) * 0.012f); float gone = s.broken < 0 ? 0 : t - s.broken;
			if (s.broken < 0) s.turf.draw(d, p -> p.y() > 0 && y < 0.2 ? null : o.add(p.x(), p.y(), p.z()), Q, 1, -1);
			else for (Turf.Piece p : s.turf.pieces) { long h = p.cell() * 0x9E3779B97F4A7C15L; float a = (h >>> 40 & 255) / 255f, b = (h >>> 48 & 255) / 255f; Vec3 q = o.add(p.x() * (1 + gone * 0.05 * a), p.y() + gone * 0.18 * b, p.z() * (1 + gone * 0.05 * b)); d.block(p.state(), q, Q.rotationXYZ(gone * (a - 0.5f) * 0.8f, gone * (b - 0.5f), gone * (a - b) * 0.6f), 0.92f, 63, d.light(q), -1); }
			if (y > 1.2 && s.broken < 0) { // ragged underside
				int below = d.light(at.add(0, Math.max(0.5, y - 5), 0));
				for (int i = 0; i < 9; i++) { double x = (i % 3 - 1) * 2.7, v = (i / 3 - 1) * 2.7; Clump.earth(d, o.add(x, i == 4 ? -4.5 : -4.2 + i % 2 * 0.25, v), Clump.turn(i * 90, 0, 0), i == 4 ? 0.98f : 0.86f, below); }
				float w = (float) Math.min(1, y / 6); d.ground(Mat.SOFT, "circle", at, 4.4f, 45, Draw.alpha(0x90101018, w)); if (up) d.beam(Mat.GLOW, "beam_soft", at.add(0, -2.5, 0), o.add(0, -3, 0), 7, 8, 1, 0, Draw.alpha(c, 0.30f * (1 - t / Ground.UP)), c & 0xFFFFFF);
			}
		}
		@Override public void end(ZoneView z) { S s = (S) z.state; stay(s.turf, z.pos, 4); }
	}

	private static void dust(Vec3 at, Turf t, float r, int n, double speed) {
		for (int i = 0; i < n; i++) { double a = i * Math.PI * 2 / n; Vec3 o = new Vec3(Math.cos(a), 0, Math.sin(a)); double q = r * 0.92 / Math.max(Math.abs(o.x), Math.abs(o.z)); BlockState b = t == null ? null : t.any(); int c = b == null ? 0xFFD8CBB0 : Turf.tint(b, 220); Fx.p("dust").frames(4).at(at.add(o.scale(q)).add(0, 0.2, 0)).vel(o.scale(speed).add(0, 0.05, 0)).drag(0.1).size(0.9f, 1.7f).color(c, c & 0xFFFFFF | 0x30000000).life(16, 8).spawn(); }
	}

	/** a = half of the edge, b = 1 for rubble */
	private static void slam(FxEvent e) {
		Vec3 at = e.at(); boolean rubble = e.b() > 0; Turf t = null; for (UnitView u : World.all()) if (u.model.equals("pomalu") && PomaluClient.state(u).slab != null && PomaluClient.state(u).slab.origin.distanceToSqr(at) < 1) t = PomaluClient.state(u).slab;
		Fx.shake(at, rubble ? 0.7f : 1.2f); dust(at, t, 4.6f, 30, rubble ? 0.2 : 0.36); if (t != null) for (int i = 0; i < 6; i++) { double a = i * Math.PI / 3; t.crumble(at.add(Math.cos(a) * 4, 0.3, Math.sin(a) * 4), 9, 0.2, rubble ? 0.2 : 0.38, 0.32f, 0.9); }
		Fx.paint(12, (d, k) -> { float o = 1 - (1 - k) * (1 - k); lifted(d, "pomalu_plat9", at, 4.6f + 4 * o, 0.05, Draw.alpha(0xFFFFFBEA, (1 - k) * (1 - k))); }); if (rubble) return;
		LoanLooks.flash(at.add(0, 0.8, 0), 6); Fx.ring("ring", at, 3, 11, 14, 0xE0F6E8C0); Fx.mark("crack", at, 5.4f, Fx.random.nextFloat() * 360, 110, 0xC0201A18);
		Fx.p("streak").at(at.add(0, 0.3, 0)).spread(3.6).vel(0, 0.5, 0).jitter(0.14).stretch(1.5f).size(0.2f, 0.05f).color(0xFFFFFBEA, 0x40F6E8C0).glow().life(9, 5).spawn(16); Fx.p("leaf_kelp").frames(3).at(at.add(0, 0.5, 0)).spread(3).vel(0, 0.36, 0).jitter(0.12).gravity(0.025).drag(0.03).size(0.4f).color(0xFF8D8646, 0xFF706342).randomRoll().spin(10).life(34, 12).spawn(12);
	}

	static double ease(double t) { double k = Math.clamp(t, 0.0, 1.0); return k * k * (3 - 2 * k); }
}
