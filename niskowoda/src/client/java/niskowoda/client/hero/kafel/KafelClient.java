package niskowoda.client.hero.kafel;

import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Fx;
import niskowoda.client.fx.Looks;
import niskowoda.client.fx.Mat;
import niskowoda.client.fx.ProjectileLook;
import niskowoda.client.fx.ZoneLook;
import niskowoda.client.hero.HeroClient;
import niskowoda.client.hud.HudPen;
import niskowoda.client.input.AimMarker;
import niskowoda.client.input.Keys;
import niskowoda.client.model.Animator;
import niskowoda.client.model.Pose;
import niskowoda.client.world.ProjectileView;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.Vision;
import niskowoda.client.world.World;
import niskowoda.client.world.ZoneView;
import niskowoda.hero.kafel.KafelKit;

public final class KafelClient extends HeroClient {
	static final int CREAM = 0xFFF6ECD8, STEAM = 0xD0F4EEE4, CRUST = 0xFFC98A4B, CRUMB = 0xFF8E5A34, FIRE = 0xFF93ECC9, FIRE_DARK = 0xFF2F9A80, SOOT = 0xFF4A4350, PLUM = 0xFF774861, WARM = 0xFFFFC98A;

	/** Per hero: how much each flame burns, the kick of the pot's lid. */
	private static final class State { final float[] flame = new float[3]; float lid, lidSpeed, tray; }
	private static State state(UnitView u) { if (!(u.data instanceof State)) u.data = new State(); return (State) u.data; }

	// ---------------------------------------------------------------- body

	@Override public void animate(UnitView u, Animator a, float dt) {
		a.loop("charge", u.aux[1] > 0 ? 1 : 0);
		a.loop("carry", u.flag(1) ? 1 : 0);
		if (u.flag(1)) { u.faceBody(u.yawAt(World.partial)); a.lookYaw = 0; } // the rider sits on the bench, not beside it
	}

	@Override public void pose(UnitView u, Pose p, float dt) {
		State s = state(u); float t = (World.tick + World.partial) * 0.05f; int loaves = Math.round(u.aux[0]);
		for (int i = 0; i < 3; i++) {
			float want = u.flag(2) ? 0.35f : i < loaves ? 1 : 0.12f; s.flame[i] += (want - s.flame[i]) * Math.min(1, dt * 7);
			float f = s.flame[i] * (1 + 0.14f * Mth.sin(t * (17 + i * 3) + i * 2)); p.scale("flame" + (i + 1), 0.4f + f * 0.6f, f, 0.4f + f * 0.6f);
		}
		// the pot: lids rattle harder the fuller it is, and stay open while it erupts
		s.lidSpeed += ((u.aux[3] > 0 ? 1 : 0) - s.lid) * 420 * Math.min(dt, 0.04f) - s.lidSpeed * 16 * Math.min(dt, 0.04f); s.lid += s.lidSpeed * Math.min(dt, 0.04f);
		float full = u.aux[1];
		for (int i = 0; i < 4; i++) { float k = full * (i == 0 ? 1.6f : 0.7f), w = t * (46 + i * 9) + i * 1.7f; p.addPos("lid" + (i + 1), 0, k * Math.abs(Mth.sin(w)), 0); p.addRot("lid" + (i + 1), k * 7 * Mth.sin(w * 1.3f), 0, k * 6 * Mth.cos(w)); }
		p.addPos("lid1", 0, s.lid * 5, s.lid * 3); p.addRot("lid1", s.lid * 65, 0, 0);
		// the whole stove shakes harder and harder, the door chatters, the cooktop jumps on every pop
		float boil = full * (float) Math.sqrt(full);
		p.addRot("torso", boil * 0.9f * Mth.sin(t * 61), boil * 1.4f * Mth.sin(t * 45), boil * 2.1f * Mth.sin(t * 76)); p.addPos("torso", boil * 0.35f * Mth.sin(t * 76 + 1), 0, 0);
		p.addPos("crown", 0, boil * 1.7f * Mth.square(Mth.sin(t * 38)), 0); p.addRot("crown", boil * 1.3f * Mth.sin(t * 65), 0, boil * 2.4f * Mth.sin(t * 76 - 0.9f));
		p.addRot("door", -boil * 11 * Math.abs(Mth.sin(t * 47)), 0, 0); p.addRot("chim2", 0, 0, boil * 4 * Mth.sin(t * 71));
	}

	@Override public void tick(UnitView u) {
		int t = World.tick + u.id; float share = u.hp / u.maxHp; Vec3 top = u.socket("smoke");
		// the chimney tells his mood: cream when well, soot when hurt, busy while he cooks
		if (t % (u.aux[1] > 0 ? 3 : 7) == 0) Fx.p("puff").frames(4).at(top).vel(0.004, 0.05, 0.006).jitter(0.008).drag(0.02).size(0.3f, 0.75f).color(share < 0.35f ? 0xD04A4350 : 0xB0F4EEE4, share < 0.35f ? 0x30605868 : 0x20D8CEC8).randomRoll().spin(1.5f).life(34, 12).fade(0.1f, 0.6f).spawn();
		if (u.aux[1] > 0 && t % 2 == 0) Fx.p("dot").at(u.at(1).add(offset(u, 0.1, 2.15, 0.38))).spread(0.22).vel(0, 0.06, 0).jitter(0.03).gravity(0.006).size(0.1f, 0.02f).glow().color(0xFFFFF0C8, 0x80FFC98A).life(8, 4).spawn();
		// warmth drawn from everybody near
		if (u.aux[2] > 0 && t % 6 == 0) for (UnitView o : World.all()) {
			if (!o.hero() || o == u || o.dead() || o.pos.distanceTo(u.pos) > 5.6) continue; Vec3 from = o.center(1).add(Fx.ball(0.4)), to = u.center(1).subtract(from);
			Fx.p("dot").at(from).vel(to.scale(1 / 16.0).add(0, 0.05, 0)).gravity(0.0062).size(0.17f, 0.05f).glow().color(0xE0FFD8A0, 0x60FF9C6A).fade(0.2f, 0.3f).life(16).spawn();
		}
	}

	/** Right, up, forward in the unit's space. */
	private static Vec3 offset(UnitView u, double r, double up, double f) { double a = Math.toRadians(u.bodyYaw()), c = Math.cos(a), s = Math.sin(a); return new Vec3(-c * r - s * f, up, -s * r + c * f); }

	static float yaw(Vec3 v) { return (float) Math.toDegrees(Math.atan2(-v.x, v.z)); }

	// ---------------------------------------------------------------- looks

	@Override public void register() {
		popcorn(); bread(); bench(); door(); KafelSmoke.register(); KafelTable.register();
		Looks.onFx("kafel.gotowe", e -> { if (e.on() == null) return; Vec3 at = e.socket("door"); Fx.p("flash").at(at).size(0.5f, 1.1f).glow().color(0xC093ECC9).life(4).spawn(); Fx.p("dot").at(at).jitter(0.07).vel(0, 0.03, 0).size(0.14f, 0).glow().color(FIRE, FIRE_DARK).life(10, 6).spawn(8); steam(at, 3, 0.25f); });
		Looks.onFx("kafel.szur", e -> { if (e.on() == null) return; UnitView u = e.on(); Fx.shake(e.at(), 0.25f); for (int i = 0; i < 4; i++) Fx.later(1 + i * 2, () -> dust(u.at(1), 5, 0.12f)); });
	}

	private static void popcorn() {
		Looks.onProjectile("kafel.ziarno", new ProjectileLook() {
			@Override public void draw(ProjectileView p, Draw d, float pt) {
				Vec3 at = p.at(pt); float t = p.age + pt, puff = Math.min(1, 0.45f + t * 0.14f);
				d.beam(Mat.GLOW, "streak", at.subtract(p.vel.scale(Math.min(1.5, t * 0.6))), at, 0.05f, 0.34f, 1, 0, 0x00FF9C5A, 0xB0FFE2A0);
				d.mesh("kafel_prazona", at, p.data + t * 23, t * 31, t * 17, puff * 1.8f);
			}
			/** Every kernel leaves the pot with its own pop. */
			@Override public void start(ProjectileView p) { Fx.p("flash").at(p.pos).size(0.5f, 1).glow().color(0xF0FFF4D0, 0x90FFB870).randomRoll().life(3).spawn(); Fx.p("puff").frames(4).at(p.pos).vel(p.vel.scale(0.12)).jitter(0.03).drag(0.1).size(0.3f, 0.7f).color(STEAM, 0x30FFE8C8).randomRoll().life(9, 4).spawn(); }
			@Override public void end(ProjectileView p, Vec3 at, int how) {
				if (how == 1) { Fx.p("flash").at(at).size(0.95f, 0.3f).glow().color(0xF0FFF0C8, 0xA0FFB070).randomRoll().life(3).spawn(); Fx.p("popcorn").at(at).vel(p.vel.scale(-0.08).add(0, 0.09, 0)).jitter(0.08).gravity(0.03).collide().size(0.26f, 0.16f).randomRoll().spin(16).life(18, 8).spawn(2); }
				else Fx.p("popcorn").at(at.add(0, 0.12, 0)).vel(p.vel.x * 0.12, 0.13, p.vel.z * 0.12).jitter(0.04).gravity(0.035).collide().size(0.34f, 0.28f).randomRoll().spin(20).life(34, 20).fade(0, 0.3f).spawn();
			}
		});
		Looks.onFx("kafel.salwa", e -> {
			Vec3 at = e.at(); float k = e.a() / 12;
			Fx.p("flash").at(at).size(0.9f + k * 0.7f, 2 + k * 1.4f).glow().color(0xF0FFF4D8, 0xA0FFB870).life(4).spawn(); Fx.p("spark").at(at).vel(e.dir().scale(0.22).add(0, 0.05, 0)).jitter(0.14).gravity(0.012).stretch(2.2f).size(0.15f, 0.02f).glow().color(0xFFFFF0C0, 0xFFFF9C5A).life(9, 5).spawn(4 + Math.round(k * 8));
			Fx.p("puff").frames(4).at(at).vel(0, 0.09, 0).jitter(0.09).drag(0.08).size(0.45f, 1f).color(STEAM, 0x40E8DCD0).randomRoll().spin(4).life(16, 8).spawn(3 + Math.round(k * 5));
			Fx.shake(at, 0.12f + k * 0.18f);
		});
		Looks.onFx("kafel.pelny", e -> { if (e.on() == null) return; Fx.p("glint").at(e.at().add(0, 0.25, 0)).size(0.9f, 0.1f).glow().color(0xFFFFFBE8).follow(e.on()).spin(12).life(8).spawn(); Fx.p("popcorn").at(e.at()).follow(e.on()).vel(0, 0.2, 0).jitter(0.05).gravity(0.03).size(0.2f).randomRoll().spin(18).life(14).spawn(3); });
	}

	private static void bread() {
		Looks.onProjectile("kafel.bochenek", new ProjectileLook() {
			@Override public void draw(ProjectileView p, Draw d, float pt) { d.mesh("kafel_bochenek", "idle", 0.4f, p.at(pt), yaw(p.vel), (p.age + pt) * -26, 0, 1, -1, 0); }
			@Override public void tick(ProjectileView p) { Fx.p("puff").frames(4).at(p.pos).jitter(0.015).size(0.28f, 0.55f).color(0xA0F8F0E4, 0x20E8DCD0).randomRoll().life(12, 4).spawn(); if (p.age % 2 == 0) Fx.p("dot").at(p.pos).size(0.13f, 0.02f).glow().color(WARM, 0x80FF9C5A).spread(0.2).life(9).spawn(); }
			@Override public void end(ProjectileView p, Vec3 at, int how) { if (how == 2) { crumbs(at, 5); dust(at, 4, 0.06f); } }
		});
		// a = 1: an enemy ate it
		Looks.onFx("kafel.chrup", e -> {
			boolean foe = e.a() > 0; crumbs(e.at(), foe ? 16 : 10);
			Fx.p("flash").at(e.at()).size(0.5f, 1.1f).glow().color(foe ? 0xD0FFD8A0 : 0xD0C8FFE4).life(4).spawn();
			if (e.on() == null) return; Vec3 feet = e.on().at(1);
			if (foe) Fx.ring("ring_double", feet, 0.5f, 1.7f, 10, 0xE0FFB070);
			else { Fx.ring("ring", feet, 0.4f, 1.6f, 12, 0xD093ECC9); Fx.p("heart").at(e.on().center(1)).spread(0.5).vel(0, 0.06, 0).jitter(0.02).size(0.26f, 0.12f).glow().color(0xFFFFB8A8, 0xFFE8788A).follow(e.on()).life(20, 8).spawn(5); }
		});
		Looks.onZone("kafel.kromka", new ZoneLook() {
			@Override public void draw(ZoneView z, Draw d, float pt) {
				float t = z.time(pt), in = Math.min(1, t / 5), left = z.ticks - t; if (left < 30 && (int) (t / 3) % 2 == 0) return; Vec3 at = z.at(pt); float hop = Math.max(0, Mth.sin(t * 0.21f)) * 0.07f;
				d.mesh("kafel_bochenek", "idle", t * 0.05f, at.add(0, 0.27 + hop, 0), z.yaw + t * 1.2f, 0, 0, in * (1.2f + hop), -1, 0);
				d.ground(Mat.GLOW, "ring_dashed", at, z.radius * in, t * 2, z.enemy() ? 0xC0FF9A6A : 0xB093ECC9); d.ground(Mat.SOFT, "shadow", at, 0.6f, 0, 0x60101828);
			}
			@Override public void tick(ZoneView z) { if (z.age % 8 == 0) Fx.p("puff").frames(4).at(z.pos.add(0, 0.4, 0)).vel(0, 0.03, 0).jitter(0.006).size(0.16f, 0.34f).color(0xA0F8F0E4, 0x10F0E4D8).randomRoll().life(22, 6).spawn(); }
		});
		// loaves in somebody's belly: z.a = unit, z.b = how many are left
		Looks.onZone("kafel.syty", new ZoneLook() {
			@Override public void tick(ZoneView z) { UnitView u = World.unit((int) z.a); if (u == null) return; u.girth = 1 + 0.13f * z.b; if (u.velocity().horizontalDistanceSqr() > 0.01 && z.age % 4 == 0) Fx.p("bread_crumb").at(u.center(1)).spread(0.35).vel(0, 0.04, 0).jitter(0.03).gravity(0.03).collide().size(0.12f, 0.08f).color(CRUST, CRUMB).randomRoll().life(16, 6).spawn(); }
			@Override public void draw(ZoneView z, Draw d, float pt) {
				UnitView u = World.unit((int) z.a); if (u == null || u.dead() || u.enemy() && Vision.smoky(d.cam, u.center(pt))) return;
				int n = (int) Math.ceil(z.b - 0.01f); float t = z.time(pt), left = z.ticks - t; if (left < 24 && (int) (t / 3) % 2 == 0) return; Vec3 at = u.at(pt).add(0, u.top() + 1.2, 0);
				for (int i = 0; i < n; i++) { float k = Math.min(1, z.b - i), x = (i - (n - 1) / 2f) * 0.5f; d.mesh("kafel_bochenek", "idle", 0, at.add(d.right.scale(x)).add(0, Mth.sin(t * 0.15f + i) * 0.04, 0), t * 3 + i * 50, 20, 0, 0.32f + 0.26f * k, -1, 0); }
			}
			@Override public void end(ZoneView z) { UnitView u = World.unit((int) z.a); if (u != null) u.girth = 1; }
		});
		Looks.onZone("kafel.drzemka", new ZoneLook() {
			@Override public void start(ZoneView z) { UnitView u = World.unit((int) z.a); if (u == null) return; Vec3 at = u.at(1); crumbs(u.center(1), 14); Fx.ring("ring_double", at, 0.6f, 2.6f, 14, 0xE0E0D4FF); Fx.p("puff").frames(4).at(at.add(0, 0.3, 0)).jitter(0.12).drag(0.1).size(0.6f, 1.2f).color(0xD0F0E8F4, 0x40C8B8D0).randomRoll().life(16, 6).spawn(9); }
			@Override public void tick(ZoneView z) { UnitView u = World.unit((int) z.a); if (u == null) return; u.girth = 1.5f + 0.09f * Mth.sin(z.age * 0.4f); if (u.mine()) Vision.limit("kafel.sen", 9, 0x2A2238); }
			@Override public void draw(ZoneView z, Draw d, float pt) { UnitView u = World.unit((int) z.a); if (u != null) d.ground(Mat.GLOW, "rune_wave", u.at(pt), 1.5f, z.time(pt) * 2, Draw.alpha(0xB0D8CCFF, 1 - z.progress(pt) * 0.5f)); }
			@Override public void end(ZoneView z) { UnitView u = World.unit((int) z.a); if (u == null) return; u.girth = 1; Fx.p("star").at(u.center(1).add(0, 0.7, 0)).jitter(0.12).gravity(0.01).size(0.24f, 0).glow().color(0xFFFFF0C0).randomRoll().spin(12).life(10, 4).spawn(6); }
		});
	}

	private static void bench() {
		Looks.onZone("kafel.zaproszenie", new ZoneLook() {
			@Override public void tick(ZoneView z) {
				UnitView k = World.unit(z.owner), me = World.self(); if (k == null) return;
				if (z.age % 3 == 0) Fx.p("puff").frames(4).at(k.at(1).add(offset(k, 0.34, 2.5, -0.34))).spread(0.3).vel(0, 0.05, 0).size(0.25f, 0.6f).color(0xC0FFF4E4, 0x20FFE0C0).randomRoll().life(18, 6).spawn();
				if (me != null && me != k && me.ally() && k.ally() && !me.dead() && me.pos.distanceTo(k.pos) < 7) World.hint(I18n.get("hero.niskowoda.kafel.siadaj", Keys.name(Minecraft.getInstance().options.keyJump)));
			}
			@Override public void draw(ZoneView z, Draw d, float pt) {
				UnitView k = World.unit(z.owner); if (k == null) return; float t = z.time(pt), in = Math.min(1, t / 6), pulse = 0.5f + 0.5f * Mth.sin(t * 0.35f); Vec3 seat = k.at(pt).add(offset(k, 0.34, 2.5, -0.34));
				d.ground(Mat.GLOW, "ring_dashed", k.at(pt), z.radius * in, t * 1.5f, z.enemy() ? 0x50FFC98A : 0xA093ECC9);
				d.sprite(Mat.GLOW, "arrow_up", seat.add(0, 0.95 + pulse * 0.25, 0), 0.62f, 180, z.enemy() ? 0x90FFD8A0 : 0xF0FFF4D8);
				for (int i = 0; i < 3; i++) { float a = (t * 0.03f + i / 3f) % 1; d.sprite(Mat.GLOW, "heart", seat.add(Math.sin(i * 2.4 + t * 0.05) * 0.4, 0.2 + a * 1.1, Math.cos(i * 2.4 + t * 0.05) * 0.4), 0.24f, 0, Draw.alpha(0xF0FFA890, Math.min(1, (1 - a) * 2) * in)); }
			}
		});
		Looks.onFx("kafel.siad", e -> { Vec3 at = e.at(); Fx.p("puff").frames(4).at(at).jitter(0.1).drag(0.1).size(0.4f, 0.8f).color(0xD0FFF4E4, 0x30E8D0C8).randomRoll().life(12, 6).spawn(8); Fx.p("feather").at(at.add(0, 0.2, 0)).vel(0, 0.1, 0).jitter(0.07).gravity(0.008).drag(0.06).size(0.22f).color(0xFFF6ECD8).randomRoll().spin(6).life(34, 12).spawn(6); Fx.shake(at, 0.15f); });
		Looks.onFx("kafel.zeskok", e -> { Fx.ring("ring", e.at(), 0.3f, 1.8f, 10, 0xD0FFD8A0); steam(e.at(), 6, 0.4f); if (e.on() != null) Fx.p("dot").at(e.at()).follow(e.on()).spread(0.5).vel(0, 0.03, 0).size(0.2f, 0).glow().color(WARM, 0xFFFF9C6A).life(20, 8).spawn(10); });
	}

	private static void door() {
		// the jaw rises out of the ground and gapes, then snaps shut
		Looks.onZone("kafel.trzask.warn", new ZoneLook() {
			@Override public void draw(ZoneView z, Draw d, float pt) {
				UnitView k = World.unit(z.owner); if (k == null) return; float t = z.progress(pt), yaw = k.yawAt(pt); Vec3 at = k.at(pt);
				d.ground(Mat.GLOW, "aim_cone_90", at, 4f, yaw + 180, Draw.alpha(z.enemy() ? 0xF0FF8A5C : 0xE0FFD8A0, 0.45f + t * 0.55f));
				d.sprite(Mat.GLOW, "flash", k.socket("door"), 0.6f + t * 1.1f, t * 40, Draw.alpha(0xF093ECC9, t));
				jaw(d, at, yaw, t < 0.75f ? 0.4f + t * 0.8f : 1 - (t - 0.75f) * 1.4f, Math.min(1, 0.25f + t));
			}
		});
		Looks.onFx("kafel.trzask", e -> {
			Vec3 f = e.dir(), at = e.at(), feet = at.add(f.scale(-1.3)).add(0, -0.9, 0), mouth = feet.add(f.scale(2.3)).add(0, 1.25, 0); boolean bit = e.a() > 0; float yaw = yaw(f);
			Fx.paint(12, (d, t) -> { float shut = Math.min(1, t * 7), rattle = t < 0.45f ? Mth.sin(t * 90) * 0.03f * (1 - t * 2) : 0; jaw(d, feet, yaw, (1 - shut * shut) * 0.65f + rattle + Math.max(0, t - 0.55f) * 0.5f, t > 0.55f ? (1 - t) / 0.45f : 1); });
			Fx.paint(bit ? 44 : 26, (d, t) -> d.strip(Mat.GLOW, "kafel_ugryz", feet, yaw, 5.2f, 5.2f, Draw.alpha(Draw.mix(0xFFFFF4D0, 0xFFFF9C62, Math.min(1, t * 3)), Math.min(1, (1 - t) * 1.6f))));
			Fx.later(1, () -> {
				Fx.p("flash").at(mouth).size(2, bit ? 5 : 3.2f).glow().color(0xF0FFF6DC, 0xA0FFB070).life(4).spawn();
				for (int i = -2; i <= 2; i++) { Vec3 q = feet.add(turned(yaw + i * 21).scale(2.2)).add(0, 1.2, 0); Fx.p("spark").at(q).vel(turned(yaw + i * 21).scale(0.14).add(0, 0.05, 0)).jitter(0.2).gravity(0.02).stretch(2.6f).size(0.2f, 0.02f).glow().color(0xFFFFF0C0, 0xFFFF9C5A).life(9, 6).spawn(bit ? 6 : 3); }
				Fx.ring("ring", mouth.add(0, -1.2, 0), 0.6f, 3.2f, 9, 0xD0FFD8A0); steam(at, 5, 0.55f); dust(mouth.add(0, -1.2, 0), 7, 0.16f); Fx.shake(at, bit ? 0.75f : 0.35f);
			});
		});
	}

	private static Vec3 turned(float yaw) { double a = Math.toRadians(yaw); return new Vec3(-Math.sin(a), 0, Math.cos(a)); }

	/** Two bent rows of iron teeth in front of him, open = 0 shut .. 1 wide. The lower one comes out of the ground. */
	private static void jaw(Draw d, Vec3 feet, float yaw, float open, float alpha) {
		int c = Draw.alpha(-1, alpha); double r = 2.5;
		for (int s = 0; s < 2; s++) for (int i = 0; i < 5; i++) {
			boolean up = s == 0; float a = yaw - 54 + i * 21.6f + (up ? 0 : 5.4f); double low = up ? 0.95 + open * 1.35 : 0.05 - open * 1.2, lean = open * 0.45, h = 1.5;
			Vec3 p = feet.add(turned(a).scale(r)), q = feet.add(turned(a + 21.6f).scale(r)), pf = feet.add(turned(a).scale(r + lean)), qf = feet.add(turned(a + 21.6f).scale(r + lean));
			// the tips lean out while it gapes
			Vec3 p1 = (up ? p : pf).add(0, low + h, 0), q1 = (up ? q : qf).add(0, low + h, 0), p0 = (up ? pf : p).add(0, low, 0), q0 = (up ? qf : q).add(0, low, 0);
			d.quad(Mat.SOFT, "kafel_szczeka", p1, p0, q0, q1, i / 5f, up ? 0 : 1, (i + 1) / 5f, up ? 1 : 0, c);
		}
	}

	static void crumbs(Vec3 at, int n) { Fx.p("bread_crumb").at(at).vel(0, 0.11, 0).jitter(0.13).gravity(0.035).collide().size(0.2f, 0.12f).color(0xFFE8B878, CRUMB).randomRoll().spin(18).life(16, 12).spawn(n); }
	static void steam(Vec3 at, int n, float size) { Fx.p("puff").frames(4).at(at).spread(0.25).vel(0, 0.05, 0).jitter(0.03).drag(0.05).size(size, size * 2.2f).color(STEAM, 0x20F0E4D8).randomRoll().spin(2).life(18, 8).spawn(n); }
	static void dust(Vec3 at, int n, float speed) { Fx.p("dust").frames(4).at(at.add(0, 0.12, 0)).each(p -> { if (p.age() == 1) { Vec3 f = Fx.flat(speed); p.speed(new Vec3(f.x, 0.03, f.z)); } }).drag(0.14).size(0.5f, 0.95f).color(0xC0E0D4C0, 0x50C0B0A8).life(13, 6).spawn(n); }

	// ---------------------------------------------------------------- owner: camera, marker, HUD

	@Override public float top(UnitView u) { return 3.05f; } // the chimney

	@Override public Vec3 camera(UnitView u) { return u.flag(1) ? new Vec3(0.2, 0.5, 1.2) : Vec3.ZERO; }

	@Override public boolean aim(int slot, UnitView u, Draw d, float pt) {
		if (slot != 3) return false;
		float yaw = Math.round(u.yawAt(pt) / 90) * 90f; Vec3 at = KafelKit.tableSpot(r -> AimMarker.ground(r, pt), u.at(pt).y, yaw);
		d.ground(Mat.GLOW, "aim_range", u.at(pt), 9.4f, 0, 0x50FFFFFF); d.ground(Mat.GLOW, "ring_dashed", at, KafelTable.RADIUS, World.tick + pt, 0x90FFD8A0); d.ground(Mat.GLOW, "aim_line", at, 0.75f, 4, yaw + 90, 0, 1, 0xE0FFF0C0);
		d.mesh("kafel_stol", "idle", 0, at, yaw, 0, 0, 1, 0x90FFFFFF, 0);
		return true;
	}

	/** Below the crosshair three loaves, right the kernels in the pot, left who is warming him. */
	@Override public boolean hud(HudPen p, UnitView u) {
		int loaves = World.ammo, near = Math.round(World.gauges[2]); float bake = World.gauges[0], pot = World.gauges[1], ride = Math.max(World.gauges[3], World.gauges[4]); boolean full = pot >= 0.999f;
		p.rect(-0.75f, -0.75f, 1.5f, 1.5f, -1); for (int i = 0; i < 2; i++) { p.push(); p.rotate(i * 180); p.rect(-0.5f, -8, 1, 3.5f, 0xD0FFFFFF); p.pop(); }
		int lit = Math.round(pot * 12); float beat = full ? 0.75f + 0.25f * Mth.sin((World.tick + p.pt) * 0.9f) : 1;
		for (int i = 0; i < 12; i++) { p.push(); p.rotate(154 - i * 11.6f); boolean on = i < lit; p.rect(-1, on ? -15.6f : -15, 2, on ? 2.8f : 1.6f, on ? Draw.alpha(0xFFFFF2C8, beat) : 0x48FFF2C8); p.pop(); }
		for (int i = 0; i < 4; i++) { p.push(); p.rotate(-126 + i * 24); boolean on = i < near; p.rect(-1.3f, on ? -16.5f : -15, 2.6f, on ? 4 : 1.6f, on ? 0xFFFFB070 : 0x40FFB070); if (on) p.rect(-0.6f, -15.4f, 1.2f, 1.8f, 0xFFFFF0C0); p.pop(); }
		for (int i = 0; i < 3; i++) { float x = (i - 1) * 11.5f, y = 22; boolean on = i < loaves; loaf(p, x, y, on ? 1 : i == loaves ? bake : 0, on, u.flag(2)); }
		if (ride > 0) p.arc(0, 0, 21, 1.3f, 0.36f, 0.28f * ride, 0xE093ECC9);
		return true;
	}

	private static void loaf(HudPen p, float x, float y, float share, boolean done, boolean cold) {
		p.rect(x - 4.5f, y - 2.5f, 9, 5, 0x90201820); p.rect(x - 3.5f, y - 3.5f, 7, 7, 0x90201820);
		float h = 5 * share; int c = done ? 0xFFDB9A55 : cold ? 0xFF7FA8B0 : 0xB0B87A48;
		p.rect(x - 3.5f, y + 2.5f - h, 7, h, c); if (!done) return;
		p.rect(x - 2.5f, y - 2.5f, 5, 1, 0xFFF6CE8C); for (int i = 0; i < 2; i++) p.rect(x - 1.8f + i * 2.4f, y - 1.2f, 1, 2.6f, 0xFFF9E4B8);
	}
}
