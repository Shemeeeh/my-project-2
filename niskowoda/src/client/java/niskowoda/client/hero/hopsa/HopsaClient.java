package niskowoda.client.hero.hopsa;

import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Fx;
import niskowoda.client.fx.Looks;
import niskowoda.client.fx.Mat;
import niskowoda.client.fx.ProjectileLook;
import niskowoda.client.fx.ZoneLook;
import niskowoda.client.hero.HeroClient;
import niskowoda.client.hud.HudPen;
import niskowoda.client.model.Animator;
import niskowoda.client.model.Pose;
import niskowoda.client.world.ProjectileView;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import niskowoda.client.world.ZoneView;

public final class HopsaClient extends HeroClient {
	private static final int MINT = 0xFFA8E6CC, MINT_DARK = 0xFF4E9C86, MOON = 0xFFF4F0DC, MOON_SHADE = 0xFFB9B6C8, COCOA = 0xFF6B4636;

	/** Per hero: smoothed cheeks. */
	private static final class State { float cheeks = 1, shown = 5; }
	private static State state(UnitView u) { if (!(u.data instanceof State)) u.data = new State(); return (State) u.data; }

	// ---------------------------------------------------------------- body

	@Override public void animate(UnitView u, Animator a, float dt) {
		boolean up = u.flag(0), air = !u.onGround() && !u.is(UnitView.S_FORCED);
		a.loop("a1_loop", up ? 1 : 0);
		a.loop("fall", air && !up && u.velocity().y < -0.12 ? 1 : 0);
	}

	@Override public void pose(UnitView u, Pose p, float dt) {
		State s = state(u); s.shown += (u.aux[0] - s.shown) * Math.min(1, dt * 18);
		float k = 0.6f + Math.min(10, s.shown) * 0.09f;
		p.scale("cheek_l", k, k, k); p.scale("cheek_r", k, k, k);
		p.show("pupils_glow", u.animator().current().startsWith("ult"));
	}

	// ---------------------------------------------------------------- looks

	@Override public void register() {
		Looks.onProjectile("hopsa.pestka", new ProjectileLook() {
			@Override public void draw(ProjectileView p, Draw d, float pt) {
				Vec3 at = p.at(pt); float t = p.age + pt;
				d.mesh("hopsa_pestka", at, yaw(p.vel), t * 40, 0, 1);
				d.beam(Mat.SOFT, "streak", at.subtract(p.vel.scale(0.55)), at, 0.02f, 0.13f, 1, 0, 0x00F6E7C0, 0xB0F6E7C0);
			}
			@Override public void end(ProjectileView p, Vec3 at, int how) {
				if (how == 0) return;
				Fx.p("shell").at(at).vel(p.vel.scale(-0.06)).jitter(0.07).gravity(0.03).size(0.13f, 0.08f).color(0xFFF2E0B4, 0xFFB98A58).randomRoll().spin(20).life(9, 5).spawn(3);
				Fx.p("flash").at(at).size(0.34f, 0.1f).color(0xE0FFF4D0).glow().life(3).spawn();
			}
		});
		Looks.onProjectile("hopsa.kapsel", new ProjectileLook() {
			@Override public void draw(ProjectileView p, Draw d, float pt) { d.mesh("hopsa_kapsel", p.at(pt), yaw(p.vel) + (p.age + pt) * 50, 0, 70, 0.9f); }
			@Override public void tick(ProjectileView p) { Fx.p("glint").at(p.pos).size(0.28f, 0).glow().color(0xE0FFFFFF, 0x80C8E8FF).life(7).spawn(); }
			@Override public void end(ProjectileView p, Vec3 at, int how) { Fx.p("spark").at(at).jitter(0.14).stretch(2).size(0.1f, 0).glow().color(0xFFFFFFFF, 0xFFA8C8E0).life(6, 3).spawn(7); }
		});
		// the cap sits on somebody's head; z.a = unit id
		Looks.onZone("hopsa.cap_worn", new ZoneLook() {
			@Override public void draw(ZoneView z, Draw d, float pt) {
				UnitView u = World.unit((int) z.a); if (u == null || u.dead()) return;
				Vec3 at = u.at(pt).add(0, u.height + 0.28 + Math.sin(z.time(pt) * 0.18) * 0.05, 0); float left = 1 - z.progress(pt);
				d.mesh("hopsa_kapsel", at, z.time(pt) * 4, 90, 0, 1.05f);
				if (left > 0.25f || (int) (z.time(pt) / 3) % 2 == 0) d.sprite(Mat.GLOW, "arrow_up", at.add(0, 0.55, 0), 0.4f, 180, 0xD0A8FFE0);
			}
		});
		Looks.onZone("hopsa.leap", new ZoneLook() {
			@Override public void draw(ZoneView z, Draw d, float pt) { float t = z.progress(pt); d.ground(Mat.GLOW, "ring_dashed", z.at(pt), z.radius * (1.25f - t * 0.25f), z.time(pt) * 4, Draw.alpha(0xD0A8FFE0, Math.min(1, t * 4))); d.ground(Mat.SOFT, "shadow", z.at(pt), 0.4f + t * 0.8f, 0, 0x70101828); }
		});
		Looks.onZone("hopsa.shadow", new ZoneLook() {
			@Override public void draw(ZoneView z, Draw d, float pt) {
				float t = z.progress(pt); Vec3 at = z.at(pt);
				d.ground(Mat.SOFT, "circle", at, z.radius * (0.25f + t * 0.75f), 45, Draw.alpha(0xB0141428, 0.3f + t * 0.7f));
				d.ground(Mat.GLOW, "ring", at, z.radius, z.time(pt), z.enemy() ? 0xD0FF8A70 : 0xD0E8ECFF);
				if (t > 0.76f) d.beam(Mat.GLOW, "beam_soft", at, at.add(0, 40, 0), 2.6f, 1, 0, Draw.alpha(0x60F4F0DC, (t - 0.76f) * 4));
			}
		});
		Looks.onZone("hopsa.moon", new Moon());

		Looks.onFx("hopsa.stomp", e -> { dust(e.at(), 14, 0.16f); Fx.ring("ring", e.at(), 0.4f, e.a(), 9, 0xD0E8FFF4); Fx.mark("crack_small", e.at(), 1.2f, Fx.random.nextFloat() * 360, 40, 0xA0202028); Fx.shake(e.at(), 0.35f); });
		Looks.onFx("hopsa.bounce", e -> { Fx.ring("ring", e.at(), 0.2f, 1.2f, 7, 0xE0A8FFE0); Fx.p("star").at(e.at()).vel(0, 0.08, 0).jitter(0.13).gravity(0.02).size(0.24f, 0).glow().color(0xFFFFF6C0, 0xFFA8FFE0).randomRoll().spin(14).life(10, 4).spawn(6); });
		Looks.onFx("hopsa.kick", e -> { Fx.ring("ring_double", e.at(), 0.3f, 2.2f, 10, 0xF0A8FFE0); dust(e.at(), 10, 0.2f); if (e.on() != null) Fx.p("dot").at(e.at()).follow(e.on()).size(0.3f, 0).color(MINT, MINT_DARK).glow().life(16, 6).spread(0.4).spawn(12); });
		Looks.onFx("hopsa.block", e -> { Fx.p("flash").at(e.at()).size(0.5f, 0.9f).color(0xC0FFF4D8).glow().life(4).spawn(); Fx.ring("ring", e.on() == null ? e.at() : e.on().at(1), 0.5f, 1.1f, 5, 0x80FFF4D8); });
		Looks.onFx("hopsa.land", e -> { dust(e.at(), 16, 0.18f); Fx.ring("ring", e.at(), 0.4f, 3, 10, 0xB0A8FFE0); });
		Looks.onFx("hopsa.peek", e -> { UnitView u = e.on(); if (u != null) Fx.paint((int) e.a(), (d, t) -> { if (!u.dead()) d.sprite(Mat.GLOW, "eye", u.at(World.partial).add(0, u.height + 0.75, 0), 0.5f, 0, Draw.alpha(0xF0FFF4C0, t < 0.05f ? t * 20 : t > 0.9f ? (1 - t) * 10 : 1)); }); });
		Looks.onFx("hopsa.cap_off", e -> Fx.p("dot").mesh("hopsa_kapsel").at(e.at().add(0, 0.2, 0)).vel(0.05, 0.28, 0.03).gravity(0.045).collide().size(0.9f).spin(24).life(30).spawn());
		Looks.onFx("hopsa.ult_up", e -> { dust(e.at(), 22, 0.24f); Fx.ring("ring_double", e.at(), 0.5f, 3.4f, 12, 0xE0E8ECFF); Fx.beam("beam_soft", e.at(), e.at().add(0, 32, 0), 1.3f, 14, 0xC0A8FFE0); Fx.shake(e.at(), 0.4f); });
		Looks.onFx("hopsa.moon_hit", e -> {
			World.moonBites++; Vec3 at = e.at().add(0, 3, 0);
			Fx.p("flash").at(at).size(5, 14).color(0xE0FFFBE8).add().life(6).spawn();
			Fx.p("moon_dust").at(at).spread(3).jitter(0.35).gravity(0.02).size(0.7f, 0.2f).color(MOON, MOON_SHADE).randomRoll().life(40, 20).spawn(40);
		});
		Looks.onFx("hopsa.moon_land", e -> {
			Fx.shake(e.at(), 1.1f); Fx.ring("ring_double", e.at(), 0.8f, e.a() * 1.25f, 14, 0xF0FFFBE8); Fx.mark("crack", e.at(), e.a(), Fx.random.nextFloat() * 360, 120, 0xC01A1A28); dust(e.at(), 30, 0.34f);
			Fx.p("flash").at(e.at().add(0, 0.8, 0)).size(3, 7).color(0xD0FFFBE8).add().life(5).spawn();
			Fx.p("moon_dust").at(e.at().add(0, 0.6, 0)).vel(0, 0.3, 0).jitter(0.34).gravity(0.035).collide().size(0.42f, 0.2f).color(MOON, MOON_SHADE).randomRoll().spin(12).life(36, 20).spawn(34);
		});
	}

	/** The chunk of moon and the light gravity around it. */
	private static final class Moon implements ZoneLook {
		@Override public void tick(ZoneView z) { if (z.age % 2 == 0) Fx.p("moon_dust").at(z.pos.add(Fx.flat(z.radius * Math.sqrt(Fx.random.nextDouble())))).vel(0, 0.05, 0).size(0.16f, 0.05f).color(0xE0F4F0DC, 0x40B9B6C8).glow().fade(0.2f, 0.5f).life(34, 14).spawn(); }
		@Override public void draw(ZoneView z, Draw d, float pt) {
			float t = z.time(pt), in = Math.min(1, t / 6), out = Math.min(1, (z.ticks - t) / 12f); Vec3 at = z.at(pt);
			d.mesh("hopsa_odlamek", at.add(0, 0.15 + Math.sin(t * 0.08) * 0.06 - (1 - out) * 1.5, 0), t * 0.4f, 8, 6, in);
			d.ground(Mat.GLOW, "rune_wave", at, z.radius, t * 0.8f, Draw.alpha(0x58E8ECFF, out)); d.ground(Mat.GLOW, "ring", at, z.radius, 0, Draw.alpha(0x90E8ECFF, out));
		}
		@Override public void end(ZoneView z) { Fx.p("moon_dust").at(z.pos.add(0, 0.8, 0)).spread(0.8).jitter(0.12).size(0.4f, 0.1f).color(MOON, MOON_SHADE).randomRoll().life(18, 8).spawn(16); }
	}

	private static void dust(Vec3 at, int n, float speed) { Fx.p("dust").frames(4).at(at.add(0, 0.12, 0)).each(p -> { if (p.age() == 1) { Vec3 f = Fx.flat(speed); p.speed(new Vec3(f.x, 0.03, f.z)); } }).drag(0.14).size(0.5f, 0.9f).color(0xC0D8CBB0, 0x60B8A890).life(12, 6).spawn(n); }

	private static float yaw(Vec3 v) { return (float) Math.toDegrees(Math.atan2(-v.x, v.z)); }

	// ---------------------------------------------------------------- own HUD: seeds as a mouthful under the crosshair

	@Override public boolean hud(HudPen p, UnitView u) {
		int n = World.ammo; boolean ground = u.onGround();
		p.rect(-0.75f, -0.75f, 1.5f, 1.5f, -1);
		for (int i = 0; i < 3; i++) { p.push(); p.rotate(i * 120); p.rect(-0.6f, -8, 1.2f, 3.5f, ground ? 0x70FFFFFF : 0xF0FFFFFF); p.pop(); }
		int max = Math.max(5, n); for (int i = 0; i < max; i++) { p.push(); p.rotate((i - (max - 1) / 2f) * -13); p.rect(-1.2f, 13, 2.4f, 4.2f, i < n ? 0xFFF6E7C0 : 0x50F6E7C0); p.pop(); }
		float wait = World.gauges[1]; if (wait > 0) p.arc(0, 0, 21, 1.2f, 0.4f, 0.2f * (1 - wait), 0x90A8FFE0);
		return true;
	}

	@Override public float zoom(UnitView u) { return u.flag(0) ? 1.08f : 1; }
}
