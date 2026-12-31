package niskowoda.client.hero.pomalu;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Fx;
import niskowoda.client.fx.FxEvent;
import niskowoda.client.fx.Looks;
import niskowoda.client.fx.Mat;
import niskowoda.client.fx.ProjectileLook;
import niskowoda.client.fx.ZoneLook;
import niskowoda.client.world.ProjectileView;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import niskowoda.client.world.ZoneView;
import niskowoda.core.UnitKind;
import org.joml.Quaternionf;

/** A borrowed block and its debt: the hole that glows, the arrows that show the way home, the block out there and on its way back. */
final class LoanLooks {
	private LoanLooks() {}

	static final int BONE = 0xFFF6E8C0, WARM = 0xFFFFA468, HOT = 0xFFFFF6A0;
	private static final double LANE = 1.35;
	private static final Quaternionf Q = new Quaternionf();

	static void register() {
		Looks.onZone("pomalu.dziura", new Hole()); Looks.onZone("pomalu.blok", new Lying()); Looks.onProjectile("pomalu.rzut", new Thrown()); Looks.onProjectile("pomalu.zwrot", new Returning());
		Looks.onFx("pomalu.wyrywa", LoanLooks::ripOut); Looks.onFx("pomalu.wraca", LoanLooks::home);
		Looks.onFx("pomalu.trafia", e -> {
			BlockState s = Turf.state(e.a()); Vec3 way = e.dir().lengthSqr() < 1e-6 ? Vec3.ZERO : e.dir().normalize(); flash(e.at(), 1.3f); Turf.crumbs(s, e.at(), way.scale(0.1), 12, 0.2, 0.2, 0.26f, 0.35); puffs(s, e.at(), 6, 0.12); streaks(e.at(), way, 7); Fx.shake(e.at(), 0.3f);
			Fx.paint(5, (d, t) -> d.sprite(Mat.GLOW, "ring", e.at(), 0.7f + 1.5f * t, 0, Draw.alpha(BONE, (1 - t) * 0.9f)));
		});
		Looks.onFx("pomalu.zahacza", e -> {
			BlockState s = Turf.state(e.a()); Vec3 way = e.dir().lengthSqr() < 1e-6 ? Vec3.ZERO : e.dir().normalize(); flash(e.at(), 1.1f); Turf.crumbs(s, e.at(), way.scale(0.16), 8, 0.14, 0.18, 0.2f, 0.3); streaks(e.at(), way, 9); Fx.shake(e.at(), 0.22f);
			Fx.paint(6, (d, t) -> d.beam(Mat.GLOW, "slash", e.at().subtract(way.scale(1.3)), e.at().add(way.scale(1.5)), 1.5f * (1 - t * 0.6f), 1, 0, Draw.alpha(BONE, 1 - t * t)));
		});
		Looks.onFx("pomalu.rozprysk", e -> { BlockState s = Turf.state(e.b()); Fx.ring("ring", e.at(), 0.4f, e.a(), 9, 0xE0FFD8D0); Turf.crumbs(s, e.at(), Vec3.ZERO, 16, 0.3, 0.16, 0.24f, 0.4); Fx.p("splash").frames(4).at(e.at()).spread(0.6).vel(0, 0.06, 0).jitter(0.1).size(0.6f, 1).color(0xD0FFE8E0, 0x40E8C0C0).life(9, 4).spawn(6); });
		Looks.onFx("pomalu.kruszy", e -> { BlockState s = Turf.state(e.a()); Turf.crumbs(s, e.at(), Vec3.ZERO, 18, 0.15, 0.2, 0.28f, 0.4); puffs(s, e.at(), 8, 0.1); flash(e.at(), 0.9f); Fx.p("spark").at(e.at()).jitter(0.2).gravity(0.02).size(0.2f, 0).stretch(2).color(BONE, WARM).glow().life(9, 4).spawn(6); });
	}

	static void flash(Vec3 at, float size) { Fx.p("flash").at(at).size(size * 0.8f, size * 1.6f).color(0xF0FFF8E0).add().life(4).spawn(); }
	static void puffs(BlockState s, Vec3 at, int n, double speed) { Fx.p("puff").frames(4).at(at).spread(0.3).jitter(speed).drag(0.12).size(0.45f, 0.95f).color(Turf.tint(s, 190), Turf.tint(s, 60)).life(12, 6).randomRoll().spawn(n); }
	static void streaks(Vec3 at, Vec3 way, int n) { Fx.p("streak").at(at).spread(0.35).vel(way.scale(0.34)).jitter(0.16).stretch(1.7f).size(0.15f, 0.03f).color(0xFFFFFBEA, 0x40F6E8C0).glow().life(7, 3).spawn(n); }

	/** The real block this debt is about. */
	static BlockState block(int mark) { ZoneView z = World.zones.get(mark); return Turf.state(z == null ? 0 : z.a); }
	static int tone(boolean foe) { return foe ? WARM : BONE; }

	/**
	 * Arrows on the ground from the block to its hole.
	 * @param lit share of the arrows, counted from the block, that shine: a clock while the block lies there
	 */
	static void way(Draw d, Vec3 from, Vec3 hole, float lit, float run, int color, float weak, float size) {
		Vec3 v = new Vec3(hole.x - from.x, 0, hole.z - from.z); double len = v.length(); if (len < 1.4) return; v = v.scale(1 / len); float yaw = yaw(v); double step = 1.05, shift = (run - Math.floor(run)) * step; int n = (int) ((len - 0.9) / step);
		for (int i = 0; i <= n; i++) {
			double at = 0.7 + i * step + shift; if (at > len - 0.75) break; float share = (float) (at / len), a = share <= lit ? 1 : weak; if (at < 1.1) a *= 0.6f;
			d.strip(Mat.GLOW, "pomalu_slad", from.lerp(hole, share).add(v.scale(-size / 2)), yaw, size, size, Draw.alpha(color, a));
		}
	}

	static float yaw(Vec3 v) { return (float) Math.toDegrees(Math.atan2(-v.x, v.z)); }

	/** Is an enemy of the owner standing where this block will fly? */
	private static boolean crossed(ZoneView z, Vec3 hole) {
		Vec3 a = z.pos, v = new Vec3(hole.x - a.x, 0, hole.z - a.z); double len = v.length(); if (len < 1) return false; v = v.scale(1 / len);
		for (UnitView u : World.all()) { if (u.team == z.team || u.dead() || u.kind != UnitKind.HERO && u.kind != UnitKind.MINION && u.kind != UnitKind.NEUTRAL) continue; Vec3 p = u.pos.subtract(a); double s = p.x * v.x + p.z * v.z; if (s < 0 || s > len || Math.abs(p.x * v.z - p.z * v.x) > LANE + u.width / 2 - 0.4) continue; double y = a.y + (hole.y - a.y) * s / len; if (y > u.pos.y - 1.4 && y < u.pos.y + u.height) return true; }
		return false;
	}

	// ---------------------------------------------------------------- the hole

	/** a = block, b = 0 in the paw, 1 out, 2 on its way home */
	private static final class Hole implements ZoneLook {
		@Override public void start(ZoneView z) { z.state = new float[]{0}; }
		@Override public void tick(ZoneView z) {
			float[] s = (float[]) z.state; s[0] = z.b >= 2 ? s[0] + 1 : 0; if (z.b < 2 || World.tick % 2 != 0) return; BlockState b = Turf.state(z.a);
			Fx.p("dust").frames(4).at(z.pos.add(Fx.flat(0.6)).add(0, 0.05, 0)).vel(0, 0.07, 0).size(0.24f, 0.4f).color(Turf.tint(b, 200), Turf.tint(b, 40)).life(8, 4).spawn();
		}
		@Override public void draw(ZoneView z, Draw d, float pt) {
			if (z.pos.distanceToSqr(d.cam) > 70 * 70) return; float t = World.tick + pt, called = ((float[]) z.state)[0]; Vec3 at = z.pos; int c = tone(z.enemy());
			if (z.b < 1) { d.ground(Mat.GLOW, "pomalu_dziura", at, 0.78f, 0, Draw.alpha(c, 0.3f)); return; }
			if (z.b < 2) { d.ground(Mat.GLOW, "pomalu_dziura", at, 0.78f, 0, Draw.alpha(c, 0.62f + 0.18f * (float) Math.sin(t * 0.2))); return; }
			float in = Math.min(1, called / 4), beat = (t * 0.16f) % 1; d.ground(Mat.GLOW, "pomalu_dziura", at, 0.78f + 0.12f * in, 0, c); d.ground(Mat.GLOW, "pomalu_dziura", at, 1.9f - 1.1f * beat, 0, Draw.alpha(c, beat * 0.8f * in));
			d.beam(Mat.GLOW, "beam_soft", at.add(0, -0.4, 0), at.add(0, 1.9 * in, 0), 0.95f, 0.75f, 1, 0, Draw.alpha(c, 0.55f), c & 0xFFFFFF);
		}
		@Override public void end(ZoneView z) {
			BlockState s = Turf.state(z.a); Vec3 at = z.pos; int c = tone(z.enemy()); if (z.b < 2) { puffs(s, at.add(0, 0.2, 0), 2, 0.04); return; }
			Fx.paint(9, (d, t) -> d.ground(Mat.GLOW, "pomalu_dziura", at, 0.78f + 1.5f * (1 - (1 - t) * (1 - t)), 0, Draw.alpha(c, (1 - t) * (1 - t))));
		}
	}

	// ---------------------------------------------------------------- lies and waits

	private static final class Rest { float wake = -1; boolean hot; float lean; }

	/** a = its hole, b = height it still falls; below zero = minus the ticks until it starts. */
	private static final class Lying implements ZoneLook {
		@Override public void start(ZoneView z) { Rest r = new Rest(); r.lean = (z.id * 37 % 17 - 8) * 1.2f; z.state = r; }
		@Override public void tick(ZoneView z) {
			Rest r = (Rest) z.state; ZoneView hole = World.zones.get((int) z.a); BlockState s = block((int) z.a); if (z.b < 0 && r.wake < 0) { r.wake = z.age; puffs(s, z.pos, 3, 0.06); }
			float fall = z.b > 0 ? (float) Math.sqrt(z.b / 0.05f) : 0; if (z.age == (int) fall + 1) { Turf.crumbs(s, z.pos, Vec3.ZERO, 6, 0.1, 0.12, 0.18f, 0.4); puffs(s, z.pos.add(0, -0.2, 0), 4, 0.09); Fx.shake(z.pos, 0.12f); }
			r.hot = z.owner == World.selfId && hole != null && crossed(z, hole.pos); if (r.hot) PomaluClient.hot();
		}
		@Override public void draw(ZoneView z, Draw d, float pt) {
			Rest r = (Rest) z.state; ZoneView hole = World.zones.get((int) z.a); float t = z.time(pt), y = z.b > 0 ? Math.max(0, z.b - 0.05f * t * t) : 0, wake = r.wake < 0 ? 0 : Math.min(1, (t - r.wake) / Math.max(1, -z.b)); BlockState s = block((int) z.a);
			float shake = wake > 0 ? 6 * (float) Math.sin(t * 2.6) : 0, hop = t < 14 && y == 0 ? 0 : 0; Q.rotationYXZ((z.id * 53 % 90) * 0.0174f, (r.lean + shake) * 0.0174f, (shake - r.lean * 0.7f) * 0.0174f); Vec3 at = z.at(pt).add(0, y + hop + 0.12 + 0.5 * wake * wake, 0);
			d.block(s, at, Q, 0.96f, 63, d.light(at.add(0, 0.7, 0)), -1); if (hole == null) return; int c = tone(z.enemy());
			// the arrows light up one after another: when the last one shines, it goes home by itself
			if (wake > 0) way(d, z.at(pt), hole.pos, 1, t * 0.35f, c, 1, 1.05f); else way(d, z.at(pt), hole.pos, t / 80, 0, r.hot ? HOT : c, r.hot ? 0.75f : 0.28f, r.hot ? 1.1f : 0.8f);
		}
	}

	// ---------------------------------------------------------------- in the air

	private static final class Trail { final List<Vec3> way = new ArrayList<>(); void add(Vec3 p, int max) { way.add(p); if (way.size() > max) way.removeFirst(); } }

	private static final class Thrown implements ProjectileLook {
		@Override public void start(ProjectileView p) { p.state = new Trail(); ((Trail) p.state).add(p.pos, 7); }
		@Override public void tick(ProjectileView p) { ((Trail) p.state).add(p.pos, 7); BlockState s = block(p.data); if (p.age % 2 == 0) Fx.p("dust").frames(4).at(p.prev).spread(0.35).vel(p.vel.scale(0.12)).gravity(0.012).size(0.3f, 0.5f).color(Turf.tint(s, 210), Turf.tint(s, 50)).life(9, 5).spawn(); }
		@Override public void draw(ProjectileView p, Draw d, float pt) {
			Vec3 at = p.at(pt); BlockState s = block(p.data); float t = p.age + pt; Q.identity().rotateY((float) Math.toRadians(180 - yaw(p.vel))).rotateX(-t * 0.42f).rotateY(t * 0.09f); d.block(s, at, Q, 0.92f, 63, d.light(at), -1);
			tail(d, (Trail) p.state, at, 0.85f, Turf.tint(s, 150)); if (p.age < 3) d.sprite(Mat.ADD, "flash", at, 1.4f - t * 0.3f, 0, 0x90FFF4D8);
		}
	}

	static void tail(Draw d, Trail t, Vec3 now, float width, int color) { List<Vec3> l = new ArrayList<>(t.way); if (l.isEmpty() || l.getLast().distanceToSqr(now) > 0.01) l.add(now); d.ribbon(Mat.GLOW, "beam_soft", l, width, color & 0xFFFFFF, color); }

	/** The block that nobody can stop: it skims home over the ground in a wake of dust. */
	private static final class Returning implements ProjectileLook {
		@Override public void start(ProjectileView p) { p.state = new Trail(); ((Trail) p.state).add(p.pos, 10); }
		@Override public void tick(ProjectileView p) {
			((Trail) p.state).add(p.pos, 10); BlockState s = block(p.data); Vec3 back = p.vel.scale(0.15), low = p.pos.add(0, -0.75, 0);
			Fx.p("dust").frames(4).at(low).spread(0.4).vel(back.add(0, 0.05, 0)).drag(0.08).size(0.5f, 1).color(Turf.tint(s, 200), Turf.tint(s, 40)).life(12, 6).spawn(2); if (p.age % 2 == 0) Turf.crumbs(s, p.pos, p.vel.scale(0.18), 1, 0.05, 0.08, 0.16f, 0.35);
			Fx.p("streak").at(p.pos).spread(0.6).vel(p.vel.scale(0.55)).stretch(1.4f).size(0.09f, 0.03f).color(0xC0FFFBEA, 0x20F6E8C0).glow().life(6).spawn(1);
		}
		@Override public void draw(ProjectileView p, Draw d, float pt) {
			Vec3 at = p.at(pt), dir = p.dir(); BlockState s = block(p.data); UnitView src = p.source(); int c = tone(src != null && src.enemy()); float t = p.age + pt, heading = yaw(p.vel);
			Q.identity().rotateY((float) Math.toRadians(180 - heading)).rotateX(-0.22f).rotateY(t * 0.5f); d.block(s, at, Q, 0.96f, 63, d.light(at), -1);
			tail(d, (Trail) p.state, at, 1.25f, Draw.alpha(c, 0.75f)); d.beam(Mat.GLOW, "beam_core", at.subtract(dir.scale(2.6)), at, 0.02f, 0.28f, 1, 0, c & 0xFFFFFF, Draw.alpha(0xFFFFFBEA, 0.7f));
			// a bow wave in front of it
			Vec3 nose = at.add(dir.scale(0.75)), side = new Vec3(-dir.z, 0, dir.x); for (int i = -1; i <= 1; i += 2) d.beam(Mat.GLOW, "streak", nose, at.add(side.scale(i * 0.95)).subtract(dir.scale(1.1)), 0.16f, 0.05f, 1, 0, Draw.alpha(c, 0.9f), c & 0xFFFFFF);
			ZoneView hole = World.zones.get(p.data); if (hole == null) return; UnitView via = p.homing == 0 ? null : World.unit(p.homing);
			if (via == null) way(d, at.add(0, -1, 0), hole.pos, 1, t * 0.35f, c, 1, 1.05f); else { way(d, at.add(0, -1, 0), via.at(pt), 1, t * 0.35f, HOT, 1, 1); way(d, via.at(pt), hole.pos, 1, t * 0.35f, c, 1, 0.8f); }
		}
	}

	/** Riding: nothing else shows this way, so the hero's own drawing asks for it. */
	static void rideWay(Draw d, UnitView u, float pt) {
		for (ZoneView z : World.zones.values()) if (z.owner == u.id && z.b >= 2 && z.kind.equals("pomalu.dziura") && !flies(z.id)) { way(d, u.at(pt), z.pos, 1, (World.tick + pt) * 0.35f, tone(u.enemy()), 1, 1.05f); return; }
	}
	private static boolean flies(int mark) { for (ProjectileView p : World.projectiles.values()) if (p.data == mark && p.kind.equals("pomalu.zwrot")) return true; for (ZoneView z : World.zones.values()) if (z.kind.equals("pomalu.blok") && (int) z.a == mark) return true; return false; }

	// ---------------------------------------------------------------- out of the ground, into the ground

	/** a = block, b = 1 when it goes to the paw */
	private static void ripOut(FxEvent e) {
		BlockState s = Turf.state(e.a()); Vec3 at = e.at(); Turf.crumbs(s, at, Vec3.ZERO, 7, 0.1, 0.2, 0.2f, 0.4); Fx.p("dust").frames(4).at(at.add(0, 0.1, 0)).spread(0.4).vel(0, 0.06, 0).jitter(0.05).size(0.45f, 0.8f).color(Turf.tint(s, 210), Turf.tint(s, 50)).life(11, 5).spawn(5); Fx.shake(at, 0.14f);
		UnitView u = e.on(); if (u == null || e.b() < 1) return; Vec3 from = at.add(0, -0.5, 0);
		Fx.paint(7, (d, t) -> { Vec3 to = u.socket("muzzle"), p = from.lerp(to, t * t * (3 - 2 * t)).add(0, 1.6 * 4 * t * (1 - t) * 0.6, 0); Q.rotationYXZ(t * 3, t * 2.4f, 0); d.block(s, p, Q, 0.96f - 0.25f * t, 63, d.light(p), -1); });
	}

	/** It hangs above its hole for a blink, slams in, and the debt is paid. */
	private static void home(FxEvent e) {
		BlockState s = Turf.state(e.a()); Vec3 at = e.at(); UnitView u = e.on();
		Fx.paint(5, (d, t) -> { float k = Math.min(1, t * 2.2f); d.block(s, at.add(0, 0.55 - 1.05 * k * k, 0), Q.rotationY((1 - k) * 0.9f), 0.998f, 63, d.light(at.add(0, 0.5, 0)), -1); });
		Fx.later(2, () -> {
			Turf.crumbs(s, at.add(0, 0.1, 0), Vec3.ZERO, 7, 0.12, 0.2, 0.17f, 0.5); Fx.shake(at, 0.22f);
			for (int i = 0; i < 12; i++) { double a = i * Math.PI / 6; Vec3 o = new Vec3(Math.cos(a), 0, Math.sin(a)); Fx.p("dust").frames(4).at(at.add(o.scale(0.55)).add(0, 0.1, 0)).vel(o.scale(0.16).add(0, 0.02, 0)).drag(0.16).size(0.35f, 0.7f).color(Turf.tint(s, 210), Turf.tint(s, 40)).life(10, 4).spawn(); }
			if (u != null && !u.dead()) mote(at.add(0, 0.3, 0), u);
		});
	}

	/** The receipt: a pale light goes back to his pegs. */
	private static void mote(Vec3 from, UnitView u) {
		Trail tr = new Trail(); Vec3 side = Fx.flat(1.2).add(0, 1.6, 0);
		Fx.paint(11, (d, t) -> { Vec3 to = u.socket("overhead").add(0, -0.9, 0); float k = t * t; Vec3 p = from.lerp(to, k).add(side.scale(Math.sin(Math.PI * t))); tr.add(p, 9); d.ribbon(Mat.GLOW, "beam_soft", tr.way, 0.3f, 0xF6E8C0, 0xE0F6E8C0); d.sprite(Mat.GLOW, "glint", p, 0.55f, t * 200, 0xFFFFFBEA); });
		Fx.later(11, () -> { if (!u.dead()) Fx.p("shield").at(u.center(1)).size(1.6f, 3.2f).color(0x70F6E8C0, 0x00F6E8C0).glow().follow(u).life(8).spawn(); });
	}
}
