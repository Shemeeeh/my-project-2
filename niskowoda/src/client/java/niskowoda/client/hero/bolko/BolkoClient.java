package niskowoda.client.hero.bolko;

import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Fx;
import niskowoda.client.fx.FxEvent;
import niskowoda.client.fx.Looks;
import niskowoda.client.fx.Mat;
import niskowoda.client.fx.ProjectileLook;
import niskowoda.client.fx.UnitLook;
import niskowoda.client.fx.ZoneLook;
import niskowoda.client.hero.HeroClient;
import niskowoda.client.hud.HudPen;
import niskowoda.client.input.AimMarker;
import niskowoda.client.model.Animator;
import niskowoda.client.model.Pose;
import niskowoda.client.world.ProjectileView;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import niskowoda.client.world.ZoneView;

/** Bolko's looks: glass from the pipe to the dome. Rules and the meaning of aux, flags and gauges: BolkoKit. */
public final class BolkoClient extends HeroClient {
	/** Radius of the bubble bone at scale 1, and its scale in clips where nothing happens to it; clips that act with the bubble keep their own size. */
	private static final float BONE = 0.547f, REST = 0.35f;
	/** The balloon he hangs on is this much bigger than the one in the model. */
	private static final float BALLOON = 1.25f;
	/** Seconds into the clip a3 at which his hand closes round the balloon. */
	private static final float GRAB = 0.18f;

	/** Per hero: the bubble on the pipe follows its size like a drop of thick glass. */
	private static final class State { float bubble = REST, speed, breath = 1, blowing, before; }
	private static State state(UnitView u) { if (!(u.data instanceof State)) u.data = new State(); return (State) u.data; }
	private static Glass.Blown blown(UnitView u) { if (!(u.data instanceof Glass.Blown)) u.data = new Glass.Blown(); return (Glass.Blown) u.data; }

	private static int rim(boolean enemy) { return enemy ? Glass.WARM_RIM : Glass.LIGHT; }
	private static float yaw(Vec3 v) { return (float) Math.toDegrees(Math.atan2(-v.x, v.z)); }
	/** Is this the player who plays Bolko? Only then the gauges mean what BolkoKit writes. */
	private static boolean me() { UnitView u = World.self(); return u != null && u.model.equals("bolko"); }

	// ---------------------------------------------------------------- body

	@Override public void animate(UnitView u, Animator a, float dt) {
		boolean hangs = u.flag(0), blows = a.current().equals("charge"); a.loop("float", hangs ? 1 : 0); a.pose.show("balloon", hangs && !(a.current().equals("a3") && a.actionTime() < GRAB));
		if (u.aux[0] > 0 && !hangs && !a.acting()) a.play("charge", 1); else if (blows && u.aux[0] == 0) a.stop();
	}

	@Override public void pose(UnitView u, Pose p, float dt) {
		State s = state(u); float size = u.aux[0], want = size > 0 ? (0.5f + 0.65f * size) / BONE : REST * (0.55f + 0.45f * u.aux[1]);
		float h = Math.min(dt, 0.04f); if (size == 0 && s.before > 0.1f) { s.bubble = 0.05f; s.speed = 0; } s.before = size; s.speed += ((want - s.bubble) * 210 - s.speed * 17) * h; s.bubble = Math.max(0.04f, s.bubble + s.speed * h);
		s.breath += (u.aux[1] - s.breath) * Math.min(1, dt * 8); s.blowing += ((size > 0 ? 1 : 0) - s.blowing) * Math.min(1, dt * 12);
		int b = p.model.bone("bubble") * 3; if (b >= 0) { float w = 1 + 0.05f * (float) Math.sin((World.tick + World.partial) * 0.7) * s.blowing; float k = s.bubble / REST; p.scl[b] *= k / w; p.scl[b + 1] *= k / w; p.scl[b + 2] *= k * w; }
		float chest = 0.94f + 0.16f * s.breath; p.scale("chest_air", chest, 1 + (chest - 1) * 0.5f, chest + 0.05f * s.breath);
		if (u.flag(0)) p.scale("balloon", BALLOON, BALLOON, BALLOON);
		if (s.blowing > 0.02f) { float k = 1 + 0.45f * s.blowing; p.scale("cheek_l", k, k, k); p.scale("cheek_r", k, k, k); }
	}

	/** The growing bubble gets the same light on it as the free ones. */
	@Override public void draw(UnitView u, Draw d, float pt) {
		float r = BONE * state(u).bubble; if (u.dead() || u.aux[0] < 0.12f) return; Vec3 dir = u.animator() == null ? null : u.animator().pose.socketDir("muzzle"); if (dir == null) return;
		Vec3 mid = u.socket("muzzle").add(dir.scale(r * 0.97)); float full = u.aux[0] >= 0.995f ? 0.8f + 0.2f * (float) Math.sin((World.tick + pt) * 0.9) : 0.75f; Glass.shine(d, mid, r * 1.04f, 1, 1, Draw.mix(Glass.HOT, rim(u.enemy()), u.aux[0]), full * Math.min(1, u.aux[0] * 4));
	}

	@Override public void event(UnitView u, String name) {
		Vec3 at = u.socket("muzzle");
		switch (name) {
			case "pop" -> { Glass.burst(at, 1.1f, 0.4f, 4); }
			case "puff", "blow" -> Fx.p("puff").frames(4).at(at).jitter(0.05).vel(0, 0.03, 0).size(0.3f, 0.6f).color(0xA0E8F0EC).life(8, 4).spawn(3);
			case "toot" -> Fx.p("note").at(at).vel(0, 0.07, 0).jitter(0.03).size(0.4f, 0.3f).glow().color(0xFFFFF4DC).life(16).spawn();
			default -> {}
		}
	}

	@Override public void tick(UnitView u) {
		if (u.aux[0] > 0 && World.tick % 2 == 0) { Vec3 at = u.socket("muzzle"); Fx.p("spark").at(at).jitter(0.05).vel(0, 0.03, 0).size(0.12f, 0).glow().color(0xFFFFB890, 0xFFB04A40).life(9, 5).spawn(); }
		if (u.aux[1] < 0.08f && World.tick % 9 == 0) Fx.p("puff").frames(4).at(u.socket("head").add(u.velocity())).vel(0, 0.02, 0).size(0.2f, 0.4f).color(0x90E8F0EC).life(12).spawn();
	}

	// ---------------------------------------------------------------- looks

	@Override public void register() {
		Looks.onProjectile("bolko.kulka", new Marble());
		Looks.onUnit("bolko_banka", new Bubble());
		Looks.onUnit("bolko_balon", new Balloon());
		Looks.onUnit("bolko_kopula", (u, d, pt) -> {});
		Looks.onZone("bolko.odprysk", new Splinters());
		Looks.onZone("bolko.klosz", new Bell());
		Looks.onZone("bolko.kopula.mark", Aquarium.OMEN); Looks.onZone("bolko.kopula", new Aquarium());
		Looks.onZone("bolko.deszcz.mark", new ZoneLook() {
			@Override public void draw(ZoneView z, Draw d, float pt) { Vec3 at = z.at(pt); float t = z.time(pt), in = Math.min(1, t / 8); d.ground(Mat.GLOW, "ring_dashed", at, z.radius, t * 1.5f, Draw.alpha(rim(z.enemy()), 0.75f * in)); d.ground(Mat.SOFT, "shadow", at, 1.5f, 0, 0x60101828); d.ground(Mat.GLOW, "circle", at, z.radius * 0.5f, -t, Draw.alpha(rim(z.enemy()), 0.25f * in)); }
		});

		Looks.onFx("bolko.pop", e -> { Glass.burst(e.at(), e.a(), e.b(), 7 + Math.round(e.a() * 2)); Fx.ring("ring", e.at(), e.b() * 0.6f, e.a(), 10, 0xB0C8F4E4); Fx.shake(e.at(), 0.12f + e.a() * 0.07f); });
		Looks.onFx("bolko.koniec", e -> { Fx.paint(8, (d, t) -> d.sprite(Mat.GLOW, "bubble_pop", e.at().add(0, t * 0.2, 0), e.b() * 2.3f, e.b() * 2.3f, 0, Math.min(2, (int) (t * 3)), 3, Draw.alpha(Glass.SEA, 0.7f * (1 - t)))); Fx.p("drop").at(e.at()).spread(e.b() * 0.7).gravity(0.02).size(0.16f, 0.1f).color(0xB0C8F0E4).life(14, 6).spawn(5); });
		// a crack jumps over to the next bubble
		Looks.onFx("bolko.zaraz", e -> { Vec3 to = e.at().add(e.dir()); Fx.paint(5, (d, t) -> { d.beam(Mat.GLOW, "lightning_arc", e.at().lerp(to, t * 0.5), to, 0.5f * (1 - t * 0.5f), 1, 0, Draw.alpha(0xFFF0FFFA, 1 - t)); d.sprite(Mat.GLOW, "crack_small", to, e.a() * 1.9f, 30, Draw.alpha(0xFFFFFFFF, t * 2)); }); });
		Looks.onFx("bolko.stuk", e -> tap(e));
		Looks.onFx("bolko.pelna", e -> { UnitView u = e.on(); if (u != null) Fx.paint(7, (d, t) -> d.sprite(Mat.GLOW, "flash", u.socket("muzzle"), 2.2f * (1 - t * 0.5f), t * 40, Draw.alpha(0xE0FFFFFF, 1 - t))); });
		Looks.onFx("bolko.pff", e -> { Vec3 at = e.on() == null ? e.at() : e.on().socket("muzzle"); Fx.p("puff").frames(4).at(at).jitter(0.04).vel(0, 0.03, 0).size(0.3f, 0.6f).color(0xA0E8F0EC).life(9, 4).spawn(3); });
		Looks.onFx("bolko.oddech", e -> breath(e));
		Looks.onFx("bolko.lot", e -> { UnitView u = e.on(); if (u == null) return; Vec3 a = u.socket("muzzle"); Fx.paint(6, (d, t) -> { Vec3 q = a.lerp(e.at(), Glass.ease(t)); d.beam(Mat.GLOW, "beam_soft", a.lerp(e.at(), t * t), q, 0.1f, 0.9f, 2, -t * 2, 0x00C8F4E4, Draw.alpha(0xC0C8F4E4, 1 - t * 0.4f)); d.sprite(Mat.GLOW, "bubble", q, 0.7f + t * 1.4f, 0, 0xE0FFFFFF); }); });
		Looks.onFx("bolko.klosz_pop", e -> { Glass.burst(e.at(), e.a(), 1.5f, 16); Fx.ring("ring_double", e.at().subtract(0, 0.8, 0), 0.8f, e.a(), 11, 0xE0D8F8EC); Fx.shake(e.at(), 0.35f); });
		Looks.onFx("bolko.tor", e -> track(e));
		Looks.onFx("bolko.wydech", e -> gust(e));
		Looks.onFx("bolko.chwyt", e -> { UnitView u = e.on(); if (u != null) Fx.paint(6, (d, t) -> d.sprite(Mat.GLOW, "bubble", e.at().lerp(u.at(World.partial).add(0, 3.5, 0), Glass.ease(t)), 2 * e.a(), 0, 0xD0FFFFFF)); });
		Looks.onFx("bolko.deszcz", e -> rain(e));
		Looks.onFx("bolko.deszcz_hit", e -> {
			Fx.shake(e.at(), 0.4f); Fx.ring("ring_double", e.at(), 0.6f, e.a(), 10, 0xE0E4FBF0);
			for (int i = 0; i < 13; i++) { Vec3 q = e.at().add(Fx.flat(e.a() * Math.sqrt(Fx.random.nextDouble()))); Fx.p("spark").at(q).vel(0, 0.2, 0).jitter(0.16).stretch(1.5f).size(0.2f, 0).glow().color(0xFFFFFFFF, Glass.SEA).life(7, 4).spawn(2); float turn = Fx.random.nextFloat() * 360, lean = Fx.random.nextFloat() * 50 - 25; Fx.paint(34 + i, (d, t) -> d.mesh("bolko_odlamek", q.add(0, 0.12 - Math.max(0, t - 0.7) * 0.9, 0), turn, lean, lean * 0.6f, 1.3f)); if (i < 4) Fx.mark("crack_small", q, 0.8f, turn, 50, 0x90E8FFF6); }
		});
		Looks.onFx("bolko.kopula_up", e -> Aquarium.rise(e.at(), e.a())); Looks.onFx("bolko.kopula_pop", e -> Aquarium.breaks(e.at(), e.a())); Looks.onFx("bolko.kopula_end", e -> Aquarium.implode(e.at(), e.a()));
	}

	/** Small, hard and fast: a glint with a tail. */
	private static final class Marble implements ProjectileLook {
		@Override public void start(ProjectileView p) { UnitView u = p.source(); p.state = u == null ? p.pos : u.socket("muzzle"); Fx.p("flash").at((Vec3) p.state).size(0.5f, 0.2f).glow().color(0xE0FFE4D0).life(2).spawn(); }
		@Override public void draw(ProjectileView p, Draw d, float pt) {
			// leaves the end of the pipe, then joins its real line
			Vec3 at = p.at(pt); float k = Math.min(1, (p.age + pt) / 3); at = ((Vec3) p.state).add(p.vel.scale(p.age + pt)).lerp(at, k); Vec3 back = at.subtract(p.vel.scale(0.75 * k));
			d.mesh("bolko_kulka", at, yaw(p.vel), (p.age + pt) * 50, 0, 1); d.beam(Mat.GLOW, "streak", back, at, 0.02f, 0.2f, 1, 0, 0x00A8E4D2, 0xB0C8F4E4); d.sprite(Mat.GLOW, "dot", at, 0.26f, 0, 0xE0F2FFF8);
		}
		@Override public void end(ProjectileView p, Vec3 at, int how) {
			if (how == 0) { Fx.p("glint").at(at).size(0.3f, 0).glow().color(0xC0E4FBF0).life(5).spawn(); return; }
			Fx.p("flash").at(at).size(0.42f, 0.15f).color(0xF0F2FFF8).glow().life(3).spawn(); Vec3 n = p.dir().scale(-0.09);
			Fx.p("dot").mesh("bolko_odlamek").at(at).vel(n).jitter(0.09).gravity(0.04).collide().size(0.45f).spin(26).life(14, 8).spawn(3); Fx.p("spark").at(at).vel(n).jitter(0.17).stretch(1.6f).size(0.15f, 0).glow().color(0xFFFFFFFF, Glass.SEA).life(5, 3).spawn(5);
		}
	}

	/** A big bubble in the air. aux[0] = owner, aux[1] = radius. */
	private static final class Bubble implements UnitLook {
		@Override public void draw(UnitView u, Draw d, float pt) {
			float r = u.aux[1], t = World.tick - u.bornTick + pt; if (r <= 0) return; Vec3 v = u.velocity(); double speed = v.length(); boolean rush = speed > 0.75;
			Vec3 mid = u.at(pt).add(0, r + Math.sin((t + u.id * 7) * 0.09) * 0.09 * Math.min(1, t / 20), 0); UnitView owner = World.unit((int) u.aux[0]);
			if (t < 4 && owner != null) mid = owner.socket("muzzle").lerp(mid, 0.4 + 0.15 * t); // slides off the pipe
			// fresh from the pipe it is soft: wobbles and is still warm
			float soft = (float) Math.exp(-t / 14), stretch = 1 + 0.17f * soft * (float) Math.cos(t * 0.75) + 0.025f * (float) Math.sin(t * 0.16 + u.id); int rim = rim(u.enemy());
			blown(u).ball(d, mid, r, stretch, t * 1.4f + u.id * 40, 10 * (float) Math.sin(t * 0.06), Draw.mix(0xFFFFFFFF, Glass.HOT, soft), Draw.mix(rim, Glass.HOT, soft), 1, t);
			if (rush) { d.beam(Mat.GLOW, "beam_soft", mid.subtract(v.scale(3.4)), mid, 0.2f, r * 1.9f, 2, -t * 0.3f, Draw.alpha(rim, 0), Draw.alpha(rim, 0.5f)); d.beam(Mat.GLOW, "streak", mid.subtract(v.scale(5)), mid, 0.02f, 0.3f, 1, 0, 0x00FFFFFF, 0xA0FFFFFF); }
			// how far the glass will fly: shown to those who stand near an enemy bubble, and to Bolko for the bubble his tap would break
			double y = d.floor(Mth.floor(mid.x), mid.y - r, Mth.floor(mid.z)); if (!Double.isNaN(y)) { Vec3 floor = new Vec3(mid.x, y, mid.z); d.ground(Mat.SOFT, "shadow", floor, r * 0.95f, 0, 0x60101828); d.ground(Mat.GLOW, "ring", floor, r * 0.55f, t, Draw.alpha(Glass.SEA, 0.3f)); UnitView me = World.self(); if (u.enemy() && me != null) { double far = me.at(pt).distanceTo(floor); if (far < 7) d.ground(Mat.GLOW, "ring_dashed", floor, 2.2f + 2 * (r - 0.5f), t * 2, Draw.alpha(Glass.WARM_RIM, (float) Math.min(1, (7 - far) / 2.5) * 0.8f)); } }
			if (me() && World.gauges[4] == u.id) Glass.onFront(d, "ring_dashed", mid, r, r * 2.55f, t * 3, World.gauges[3] > 0 ? 0x40FFFFFF : 0xB0FFF4DC);
		}
	}

	/** The bubble he hangs on belongs to his own model; here is only the light on it and what the enemy has done to it. aux[0] = owner. */
	private static final class Balloon implements UnitLook {
		@Override public void draw(UnitView u, Draw d, float pt) {
			UnitView h = World.unit((int) u.aux[0]); if (h == null || !h.flag(0)) return; float t = World.tick - u.bornTick + pt, r = 0.93f * BALLOON * Glass.pop(Math.min(1, (t - 3) / 6)), hurt = 1 - u.hp / u.maxHp; if (t < 4) return; Vec3 mid = h.socket("balloon");
			Glass.shine(d, mid, r, 1, 1, u.flash > 0 ? Glass.HOT : rim(u.enemy()), 1); if (hurt > 0.02f) Glass.onFront(d, "crack_small", mid, r, r * 2.1f, 25, Draw.alpha(0xFFFFFFFF, Math.min(1, 0.5f + hurt)));
		}
	}

	/** Glass over a friend. z.a = who; it cracks as it drinks damage and trembles before it breaks. */
	private static final class Bell implements ZoneLook {
		@Override public void start(ZoneView z) { z.state = new Glass.Blown(); }
		@Override public void draw(ZoneView z, Draw d, float pt) {
			UnitView u = World.unit((int) z.a); if (u == null || u.dead()) return; float t = z.time(pt), left = z.ticks - t; boolean late = left < 14, lands = t < 9; int rim = rim(z.enemy());
			float r = Math.max(u.width * 0.5f + 0.45f, (u.height + 0.35f) * 0.5f), high = (u.height + 0.35f) / (r * 2.06f); Vec3 feet = u.at(pt); if (late) feet = feet.add(Math.sin(t * 5) * 0.03, 0, Math.cos(t * 6) * 0.03);
			float lost = 1 - Math.min(1, u.shield / 200), drinks = u.flash > 0 ? 1 : 0; Glass.Blown g = (Glass.Blown) z.state; Vec3 mid = feet.add(0, r * high, 0);
			if (g.pose("bolko_klosz", lands ? "spawn" : "idle", t / 20) != null) g.submit(d, mid, r, 1 + 0.03f * drinks, high, u.bodyYaw() * 0.4f + 20, 0, Draw.mix(0xFFFFFFFF, Glass.HOT, late ? 0.25f + 0.25f * (float) Math.sin(t * 1.6) : 0.4f * drinks), d.light(mid));
			if (!lands && (lost > 0.15f || late)) Glass.onFront(d, "crack", mid, r, r * 1.9f, 20, Draw.alpha(0xFFF4FFFA, Math.max(lost, late ? 0.8f : 0)));
			d.ground(Mat.GLOW, "ring_dashed", feet, z.radius, t * 2, Draw.alpha(rim, late ? 0.95f : 0.4f)); if (late) d.ground(Mat.GLOW, "circle", feet, z.radius * (1 - left / 14), -t * 2, Draw.alpha(rim, 0.45f));
		}
		@Override public void tick(ZoneView z) { UnitView u = World.unit((int) z.a); if (u != null && z.age == 4) { Fx.ring("ring", u.pos, 0.5f, 2.2f, 7, 0xC0E4FBF0); Fx.p("dust").frames(4).at(u.pos.add(0, 0.1, 0)).spread(0.9).jitter(0.05).size(0.3f, 0.5f).color(0x90E0ECE6).life(8, 4).spawn(6); } }
	}

	/** Bits of glass that stick in somebody. z.a = who, z.b = how many (1..5). */
	private static final class Splinters implements ZoneLook {
		@Override public void draw(ZoneView z, Draw d, float pt) {
			UnitView u = World.unit((int) z.a); if (u == null || u.dead() || u.at(pt).distanceTo(d.cam) > 40) return; double body = Math.toRadians(u.bodyYaw()); float t = z.time(pt);
			for (int i = 0; i < (int) z.b; i++) {
				double a = body + i * 2.5 + 0.6, y = u.height * (0.38 + 0.13 * (i * 2 % 5)); Vec3 out = new Vec3(Math.cos(a), 0, Math.sin(a)), at = u.at(pt).add(out.scale(u.width * 0.42)).add(0, y, 0);
				d.mesh("bolko_odlamek", at, yaw(out), 60 + i * 17, i * 40, 1.15f); float g = (t * 0.05f + i * 0.31f) % 1; if (g < 0.16f) d.sprite(Mat.GLOW, "glint", at.add(out.scale(0.1)), 0.42f * (float) Math.sin(g / 0.16f * Math.PI), 0, 0xF0FFFFFF);
			}
		}
	}

	// ---------------------------------------------------------------- one-shot effects

	/** A clear "ting": rings of sound run along to the bubble. */
	private static void tap(FxEvent e) {
		Vec3 a = e.on() == null ? e.at() : e.on().socket("muzzle"), b = e.at(); Fx.p("note").at(a).vel(0, 0.07, 0).size(0.4f, 0.3f).glow().color(0xFFFFF4DC).life(16).spawn(); Fx.p("flash").at(a).size(0.6f, 0.2f).glow().color(0xE0FFFFFF).life(3).spawn();
		Fx.paint(6, (d, t) -> { d.beam(Mat.GLOW, "streak", a, b, 0.05f, 1, 0, Draw.alpha(0x90E4FBF0, 1 - t)); for (int i = 0; i < 3; i++) { float k = t * 1.35f - i * 0.13f; if (k > 0 && k < 1) d.sprite(Mat.GLOW, "ring", a.lerp(b, k), 0.35f + k * 0.5f, 0, Draw.alpha(0xF0F4FFFA, 1 - i * 0.28f)); } if (t > 0.6f) d.sprite(Mat.GLOW, "crack_small", b.subtract(d.fwd.scale(e.a() * 0.5)), e.a() * 2, 60, Draw.alpha(0xFFFFFFFF, (t - 0.6f) * 2.5f)); });
	}

	/** Air from the broken bubble goes back into his chest. */
	private static void breath(FxEvent e) {
		UnitView u = e.on(); if (u == null) return;
		for (int i = 0; i < 6; i++) { Vec3 a = e.at().add(Fx.ball(0.6)), side = Fx.ball(0.9); int wait = i; Fx.later(1 + i / 2, () -> Fx.paint(9 + wait % 3, (d, t) -> { Vec3 q = a.lerp(u.socket("chest"), t * t).add(side.scale(Math.sin(t * Math.PI))); d.sprite(Mat.GLOW, "bubble", q, 0.3f * (1 - t * 0.6f), 0, 0xF0E4FBF0); })); }
	}

	/** Straight line on which a bubble is about to rush; a = its radius, b = ticks. */
	private static void track(FxEvent e) {
		Vec3 a = e.at(), b = a.add(e.dir()); Fx.paint(Math.max(6, (int) e.b()), (d, t) -> { float in = Math.min(1, t * 6), out = 1 - t * t; d.beam(Mat.GLOW, "streak", a, b, 0.1f, Math.max(1, (float) e.dir().length() / 3), 0, Draw.alpha(0x90FFF4DC, in * out)); for (int i = 0; i < 5; i++) { float k = (t * 1.6f + i * 0.2f) % 1; d.sprite(Mat.GLOW, "dot", a.lerp(b, k), 0.2f, 0, Draw.alpha(0xD0FFFFFF, in * out)); } });
		Fx.paint(Math.max(6, (int) e.b()), (d, t) -> d.sprite(Mat.GLOW, "target", b, 1.3f - t * 0.6f, t * 90, Draw.alpha(0xE0FFF4DC, Math.min(1, t * 6))));
	}

	/** One enormous breath out: a cone of air that rolls away from him. */
	private static void gust(FxEvent e) {
		Vec3 f = e.dir(), from = e.on() == null ? e.at() : e.on().socket("muzzle"), feet = e.on() == null ? e.at() : e.on().pos, flat = new Vec3(f.x, 0, f.z).normalize(), s = new Vec3(-flat.z, 0, flat.x); float turn = yaw(flat) + 180; Fx.shake(e.at(), 0.25f);
		Fx.paint(9, (d, t) -> { float k = Glass.ease(t); for (int i = 0; i < 2; i++) { float q = Math.max(0, k - i * 0.22f); d.ground(Mat.GLOW, "wave_arc", feet.add(flat.scale(q * e.a() * 0.55)), 1 + q * e.a() * 0.5f, 1 + q * e.a() * 0.5f, turn, 0, 1, Draw.alpha(0xD0E4FBF0, (1 - t) * (1 - i * 0.4f))); } });
		for (int i = 0; i < 22; i++) { double a = (Fx.random.nextDouble() - 0.5) * 1.05, up = (Fx.random.nextDouble() - 0.45) * 0.5; Vec3 v = flat.scale(Math.cos(a)).add(s.scale(Math.sin(a))).add(0, f.y + up, 0).normalize().scale(0.55 + Fx.random.nextDouble() * 0.45); if (i % 2 == 0) Fx.p("puff").frames(4).at(from).vel(v).drag(0.12).size(0.4f, 1.5f).color(0xB0F0FAF6, 0x50D0E8E0).randomRoll().life(13, 6).spawn(); else Fx.p("streak").at(from).vel(v.scale(1.2)).drag(0.1).stretch(1.8f).size(0.12f, 0.03f).glow().color(0xC0FFFFFF, Glass.SEA).life(9, 5).spawn(); }
	}

	/** The balloon bursts above; b = ticks until its glass reaches the floor, 0 = it was shot down and only crumbles. */
	private static void rain(FxEvent e) {
		Glass.burst(e.at(), 2.4f, 1.2f, 10); Fx.shake(e.at(), 0.3f); int t = (int) e.b(); if (t <= 0) return; Vec3 floor = e.at().add(e.dir());
		for (int i = 0; i < 30; i++) { Vec3 a = e.at().add(Fx.ball(0.9)), b = floor.add(Fx.flat(e.a() * Math.sqrt(Fx.random.nextDouble()))), v = b.subtract(a).scale(1.0 / t); if (i % 2 == 0) Fx.p("dot").mesh("bolko_odlamek").at(a).vel(v).size(1.3f).sizeVar(0.4f).spin(30).fade(0, 0).life(t).spawn(); else Fx.p("streak").at(a).vel(v).stretch(1.3f).size(0.12f).glow().color(0xD0E4FBF0).fade(0, 0).life(t).spawn(); }
	}

	// ---------------------------------------------------------------- aiming

	@Override public boolean aim(int slot, UnitView u, Draw d, float pt) {
		if (slot == 0 && AimMarker.ally(18) == null) d.ground(Mat.GLOW, "aim_circle", u.at(pt), 3.5f, (World.tick + pt) * 1.5f, 0xB0A8FFD8);
		if (slot == 1) { Vec3 to = AimMarker.point(28); boolean any = false; for (UnitView b : World.all()) if (b.model.equals("bolko_banka") && b.aux[0] == u.id) { any = true; Vec3 a = b.at(pt).add(0, b.aux[1], 0); d.beam(Mat.GLOW, "chalk_line", a, to, 0.14f, Math.max(1, (float) a.distanceTo(to) / 4), -(World.tick + pt) * 0.08f, 0xA0FFF4DC); } if (any) d.sprite(Mat.GLOW, "target", to, 1.1f, (World.tick + pt) * 3, 0xE0FFF4DC); }
		return false;
	}

	@Override public float zoom(UnitView u) { return 1 - 0.07f * u.aux[0]; }

	/** Steps aside while he blows, or his own hair would hide the bubble from the player. */
	@Override public Vec3 camera(UnitView u) { float k = state(u).blowing; k = k * k * (3 - 2 * k); return new Vec3(0.4 * k, 0.25 * k, 0.4 * k); }

	// ---------------------------------------------------------------- own HUD: a ring of breath, the growing bubble inside it, one bead per bubble in the air

	@Override public boolean hud(HudPen p, UnitView u) {
		float[] g = World.gauges; float t = World.tick + p.pt; boolean empty = g[6] > 0; State s = state(u); float air = s.breath;
		p.rect(-0.75f, -0.75f, 1.5f, 1.5f, -1);
		if (g[1] > 0) { float r = 3 + 9.5f * g[1]; boolean full = g[1] >= 0.995f; p.arc(0, 0, r, full ? 1.6f : 1, 0, 1, full ? 0xFFFFFFFF : 0xD0E4FBF0); p.arc(0, 0, r - 2, 1, 0.8f, 0.12f, 0xB0FFFFFF); if (!full) p.arc(0, 0, 12.5f, 0.6f, 0, 1, 0x38FFFFFF); }
		else for (int i = 0; i < 4; i++) { p.push(); p.rotate(45 + i * 90); p.rect(-0.5f, 5, 1, 3, 0xE0FFFFFF); p.pop(); }
		p.arc(0, 0, 18, 2.4f, 0.125f, 0.75f, 0x50101820); int col = empty ? Draw.mix(0xFFFF9A84, 0x80FF9A84, 0.5f + 0.5f * (float) Math.sin(t * 0.8)) : air < 0.25f ? 0xFFFFC2A6 : 0xF0B8ECDA;
		// shrinks from both ends towards the bottom, like lungs
		if (air > 0.01f) p.arc(0, 0, 18, 1.6f, 0.5f - 0.375f * air, 0.75f * air, col);
		for (int i = 0; i < 4; i++) { p.push(); p.rotate((i - 1.5f) * 14); p.move(0, -18); boolean on = i < (int) g[2]; p.arc(0, 0, 2.4f, 0.9f, 0, 1, on ? 0xFFF2FFF8 : 0x40FFFFFF); if (on) p.rect(-1, -1, 2, 2, 0xD0B8ECDA); p.pop(); }
		if (g[3] > 0) p.arc(0, 0, 22, 1, 0.5f - 0.08f * (1 - g[3]), 0.16f * (1 - g[3]), 0xA0FFF4DC); if (g[5] > 0) p.arc(0, 0, 25, 1.4f, 0.5f - 0.2f * g[5], 0.4f * g[5], 0xE0FFE8C8);
		return true;
	}
}
