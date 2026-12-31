package niskowoda.client.hero.zefka;

import static niskowoda.client.hero.zefka.ZefkaClient.*;

import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Fx;
import niskowoda.client.fx.FxEvent;
import niskowoda.client.fx.Looks;
import niskowoda.client.fx.Mat;
import niskowoda.client.fx.ProjectileLook;
import niskowoda.client.fx.ZoneLook;
import niskowoda.client.model.Animator;
import niskowoda.client.model.Models;
import niskowoda.client.model.NkModel;
import niskowoda.client.model.Pose;
import niskowoda.client.world.ProjectileView;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import niskowoda.client.world.ZoneView;

/** Cut paper, string and stone: every effect of the pair. */
final class ZefkaLooks {
	private ZefkaLooks() {}
	private static final int[] PAPERS = {FUCHSIA, PINK, LIME, CREAM, APRICOT, FUCHSIA};

	static void register() {
		Looks.onProjectile("zefka.wycinanka", new Cutout()); Looks.onProjectile("zefka.duza", new Stamp());
		Looks.onZone("zefka.lift", new Lift()); Looks.onZone("zefka.lece.mark", new Leap()); Looks.onZone("zefka.flap", new Flap()); Looks.onZone("zefka.stamp.mark", new StampMark());

		Looks.onFx("zefka.hug", e -> { flash(e.at(), 0.7f, 0xC0FFE0F0); Fx.p("heart").at(e.at()).follow(e.on()).vel(0, 0.09, 0).jitter(0.08).size(0.34f, 0.16f).color(PINK, FUCHSIA).fade(0, 0.3f).glow().life(16, 6).spawn(5); scraps(e.at(), 7, 0.12, 0.2f); Fx.ring("ring", e.on().at(1), 0.3f, 1.5f, 8, 0xC0F27DB4); });
		Looks.onFx("zefka.panic", e -> { flash(e.at(), 1.6f, 0xD0FFFFFF); burst(e.at(), 0.4f, 2.6f, 8, 0xD0F27DB4); scraps(e.at(), 16, 0.2, 0.26f); Fx.p("status_mark").at(e.at().add(0, 1.1, 0)).follow(e.on()).vel(0, 0.05, 0).size(0.9f, 0.7f).color(-1).glow().life(18).spawn(); });
		Looks.onFx("zefka.tied", e -> {
			UnitView a = e.on(); if (a == null) return; Fx.ring("ring_double", e.at(), 0.4f, 2, 10, 0xD0A6C938); scraps(e.at().add(0, a.height * 0.7, 0), 8, 0.12, 0.2f);
			// the line winds itself around the friend's waist
			Fx.paint(12, (d, t) -> { Vec3 c = a.at(World.partial).add(0, a.height * 0.6, 0), last = null; double r = 1.3 - t * 0.75; for (int i = 0; i <= 20; i++) { double w = i / 20.0 * 11 + t * 9; Vec3 p = c.add(Math.cos(w) * r, i * 0.03 - 0.3, Math.sin(w) * r); if (last != null && i / 20.0 < t * 2.2) line(d, last, p, 0, 0, 0); last = p; } });
		});
		Looks.onFx("zefka.yank", e -> yank(e.on(), e.at()));
		Looks.onFx("zefka.cling", e -> { UnitView u = e.on(); if (u == null) return; Fx.ring("ring_double", e.at(), 0.4f, 1.9f, 10, 0xD0EDDFBF); dust(e.at(), 8, 0.14f); Fx.p("shield").at(u.at(1).add(0, u.height * 0.6, 0)).follow(u).size(1.5f, 2.1f).color(0xE0EDDFBF, 0x00EDDFBF).glow().life(12).spawn(); Fx.p("heart").at(u.at(1).add(0, u.height + 0.3, 0)).follow(u).vel(0, 0.05, 0).size(0.45f, 0.3f).color(PINK).glow().life(16).spawn(); });
		Looks.onFx("zefka.crash", e -> {
			Vec3 at = e.at(); Fx.shake(at, 0.7f); flash(at.add(0, 0.5, 0), 2.2f, 0xE0FFF0D0); Fx.ring("ring_double", at, 0.5f, e.a() * 1.15f, 10, 0xF0FFE6C0); Fx.mark("crack", at, 1.7f, Fx.random.nextFloat() * 360, 70, 0xC0241E2C); dust(at, 18, 0.26f);
			Fx.p("dot").at(at.add(0, 0.3, 0)).vel(0, 0.3, 0).jitter(0.24).gravity(0.045).collide().size(0.26f, 0.16f).color(STONE, 0xFF7C7873).cutout().fade(0, 0.15f).randomRoll().spin(17).life(24, 12).spawn(11); scraps(at.add(0, 1, 0), 8, 0.2, 0.22f);
		});
		Looks.onFx("zefka.gust", ZefkaLooks::gust);
		Looks.onFx("zefka.snap", e -> {
			Vec3 at = e.at(); Fx.shake(at, 0.5f); flash(at, 2.4f, 0xF0FFFFFF); burst(at, 0.3f, 3.4f, 10, 0xE0F27DB4); burst(at, 0.2f, 2, 8, 0xE0A6C938); scraps(at, 26, 0.32, 0.3f); Fx.ring("ring_double", e.on() == null ? at : e.on().at(1), 0.5f, 3, 12, 0xC0EDDFBF);
			for (int k = 0; k < 2; k++) { double way = k == 0 ? 0.16 : -0.16; int turn = k * 180; Fx.paint(16, (d, t) -> { Vec3 last = null; for (int i = 0; i <= 14; i++) { double w = i * 0.55 + turn + t * 8, r = 0.05 + i * 0.022; Vec3 p = at.add(Math.cos(w) * r, way * (i + t * 9) * 0.8 - t * t * 0.7, Math.sin(w) * r); if (last != null && i / 14.0 > t * 1.1 - 0.1) line(d, last, p, 0, 0, 0); last = p; } }); }
		});
		Looks.onFx("zefka.swoop", e -> { UnitView u = e.on(); if (u == null) return; Vec3 at = u.socket("chest"); burst(at, 0.4f, 2.4f, 8, 0xD0EDDFBF); scraps(at, 8, 0.14, 0.2f); Fx.p("streak").at(at).spread(1.3).vel(u.velocity().scale(0.4)).stretch(3).size(0.09f, 0.04f).color(0xC0FFFFFF).glow().life(8, 3).spawn(7); });
		Looks.onFx("zefka.stamp", ZefkaLooks::stamped);
		Looks.onFx("zefka.home", e -> { boolean foe = e.on() != null && e.on().enemy(); int c = foe ? 0x70FF7A6A : 0x70F27DB4; flash(e.at(), 1.4f, 0xD0FFFFFF); Vec3 a = e.at(), b = e.dir().add(0, 0.8, 0); Fx.paint(Math.max(4, (int) e.a()), (d, t) -> d.beam(Mat.GLOW, "beam_soft", a.lerp(b, t), b, 0.3f, 0.9f, 1, 0, Draw.alpha(c, 0.4f), c)); Fx.ring("ring_dashed", e.dir(), 2.4f, 0.6f, Math.max(4, (int) e.a()), c | 0xC0000000); });
		Looks.onFx("zefka.back", e -> { UnitView u = e.on(); Fx.ring("ring_double", e.at(), 0.4f, 2.4f, 11, 0xD0F27DB4); dust(e.at(), 9, 0.15f); scraps(e.at().add(0, 1.6, 0), 14, 0.18, 0.24f); if (u != null) Fx.p("heart").at(e.at().add(0, 1.5, 0)).follow(u).vel(0, 0.07, 0).jitter(0.07).size(0.42f, 0.2f).color(PINK, FUCHSIA).glow().life(20, 8).spawn(6); });
		Looks.onFx("zefka.clunk", e -> { Fx.p("spark").at(e.at()).jitter(0.13).stretch(2).size(0.09f, 0).color(0xFFFFF4DC, STONE).glow().life(5, 3).spawn(4); Fx.p("dot").at(e.at()).jitter(0.09).gravity(0.04).size(0.11f, 0.07f).color(STONE, 0xFF7C7873).cutout().life(9, 4).spawn(2); });
	}

	// ---------------------------------------------------------------- building blocks

	/** Snippets that flutter down. */
	static void scraps(Vec3 at, int n, double speed, float size) {
		for (int i = 0; i < n; i++) { float sway = Fx.random.nextFloat() * 6; Fx.p("paper").frames(4).at(at).spread(0.12).jitter(speed).gravity(0.012).drag(0.09).size(size, size * 0.6f).color(PAPERS[Fx.random.nextInt(PAPERS.length)]).cutout().fade(0, 0).randomRoll().spin(Fx.random.nextFloat() * 26 - 13).life(14, 14).each(p -> p.speed(p.speed().add(Math.sin(p.age() * 0.55 + sway) * 0.008, 0, Math.cos(p.age() * 0.5 + sway) * 0.008))).spawn(); }
	}

	private static void flash(Vec3 at, float size, int color) { Fx.p("flash").at(at).size(size * 0.7f, size).color(color).glow().randomRoll().life(4).spawn(); }

	/** A ring in the air, turned to the viewer. */
	private static void burst(Vec3 at, float from, float to, int ticks, int color) { Fx.paint(ticks, (d, t) -> d.sprite(Mat.GLOW, "ring", at, 2 * (from + (to - from) * (1 - (1 - t) * (1 - t))), 0, Draw.alpha(color, 1 - t * t))); }

	private static void dust(Vec3 at, int n, float speed) { Fx.p("dust").frames(4).at(at.add(0, 0.12, 0)).each(p -> { if (p.age() == 1) { Vec3 f = Fx.flat(speed); p.speed(new Vec3(f.x, 0.03, f.z)); } }).drag(0.14).size(0.45f, 0.85f).color(0xC0D8CBB0, 0x50B8A890).life(12, 6).spawn(n); }

	private static float yaw(Vec3 v) { return (float) Math.toDegrees(Math.atan2(-v.x, v.z)); }
	private static float pitch(Vec3 v) { return (float) -Math.toDegrees(Math.atan2(v.y, Math.hypot(v.x, v.z))); }
	private static int paint(ProjectileView p) { return Draw.mix(LIME, FUCHSIA, p.data / 70f); }

	// ---------------------------------------------------------------- the weapon

	/** Small quick lime stars from below, a big slow fuchsia one from the top. */
	private static final class Cutout implements ProjectileLook {
		@Override public void start(ProjectileView p) { float k = p.data / 100f; flash(p.pos, 0.35f + 0.7f * k, Draw.alpha(paint(p) | 0xFF000000, 0.8f)); scraps(p.pos, k > 0.55f ? 6 : 1, 0.1, 0.1f + 0.1f * k); if (k > 0.55f) { Vec3 at = p.pos; burst(at, 0.2f, 1.1f, 6, 0xB0F27DB4); } }
		@Override public void draw(ProjectileView p, Draw d, float pt) {
			float k = p.data / 100f, t = p.age + pt; Vec3 at = p.at(pt), tail = p.age < 1 ? p.vel.scale(0.4 * pt) : p.vel.scale(0.5 + 0.9 * k); int c = paint(p);
			d.beam(Mat.GLOW, "streak", at.subtract(tail), at, 0.03f, 0.16f + 0.24f * k, 1, 0, c & 0xFFFFFF, Draw.alpha(c, 0.75f)); if (k > 0.3f) d.beam(Mat.GLOW, "streak", at.subtract(tail.scale(0.6)), at, 0.02f, 0.05f + 0.09f * k, 1, 0, 0x00FFFFFF, 0xD0FFFFFF);
			d.mesh("zefka_wycinanka", at, yaw(p.vel), pitch(p.vel), t * 47, p.size);
		}
		@Override public void end(ProjectileView p, Vec3 at, int how) {
			if (how == 0) { scraps(at, 2, 0.05, 0.14f); return; } float k = p.data / 100f, size = p.size, y = yaw(p.vel), x = pitch(p.vel); int c = paint(p); Vec3 mid = at.subtract(p.dir().scale(0.1));
			flash(at, 0.5f + 0.9f * k, 0xD0FFF4E8); scraps(at, k > 0.55f ? 11 : 3, 0.08 + 0.1 * k, 0.13f + 0.09f * k); if (k > 0.55f) { burst(at, 0.2f, 1.5f, 8, Draw.alpha(c, 0.9f)); if (how == 1) Fx.shake(at, 0.12f); }
			// the cut-out unfolds on what it hit; on a wall it stays there for a moment
			float roll = Fx.random.nextFloat() * 90; int stay = how == 2 ? 26 : 6; Fx.paint(stay, (d, t) -> { float grow = Math.min(1, t * stay / 4), out = Math.min(1, (1 - t) * stay / 5); d.mesh("zefka_wycinanka", null, 0, mid, y, x, roll, size * (0.9f + 0.7f * grow), Math.round(255 * out) << 24 | 0xFFFFFF, 0); });
		}
	}

	private static final class Stamp implements ProjectileLook {
		@Override public void start(ProjectileView p) { burst(p.pos, 0.3f, 1.8f, 7, 0xD0F27DB4); scraps(p.pos, 5, 0.12, 0.22f); }
		@Override public void tick(ProjectileView p) { if ((p.age & 1) == 0) scraps(p.pos, 1, 0.05, 0.2f); }
		@Override public void draw(ProjectileView p, Draw d, float pt) { float t = p.age + pt; Vec3 at = p.at(pt); d.beam(Mat.GLOW, "streak", at.subtract(p.vel.scale(1.6)), at, 0.1f, 0.9f, 1, 0, 0x00F27DB4, 0x80F27DB4); d.mesh("zefka_wycinanka_duza", "idle", t / 20, at, yaw(p.vel) + t * 13, (float) Math.sin(t * 0.35) * 14, (float) Math.cos(t * 0.3) * 10, Math.min(1, 0.35f + t * 0.12f), -1, 0); }
	}

	/** The pattern is printed on the pavement. */
	private static void stamped(FxEvent e) {
		Vec3 at = e.at(); float turn = Fx.random.nextFloat() * 360; Fx.shake(at, 0.55f); flash(at.add(0, 0.5, 0), 2.4f, 0xE0FFF0F8); Fx.ring("ring_double", at, 0.4f, e.a() * 1.2f, 10, 0xF0F27DB4); dust(at, 10, 0.2f); scraps(at.add(0, 0.4, 0), 16, 0.24, 0.28f);
		Fx.paint(46, (d, t) -> { float press = t < 0.07f ? 1.25f - t * 3.5f : 1, out = Math.min(1, (1 - t) * 3); d.mesh("zefka_wycinanka_duza", null, 0, at.add(0, 0.06, 0), turn, 0, 0, press * 1.7f, Math.round(235 * out) << 24 | 0xFFFFFF, 0); });
	}

	private static final class StampMark implements ZoneLook {
		@Override public void draw(ZoneView z, Draw d, float pt) { float t = z.progress(pt); int c = z.enemy() ? 0xE0FF6A5A : 0xD0F27DB4; d.ground(Mat.SOFT, "shadow", z.at(pt), z.radius * (0.35f + 0.65f * t), 0, 0x90201028); d.ground(Mat.GLOW, "ring_dashed", z.at(pt), z.radius, z.time(pt) * 5, Draw.alpha(c, Math.min(1, t * 6))); d.ground(Mat.GLOW, "ring", z.at(pt), z.radius * (1.6f - 0.6f * t), 0, Draw.alpha(c, t * 0.8f)); }
	}

	// ---------------------------------------------------------------- abilities

	/** Under the friend who carries her: he hardly touches the ground. */
	private static final class Lift implements ZoneLook {
		@Override public void tick(ZoneView z) { UnitView u = World.unit((int) z.a); if (u != null && z.age % 3 == 0) Fx.p("feather").at(u.pos.add(Fx.flat(0.6))).vel(0, 0.05, 0).size(0.24f, 0.1f).color(CREAM, LIME).randomRoll().spin(6).fade(0.2f, 0.4f).life(12, 6).spawn(); }
		@Override public void draw(ZoneView z, Draw d, float pt) { UnitView u = World.unit((int) z.a); if (u == null) return; float a = Math.min(1, z.time(pt) / 5) * Math.min(1, (z.ticks - z.time(pt)) / 8); d.ground(Mat.GLOW, "ring_dashed", u.at(pt), 1.05f, z.time(pt) * 3, Draw.alpha(z.enemy() ? 0xB0FF7A6A : 0xB0A6C938, a)); }
	}

	/** Way and landing place of the stone. z.a = unit, z.b = ticks before he lets go */
	private static final class Leap implements ZoneLook {
		@Override public void start(ZoneView z) { UnitView u = World.unit((int) z.a); z.state = u == null ? z.pos : u.pos; }
		@Override public void draw(ZoneView z, Draw d, float pt) {
			float t = z.progress(pt), wait = z.b / z.ticks, gone = Math.max(0, (t - wait) / (1 - wait)); int c = z.enemy() ? 0xF0FF6A5A : 0xE0FFE0A8; Vec3 at = z.at(pt);
			arc(d, (Vec3) z.state, at, gone, z.time(pt), c); d.ground(Mat.SOFT, "shadow", at, 0.5f + 1.4f * t, 0, 0xA0181420); d.ground(Mat.GLOW, "ring_dashed", at, z.radius, z.time(pt) * 3, c); d.ground(Mat.GLOW, "circle", at, z.radius * t, 0, Draw.alpha(c, 0.45f));
		}
		@Override public void tick(ZoneView z) { UnitView u = World.unit((int) z.a); if (u != null && z.age > z.b) { Fx.p("puff").frames(4).at(u.pos.add(0, 0.5, 0)).size(0.5f, 0.2f).color(0xB0EDDFBF, 0x40EDDFBF).life(9).spawn(); scraps(u.pos.add(0, 0.9, 0), 1, 0.04, 0.16f); } }
	}

	private static final class Flap implements ZoneLook {
		@Override public void draw(ZoneView z, Draw d, float pt) { UnitView u = World.unit((int) z.a); Vec3 at = u == null ? z.at(pt) : u.at(pt); float t = z.progress(pt), turn = (u == null ? z.yaw : u.yawAt(pt)) + 180; int c = z.enemy() ? 0xFFFF6A5A : 0xFFFFE0F0; d.ground(Mat.GLOW, "aim_cone_60", at, z.radius, turn, Draw.alpha(c, 0.75f)); d.ground(Mat.GLOW, "aim_cone_60", at, z.radius * t, turn, Draw.alpha(c, 0.5f)); }
	}

	/** One big sheet of wind: three bent fronts racing over the ground, snippets and dust in between. */
	private static void gust(FxEvent e) {
		Vec3 f = e.dir(), r = new Vec3(-f.z, 0, f.x), at = e.at(); double high = Math.max(1, e.b()); Fx.shake(at, 0.3f);
		for (int k = 0; k < 3; k++) { int late = k * 2; float base = 0.5f + k * 0.75f; int c = k == 1 ? 0xD0F27DB4 : 0xE0FFF6EA; Fx.paint(9 + late, (d, t0) -> {
			float t = (t0 * (9 + late) - late) / 9; if (t <= 0) return; double dist = 1 + 7.4 * (1 - (1 - t) * (1 - t)); Vec3 last = null; int n = 14;
			for (int i = 0; i <= n; i++) { double a = Math.toRadians(-35 + 70.0 * i / n), edge = Math.abs(i / (double) n - 0.5) * 2; Vec3 p = at.add(f.scale(Math.cos(a) * dist)).add(r.scale(Math.sin(a) * dist)).add(0, base + (1 - t) * high * 0.35 + Math.sin(i * 1.3 + t * 9) * 0.12, 0); if (last != null) d.beam(Mat.GLOW, "streak", last, p, (float) (0.5 * (1.15 - edge)) * (1 - t * 0.5f), 1, 0, Draw.alpha(c, (1 - t * t) * (float) (1.05 - edge))); last = p; }
		}); }
		for (int i = 0; i < 16; i++) { double a = Math.toRadians(Fx.random.nextDouble() * 64 - 32), s = 0.4 + Fx.random.nextDouble() * 0.5; Vec3 way = f.scale(Math.cos(a)).add(r.scale(Math.sin(a))); Vec3 p = at.add(way.scale(0.8)).add(0, 0.3 + Fx.random.nextDouble() * high, 0); Fx.p(i % 4 == 3 ? "feather" : "paper").frames(i % 4 == 3 ? 1 : 4).at(p).vel(way.scale(s).add(0, 0.05, 0)).drag(0.07).gravity(0.006).size(0.26f, 0.14f).color(PAPERS[i % PAPERS.length]).cutout().randomRoll().spin(23).fade(0, 0).life(13, 7).spawn(); if (i % 2 == 0) Fx.p("dust").frames(4).at(at.add(way.scale(1.2)).add(0, 0.15, 0)).vel(way.scale(s * 0.9)).drag(0.1).size(0.5f, 0.9f).color(0xA0D8CBB0, 0x30B8A890).life(11, 5).spawn(); }
	}

	/** Reeled in from far away: he comes flying on his string. */
	private static void yank(UnitView u, Vec3 from) {
		NkModel m = Models.get("zefka"); if (u == null || m == null) return; int ticks = 8; state(u).noStone = World.tick + ticks; Pose p = new Pose(m); p.show("kite", false); dust(from, 7, 0.14f); long[] last = {System.nanoTime()};
		Fx.paint(ticks, (d, t) -> {
			Vec3 to = u.at(World.partial), at = from.lerp(to, t * (0.4 + 0.6 * t)).add(0, 4 * t * (1 - t) * (0.6 + from.distanceTo(to) * 0.12), 0); long now = System.nanoTime(); p.clear(); if (m.clips.containsKey("gruda_fly")) Animator.sampleClip(p, m.clips.get("gruda_fly"), t * ticks / 20f);
			p.build(at, yaw(to.subtract(from)), 0, 0, 1, Math.min(0.05f, (now - last[0]) / 1e9f)); last[0] = now; d.submit(p, at, -1, d.light(at.add(0, 0.6, 0)), OverlayTexture.NO_OVERLAY); line(d, at.add(0, 0.9, 0), u.socket("line_top"), 0.1, 0, 0);
		});
		Fx.later(ticks, () -> { dust(u.pos, 8, 0.14f); Fx.ring("ring", u.pos, 0.3f, 1.4f, 7, 0xB0EDDFBF); });
	}
}
