package niskowoda.client.hero.glusza;

import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientLifecycleEvents;
import net.fabricmc.fabric.api.client.event.lifecycle.v1.ClientTickEvents;
import net.fabricmc.fabric.api.client.rendering.v1.hud.HudElementRegistry;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import niskowoda.Niskowoda;
import niskowoda.client.fx.CommonLooks;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Fx;
import niskowoda.client.fx.Looks;
import niskowoda.client.fx.Mat;
import niskowoda.client.fx.ZoneLook;
import niskowoda.client.hero.HeroClient;
import niskowoda.client.hud.Hud;
import niskowoda.client.hud.HudPen;
import niskowoda.client.hud.Minimap;
import niskowoda.client.model.Animator;
import niskowoda.client.model.Pose;
import niskowoda.client.world.CameraRig;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.Vision;
import niskowoda.client.world.World;
import niskowoda.client.world.ZoneView;
import niskowoda.core.Status;

public final class GluszaClient extends HeroClient {
	private static final int INK = 0xFF0F1A1C, BRONZE = 0xFF2F4B45, VERDI = 0xFF61947F, PALE = 0xFFBCD6B4, BONE = 0xFFF0EBD2, FLESH = 0xFF784755, FLESH_DARK = 0xFF4A2836, BLOOD = 0xFFC8606A, EYE = 0xFFEEF6DA, NIGHT = 0x0A1412;
	private static final Vec3 UP = new Vec3(0, 1, 0);
	private static final double LOOK = Math.cos(Math.toRadians(30));
	/** The thrown bell is bigger than the one on her neck. */
	private static final float WORN = 0.66f, THROWN = 1.8f;
	/** Height of the ghost bell above her feet. */
	private static final double HANG = 4.4;
	private static final SoundSource[] HUSHED = {SoundSource.WEATHER, SoundSource.BLOCKS, SoundSource.HOSTILE, SoundSource.NEUTRAL, SoundSource.PLAYERS, SoundSource.AMBIENT, SoundSource.RECORDS};

	private static final class State {
		float alpha = 1, alphaPrev = 1, walked; boolean left;
		int lashAt = -99, lashUnit, trailUntil; Vec3 lashEnd = Vec3.ZERO; boolean wall;
		/** Eye on the own HUD, 0 closed. */
		float open;
	}
	private static State state(UnitView u) { if (!(u.data instanceof State)) u.data = new State(); return (State) u.data; }

	/** What this player still hears, 1 = everything. */
	private float hearing = 1, applied = 1;
	/** How dark her night is for this player, 0..1. */
	private float gloom, gloomWas;
	/** Ticks until the own heartbeat sounds again inside the silence. */
	private int heart;
	/** Own Glusza: how deep in hiding, 0..1, and when she may sigh about it again. */
	private float hiding; private int vanishAt, noticeAt; private boolean seen;

	// ---------------------------------------------------------------- body

	@Override public void animate(UnitView u, Animator a, float dt) {
		float speed = (float) u.velocity().horizontalDistance() * 20; boolean walks = speed > 0.6f && u.onGround() && !u.is(UnitView.S_FORCED);
		a.loop("stalk", u.flag(2) && !u.flag(0) && walks ? 1 : 0, speed * 0.46f / 3.2f); a.loop("headless", u.flag(0) && walks ? 1 : 0, speed * 0.48f / 3.2f); a.loop("leap", u.flag(1) ? 1 : 0);
		if (walks && a.current().equals("ult_loop")) a.stop();
	}

	@Override public void pose(UnitView u, Pose p, float dt) {
		boolean headless = u.flag(0); p.show("bell", !headless); p.show("stump", headless);
		p.show("tongue1", lashTime(u) > 8);
		// the eye turns to the nearest enemy, never to a friend
		UnitView prey = null; double best = 900; for (UnitView v : World.all()) if (v.hero() && v.team != u.team && !v.dead()) { double d = v.pos.distanceToSqr(u.pos); if (d < best) { best = d; prey = v; } }
		if (prey != null) { float side = Mth.wrapDegrees(yaw(prey.pos.subtract(u.pos)) - u.bodyYaw()); p.addPos("pupil", Math.clamp(side / 45, -1.3f, 1.3f), 0, 0); }
	}

	@Override public float alpha(UnitView u, float common) { State s = state(u); return Mth.lerp(World.partial, s.alphaPrev, s.alpha); }

	/** A little wider and faster while nobody looks. */
	@Override public float zoom(UnitView u) { return 1 + 0.07f * hiding; }

	/** The moment she drops out of everybody's sight, and the moment somebody finds her, only for her own player. */
	private void feel() {
		boolean hidden = World.gauges[1] >= 1, watched = World.gauges[0] > 0.5f; if (hidden && hiding < 0.05f && World.tick > vanishAt) { vanishAt = World.tick + 80; CommonLooks.ui("glusza.silence", 1.15f, 0.55f); }
		if (watched && !seen && World.tick > noticeAt) { noticeAt = World.tick + 30; CommonLooks.ui("glusza.impact", 0.55f, 0.4f); } seen = watched; hiding += ((hidden ? 1 : 0) - hiding) * (hidden ? 0.12f : 0.35f);
	}

	@Override public void tick(UnitView u) {
		if (u.mine()) feel();
		State s = state(u); boolean unseen = u.has(Status.Type.UNSEEN); double far = CameraRig.pos.distanceTo(u.center(1)); float want = 1;
		if (unseen) want = u.mine() ? 0.72f : u.ally() ? 0.45f : (float) Math.max(0, 1 - far / 13) * (Math.floorMod(World.tick / 2 * 7 + u.id, 5) < 2 ? 0.12f : 0.3f);
		s.alphaPrev = s.alpha; s.alpha += (want - s.alpha) * (want > s.alpha ? 0.45f : 0.3f);
		if (u.flag(0) && far < 30 && (!unseen || !u.enemy()) && World.tick % 3 == 0) Fx.p("smoke").frames(4).at(u.socket("head")).spread(0.12).vel(0, 0.05, 0).drag(0.04).size(0.35f, 0.8f).color(0xB0131F1C, 0x20203432).randomRoll().life(16, 6).spawn();
		// she makes no sound, but she is wet
		s.walked += (float) u.velocity().horizontalDistance();
		if (s.walked > 1.1f && u.onGround()) {
			s.walked = 0; s.left = !s.left; if (far < 24) { double r = Math.toRadians(u.yaw), k = s.left ? -0.34 : 0.34; Fx.mark("glusza_slad", u.pos.add(-Math.cos(r) * k, 0, -Math.sin(r) * k), 0.34f, u.yaw + 180 + (s.left ? -14 : 14), 60, 0xB0162826); }
		}
		if (World.tick < s.trailUntil && (!unseen || !u.enemy())) { ink(u.center(1), 2, 0.05f, 0.9f); Fx.p("drop").at(u.center(1)).spread(0.7).gravity(0.03).size(0.16f).color(0xE02C5450).life(14, 6).spawn(2); }
	}

	// ---------------------------------------------------------------- tongue

	private static float lashTime(UnitView u) { return World.tick - state(u).lashAt + World.partial; }

	@Override public void draw(UnitView u, Draw d, float pt) {
		State s = state(u); float t = lashTime(u);
		if (t <= 8 && !u.flag(0)) {
			Vec3 from = u.socket("muzzle"), to = s.lashEnd; UnitView v = World.unit(s.lashUnit); if (v != null && !v.dead()) to = v.at(pt).add(s.lashEnd);
			float out = t < 2 ? 1 - (1 - t / 2) * (1 - t / 2) : t < 3 ? 1 : 1 - (t - 3) / 5 * ((t - 3) / 5), slack = t < 2 ? 0.12f : t < 3 ? 0 : (t - 3) / 5; tongue(d, from, from.lerp(to, out), slack, t);
		}
		if (u.mine()) looks(u, d, pt);
	}

	/** Where the enemies near her look, for her player only: pale while it misses her, red when it does not. */
	private static void looks(UnitView u, Draw d, float pt) {
		for (UnitView v : World.all()) {
			if (!v.hero() || !v.enemy() || v.dead() || !v.visible || v.has(Status.Type.TRAPPED)) continue; Vec3 at = v.at(pt); double far = at.distanceTo(u.pos); if (far > 32) continue;
			boolean on = watching(v.id); float yaw = v.yawAt(pt); d.ground(Mat.GLOW, "glusza_wzrok", at.add(Vec3.directionFromRotation(0, yaw).scale(3.6)), 3.6f, 3.6f, yaw + 180, 0, 1, Draw.alpha(on ? 0xD0F0A090 : 0x90DDEED2, (float) Math.min(1, (32 - far) / 6)));
		}
	}

	private static boolean watching(int id) { for (int i = 2; i < 5; i++) if (Math.round(World.gauges[i]) == id) return true; return false; }

	/** A real, square-cut tongue between two points with the heart at the end. Slack makes it whip about. */
	private static void tongue(Draw d, Vec3 a, Vec3 tip, float slack, float t) {
		Vec3 dir = tip.subtract(a); double len = dir.length(); if (len < 0.15) return; dir = dir.scale(1 / len); Vec3 side = dir.cross(UP); side = side.lengthSqr() < 1e-4 ? new Vec3(1, 0, 0) : side.normalize(); Vec3 up = side.cross(dir);
		int n = (int) Math.clamp(Math.round(len / 0.36), 3, 32); Vec3 last = null; double lastW = 0; double whip = slack * Math.min(1.1, len * 0.22);
		for (int i = 0; i <= n; i++) {
			double s = i / (double) n, env = Math.sin(s * Math.PI) * whip; Vec3 p = a.lerp(tip, s).add(side.scale(env * Math.sin(s * 10 + t * 1.7))).add(up.scale(env * 0.7 * Math.cos(s * 8 + t * 1.3) - Math.sin(s * Math.PI) * slack * 0.5)); double w = 0.165 - 0.085 * s + 0.04 * Math.max(0, Math.sin(s * 9 - t * 2.4));
			if (last != null) { boolean odd = i % 2 == 0; box(d, last, p, side, up, lastW, w, odd ? FLESH : 0xFF6A3D4B, odd ? 0xFF9C6A70 : 0xFF8A5862, FLESH_DARK); } last = p; lastW = w;
		}
		d.mesh("glusza_serce", "idle", t / 20, tip, yaw(dir), 90 + (float) Math.toDegrees(Math.asin(dir.y)), t * 8, 1.5f, -1, 0);
	}

	/** One link: twice as wide as thick. */
	private static void box(Draw d, Vec3 a, Vec3 b, Vec3 side, Vec3 up, double wa, double wb, int sides, int top, int bottom) {
		Vec3 a0 = a.add(side.scale(-wa)).add(up.scale(wa * 0.55)), a1 = a.add(side.scale(wa)).add(up.scale(wa * 0.55)), a2 = a.add(side.scale(wa)).add(up.scale(-wa * 0.55)), a3 = a.add(side.scale(-wa)).add(up.scale(-wa * 0.55));
		Vec3 b0 = b.add(side.scale(-wb)).add(up.scale(wb * 0.55)), b1 = b.add(side.scale(wb)).add(up.scale(wb * 0.55)), b2 = b.add(side.scale(wb)).add(up.scale(-wb * 0.55)), b3 = b.add(side.scale(-wb)).add(up.scale(-wb * 0.55));
		solid(d, Mat.CUTOUT, a0, a1, b1, b0, top); solid(d, Mat.CUTOUT, a3, a2, b2, b3, bottom); solid(d, Mat.CUTOUT, a1, a2, b2, b1, sides); solid(d, Mat.CUTOUT, a0, a3, b3, b0, sides);
	}

	/** Plain colour: the middle texels of a white picture. */
	private static void solid(Draw d, Mat m, Vec3 a, Vec3 b, Vec3 c, Vec3 e, int color) { d.quad(m, "dot", a, b, c, e, 0.45f, 0.45f, 0.55f, 0.55f, color); }

	// ---------------------------------------------------------------- looks of effects

	@Override public void register() {
		ClientTickEvents.END_CLIENT_TICK.register(this::hush);
		HudElementRegistry.addLast(Niskowoda.id("glusza"), this::overlay);
		// first of all, so that the darkness lies under the bars and the map; the match HUD must be registered by then
		ClientLifecycleEvents.CLIENT_STARTED.register(mc -> HudElementRegistry.addFirst(Niskowoda.id("glusza_dark"), this::darkness));

		Looks.onFx("glusza.jezyk", e -> {
			UnitView u = e.on(); if (u == null) return; State s = state(u); s.lashAt = World.tick; s.lashUnit = (int) e.a(); s.wall = e.b() > 0; UnitView v = World.unit(s.lashUnit); s.lashEnd = v == null ? e.at() : e.at().subtract(v.pos);
			if (s.wall && v == null) Fx.later(2, () -> { Fx.p("drop").at(e.at()).jitter(0.14).gravity(0.03).size(0.16f).color(0xE0784755).life(10, 5).spawn(5); Fx.p("dust").frames(4).at(e.at()).jitter(0.04).size(0.4f, 0.6f).color(0xB0B8B8A0, 0x40909888).life(9, 4).spawn(3); });
		});
		Looks.onFx("glusza.trafienie", e -> {
			boolean third = e.a() >= 3; Fx.p("flash").at(e.at()).size(third ? 0.9f : 0.55f, third ? 1.7f : 0.9f).color(0xE0F0EBD2).glow().life(3).spawn();
			Fx.p("drop").at(e.at()).vel(0, 0.08, 0).jitter(third ? 0.24 : 0.15).gravity(0.035).collide().size(0.2f, 0.12f).color(BLOOD, FLESH_DARK).life(14, 8).spawn(third ? 14 : 7);
			Fx.p("heart").at(e.at()).vel(0, 0.03, 0).size(third ? 0.8f : 0.45f, third ? 1.5f : 0.7f).color(0xD0C8606A, 0x00C8606A).glow().life(third ? 9 : 6).spawn();
			if (third && e.on() != null) { Fx.ring("ring", e.on().pos, 1.4f, 0.3f, 8, 0xD0C8606A); Fx.shake(e.at(), 0.3f); }
		});
		Looks.onFx("glusza.zza_plecow", e -> {
			Vec3 at = e.at(); ink(at, 9, 0.12f, 1.1f); Fx.shake(at, 0.4f); UnitView u = e.on(); Vec3 off = u == null ? Vec3.ZERO : at.subtract(u.pos);
			Fx.paint(12, (d, t) -> { float age = t * 12, shut = Math.min(1, age / 3), back = Math.max(0, age - 7) / 5; bite(d, u == null ? at.add(0, -1, 0) : u.at(World.partial), u == null ? 0.6 : u.width * 0.5 + 0.35, u == null ? 1 : u.height * 0.55, shut * shut * (1 - back), 1 - back); });
			Fx.later(3, () -> { Fx.p("drop").at(at).vel(0, 0.1, 0).jitter(0.26).gravity(0.035).collide().size(0.24f, 0.14f).color(BLOOD, FLESH_DARK).life(18, 8).spawn(16); Fx.ring("ring", at.subtract(off), 0.3f, 2.2f, 9, 0xC0EEF6DA); });
		});
		Looks.onFx("glusza.bicie", e -> {
			float r = e.a(); Vec3 c = e.at(); Fx.shake(c, 0.35f);
			Fx.paint(10, (d, t) -> { float k = Math.min(1, t * 10 / 8), a = 1 - t * t; d.ground(Mat.GLOW, "ring_double", c, 0.6f + r * k, 0, Draw.alpha(0xB0BCD6B4, a)); hoop(d, c.add(0, 2.1, 0), 0.5 + r * k * 0.96, 0.34f * a, Draw.alpha(0xC0EEF6DA, a)); hoop(d, c.add(0, 1.1, 0), 0.4 + r * k * 0.8, 0.2f * a, Draw.alpha(0x9061947F, a)); });
			for (int i = 0; i < 14; i++) { double q = i / 14.0 * Math.PI * 2; Fx.p("dust").frames(4).at(c.add(Math.cos(q), 0.15, Math.sin(q))).vel(Math.cos(q) * 0.55, 0.01, Math.sin(q) * 0.55).drag(0.08).size(0.5f, 0.9f).color(0xA0A8B4A0, 0x3088948A).life(12, 4).spawn(); }
		});
		Looks.onFx("glusza.poczul", e -> { UnitView u = e.on(); Fx.p("flash").at(e.at()).size(0.4f, 1.1f).color(0xC0BCD6B4).glow().life(4).spawn(); if (u != null && u.hero()) Fx.paint(60, (d, t) -> { if (!u.dead()) d.sprite(Mat.GLOW, "eye", u.at(World.partial).add(0, u.height + 0.7, 0), 0.5f, 0.5f * Math.min(1, Math.min(t * 12, (1 - t) * 8)), 0, 0, 1, 0xE0EEF6DA); }); });

		Looks.onZone("glusza.cisza", new Hush());
		Looks.onFx("glusza.kara", e -> {
			Vec3 at = e.at(); UnitView u = e.on(); Fx.ring("ring_double", at, 2.6f, 0.3f, 7, 0xE0C8606A); Fx.mark("crack_small", at, 1.1f, Fx.random.nextFloat() * 360, 50, 0xA0101A18); Fx.shake(at, 0.4f);
			Fx.later(4, () -> { Fx.p("flash").at(at.add(0, 1, 0)).size(1.2f, 2.4f).color(0xD0E88478).glow().life(4).spawn(); ink(at.add(0, 1, 0), 8, 0.13f, 1); });
			if (u != null) Fx.paint(22, (d, t) -> { if (!u.dead()) d.sprite(Mat.GLOW, "status_silence", u.at(World.partial).add(0, u.height + 0.6 + t * 0.4, 0), 0.85f, 0, Draw.alpha(0xFFE8A090, t > 0.6f ? (1 - t) / 0.4f : 1)); });
		});

		Looks.onZone("glusza.dzwon.warn", new ZoneLook() {
			@Override public void draw(ZoneView z, Draw d, float pt) {
				float t = z.progress(pt); Vec3 at = z.at(pt); int rim = z.enemy() ? 0xE0E88478 : 0xD0BCD6B4; d.ground(Mat.SOFT, "shadow", at, z.radius * (0.5f + t * 0.95f), 0, Draw.alpha(0xF00A1412, 0.35f + t * 0.65f)); d.ground(Mat.GLOW, "glusza_zeby", at, z.radius * (1.9f - 0.8f * t), z.time(pt) * 3, rim);
				d.ground(Mat.GLOW, "ring", at, z.radius, 0, Draw.alpha(rim, 0.5f));
			}
		});
		Looks.onFx("glusza.rzut", e -> {
			UnitView u = e.on(); if (u == null) return; Vec3 a = u.socket("head"), b = e.at(); float turn = u.bodyYaw(); int n = (int) e.a(); ink(a, 5, 0.06f, 0.7f);
			Fx.paint(n, (d, t) -> flight(d, a, b, t, 3.4, turn, 46 + 314 * t, WORN + (THROWN - WORN) * t));
			for (int i = 1; i < n; i += 2) { float t = i / (float) n; Fx.later(i, () -> Fx.p("drop").at(arc(a, b, t, 3.4)).spread(0.7).gravity(0.03).size(0.18f).color(0xE0437367).life(12, 6).spawn(3)); }
		});
		Looks.onZone("glusza.dzwon", new Cover());
		Looks.onFx("glusza.powrot", e -> { UnitView u = e.on(); if (u == null) return; Vec3 a = e.at(); Fx.p("dust").frames(4).at(a.add(0, 0.2, 0)).spread(1.4).vel(0, 0.03, 0).size(0.6f, 1).color(0xA0B0B8A4, 0x4088948A).life(12, 6).spawn(8); Fx.paint((int) e.a(), (d, t) -> { float k = t * t * (3 - 2 * t); flight(d, a, u.at(World.partial).add(0, 2, 0), k, 1.6, u.bodyYaw(), 46 * k, THROWN + (WORN - THROWN) * k); }); });

		Looks.onFx("glusza.skok", e -> { UnitView u = e.on(); if (u == null) return; state(u).trailUntil = World.tick + (int) e.a(); if (e.b() > 0 && u.enemy()) return; ink(e.at().add(0, 0.6, 0), 9, 0.12f, 1.2f); Fx.ring("ring", e.at(), 0.4f, 2.2f, 9, 0xB061947F); Fx.p("splash").frames(4).at(e.at().add(0, 0.5, 0)).size(1.6f, 1.9f).color(0xE02C5450).life(8).spawn(); });
		Looks.onZone("glusza.ladowanie", new ZoneLook() { @Override public void draw(ZoneView z, Draw d, float pt) { float t = z.progress(pt), a = z.enemy() && z.a > 0 ? 0.25f : 1; d.ground(Mat.SOFT, "shadow", z.at(pt), 0.4f + t, 0, Draw.alpha(0xC00A1412, t * a)); d.ground(Mat.GLOW, "ring_dashed", z.at(pt), 1.5f - t * 0.4f, z.time(pt) * 6, Draw.alpha(0xB0BCD6B4, a * Math.min(1, t * 5))); } });
		Looks.onFx("glusza.laduje", e -> { boolean secret = e.on() != null && e.on().enemy() && e.on().has(Status.Type.UNSEEN); Fx.mark("shadow", e.at(), 1.1f, 0, 50, 0x9010201E); if (secret) return; ink(e.at().add(0, 0.3, 0), 7, 0.15f, 0.9f); Fx.ring("ring", e.at(), 0.3f, 1.9f, 8, 0x9061947F); });

		Looks.onFx("glusza.wstaje", e -> { UnitView u = e.on(); if (u == null) return; int n = (int) e.a();
			// the dark runs together under her feet and the ghost of the great bell sinks out of the sky
			Fx.paint(n, (d, t) -> { Vec3 at = u.at(World.partial); d.ground(Mat.SOFT, "shadow", at, 1 + 4.5f * t, 0, Draw.alpha(0xC00A1412, t)); d.ground(Mat.GLOW, "glusza_zeby", at, 9 - 2.5f * t, t * 40, Draw.alpha(0xD0BCD6B4, Math.min(1, t * 3))); d.mesh("glusza_dzwon", null, 0, at.add(0, HANG + 7 * (1 - t) * (1 - t), 0), 0, 0, 0, 1.9f, Draw.alpha(0x628BB698, t), 0); });
			for (int i = 0; i < n - 4; i += 2) Fx.later(i + 1, () -> { for (int k = 0; k < 3; k++) { Vec3 out = Fx.flat(3.4 + Fx.random.nextDouble()); Fx.p("smoke").frames(4).at(u.pos.add(out).add(0, 0.15, 0)).vel(out.scale(-0.09).add(0, 0.015, 0)).size(1.1f, 0.5f).color(0xC0131F1C, 0x60203432).fade(0.3f, 0.3f).randomRoll().life(10).spawn(); } });
		});
		Looks.onZone("glusza.noc", new Night());
		Looks.onFx("glusza.uderzenie", e -> {
			UnitView u = e.on(); Vec3 c = e.at(); Fx.shake(c, 0.6f); Fx.ring("ring_double", c, 0.8f, 14, 13, 0xC0BCD6B4);
			Fx.paint(12, (d, t) -> { Vec3 at = u == null ? c : u.at(World.partial); float k = 1 - (1 - t) * (1 - t), a = 1 - t; for (int i = 0; i < 3; i++) hoop(d, at.add(0, 5.4 - i * 1.7, 0), 1 + (15 - i * 3) * k, 0.5f * a, Draw.alpha(i == 1 ? 0xC0EEF6DA : 0xA061947F, a)); });
			Fx.p("dust").frames(4).at(c.add(0, 0.2, 0)).spread(2.5).vel(0, 0.05, 0).size(0.6f, 1.2f).color(0xA0708078, 0x30506058).life(16, 8).spawn(12);
		});
		Looks.onFx("glusza.zastygl", e -> {
			UnitView u = e.on(); if (u == null) return; Fx.p("flash").at(u.center(1)).size(1, 2.2f).color(0xC0EEF6DA).glow().life(3).spawn();
			Fx.paint((int) e.a(), (d, t) -> { Vec3 at = u.at(World.partial); float a = t > 0.75f ? (1 - t) * 4 : 1; for (int i = 0; i < 3; i++) hoop(d, at.add(0, u.height * (0.25 + i * 0.3), 0), u.width * 0.75 + 0.15 + i % 2 * 0.12, 0.1f, Draw.alpha(0xD0EEF6DA, a)); d.sprite(Mat.GLOW, "eye", at.add(0, u.height + 0.8, 0), 0.95f, 0.95f * Math.min(1, t * 6), 0, 0, 1, Draw.alpha(EYE, a)); });
		});
	}

	/** A patch where sound sinks into the ground. */
	private static final class Hush implements ZoneLook {
		@Override public void start(ZoneView z) { Fx.ring("ring_double", z.pos, z.radius * 1.3f, 0.6f, 9, 0xC0BCD6B4); }
		@Override public void tick(ZoneView z) {
			if (z.ticks - z.age < 16) return;
			if (z.age % 5 == 0) Fx.p("note").at(z.pos.add(Fx.flat(z.radius * 0.85 * Math.sqrt(Fx.random.nextDouble()))).add(0, 2.4 + Fx.random.nextDouble(), 0)).vel(0, -0.05, 0).drag(0.012).size(0.42f, 0.3f).color(0xE0BCD6B4, 0x00203432).fade(0.15f, 0.6f).life(44, 10).roll(180).spawn();
			if (z.age % 2 == 0) { Vec3 rim = z.pos.add(Fx.flat(z.radius * 0.97)); Fx.p("smoke").frames(4).at(rim.add(0, 0.3, 0)).vel(z.pos.subtract(rim).normalize().scale(0.03)).size(0.9f, 1.3f).color(0x90203432, 0x30131A1F).fade(0.25f, 0.4f).randomRoll().life(26, 8).spawn(); }
		}
		@Override public void draw(ZoneView z, Draw d, float pt) {
			float t = z.time(pt), a = Math.min(1, t / 8) * Math.min(1, Math.max(0, z.ticks - t) / 8f); Vec3 at = z.at(pt); int rim = z.enemy() ? 0xE0E88478 : 0xE0BCD6B4;
			d.ground(Mat.SOFT, "shadow", at, z.radius * 1.25f, 0, Draw.alpha(0xE00C1614, a)); d.ground(Mat.GLOW, "glusza_cisza", at, z.radius * 1.03f, -t * 0.35f, Draw.alpha(rim, a));
			// waves run inwards and die
			float w = t % 24 / 24; d.ground(Mat.GLOW, "ring", at, z.radius * (1 - w * 0.9f), 0, Draw.alpha(0x9061947F, a * (1 - w)));
			curtain(d, at, z.radius, 1.5 * Math.min(1, t / 6), Draw.alpha(rim, 0.42f * a)); for (int i = 0; i < 2; i++) { float y = 1 - (t * 0.012f + i * 0.5f) % 1; hoop(d, at.add(0, 0.1 + y * 2.6, 0), z.radius * (1 - 0.35 * y * y), 0.1f, Draw.alpha(rim, a * (float) Math.sin(y * Math.PI) * 0.7f)); }
			d.sprite(Mat.GLOW, "status_silence", at.add(0, 2.7 + Math.sin(t * 0.07) * 0.1, 0), 1.15f, 0, Draw.alpha(0xC0EEF6DA, d.cam.distanceTo(at) < z.radius + 2 ? a * 0.4f : a));
		}
	}

	/** The bell standing over its catch. */
	private static final class Cover implements ZoneLook {
		@Override public void start(ZoneView z) {
			Vec3 at = z.pos; Fx.shake(at, 0.9f); Fx.ring("ring_double", at, 1.2f, 4.6f, 10, 0xE0EEF6DA); Fx.mark("crack", at, 2.8f, Fx.random.nextFloat() * 360, 110, 0xB0101A18);
			for (int i = 0; i < 18; i++) { double q = i / 18.0 * Math.PI * 2; Fx.p("dust").frames(4).at(at.add(Math.cos(q) * 1.6, 0.15, Math.sin(q) * 1.6)).vel(Math.cos(q) * 0.24, 0.03, Math.sin(q) * 0.24).drag(0.1).size(0.7f, 1.2f).color(0xD0C8C8B4, 0x5088948A).life(14, 6).spawn(); }
		}
		@Override public void tick(ZoneView z) { if (z.a > 0 && z.age % 7 == 3) { Fx.p("dust").frames(4).at(z.pos.add(Fx.flat(1.7)).add(0, 0.1, 0)).size(0.4f, 0.7f).color(0xB0C8C8B4, 0x4088948A).life(10).spawn(3); Fx.ring("ring", z.pos, 1.7f, 2.3f, 6, 0x708BB698); } }
		@Override public void draw(ZoneView z, Draw d, float pt) {
			float t = z.time(pt), knock = z.a > 0 ? (float) Math.exp(-(t + 4) % 7 * 0.6) : 0, land = (float) Math.exp(-t * 0.5) * (float) Math.cos(t * 1.6); Vec3 at = z.at(pt);
			d.mesh("glusza_dzwon", at.add(0, Math.max(0, knock * 0.12), 0), z.owner * 37, land * 5 + (float) Math.sin(t * 2.6) * 4 * knock, (float) Math.cos(t * 2.1) * 4 * knock, THROWN);
			d.ground(Mat.GLOW, "ring", at, 2.05f, 0, z.b > 0 ? 0xC0D8F0C8 : z.enemy() ? 0x90E88478 : 0x90BCD6B4); if (z.b > 0) hoop(d, at.add(0, 0.25 + t * 0.05 % 0.8, 0), 1.95, 0.16f, 0xA0EEF6DA);
		}
	}

	/** Night around her: a ghost of the great bell swings overhead and strikes three times. */
	private final class Night implements ZoneLook {
		@Override public void start(ZoneView z) { UnitView u = World.unit(z.owner); if (u != null) { ink(u.center(1), 16, 0.22f, 1.8f); Fx.shake(u.pos, 0.5f); } }
		@Override public void tick(ZoneView z) {
			UnitView u = World.unit(z.owner); if (u == null || u.dead()) return;
			if (z.age % 3 == 0) Fx.p("smoke").frames(4).at(u.pos.add(Fx.flat(1.6)).add(0, 0.4, 0)).vel(0, 0.05, 0).size(1.1f, 1.8f).color(0xA0131F1C, 0x200A1412).fade(0.2f, 0.5f).randomRoll().life(26, 10).spawn();
		}
		@Override public void draw(ZoneView z, Draw d, float pt) {
			UnitView u = World.unit(z.owner); if (u == null || u.dead()) return; if (inNight(z)) Vision.limit("glusza.noc", 9 + d.cam.distanceTo(World.self().center(pt)), NIGHT); float every = z.a, t = z.time(pt), in = Math.min(1, Math.max(0, z.ticks - t) / 8f), k = t % every / every; Vec3 at = u.at(pt);
			float swing = (float) Math.cos(Math.PI * t / every) * 30, struck = (float) Math.exp(-(t % every) * 0.35) * (t > every ? 1 : 0); int glow = Draw.mix(0x62, 0xC8, struck) << 24 | Draw.mix(0x8BB698, 0xEEF6DA, struck) & 0xFFFFFF;
			d.mesh("glusza_dzwon", null, 0, at.add(Math.sin(Math.toRadians(swing)) * 1.4, HANG, 0), 0, 0, swing, 1.9f, Draw.alpha(glow, in), 0);
			d.ground(Mat.SOFT, "shadow", at, 5.5f, 0, Draw.alpha(0xC00A1412, in)); d.ground(Mat.GLOW, "glusza_zeby", at, 6.5f - 4.7f * k * k, t * 0.8f, Draw.alpha(k > 0.75f ? 0xE0E88478 : 0x90BCD6B4, in));
			// the dark opens its eyes one by one; her enemies get them on the screen, where no fog can cover them
			if (!inNight(z)) for (int i = 0; i < 11; i++) { float wide = lurkOpen(z, i, t) * in, size = lurkSize(i); Vec3 c = lurk(z, i, at); if (wide > 0.05f && c.distanceToSqr(d.cam) > 9) d.sprite(Mat.GLOW, "eye", c, size, size * wide, 0, 0, 1, Draw.alpha(k > 0.75f ? 0xFFFFA494 : 0xFFE2F2D2, Math.min(1, wide * 2))); }
			// sun, stars and the evening sky know no fog: a black tent far out hides them
			float dark = Mth.lerp(pt, gloomWas, gloom); if (dark > 0.02f) tent(d, 44, Draw.alpha(0xFF000000 | NIGHT, dark));
		}
	}

	private static Vec3 lurk(ZoneView z, int i, Vec3 at) { double q = i * 2.4 + z.id, far = 2.6 + i % 4 * 0.85; return at.add(Math.cos(q) * far, 0.9 + i * 5 % 7 * 0.45, Math.sin(q) * far); }
	private static float lurkSize(int i) { return 0.3f + i % 3 * 0.13f; }
	/** They open one after another before a toll and all fall shut when it strikes. */
	private static float lurkOpen(ZoneView z, int i, float t) { float every = z.a, k = t % every / every; return t >= 3 * every ? 0 : Math.max(Math.clamp((k - 0.08f - i * 0.055f) * 7, 0f, 1f), t > every ? 1 - k * every / 3 : 0); }

	private static void tent(Draw d, double r, int color) {
		Vec3 c = d.cam; Vec3[] v = new Vec3[8]; for (int i = 0; i < 8; i++) v[i] = c.add((i & 1) == 0 ? -r : r, (i & 2) == 0 ? -r : r, (i & 4) == 0 ? -r : r);
		int[][] sides = {{0, 1, 3, 2}, {4, 5, 7, 6}, {0, 1, 5, 4}, {2, 3, 7, 6}, {0, 2, 6, 4}, {1, 3, 7, 5}}; for (int[] f : sides) solid(d, Mat.GLOW, v[f[0]], v[f[1]], v[f[2]], v[f[3]], color);
	}

	private static boolean inNight(ZoneView z) { UnitView me = World.self(), u = World.unit(z.owner); return z.enemy() && me != null && !me.dead() && u != null && !u.dead() && u.pos.distanceTo(me.pos) <= 30.5 && z.age < 3 * z.a; }

	// ---------------------------------------------------------------- shapes

	private static Vec3 arc(Vec3 a, Vec3 b, double t, double high) { return a.lerp(b, t).add(0, high * 4 * t * (1 - t), 0); }
	private static void flight(Draw d, Vec3 a, Vec3 b, float t, double high, float yaw, float pitch, float scale) { d.mesh("glusza_dzwon", arc(a, b, t, high), yaw, pitch, 0, scale); }

	private static void hoop(Draw d, Vec3 c, double r, float w, int color) { if (w < 0.01f || (color >>> 24) < 4) return; int n = 24; Vec3 last = c.add(r, 0, 0); for (int i = 1; i <= n; i++) { double q = i / (double) n * Math.PI * 2; Vec3 p = c.add(Math.cos(q) * r, 0, Math.sin(q) * r); d.beam(Mat.GLOW, "beam_core", last, p, w, 1, 0, color); last = p; } }

	/** Light that stands up from a circle on the ground and fades out upwards. */
	private static void curtain(Draw d, Vec3 at, double r, double high, int color) {
		Vec3 last = at.add(r, 0.05, 0); for (int i = 1; i <= 28; i++) { double q = i * Math.PI / 14; Vec3 p = at.add(Math.cos(q) * r, 0.05, Math.sin(q) * r); d.quad(Mat.GLOW, Draw.tex("dot"), last, p, p.add(0, high, 0), last.add(0, high, 0), 0.45f, 0.45f, 0.55f, 0.55f, color, color & 0xFFFFFF); last = p; }
	}

	/** The mouth of the bell snaps together round somebody: two rings of fangs; close 0..1, size shrinks them away again. */
	private static void bite(Draw d, Vec3 feet, double r, double mid, float close, float size) {
		if (size < 0.05f) return; double gap = (1 - close) * 1.3, len = 0.85 * size, w = 0.15 * size;
		for (int row = -1; row <= 1; row += 2) {
			Vec3 last = null; for (int i = 0; i <= 9; i++) {
				double q = (i + (row > 0 ? 0 : 0.5)) * Math.PI * 2 / 9; Vec3 out = new Vec3(Math.cos(q), 0, Math.sin(q)), side = new Vec3(-out.z, 0, out.x).scale(w), base = feet.add(out.scale(r + 0.12)).add(0, mid + row * (gap + len * 0.62), 0), lip = base.add(0, row * 0.24 * size, 0);
				if (last != null) { solid(d, Mat.CUTOUT, last, base, lip, last.add(0, row * 0.24 * size, 0), i % 2 == 0 ? BRONZE : 0xFF41685E); if (row > 0) solid(d, Mat.CUTOUT, last.add(0, 0.24 * size, 0), lip, lip.subtract(out.scale(0.3 * size)), last.add(0, 0.24 * size, 0), VERDI); } last = base; if (i == 9) break;
				double long_ = len * (1 + (i * 5 % 4 - 1.5) * 0.09); Vec3 tip = feet.add(out.scale(r * 0.8)).add(0, mid + row * (gap + len * 0.62 - long_), 0), in = out.scale(-w * 1.3);
				Vec3 a = base.subtract(side), b = base.add(side), c = b.add(in), e = a.add(in); solid(d, Mat.CUTOUT, a, b, tip, tip, BONE); solid(d, Mat.CUTOUT, c, e, tip, tip, 0xFFB9B394); solid(d, Mat.CUTOUT, b, c, tip, tip, 0xFFD6CFB0); solid(d, Mat.CUTOUT, e, a, tip, tip, 0xFFD6CFB0);
			}
		}
	}

	private static void ink(Vec3 at, int n, float speed, float size) { Fx.p("smoke").frames(4).at(at).spread(0.3).jitter(speed).drag(0.1).size(size * 0.6f, size).color(0xD0131F1C, 0x40203432).randomRoll().life(15, 7).spawn(n); }

	private static float yaw(Vec3 v) { return (float) Math.toDegrees(Math.atan2(-v.x, v.z)); }

	// ---------------------------------------------------------------- silence

	/** Near her the world of her enemies goes quiet; under her silence nothing is left of it. */
	private void hush(Minecraft mc) {
		float want = 1; UnitView me = World.self(); boolean black = false; if (mc.level != null && World.joined) for (ZoneView z : World.zones.values()) if (z.kind.equals("glusza.noc") && !z.ended && inNight(z)) black = true;
		gloomWas = gloom; gloom = Math.clamp(gloom + (black ? 0.2f : -0.2f), 0f, 1f);
		if (me != null && !me.dead() && me.has(Status.Type.MUFFLED)) { Minimap.blindUntil = World.tick + 2; if (heart-- <= 0) { heart = 38; CommonLooks.ui("glusza.silence", 1, 1); } } else heart = 0;
		if (mc.level != null && World.joined && me != null && !me.dead()) { if (me.has(Status.Type.MUFFLED)) want = 0.02f; else for (UnitView u : World.all()) if (u.hero() && u.enemy() && !u.dead() && u.model.equals("glusza")) want = Math.min(want, (float) Math.clamp(u.pos.distanceTo(me.pos) / 14 - 0.1, 0.15, 1)); }
		hearing += (want - hearing) * 0.14f; if (Math.abs(want - hearing) < 0.01f) hearing = want; if (Math.abs(hearing - applied) < 0.02f && hearing != want || hearing == applied) return;
		applied = hearing; for (SoundSource s : HUSHED) mc.getSoundManager().updateCategoryVolume(s, hearing);
	}

	// ---------------------------------------------------------------- what her enemies see on their screens

	private void overlay(GuiGraphicsExtractor g) {
		UnitView me = World.self(); if (!World.joined || me == null || me.dead() || Hud.hidden || Minecraft.getInstance().level == null) return; HudPen p = new HudPen(g, World.partial).begin();
		for (ZoneView z : World.zones.values()) if (z.kind.equals("glusza.noc") && !z.ended) { if (inNight(z)) watchOut(p, z, me); else if (World.unit(z.owner) == me) clock(p, z, false, 17); }
		p.end();
	}

	private void darkness(GuiGraphicsExtractor g) {
		UnitView me = World.self(); if (!World.joined || me == null || me.dead() || Hud.hidden || Minecraft.getInstance().level == null) return; float night = 0;
		for (ZoneView z : World.zones.values()) if (z.kind.equals("glusza.noc") && !z.ended && World.unit(z.owner) == me) night = 0.5f; if (me.has(Status.Type.FROZEN) && hearing < 0.9f) night = 0.85f;
		HudPen p = new HudPen(g, World.partial).begin(); float quiet = (1 - hearing) * 0.4f, hide = me.model.equals("glusza") ? hiding * 0.3f : 0;
		if (Math.max(night, quiet) > 0.02f) edges(p, NIGHT, Math.max(night, quiet)); else if (hide > 0.02f) edges(p, 0x0E2C26, hide); p.end();
	}

	/** An eye in the dark where she is, and the clock of the next toll. */
	private static void watchOut(HudPen p, ZoneView z, UnitView me) {
		UnitView u = World.unit(z.owner); float t = z.time(p.pt), k = t % z.a / z.a; Vec3 bell = u.at(p.pt).add(0, 2.2, 0), to = bell.subtract(me.at(p.pt).add(0, me.height * 0.9, 0)); boolean caught = to.dot(Vec3.directionFromRotation(me.pitchAt(p.pt), me.yawAt(p.pt))) >= to.length() * LOOK;
		for (int i = 0; i < 11; i++) {
			float wide = lurkOpen(z, i, t); if (wide <= 0.05f) continue; float[] e = Hud.project(lurk(z, i, u.at(p.pt)), p); if (e == null) continue; float w = Math.clamp(150 * lurkSize(i) / e[2], 2f, 9f);
			p.push(); p.move(e[0], e[1]); eye(p, w, w * 0.6f * wide, k > 0.75f ? 0.75f : 0.55f); p.pop();
		}
		float[] s = Hud.project(bell, p); if (s != null) { float size = (float) Math.clamp(150 / Math.max(5, to.length()), 9, 24); p.push(); p.move(s[0], s[1]); eye(p, size, size * 0.62f * Math.min(1, 0.12f + k * k * 1.1f), caught ? 1 : 0.5f); p.pop(); }
		p.push(); p.move(p.w / 2f, p.h / 2f); clock(p, z, caught, 26); if (caught && k > 0.45f) p.text(I18n.get("hero.niskowoda.glusza.warn"), 0, 34, 1, Draw.alpha(0xFFFFC0B4, Math.min(1, (k - 0.45f) * 6)), 0.5f, true); p.pop();
	}

	/** Twelve strokes that go out one by one until the bell strikes; small marks below count the tolls to come. */
	private static void clock(HudPen p, ZoneView z, boolean danger, float r) {
		float t = z.time(p.pt), k = t % z.a / z.a; int toll = (int) (t / z.a); if (toll > 2) return; boolean owner = r < 20; if (owner) { p.push(); p.move(p.w / 2f, p.h / 2f); }
		int col = danger ? k > 0.7f ? 0xFFFF9080 : 0xF0E8A090 : 0xD0CFE4C4; float grip = k > 0.75f ? (k - 0.75f) * 4 : 0;
		for (int i = 0; i < 12; i++) { p.push(); p.rotate(i * 30); boolean on = i >= k * 12; p.rect(-0.75f, -r - 2 + grip * 5, 1.5f, i % 3 == 0 ? 6 : 4, on ? col : 0x38CFE4C4); p.pop(); }
		for (int i = 0; i < 3; i++) p.rect(-9 + i * 7, r + 1, 4, 4, i < toll ? 0x38CFE4C4 : col); if (owner) p.pop();
	}

	private static void eye(HudPen p, float w, float h, float a) {
		for (float x = -w; x < w; x++) { float q = (x + 0.5f) / w, y = h * (1 - q * q); p.rect(x, -y - 1.5f, 1, 2 * y + 3, Draw.alpha(0xB0101C1A, a)); p.rect(x, -y, 1, 2 * y, Draw.alpha(EYE, a * 0.9f)); }
		float r = w * 0.4f; for (float x = -r; x < r; x++) { float y = Math.min(h * 0.93f, (float) Math.sqrt(r * r - x * x)); p.rect(x, -y, 1, 2 * y, Draw.alpha(0xFF7FAE9C, a)); } p.rect(-w * 0.09f, -Math.min(h * 0.9f, r * 0.9f), w * 0.18f, 2 * Math.min(h * 0.9f, r * 0.9f), Draw.alpha(0xFF0C1615, a));
	}

	/** Soft darkness from the edges of the screen. */
	private static void edges(HudPen p, int rgb, float a) {
		int dark = Math.round(Math.min(1, a) * 255) << 24 | rgb, none = rgb, h = p.h / 3, w = p.w / 4; p.gradient(0, 0, p.w, h, dark, none); p.gradient(0, p.h - h, p.w, h, none, dark);
		p.push(); p.rotate(-90); p.gradient(-p.h, 0, p.h, w, dark, none); p.pop(); p.push(); p.move(p.w, 0); p.rotate(90); p.gradient(0, 0, p.h, w, dark, none); p.pop();
	}

	// ---------------------------------------------------------------- own HUD: an eyelid under the crosshair that opens round it when somebody looks

	@Override public boolean hud(HudPen p, UnitView u) {
		State s = state(u); boolean watched = World.gauges[0] > 0.5f; float hide = World.gauges[1], want = watched ? 1 : (1 - hide) * 0.45f; s.open += (want - s.open) * (watched ? 0.3f : 0.12f); float o = s.open; boolean ready = World.gauges[7] > 0.5f && !u.flag(0);
		int col = Draw.mix(hide >= 1 ? 0xE0BCD6B4 : 0xA0BCD6B4, 0xFFFFD8C4, o);
		for (int x = -12; x < 12; x++) { float q = (x + 0.5f) / 12, c = 1 - q * q, shut = 10 + 3 * c; p.rect(x, o * 7.5f * c + (1 - o) * shut - 0.6f, 1, 1.2f, col); p.rect(x, -o * 7.5f * c + (1 - o) * shut - 0.6f, 1, 1.2f, col); }
		if (o < 0.5f) for (int i = -1; i <= 1; i++) { p.push(); p.move(i * 6, 13.2f - Math.abs(i) * 0.9f); p.rotate(i * -22); p.rect(-0.5f, 0, 1, 3, Draw.alpha(col, 1 - o * 2)); p.pop(); }
		else p.arc(0, 0, 4, 1, 0, 1, Draw.alpha(0xD0FFB8A8, (o - 0.5f) * 2));
		if (ready) { p.rect(-2.5f, -1.5f, 2, 2, 0xFFFF8C90); p.rect(0.5f, -1.5f, 2, 2, 0xFFFF8C90); p.rect(-2.5f, -0.5f, 5, 1.5f, 0xFFFF8C90); p.rect(-1.5f, 1, 3, 1, 0xFFFF8C90); p.rect(-0.5f, 2, 1, 1, 0xFFFF8C90); } else p.rect(-0.75f, -0.75f, 1.5f, 1.5f, u.flag(0) ? 0x60FFFFFF : -1);
		// towards everybody who looks
		for (int i = 2; i < 5; i++) { UnitView v = World.unit(Math.round(World.gauges[i])); if (!watched || v == null) continue; Vec3 to = v.at(p.pt).subtract(CameraRig.pos); p.push(); p.rotate(Mth.wrapDegrees(yaw(to) - CameraRig.yaw)); for (int k = 0; k < 5; k++) { int a = Math.round((230 - k * 38) * o) << 24 | 0xFFB8A8; p.rect(-k - 1, -27 + k, 1.4f, 1.8f, a); p.rect(k, -27 + k, 1.4f, 1.8f, a); } p.pop(); }
		int hits = Math.round(World.gauges[5]); if (hits > 0) for (int i = 0; i < 3; i++) p.rect(17, 4 - i * 4.5f, 2.5f, 2.5f, i < hits ? 0xFFFF8C90 : 0x50FF8C90);
		float wait = World.gauges[6]; if (wait > 0) p.arc(0, 0, 20, 1.2f, 0.66f, 0.18f * (1 - wait), 0x90BCD6B4); return true;
	}
}
