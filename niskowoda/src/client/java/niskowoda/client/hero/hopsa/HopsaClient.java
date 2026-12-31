package niskowoda.client.hero.hopsa;

import java.util.ArrayList;
import java.util.List;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.util.Mth;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Fx;
import niskowoda.client.fx.FxEvent;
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
import niskowoda.core.Status;
import niskowoda.core.UnitKind;
import niskowoda.hero.HeroDef;
import niskowoda.hero.Heroes;

public final class HopsaClient extends HeroClient {
	static final int MINT = 0xFFA8E6CC, MINT_DARK = 0xFF4E9C86, CREAM = 0xFFF6E7C0, GOLD = 0xFFFFD27A, MOON = 0xFFF4F0DC, MOON_SHADE = 0xFFB9B6C8;
	/** Ticks of the ultimate: take-off, headbutt, end of the slide across the sky, landing. Same numbers as in the kit. */
	private static final int LEAVE = 7, BONK = 14, DIVE = 24, CRASH = 34;

	private static final class Spring { float x, v; void step(float want, float k, float damp, float dt) { for (float left = Math.min(dt, 0.2f); left > 0; left -= 0.02f) { float d = Math.min(left, 0.02f); v += ((want - x) * k - v * damp) * d; x += v * d; } } }

	private static final class State {
		float cheeks = 5; final Spring foot = new Spring(), umbrella = new Spring();
		/** Where the sole was lately, oldest first. */
		final List<Vec3> trail = new ArrayList<>();
		int ultAt = -99, bonkAt = -99;
		/** Height that the camera of her own player follows, now and a tick ago. */
		double eye, eyeBefore, ultFrom;
	}
	private static State state(UnitView u) { if (!(u.data instanceof State)) u.data = new State(); return (State) u.data; }

	// ---------------------------------------------------------------- body

	@Override public void animate(UnitView u, Animator a, float dt) {
		boolean up = u.flag(0), air = !u.onGround() && !u.is(UnitView.S_FORCED);
		a.loop("a1_loop", up ? 1 : 0);
		a.loop("fall", air && !up && u.velocity().y < -0.12 ? 1 : 0);
		a.loop("ult", u.aux[2] > 0 ? 1 : 0, 0.33f); // the deep squat before her big jump serves the long leap too
	}

	@Override public void pose(UnitView u, Pose p, float dt) {
		State s = state(u); s.cheeks += (u.aux[0] - s.cheeks) * Math.min(1, dt * 18); float k = 0.6f + Math.min(10, s.cheeks) * 0.09f;
		p.scale("cheek_l", k, k, k); p.scale("cheek_r", k, k, k);
		// the foot: flat after a landing, huge while it falls on somebody
		s.foot.step(u.flag(2) ? 0.7f : 0, 420, 15, dt); s.umbrella.step(u.flag(0) ? 1 : 0, 260, 15, dt);
		float f = Math.clamp(s.foot.x, -0.5f, 0.9f), wide = f > 0 ? 1 + f : 1 - f * 0.7f; p.scale("foot", wide, f > 0 ? 1 + f * 0.5f : 1 + f, wide);
		String now = u.animator().current(); if (!now.equals("a3")) p.show("prop_kapsel", false); if (!now.equals("select")) p.show("prop_ksiezyc", false);
		p.show("pupils_glow", now.startsWith("ult") && World.tick - s.ultAt < CRASH);
	}

	@Override public void event(UnitView u, String name) {
		if (name.startsWith("show ")) u.animator().pose.show(name.substring(5), true); else if (name.startsWith("hide ")) u.animator().pose.show(name.substring(5), false);
		if (name.equals("fire") && u.animator().current().equals("primary")) Fx.p("puff").frames(4).at(u.socket("muzzle")).vel(u.velocity().scale(0.6)).jitter(0.03).size(0.14f, 0.3f).color(0xB0FFF4D8, 0x40F6E7C0).life(5).spawn(2);
	}

	@Override public void tick(UnitView u) {
		State s = state(u); if (Math.abs(u.pos.y - s.eye) > 8) s.eye = u.pos.y; s.eyeBefore = s.eye; s.eye = Math.clamp(s.eye + (u.pos.y - s.eye) * 0.13, u.pos.y - 1.5, u.pos.y + 1.2);
		s.trail.add(u.socket("sole")); if (s.trail.size() > 9) s.trail.remove(0);
		int chain = (int) u.aux[1]; Vec3 sole = u.socket("sole"), back = u.velocity().scale(0.2);
		if (chain >= 3) Fx.p("star").at(sole).spread(0.25).vel(back).size(0.2f, 0).glow().color(chain == 5 ? GOLD : CREAM, MINT).randomRoll().spin(12).life(9, 4).spawn();
		if (u.flag(1)) Fx.p("streak").at(u.center(1).add(Fx.ball(0.9))).vel(0, 0, Math.signum(World.match.wind) * 0.9).stretch(1.4f).size(0.1f, 0.03f).color(0x90FFFFFF, 0x20C8E8E0).glow().life(6).spawn(2);
		if (u.flag(2)) Fx.p("streak").at(sole.add(Fx.flat(0.5))).vel(0, -0.5, 0).stretch(1.6f).size(0.12f, 0.04f).color(0xC0E8FFF4, 0x30A8E6CC).glow().life(5).spawn(3);
		int t = World.tick - s.ultAt;
		if (t < LEAVE) Fx.p("dust").frames(4).at(u.pos.add(Fx.flat(1.7)).add(0, 0.1, 0)).each(p -> p.speed(u.pos.subtract(p.pos()).scale(0.16))).size(0.3f, 0.5f).color(0x90D8CBB0, 0x30B8A890).life(8).spawn(3);
		else if (t < BONK || t >= DIVE && t < CRASH) Fx.p("moon_dust").at(sole).spread(0.8).vel(back).size(0.4f, 0.1f).color(t < BONK ? MINT : MOON, MOON_SHADE).randomRoll().life(16, 8).spawn(3);
	}

	@Override public void draw(UnitView u, Draw d, float pt) {
		State s = state(u); int chain = (int) u.aux[1]; float ult = World.tick - s.ultAt + pt; boolean fast = u.flag(2) || ult > LEAVE && ult < CRASH;
		if (chain > 0 || fast) { int c = ult > BONK && ult < CRASH ? MOON : Draw.mix(MINT, GOLD, chain / 5f); d.ribbon(Mat.GLOW, "beam_soft", s.trail, fast ? 1.1f : 0.25f + chain * 0.09f, Draw.alpha(c, 0), Draw.alpha(c, fast ? 0.8f : 0.35f + chain * 0.1f)); }
		if (ult > DIVE && ult < CRASH + 1) { Vec3 at = u.at(pt); d.beam(Mat.LIGHT, "beam_soft", at.subtract(0, 1.5, 0), at.add(0, 14, 0), 3.4f, 0.5f, 1, 0, 0xE0FFF6DC, 0x00B9B6F0); d.sprite(Mat.LIGHT, "flash", at.add(0, -0.6, 0), 6, ult * 20, 0x90FFF6DC); } // a falling star
		if (s.umbrella.x > 0.03f) umbrella(u, d, pt, s.umbrella.x);
		if (u.animator() != null && u.animator().current().equals("ult_loop")) d.mesh("hopsa_odlamek", "fall", ult / 20, u.socket("odlamek"), u.bodyYaw(), 0, 0, 1, -1, 0);
		if (u.mine() && !u.onGround() && !u.is(UnitView.S_FORCED)) trampolines(u, d, pt);
	}

	/**
	 * The foot as an umbrella: a small roof all around and a long front. Its back is open, which is where she can be hurt.
	 */
	private static void umbrella(UnitView u, Draw d, float pt, float open) {
		Vec3 at = u.at(pt); double yaw = Math.toRadians(u.bodyYaw()), size = 2.05 * Math.max(0, open); float alpha = Math.min(1, open);
		for (int i = 0; i < 12; i++) {
			double a0 = (i - 0.5) * 30, a1 = a0 + 30; boolean front = i <= 2 || i >= 10; int rows = front ? 3 : 1, c = Draw.alpha(i % 2 == 0 ? MINT : CREAM, 0.72f * alpha);
			for (int r = 0; r < rows; r++) {
				double t0 = 6 + r * 30, t1 = t0 + 30; Vec3 a = dome(at, yaw, a0, t0, size), b = dome(at, yaw, a0, t1, size), e = dome(at, yaw, a1, t1, size), f = dome(at, yaw, a1, t0, size);
				d.quad(Mat.GLOW, "hopsa_parasol", a, b, e, f, 0, r / (float) rows, 1, (r + 1) / (float) rows, c);
			}
		}
		if (u.mine() || !u.ally()) return;
		// friends see where to jump
		UnitView me = World.self(); if (me != null && !me.dead() && me.pos.distanceTo(u.pos) < 5) World.hint(I18n.get("hero.niskowoda.hopsa.wskocz", Minecraft.getInstance().options.keyJump.getTranslatedKeyMessage().getString()));
		Vec3 top = dome(at, yaw, 0, 0, size); float hop = (float) Math.abs(Math.sin((World.tick + pt) * 0.25)) * 0.3f; flat(d, "hopsa_batut", top.add(0, 0.06, 0), 1.3f, (World.tick + pt) * 3, 0xE0FFF6C8); d.sprite(Mat.GLOW, "arrow_up", top.add(0, 0.75 + hop, 0), 0.55f, 180, 0xF0FFF6C8);
	}

	/** Point of the umbrella: degrees around from the front, degrees down from the top. */
	private static Vec3 dome(Vec3 at, double yaw, double around, double down, double size) {
		double a = Math.toRadians(around) + yaw, t = Math.toRadians(down), r = Math.sin(t) * size; return at.add(-Math.sin(a) * r, 0.25 + Math.cos(t) * size * 0.92 + 0.12, Math.cos(a) * r);
	}

	/** Square lying in the air. */
	private static void flat(Draw d, String tex, Vec3 at, float size, float turn, int color) {
		double a = Math.toRadians(turn), c = Math.cos(a) * size / 2, s = Math.sin(a) * size / 2; Vec3 x = new Vec3(c, 0, s), z = new Vec3(-s, 0, c); d.quad(Mat.GLOW, tex, at.subtract(x).subtract(z), at.subtract(x).add(z), at.add(x).add(z), at.add(x).subtract(z), 0, 0, 1, 1, color);
	}

	/** Every head in reach is a trampoline; the one she is about to hit lights up. Only for her own player. */
	private static void trampolines(UnitView u, Draw d, float pt) {
		Vec3 me = u.at(pt), v = u.velocity(); float t = World.tick + pt;
		for (UnitView o : World.all()) {
			boolean step = o.kind == UnitKind.DEPLOYABLE && o.model.equals("hopsa_kapsel") && o.ally(); if (o == u || o.dead() || !step && o.kind != UnitKind.HERO && o.kind != UnitKind.MINION && o.kind != UnitKind.NEUTRAL || o.enemy() && o.has(Status.Type.UNSEEN)) continue;
			Vec3 head = o.at(pt).add(0, o.height + 0.1, 0); double far = head.subtract(me).horizontalDistance(); if (far > 9 || Math.abs(head.y - me.y) > 6) continue;
			boolean hit = lands(me, v, head, o.width / 2 + 0.6); if (!hit && o.ally() && !step) continue;
			float size = o.width + (hit ? 1.0f + 0.12f * (float) Math.sin(t * 0.9) : 0.7f); flat(d, "hopsa_batut", head, size, t * (hit ? 6 : 1.5f), Draw.alpha(hit ? GOLD : MINT, hit ? 1 : 0.4f * (float) Math.min(1, (9 - far) / 4)));
		}
	}

	/** Will this flight come down on the head? */
	private static boolean lands(Vec3 p, Vec3 v, Vec3 head, double reach) {
		for (int i = 0; i < 24; i++) { v = new Vec3(v.x, (v.y - 0.08) * 0.98, v.z); p = p.add(v); if (v.y < 0 && p.y <= head.y) return p.subtract(head).horizontalDistance() < reach; }
		return false;
	}

	// ---------------------------------------------------------------- looks

	@Override public void register() {
		SkyMoon sky = new SkyMoon(); ClientTickEvents.END_CLIENT_TICK.register(mc -> sky.sync());
		Looks.onProjectile("hopsa.pestka", new Seed()); Looks.onProjectile("hopsa.kapsel", new Cap()); Looks.onZone("hopsa.cap_worn", new CapWorn()); Looks.onUnit("hopsa_kapsel", HopsaClient::step);
		Looks.onFx("hopsa.cap_off", e -> { Fx.p("dot").mesh("hopsa_kapsel").at(e.at().add(0, 0.2, 0)).vel(0.05, 0.3, 0.03).gravity(0.045).collide().size(0.9f).spin(24).life(30).spawn(); glitter(e.at(), 8); });

		Looks.onFx("hopsa.step", e -> {
			UnitView u = e.on(); if (u == null) return; state(u).foot.v = -5 - Math.min(1, e.a()) * 5;
			Fx.mark("hopsa_slad", e.at(), 0.42f, u.bodyYaw() + 180, 34, 0x50202A2C); Fx.p("puff").frames(4).at(e.at().add(Fx.flat(0.25)).add(0, 0.1, 0)).each(p -> p.speed(p.pos().subtract(e.at()).multiply(1, 0, 1).scale(0.12))).size(0.25f, 0.45f).color(0x90E4DAC4, 0x30C8BCA4).life(8, 4).spawn(4);
		});
		Looks.onFx("hopsa.leap_off", e -> { Fx.ring("ring", e.at(), 0.3f, 1.8f * e.a(), 9, 0xD0A8E6CC); dust(e.at(), 12, 0.2f); Fx.p("streak").at(e.at().add(0, 0.3, 0)).spread(0.5).vel(0, 0.5, 0).jitter(0.08).stretch(1.6f).size(0.12f, 0.03f).color(MINT, 0x40A8E6CC).glow().life(9, 4).spawn(8); });
		Looks.onFx("hopsa.bounce", HopsaClient::bounce);
		Looks.onFx("hopsa.stomp", HopsaClient::stomp);

		Looks.onFx("hopsa.block", e -> {
			if (e.on() == null) return; UnitView u = e.on(); state(u).umbrella.v = -4; Vec3 at = u.at(1).add(0, 0.6, 0).add(e.dir().scale(1.9)); boolean above = e.a() > 0;
			Fx.p("flash").at(at).size(0.9f, 1.4f).color(above ? 0xE0FFF6C8 : 0x90FFF6C8).add().life(4).spawn(); Fx.p("shield").at(at).size(0.5f, 1.1f).color(0xC0A8E6CC, 0x00A8E6CC).glow().life(6).spawn(); Fx.p("spark").at(at).vel(e.dir().scale(0.2)).jitter(0.14).gravity(0.03).stretch(2).size(0.12f, 0).color(CREAM, MINT).glow().life(8, 4).spawn(above ? 8 : 4);
		});
		Looks.onFx("hopsa.kick", HopsaClient::kick);

		Looks.onZone("hopsa.leap", new ZoneLook() {
			@Override public void draw(ZoneView z, Draw d, float pt) { float t = z.progress(pt), in = Math.min(1, t * 4); d.ground(Mat.GLOW, "ring_dashed", z.at(pt), z.radius * (1.25f - t * 0.25f), z.time(pt) * 4, Draw.alpha(z.enemy() ? 0xD0FFB890 : 0xD0A8E6CC, in)); d.ground(Mat.SOFT, "hopsa_slad", z.at(pt), 0.4f + t * 0.8f, 0, Draw.alpha(0x90182428, in)); }
		});
		Looks.onFx("hopsa.land", e -> { dust(e.at(), 16, 0.2f); Fx.ring("ring", e.at(), 0.4f, e.a(), 10, 0xB0A8E6CC); if (e.on() != null) state(e.on()).foot.v = -11; });
		Looks.onZone("hopsa.pocket", new Pocket());
		Looks.onFx("hopsa.peek", e -> {
			// whatever people carry in their pockets, thrown out by a curious snout
			for (String what : new String[]{"paper", "glint", "bread_crumb", "leaf_kelp", "shell", "feather", "note"}) Fx.p(what).frames(what.equals("paper") ? 4 : 1).at(e.at()).vel(0, 0.24, 0).jitter(0.14).gravity(0.025).collide().size(0.3f, 0.24f).randomRoll().spin(14).life(26, 10).spawn();
			Fx.p("flash").at(e.at()).size(1.2f, 2).color(0xC0FFF6C8).add().life(4).spawn();
		});

		Looks.onFx("hopsa.ult_up", HopsaClient::takeOff);
		Looks.onFx("hopsa.moon_hit", HopsaClient::bonk);
		Looks.onZone("hopsa.bite", new ZoneLook() { @Override public void start(ZoneView z) { World.moonBites++; } });
		Looks.onZone("hopsa.shadow", new Shadow());
		Looks.onFx("hopsa.moon_land", HopsaClient::crash);
		Looks.onZone("hopsa.moon", new LightGround());
	}

	/** a = length of the chain, b = whose head it was */
	private static void bounce(FxEvent e) {
		float k = e.a() / 5; int c = Draw.mix(MINT, GOLD, k); Vec3 at = e.at().add(0, 0.05, 0); if (e.on() != null) state(e.on()).foot.v = -13;
		Fx.paint(9, (d, t) -> { float out = 1 - (1 - t) * (1 - t); flat(d, "hopsa_batut", at.add(0, -0.35 * Math.sin(t * Math.PI), 0), 0.9f + out * (1.2f + k), t * 60, Draw.alpha(c, 1 - t * t)); });
		Fx.p("flash").at(at).size(0.7f, 1.3f + k).color(0xE0FFF6DC).add().life(4).spawn();
		Fx.p("star").at(at).vel(0, 0.1, 0).jitter(0.15 + 0.05 * k).gravity(0.025).size(0.26f + 0.1f * k, 0).glow().color(CREAM, c).randomRoll().spin(14).life(11, 5).spawn(5 + (int) e.a() * 2);
		UnitView head = World.unit((int) e.b()); if (head == null) return;
		float before = head.girth; head.girth = before * 1.35f; Fx.later(3, () -> head.girth = before); // squashed flat for a moment
	}

	private static void stomp(FxEvent e) {
		UnitView u = e.on(); Vec3 at = e.at(); float yaw = u == null ? 0 : u.bodyYaw() + 180;
		Fx.paint(9, (d, t) -> d.ground(Mat.GLOW, "hopsa_slad", at, 1.0f + 0.5f * (1 - (1 - t) * (1 - t)), yaw, Draw.alpha(0xFFE8FFF4, (1 - t) * (1 - t)))); Fx.mark("hopsa_slad", at, 1.2f, yaw, 60, 0xA0182024);
		Fx.ring("ring", at, 0.5f, e.a(), 8, 0xF0E8FFF4); dust(at, 16, 0.22f); Fx.shake(at, 0.4f); if (u != null) state(u).foot.v = -14;
		Fx.p("streak").at(at.add(0, 0.2, 0)).each(p -> { if (p.age() == 1) { Vec3 f = Fx.flat(0.3); p.speed(new Vec3(f.x, 0.2, f.z)); } }).gravity(0.04).stretch(1.3f).size(0.14f, 0.04f).color(0xFFFFFFFF, MINT).glow().life(8, 4).spawn(10);
	}

	private static void kick(FxEvent e) {
		Fx.ring("ring_double", e.at(), 0.3f, 2.4f, 10, 0xF0FFF6C8); Fx.p("flash").at(e.at()).size(1.2f, 2.4f).color(0xE0FFF6DC).add().life(4).spawn(); dust(e.at(), 12, 0.24f); glitter(e.at(), 10); Fx.shake(e.at(), 0.3f);
		UnitView a = e.on(); if (a == null) return; List<Vec3> way = new ArrayList<>();
		Fx.paint(28, (d, t) -> {
			Vec3 now = a.at(World.partial).add(0, a.height * 0.4, 0); if (t < 0.75f && (way.isEmpty() || way.getLast().distanceTo(now) > 0.35)) way.add(now); if (way.size() > 16 || t >= 0.75f && !way.isEmpty()) way.removeFirst();
			d.ribbon(Mat.GLOW, "beam_soft", way, 0.9f, Draw.alpha(MINT, 0), Draw.alpha(CREAM, 0.7f));
		});
	}

	private static void takeOff(FxEvent e) {
		UnitView u = e.on(); if (u == null) return; State s = state(u); s.ultAt = World.tick; Vec3 at = e.at(); s.ultFrom = at.y; Fx.ring("ring", at, 2.4f, 0.4f, LEAVE, 0xB0A8E6CC);
		Fx.later(LEAVE, () -> { dust(at, 24, 0.3f); Fx.ring("ring_double", at, 0.5f, 3.6f, 12, 0xE0E8ECFF); Fx.mark("crack_small", at, 1.5f, 0, 50, 0xA0202028); Fx.beam("beam_soft", at, at.add(0, e.a(), 0), 1.6f, 16, 0xD0A8E6CC); Fx.shake(at, 0.5f); });
		BigMoon moon = new BigMoon(at.add(0, e.a() + 1.9, 0), u.yaw);
		Fx.paint(46, (d, t) -> { float age = t * 46, broken = s.bonkAt >= s.ultAt ? World.tick - s.bonkAt + World.partial : -1; if (broken < 0 && age > BONK + 4) return; if (age > 2) moon.draw(d, age - 2, broken); });
	}

	private static void bonk(FxEvent e) {
		if (e.on() != null) state(e.on()).bonkAt = World.tick; Vec3 at = e.at(); SkyMoon.flash(); Fx.shake(at, 1);
		Fx.p("flash").at(at).size(7, 16).color(0xF0FFFBE8).add().life(5).spawn();
		Fx.p("moon_dust").at(at).spread(2.5).jitter(0.45).gravity(0.03).size(0.8f, 0.3f).color(MOON, MOON_SHADE).randomRoll().spin(9).life(30, 20).spawn(26);
		Fx.p("moon_dust").mesh("hopsa_odlamek").at(at).spread(1.5).jitter(0.4).gravity(0.045).size(0.35f).spin(11).life(34, 10).spawn(8);
	}

	private static void crash(FxEvent e) {
		Vec3 at = e.at(); float r = e.a(); Fx.shake(at, 1.2f); Fx.ring("ring_double", at, 0.8f, r, 12, 0xF0FFFBE8); Fx.ring("ring", at, 0.5f, r * 1.5f, 18, 0x80E8ECFF); Fx.mark("crack", at, r, Fx.random.nextFloat() * 360, 120, 0xC01A1A28); dust(at, 26, 0.42f);
		Fx.p("flash").at(at.add(0, 1, 0)).size(4, 11).color(0xE0FFFBE8).add().life(5).spawn(); Fx.paint(12, (d, t) -> d.beam(Mat.GLOW, "beam_soft", at, at.add(0, 26 * (1 - t * 0.4), 0), 5 * (1 - t), 1, 0, Draw.alpha(0xC0F4F0DC, 1 - t)));
		Fx.p("moon_dust").at(at.add(0, 0.6, 0)).vel(0, 0.32, 0).jitter(0.36).gravity(0.035).collide().size(0.45f, 0.2f).color(MOON, MOON_SHADE).randomRoll().spin(12).life(36, 20).spawn(26);
		Fx.p("moon_dust").mesh("hopsa_odlamek").at(at.add(0, 0.8, 0)).vel(0, 0.42, 0).jitter(0.3).gravity(0.05).collide().size(0.24f).spin(15).life(50, 20).spawn(9);
	}

	private static final class Seed implements ProjectileLook {
		@Override public void draw(ProjectileView p, Draw d, float pt) {
			Vec3 at = p.at(pt); d.mesh("hopsa_pestka", at, yaw(p.vel), (p.age + pt) * 40, 0, 1);
			d.beam(Mat.GLOW, "beam_soft", at.subtract(p.vel.scale(0.6)), at, 0.03f, 0.17f, 1, 0, 0x00F6E7C0, 0xB0F6E7C0);
		}
		@Override public void end(ProjectileView p, Vec3 at, int how) {
			if (how == 0) return;
			Fx.p("shell").at(at).vel(p.vel.scale(-0.06)).jitter(0.08).gravity(0.03).size(0.14f, 0.08f).color(0xFFF2E0B4, 0xFFB98A58).randomRoll().spin(20).life(9, 5).spawn(3);
			Fx.p("flash").at(at).size(0.4f, 0.12f).color(0xE0FFF4D0).add().life(3).spawn();
		}
	}

	private static final class Cap implements ProjectileLook {
		@Override public void draw(ProjectileView p, Draw d, float pt) { Vec3 at = p.at(pt); d.mesh("hopsa_kapsel", at, yaw(p.vel) + (p.age + pt) * 50, 0, 70, 0.9f); d.beam(Mat.GLOW, "beam_soft", at.subtract(p.vel.scale(1.6)), at, 0.02f, 0.4f, 1, 0, 0x00FFFFFF, 0x90E8F4FF); }
		@Override public void tick(ProjectileView p) { Fx.p("glint").at(p.pos).spread(0.15).size(0.34f, 0).glow().color(0xE0FFFFFF, 0x80C8E8FF).life(7).spawn(); }
		@Override public void end(ProjectileView p, Vec3 at, int how) { glitter(at, 9); Fx.p("flash").at(at).size(0.8f, 0.3f).color(0xD0F4FAFF).add().life(3).spawn(); }
	}

	/** The cap sits on somebody's head: a = unit, b = 1 while they crouch to shake it off. */
	private static final class CapWorn implements ZoneLook {
		@Override public void draw(ZoneView z, Draw d, float pt) {
			UnitView u = World.unit((int) z.a); if (u == null || u.dead()) return;
			float t = z.time(pt), left = 1 - z.progress(pt), in = Math.min(1, t / 5), drop = (1 - in) * (1 - in), shaky = z.b > 0 ? (float) Math.sin(t * 2.4) * 16 : 0; Vec3 at = u.at(pt).add(0, u.height + 0.16 + Math.sin(t * 0.18) * 0.04 + drop, 0);
			d.mesh("hopsa_kapsel", at, t * 4, 90 + shaky, shaky, 1.15f); if (left < 0.25f && (int) (t / 3) % 2 == 1) return;
			flat(d, "hopsa_batut", at.add(0, 0.06, 0), 1.5f, -t * 4, Draw.alpha(GOLD, 0.8f * in)); if (!z.enemy()) d.sprite(Mat.GLOW, "arrow_up", at.add(0, 0.6 + Math.abs(Math.sin(t * 0.2)) * 0.2, 0), 0.45f, 180, 0xE0FFE0A0);
		}
	}

	/** A cap stuck to a wall: a step in the air for her alone. */
	private static void step(UnitView u, Draw d, float pt) {
		float t = World.tick - u.bornTick + pt; Vec3 at = u.at(pt).add(0, 0.08, 0); d.mesh("hopsa_kapsel", t < 8 ? "stick" : "idle", t / 20, at, u.yaw, 90, 0, 1.3f, -1, 0); if (!u.ally() || t > 130 && (int) (t / 3) % 2 == 1) return;
		flat(d, "hopsa_batut", at.add(0, -0.12, 0), 1.5f, t * 3, Draw.alpha(GOLD, 0.75f)); float glint = t % 34 / 10; if (glint < 1) d.sprite(Mat.LIGHT, "glint", at.add(d.right.scale(0.25)).add(0, 0.15, 0), 0.8f * (float) Math.sin(glint * Math.PI), glint * 60, 0xE0FFF6DC);
	}

	/** What the foe has left in the pockets: a = unit, b = four cooldowns of 6 bits. Only Hopsa's team can read it. */
	private static final class Pocket implements ZoneLook {
		@Override public void draw(ZoneView z, Draw d, float pt) {
			UnitView u = World.unit((int) z.a); HeroDef def = u == null ? null : Heroes.def(u.model); if (def == null || u.dead()) return;
			float t = z.time(pt), in = Math.min(1, t / 5), a = Math.min(in, (z.ticks - t) / 8), pop = 1 + 0.5f * (1 - in); Vec3 at = u.at(pt).add(0, u.height + (z.enemy() ? 0.7 : 1.35), 0);
			float blink = t % 46 < 4 ? 0.15f : 1; d.sprite(Mat.GLOW, "eye", at, 0.6f * pop, 0.6f * pop * blink, 0, 0, 1, Draw.alpha(0xFFFFF4C0, a)); if (z.enemy()) return;
			for (int i = 0; i < 4; i++) {
				float left = ((int) z.b >> i * 6 & 63) / 63f; Vec3 c = at.add(d.right.scale((i - 1.5) * 0.42)).subtract(d.up.scale(0.48)); double h = 0.18 * pop; Vec3 r = d.right.scale(h), up = d.up.scale(h);
				int tone = Draw.alpha(left > 0 ? 0xFF6A6A80 : -1, a); d.quad(Mat.GLOW, HudPen.gui("ability/" + u.model + "_" + def.abilities.get(i).id()), c.subtract(r).add(up), c.subtract(r).subtract(up), c.add(r).subtract(up), c.add(r).add(up), 0, 0, 1, 1, tone, tone);
				// a bar under the picture: full and mint = ready to be used against you
				Vec3 low = c.subtract(d.up.scale(h + 0.05)); d.beam(Mat.GLOW, "beam_core", low.subtract(r), low.subtract(r).add(r.scale(2 * (1 - left))), 0.06f, 1, 0, Draw.alpha(left > 0 ? 0xFFB9B6C8 : MINT, a));
			}
		}
	}

	/** Grows during the whole flight, so everybody can read where the piece comes down. */
	private static final class Shadow implements ZoneLook {
		@Override public void draw(ZoneView z, Draw d, float pt) {
			float t = z.progress(pt), late = Math.max(0, (t - 0.7f) / 0.3f); Vec3 at = z.at(pt); int rim = z.enemy() ? 0xFFFF9478 : 0xFFE8ECFF;
			d.ground(Mat.SOFT, "shadow", at, z.radius * (0.3f + t * 0.95f), 0, Draw.alpha(0xFF0C0C22, 0.45f + t * 0.55f)); d.ground(Mat.GLOW, "ring", at, z.radius, z.time(pt), Draw.alpha(rim, Math.min(1, t * 6) * (0.75f + 0.25f * (float) Math.sin(t * t * 60))));
			d.ground(Mat.GLOW, "ring_dashed", at, z.radius * (1.9f - t * 0.9f), z.time(pt) * 5, Draw.alpha(rim, t * 0.7f)); if (late > 0) d.beam(Mat.GLOW, "beam_soft", at, at.add(0, 40, 0), 1 + late * 4, 1, 0, Draw.alpha(0x70F4F0DC, late));
		}
		@Override public void tick(ZoneView z) { if (z.age > 6) Fx.p("moon_dust").at(z.pos.add(Fx.flat(z.radius * Math.sqrt(Fx.random.nextDouble()))).add(0, 0.1, 0)).vel(0, 0.03 + z.age * 0.004, 0).size(0.14f, 0.05f).color(0xC0F4F0DC, 0x40B9B6C8).glow().life(12).spawn(); }
	}

	/** The piece of moon and the light ground around it: things float, dust falls upwards. */
	private static final class LightGround implements ZoneLook {
		@Override public void tick(ZoneView z) { if (z.age % 2 == 0) Fx.p("moon_dust").at(z.pos.add(Fx.flat(z.radius * Math.sqrt(Fx.random.nextDouble())))).vel(0, 0.05, 0).size(0.18f, 0.05f).color(0xE0F4F0DC, 0x40B9B6C8).glow().fade(0.2f, 0.5f).life(34, 14).spawn(); }
		@Override public void draw(ZoneView z, Draw d, float pt) {
			float t = z.time(pt), in = Math.min(1, t / 8), out = Math.min(1, (z.ticks - t) / 12f), on = Math.min(in, out); Vec3 at = z.at(pt); double sink = (1 - out) * 1.8;
			float left = z.ticks - t; String clip = t < 12 ? "land" : left < 16 ? "gone" : "idle"; d.mesh("hopsa_odlamek", clip, (left < 16 ? 16 - left : t) / 20, at.add(0, -0.1, 0), z.yaw, 11, 7, 1.25f, -1, 0);
			// where it lies it is night
			d.ground(Mat.SOFT, "shadow", at, z.radius * 1.25f, 0, Draw.alpha(0xD8101030, on)); d.ground(Mat.GLOW, "ring", at, z.radius, t * 0.5f, Draw.alpha(0x90C8D0FF, on));
			for (int i = 0; i < 16; i++) { double a = i * 2.4, r = z.radius * Math.sqrt((i + 3) / 20.0); d.ground(Mat.GLOW, "star", at.add(Math.cos(a) * r, 0, Math.sin(a) * r), 0.13f + i % 3 * 0.05f, i * 40, Draw.alpha(i % 4 == 0 ? CREAM : 0xFFFFFFFF, on * (0.35f + 0.65f * Math.abs((float) Math.sin(t * 0.09 + i * 1.7))))); }
			float wave = t % 40 / 40; d.ground(Mat.GLOW, "ring", at, z.radius * (1 - wave), 0, Draw.alpha(0x70E8ECFF, on * wave * (1 - wave) * 4));
			for (int i = 0; i < 7; i++) { double a = i * 0.9 + t * 0.012, r = 1.7 + i % 4 * 0.95; d.mesh("hopsa_odlamek", at.add(Math.cos(a) * r, in * (0.7 + i % 3 * 0.55) + Math.sin(t * 0.07 + i * 2) * 0.22 - sink, Math.sin(a) * r), i * 70 + t * 1.3f, t * 0.9f + i * 40, 0, 0.13f + i % 3 * 0.05f); }
		}
		@Override public void end(ZoneView z) { Fx.p("moon_dust").at(z.pos.add(0, 0.8, 0)).spread(0.8).jitter(0.12).size(0.4f, 0.1f).color(MOON, MOON_SHADE).randomRoll().life(18, 8).spawn(16); }
	}

	private static void dust(Vec3 at, int n, float speed) { Fx.p("dust").frames(4).at(at.add(0, 0.12, 0)).each(p -> { if (p.age() == 1) { Vec3 f = Fx.flat(speed); p.speed(new Vec3(f.x, 0.03, f.z)); } }).drag(0.14).size(0.5f, 0.9f).color(0xC0D8CBB0, 0x60B8A890).life(12, 6).spawn(n); }
	private static void glitter(Vec3 at, int n) { Fx.p("spark").at(at).jitter(0.16).gravity(0.015).stretch(2).size(0.12f, 0).glow().color(0xFFFFFFFF, 0xFFA8C8E0).life(8, 4).spawn(n); }
	private static float yaw(Vec3 v) { return (float) Math.toDegrees(Math.atan2(-v.x, v.z)); }

	// ---------------------------------------------------------------- own screen

	/** Under the crosshair a mouthful of seeds, above it the five toes of the chain. The dot opens its three legs only in the air, where she can shoot. */
	@Override public boolean hud(HudPen p, UnitView u) {
		int seeds = World.ammo, chain = (int) World.gauges[2]; boolean ground = u.onGround(); float stomp = World.gauges[1], fuse = World.gauges[3], squat = World.gauges[4];
		p.rect(-0.75f, -0.75f, 1.5f, 1.5f, -1);
		for (int i = 0; i < 3; i++) { p.push(); p.rotate(i * 120); p.rect(-0.6f, ground ? -7 : -9, 1.2f, 3.5f, ground ? 0x60FFFFFF : 0xF0FFFFFF); p.pop(); }
		int max = Math.max(World.ammoMax, seeds); for (int i = 0; i < max; i++) { p.push(); p.rotate((i - (max - 1) / 2f) * -12); p.rect(-1.6f, 12.6f, 3.2f, 5.2f, 0x60101820); p.rect(-1.1f, 13.1f, 2.2f, 4.2f, i < seeds ? CREAM : 0x40F6E7C0); p.pop(); }
		if (chain > 0) for (int i = 0; i < 5; i++) {
			float s = 5 - i * 0.55f; boolean lit = i < chain; p.push(); p.rotate(-32 + i * 15.5f); p.rect(-s / 2 - 0.5f, -22.5f - s / 2, s + 1, s + 1, 0x70101820); p.rect(-s / 2, -22 - s / 2, s, s, lit ? Draw.alpha(Draw.mix(MINT, GOLD, chain / 5f), 0.35f + 0.65f * fuse) : 0x38FFFFFF); p.pop();
		}
		if (chain > 0 && fuse < 1) p.arc(0, 0, 27.5f, 1.2f, -0.1f, 0.2f * fuse, 0xE0FFB070);
		if (stomp > 0) p.arc(0, 0, 24, 1.4f, 0.3f, 0.12f * (1 - stomp), 0x90A8E6CC);
		if (squat > 0) p.arc(0, 0, 24, 2, 0.7f - 0.12f, 0.24f * squat, squat >= 0.95f ? GOLD : MINT);
		return true;
	}

	@Override public float zoom(UnitView u) { int t = World.tick - state(u).ultAt; return u.flag(0) ? 1.08f : t > LEAVE && t < CRASH ? 1.18f : 1 + 0.015f * World.gauges[2] + 0.05f * World.gauges[4]; }

	/** Up to the moon, over to the target, down with the piece. The rest of the time she hops in the picture instead of the picture hopping with her. */
	@Override public float tilt(UnitView u) {
		float t = World.tick - state(u).ultAt + World.partial, look = u.pitchAt(World.partial); if (t < 0 || t > CRASH + 6) return 0;
		float turn = ramp(t, BONK + 2, DIVE + 1); return (ramp(t, 1, LEAVE + 2) - turn) * (-52 - look) + (turn - ramp(t, CRASH - 3, CRASH + 6)) * (36 - look);
	}

	@Override public Vec3 camera(UnitView u) {
		State s = state(u); float pt = Minecraft.getInstance().getDeltaTracker().getGameTimeDeltaPartialTick(true), t = World.tick - s.ultAt + pt, far = t < 0 || t > CRASH + 6 ? 0 : ramp(t, 2, BONK) - ramp(t, CRASH - 6, CRASH + 5);
		Vec3 feet = u.at(pt); double behind = Math.min(6, (feet.y - s.ultFrom) * 0.25) * (ramp(t, LEAVE, BONK) - ramp(t, BONK, DIVE)), calm = Mth.lerp(pt, s.eyeBefore, s.eye) - feet.y; if (calm > 0.05) calm = Math.min(calm, room(feet.add(0, 1.9, 0), 1.6)); return new Vec3(0, calm * (1 - far) - 0.75 * far - Math.max(0, behind), 5.5 * far);
	}

	/** Free height above a point, at most so much. */
	private static double room(Vec3 p, double most) {
		Minecraft mc = Minecraft.getInstance(); HitResult hit = mc.level.clip(new ClipContext(p, p.add(0, most, 0), ClipContext.Block.VISUAL, ClipContext.Fluid.NONE, mc.player)); return hit.getType() == HitResult.Type.MISS ? most : Math.max(0, hit.getLocation().y - p.y - 0.3);
	}

	private static float ramp(float t, float from, float to) { return (float) Mth.smoothstep(Math.clamp((t - from) / (to - from), 0, 1)); }
}
