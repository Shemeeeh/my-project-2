package niskowoda.client.hero.sirkiel;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import net.minecraft.client.Minecraft;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.client.resources.sounds.AbstractTickableSoundInstance;
import net.minecraft.client.resources.sounds.SoundInstance;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import niskowoda.Niskowoda;
import niskowoda.client.fx.CommonLooks;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Fx;
import niskowoda.client.fx.FxEvent;
import niskowoda.client.fx.Looks;
import niskowoda.client.fx.Mat;
import niskowoda.client.fx.ProjectileLook;
import niskowoda.client.fx.ZoneLook;
import niskowoda.client.hero.HeroClient;
import niskowoda.client.hud.HudPen;
import niskowoda.client.input.AimMarker;
import niskowoda.client.input.Controls;
import niskowoda.client.model.Animator;
import niskowoda.client.model.Pose;
import niskowoda.client.world.CameraRig;
import niskowoda.client.world.ProjectileView;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import niskowoda.client.world.ZoneView;
import niskowoda.core.Status;
import niskowoda.core.UnitKind;
import niskowoda.hero.Input;
import niskowoda.hero.sirkiel.SirkielKit;

import static niskowoda.client.hero.sirkiel.Paper.BONE;
import static niskowoda.client.hero.sirkiel.Paper.BRASS;
import static niskowoda.client.hero.sirkiel.Paper.LEAD;
import static niskowoda.client.hero.sirkiel.Paper.LEAD_LIGHT;
import static niskowoda.client.hero.sirkiel.Paper.SHEET;
import static niskowoda.client.hero.sirkiel.Paper.TICK;
import static niskowoda.client.hero.sirkiel.Paper.WARM;

public final class SirkielClient extends HeroClient {
	private record Dot(int id, Vec3 p, int born, boolean joined) {}

	private static final class State {
		final List<Dot> dots = new ArrayList<>(); Paper.Figure closed;
		/** Radius as drawn, how far the legs are open for it 0..1, turn of the screw. */
		float radius = 14, open, screw, lead = 1;
		/** 0 standing .. 1 walking, height at which the body is drawn, and until when he steps over something. */
		float walk; double height = Double.NaN; int crossUntil;
		/** Ticks he has been opening his legs, for the sound of the screw. */
		int turning;
		/** Own legs: ticks since they began to open here (-1 = closed) and how late the server hears of it. */
		int opening = -1, lag = 1; boolean held;
		/** Own range finder: distance of what is under the crosshair, and whether it is an enemy. */
		float found; boolean enemy, hot; UnitView target;
		int exactAt = -99, twangAt = -99; Vec3 closing, needle;
	}
	private static State state(UnitView u) { if (!(u.data instanceof State)) u.data = new State(); return (State) u.data; }

	private static final int RUBBER = 0xFFF0D8CC;

	// ---------------------------------------------------------------- body

	/** 1 = shooting or measuring, 0 = walking normally. */
	private static boolean measuring(UnitView u, State s) { return u.flag(0) || u.flag(1) || s.opening >= 0; }

	/** Radius to draw this frame. The own hero counts by himself, so that what he sees is what he shoots; half a tick ahead, because the button is read at the end of the tick. */
	private static float radius(UnitView u, State s, float pt) { return u.mine() && s.opening >= 0 ? SirkielKit.sweep(s.opening + pt + 0.5f) : u.mine() ? World.gauges[0] : s.radius; }

	@Override public void animate(UnitView u, Animator a, float dt) {
		State s = state(u); s.walk += ((u.velocity().horizontalDistance() > 0.06 ? 1 : 0) - s.walk) * Math.min(1, dt * 9);
		// while he walks he keeps stepping and only leans into it
		a.loop("charge", measuring(u, s) ? 1 - 0.8f * s.walk : 0); a.loop("crossing", World.tick < s.crossUntil ? 1 : 0);
	}

	@Override public void pose(UnitView u, Pose p, float dt) {
		State s = state(u); float r = radius(u, s, World.partial), k = Math.min(1, dt * 14); s.open += ((measuring(u, s) ? 1 : 0) - s.open) * k; float before = s.screw; s.screw += (r * 26 - s.screw) * Math.min(1, dt * 20);
		// the clip "charge" stands with bent knees; near = legs together, far = nearly the splits. The hinge sinks so that the points stay on the floor.
		float share = (r - SirkielKit.NEAR) / 28, w = s.walk, thigh = Mth.lerp(w, 24 * share - 14, 13 * share - 5) * s.open, knee = 38 * share * s.open * (1 - w), thigh0 = Mth.lerp(w, 39, 17), knee0 = 46 * (1 - w); p.addRot("snap_l", 0, 0, -thigh); p.addRot("snap_r", 0, 0, thigh); p.addRot("flex_l", 0, 0, -knee); p.addRot("flex_r", 0, 0, knee); p.addPos("body", 0, (height(thigh0 + thigh, knee0 - knee) - height(thigh0, knee0)) * s.open, 0);
		step(u, s, p, dt);
		p.addRot("screw", 0, 0, s.screw); p.addRot("pointer", 0, 0, 82 - share * 164); p.show("tick_glow", World.tick - s.exactAt < 9);
		String clip = u.animator().current();
		// the holder slides down as the lead gets shorter, so the point stays on the floor
		if (!clip.equals("reload")) { s.lead += (u.aux[1] - s.lead) * k; float used = (1 - s.lead) * 3.4f; p.addPos("holder_r", 0, -used, 0); p.addPos("lead", 0, used, 0); }
		if (clip.equals("a1") && s.needle != null) { Vec3 c = s.needle.subtract(u.at(World.partial)); float t = u.animator().actionTime(), in = Math.clamp(Math.min(t / 0.1f, (0.6f - t) / 0.1f), 0, 1), yaw = (float) Math.toDegrees(Math.atan2(-c.x, c.z)) + 90; p.addRot("root", 0, -Mth.wrapDegrees(yaw - u.bodyYaw()) * in, 0); }
		if (Math.abs(s.screw - before) > 60 * dt && Fx.random.nextFloat() < dt * 8) Fx.p("dot").at(u.socket("chest")).jitter(0.03).gravity(0.02).size(0.05f, 0).color(LEAD_LIGHT).life(8, 4).spawn();
	}

	/** A step of up to a block and a half is no jump for him: the body glides up while the legs reach over. */
	private static void step(UnitView u, State s, Pose p, float dt) {
		double y = u.at(World.partial).y; if (Double.isNaN(s.height) || !u.onGround() || u.is(UnitView.S_FORCED) || Math.abs(y - s.height) > 1.7) s.height = y;
		s.height += (y - s.height) * (1 - Math.exp(-dt * 10)); p.addPos("root", 0, (float) (s.height - y) * 16, 0);
	}

	/** Height of the hinge in units with the thigh turned out and the shin turned back in, in degrees. */
	private static float height(float thigh, float knee) { return 21 * Mth.cos(thigh * Mth.DEG_TO_RAD) + 19 * Mth.cos((thigh - knee) * Mth.DEG_TO_RAD); }

	@Override public void tick(UnitView u) {
		State s = state(u); s.dots.removeIf(d -> World.tick - d.born > SirkielKit.LINE_LIFE); s.radius += (u.aux[0] - s.radius) * 0.7f;
		double len = 0; for (int i = s.dots.size() - 1; i > 0; i--) { if (s.dots.get(i).joined) len += s.dots.get(i).p.distanceTo(s.dots.get(i - 1).p); if (len > SirkielKit.LINE) { s.dots.subList(0, i).clear(); break; } }
		if (u.flag(2) && World.tick % 3 == 0 && u.velocity().horizontalDistanceSqr() > 0.004) Fx.p("dot").at(u.pos.add(0, 0.08, 0)).spread(0.12).vel(u.velocity().scale(-0.15).add(0, 0.03, 0)).jitter(0.02).gravity(0.012).size(0.1f, 0.03f).color(LEAD, LEAD_LIGHT).life(10, 6).spawn();
		if (Math.abs(u.pos.y - u.prev.y) > 0.55 && u.onGround() && !u.is(UnitView.S_FORCED)) s.crossUntil = World.tick + 9;
		if (u.mine()) aim(u, s);
		boolean open = opening(u, s); if (open && s.turning % SirkielKit.SWEEP == 0) Minecraft.getInstance().getSoundManager().play(new Ratchet(u)); s.turning = open ? s.turning + 1 : 0;
	}

	private static boolean opening(UnitView u, State s) { return !u.dead() && (u.mine() ? s.opening >= 0 : u.flag(0)); }

	/** The screw turning, one tooth for every block. Heard by everybody near; stops when he lets go. */
	private static final class Ratchet extends AbstractTickableSoundInstance {
		private final UnitView u;
		Ratchet(UnitView u) { super(SoundEvent.createVariableRangeEvent(Niskowoda.id("sirkiel.charge")), SoundSource.PLAYERS, SoundInstance.createUnseededRandom()); this.u = u; pitch = 24f / SirkielKit.SWEEP; tick(); }
		@Override public void tick() { if (!opening(u, state(u)) && state(u).turning > 0) stop(); x = u.pos.x; y = u.pos.y + 2; z = u.pos.z; }
	}

	/** Own weapon: runs ahead of the server so that the line does not lag behind the button. */
	private static void aim(UnitView u, State s) {
		int b = Controls.bits(), server = (int) World.gauges[1]; boolean held = (b & Input.PRIMARY) != 0 && (b & Input.SECONDARY) == 0;
		if (!held || World.charge > 0) s.opening = -1;
		else if (s.opening >= 0) { s.opening++; if (server >= 1 && server <= 3) s.lag = Math.clamp(s.opening - server, 0, 10); if (server < 0 && s.opening > s.lag + 5) s.opening = -1; }
		else if (server >= 0) s.opening = server + s.lag;
		else if (!s.held && World.gauges[6] <= 0 && World.ammo > 0) s.opening = 0;
		s.held = held; measure(u, s); hint(u, s);
		boolean hot = s.opening >= 0 && s.enemy && Math.abs(s.found - radius(u, s, 0.5f)) <= SirkielKit.TOLERANCE; if (hot && !s.hot) CommonLooks.ui("sirkiel.secondary", 1.9f, 0.4f); s.hot = hot;
	}

	/** Distance along the floor to the enemy, or else the wall, under the crosshair. */
	private static void measure(UnitView u, State s) {
		Vec3 cam = CameraRig.pos, look = Vec3.directionFromRotation(u.pitch, u.yaw); UnitView best = null; double bd = 46;
		for (UnitView o : World.all()) {
			if (!o.enemy() || o.dead() || o.kind == UnitKind.DEPLOYABLE || !o.visible) continue; Vec3 to = o.center(1).subtract(cam); double along = to.dot(look); if (along < 3 || along > bd) continue;
			Vec3 off = to.subtract(look.scale(along)); if (Math.hypot(off.x, off.z) < o.width / 2 + 0.4 && Math.abs(off.y) < o.height * 0.55 + 0.3) { best = o; bd = along; }
		}
		Vec3 at = best != null ? best.pos : AimMarker.point(44); s.enemy = best != null; s.target = best; s.found = (float) Math.hypot(at.x - u.pos.x, at.z - u.pos.z) - (best != null && best.kind == UnitKind.STRUCTURE ? best.width / 2 : 0);
	}

	/** Point of the own line that would close a figure with the shortest way from here. */
	private static void hint(UnitView u, State s) {
		s.closing = null; int n = s.dots.size(); if (World.gauges[2] > 0 || n < 9 || !u.flag(2)) return; double best = 6; int from = n - 1; while (from > 0 && s.dots.get(from).joined) from--;
		double sum = 0; Vec3 q = u.pos; for (int i = n - 1; i >= from; i--) { Vec3 p = s.dots.get(i).p; sum += q.x * p.z - p.x * q.z; double area = Math.abs(sum + p.x * u.pos.z - u.pos.x * p.z) / 2, way = p.distanceTo(u.pos); q = p; if (i < n - 7 && area > 12 && area < 150 && way < best) { best = way; s.closing = p; } }
	}

	// ---------------------------------------------------------------- around the hero

	@Override public void draw(UnitView u, Draw d, float pt) {
		State s = state(u); line(u, s, d, pt); if (!measuring(u, s)) return;
		float r = radius(u, s, pt), yaw = u.yawAt(pt); boolean fixed = u.flag(1) && s.opening < 0, hot = u.mine() && s.enemy && Math.abs(s.found - r) <= SirkielKit.TOLERANCE;
		arc(d, u.at(pt), yaw, r, fixed ? 180 : 24, u.mine() ? 1 : u.enemy() ? 0.85f : 0.45f, hot ? TICK : u.enemy() ? WARM : BONE);
		if (u.mine() && s.target != null && !s.target.dead()) brackets(d, s.target, Math.abs(s.found - r) - SirkielKit.TOLERANCE, hot, pt);
	}

	/** Four corners that close in on the target as the line comes nearer, and light up while a shot would be exact. */
	private static void brackets(Draw d, UnitView o, float off, boolean hot, float pt) {
		Vec3 c = o.center(pt); double gap = Math.clamp(off * 0.13, 0, 1.6), w = o.width / 2 + 0.3 + gap, h = o.height / 2 + 0.25 + gap, far = c.distanceTo(d.cam), thick = 0.02 + far * 0.0035, arm = 0.22 + far * 0.012; int color = hot ? TICK : Draw.alpha(BONE, 0.75f - (float) gap * 0.25f), dark = Draw.alpha(LEAD, hot ? 0.9f : 0.5f);
		for (int x = -1; x <= 1; x += 2) for (int y = -1; y <= 1; y += 2) { Vec3 k = c.add(d.right.scale(x * w)).add(d.up.scale(y * h)); Paper.rope(d, k.add(d.right.scale(x * thick / 2)), k.subtract(d.right.scale(x * arm)), thick, thick * 0.5, color, dark); Paper.rope(d, k, k.subtract(d.up.scale(y * arm)), thick, thick * 0.5, color, dark); }
	}

	/** The set distance: an upright ruler strip that runs over the floor, readable even far away, and flat behind and before it the tolerance. */
	private static void arc(Draw d, Vec3 feet, float yaw, float r, float half, float alpha, int color) {
		Paper.Walker w = new Paper.Walker(d, feet.y); int n = Math.max(12, Math.round(r * half / 180 * 3.6f)); double thick = 0.05 + r * 0.008, rim = thick * 0.45, top = 0.03 + thick + 2 * rim, glow = 0.3 + r * 0.04; Vec3 last = null, lastIn = null, lastOut = null;
		for (int i = -n; i <= n; i++) {
			double deg = half * i / (double) n, a = Math.toRadians(yaw + deg), sx = -Math.sin(a), cz = Math.cos(a), tol = SirkielKit.TOLERANCE; Vec3 p = w.at(feet.x + sx * r, feet.z + cz * r), in = new Vec3(feet.x + sx * (r - tol), p.y, feet.z + cz * (r - tol)), out = new Vec3(feet.x + sx * (r + tol), p.y, feet.z + cz * (r + tol));
			boolean front = half < 90 || Math.abs(deg) <= 24; float f = alpha * (front ? half > 90 ? 1 : (float) Math.min(1, (half - Math.abs(deg)) / 7) : 0.4f); int c = Draw.alpha(color, f), k = Draw.alpha(LEAD, f * 0.85f);
			if (last != null) {
				Vec3 q = Math.abs(last.y - p.y) > 0.2 ? new Vec3(last.x, p.y, last.z) : last;
				Paper.wall(d, q, p, 0.03, 0.03 + rim, k, k); Paper.wall(d, q, p, 0.03 + rim, top - rim, c, c); Paper.wall(d, q, p, top - rim, top, k, k);
				if (front) { Paper.wall(d, q, p, top, top + glow, Draw.alpha(color, f * 0.42f), Draw.alpha(color, 0)); Paper.fill(d, Mat.GLOW, lastIn.add(0, 0.05, 0), in.add(0, 0.05, 0), out.add(0, 0.05, 0), lastOut.add(0, 0.05, 0), Draw.alpha(color, f * 0.2f), Draw.alpha(color, f * 0.2f)); Paper.line(d, Mat.GLOW, lastIn, in, 0.07, 0.06, Draw.alpha(color, f * 0.7f)); Paper.line(d, Mat.GLOW, lastOut, out, 0.07, 0.06, Draw.alpha(color, f * 0.7f)); }
			}
			if (half < 90 && i % Math.max(1, n / 6) == 0) { Vec3 t = new Vec3(-cz, 0, sx).scale((i == 0 ? 0.007 : 0.0035) * r + 0.02); Paper.wall(d, p.subtract(t), p.add(t), top, top + glow * (i == 0 ? 1.1 : 0.45), c, i == 0 ? Draw.alpha(color, f * 0.5f) : c); }
			last = p; lastIn = in; lastOut = out;
		}
	}

	/** The graphite line behind him. */
	private static void line(UnitView u, State s, Draw d, float pt) {
		int n = s.dots.size(); if (n == 0) return; float now = World.tick + pt;
		for (int i = 1; i <= n; i++) {
			Dot b = i < n ? s.dots.get(i) : null, a = s.dots.get(i - 1); if (b != null && !b.joined) continue; Vec3 end = b != null ? b.p : u.at(pt); if (b == null && (!u.flag(2) || !u.onGround() || end.distanceTo(a.p) > 1.4)) break;
			float f = Math.min(1, (SirkielKit.LINE_LIFE - (now - a.born)) / 40); if (f <= 0) continue; double j = Math.sin(a.id * 7.3) * 0.05; Vec3 q = a.p, off = new Vec3(j, 0, -j);
			Paper.line(d, Mat.SOFT, q, end, 0.5, 0.028, Draw.alpha(SHEET, f * 0.4f)); Paper.pencil(d, q, end, 0.8, 0.04, a.id, Draw.alpha(LEAD, f)); Paper.pencil(d, q.add(off), end.add(off.scale(-1)), 0.42, 0.046, a.id * 3, Draw.alpha(LEAD, f * 0.8f));
		}
		if (!u.mine() || s.closing == null) return; Vec3 a = u.at(pt), b = s.closing; double len = a.distanceTo(b); float f = (float) Math.min(0.85, (6.4 - len) * 0.4);
		for (double t = (World.tick + pt) * 0.02 % 0.6; t + 0.3 < len; t += 0.6) Paper.line(d, Mat.GLOW, a.lerp(b, t / len), a.lerp(b, (t + 0.3) / len), 0.08, 0.05, Draw.alpha(BONE, f)); d.ground(Mat.GLOW, "target", b, 0.5f, now * 3, Draw.alpha(BONE, f));
	}

	// ---------------------------------------------------------------- looks

	@Override public void register() {
		Looks.onFx("sirkiel.ray", this::ray);
		Looks.onFx("sirkiel.exact", e -> {
			Vec3 at = e.at(); Fx.p("flash").at(at).size(0.7f, 1.7f).color(0xFFF4FFFB, TICK).glow().life(4).sizeVar(0).spawn(); Fx.p("spark").at(at).jitter(0.24).stretch(2.4f).size(0.16f, 0.02f).color(0xFFFFFFFF, TICK).glow().life(7, 4).spawn(9);
			splinters(at, 5);
			Fx.paint(11, (d, t) -> { Vec3 c = e.on() == null ? at : at.lerp(e.on().center(World.partial), 0.5); float k = Math.min(1, t * 2.4f); d.sprite(Mat.GLOW, "target", c, 3.4f - 2.1f * k * (2 - k), 45 * (1 - k), Draw.alpha(TICK, t < 0.6f ? 1 : (1 - t) / 0.4f)); });
		});
		Looks.onFx("sirkiel.dot", e -> { if (e.on() != null) state(e.on()).dots.add(new Dot((int) e.a(), e.at(), World.tick, e.b() > 0)); });
		Looks.onFx("sirkiel.smudge", e -> {
			if (e.on() == null) return; List<Dot> l = state(e.on()).dots; boolean cut = false;
			for (int i = 0; i < l.size(); i++) { Dot d = l.get(i); if (Math.hypot(d.p.x - e.at().x, d.p.z - e.at().z) < e.a()) { l.remove(i--); cut = true; } else if (cut) { l.set(i, new Dot(d.id, d.p, d.born, false)); cut = false; } }
			dust(e.at(), 9, 0.1f, LEAD, LEAD_LIGHT); Fx.mark("scorch", e.at(), 0.9f, Fx.random.nextFloat() * 360, 50, 0x8027252E);
		});
		Looks.onFx("sirkiel.close", e -> { if (e.on() == null) return; State s = state(e.on()); List<Vec3> l = new ArrayList<>(); for (Dot d : s.dots) if (d.id >= e.a() && d.id < e.b()) l.add(d.p); l.add(e.at()); s.dots.removeIf(d -> d.id < e.b()); if (!s.dots.isEmpty()) { Dot d = s.dots.getFirst(); s.dots.set(0, new Dot(d.id, d.p, d.born, false)); } s.closed = l.size() > 2 ? new Paper.Figure(l) : null; });
		Looks.onZone("sirkiel.figura", new FigureLook());
		Looks.onFx("sirkiel.marked", e -> { UnitView u = e.on(); if (u == null) return; Fx.ring("target", e.at(), 1.8f, 0.7f, 9, 0xF0F6EFD8); Fx.paint(100, (d, t) -> { if (u.dead() || !u.has(Status.Type.VULNERABLE)) return; Vec3 at = u.at(World.partial).add(0, u.height + 0.85, 0); d.sprite(Mat.GLOW, "target", at, 0.56f, 45 + World.tick * 2, Draw.alpha(BONE, t > 0.85f ? (1 - t) / 0.15f : 1)); }); });

		Looks.onZone("sirkiel.needle", new NeedleLook());
		Looks.onFx("sirkiel.cut", e -> { Fx.p("slash").at(e.at()).size(1.6f, 2.3f).color(BONE, 0x00F6EFD8).glow().randomRoll().life(5).spawn(); Fx.p("spark").at(e.at()).jitter(0.2).stretch(2.2f).size(0.14f, 0.02f).color(BONE, BRASS).glow().life(6, 4).spawn(8); dust(e.at().add(0, -0.4, 0), 6, 0.1f, LEAD, LEAD_LIGHT); });

		Looks.onZone("sirkiel.cieciwa", new ChordLook());
		Looks.onFx("sirkiel.trip", e -> { UnitView o = World.unit((int) e.a()); if (o != null) state(o).twangAt = World.tick; Fx.p("flash").at(e.at()).size(0.5f, 1.3f).color(BONE).glow().life(4).spawn(); Fx.ring("ring", e.at().add(0, -0.4, 0), 0.3f, 1.5f, 8, 0xD0F6EFD8); dust(e.at().add(0, -0.4, 0), 12, 0.16f, 0xFFD8CBB0, 0xFFB8A890); });
		Looks.onFx("sirkiel.snap", e -> { if (e.on() != null) for (int i = 0; i < 8; i++) { Vec3 at = e.on().pos.lerp(e.dir(), i / 7.0).add(0, 0.5, 0); Fx.p("chalk_line").at(at).jitter(0.08).gravity(0.02).size(0.35f, 0.2f).color(LEAD).randomRoll().spin(14).life(12, 5).spawn(); } });

		Looks.onProjectile("sirkiel.gumka", new RubberLook());
		Looks.onFx("sirkiel.erase", SirkielClient::erase);
		Looks.onFx("sirkiel.erased", e -> { Vec3 at = e.at().add(0, 0.6, 0); float r = Math.max(1, e.a()); Fx.p("flash").at(at).size(r, r * 1.7f).color(0xF0FFFFFF, SHEET).glow().life(5).spawn(); Fx.p("paper").frames(4).at(at).spread(r * 0.5).jitter(0.12).gravity(0.008).drag(0.05).size(0.34f).color(0xFFFFFFFF, SHEET).randomRoll().spin(10).life(18, 12).spawn(8); Fx.p("puff").frames(4).at(at).spread(r * 0.4).vel(0, 0.03, 0).size(0.8f, 1.5f).color(0xE0FFFFFF, 0x60EFE4C6).life(12, 6).spawn(6); });
		Looks.onFx("sirkiel.cleanse", e -> { if (e.on() == null) return; Fx.ring("ring", e.at(), 1.6f, 0.4f, 12, 0xE0FFFFFF); Fx.p("glint").at(e.at().add(0, 0.9, 0)).follow(e.on()).spread(0.7).vel(0, 0.07, 0).size(0.32f, 0).color(0xFFFFFFFF, SHEET).glow().life(14, 6).spawn(10); });

		Looks.onZone("sirkiel.kolo.warn", new DrawingLook());
		Looks.onZone("sirkiel.kolo", new CircleLook());
		Looks.onFx("sirkiel.square", e -> { Fx.shake(e.at(), 0.7f); Fx.ring("ring_double", e.at(), 1.5f, 10.5f, 10, 0xD0F6EFD8); Fx.p("flash").at(e.at().add(0, 1.2, 0)).size(2.4f, 5).color(0xE0F4FFFB, TICK).glow().life(5).spawn(); dust(e.at(), 16, 0.4f, 0xFFD8CBB0, 0xFFB8A890); });
		Looks.onFx("sirkiel.pushed", e -> { UnitView u = e.on(); if (u == null) return; for (int i = 0; i < 5; i++) Fx.later(i * 2, () -> { dust(u.pos, 3, 0.05f, LEAD, 0xFFB8A890); Fx.p("streak").at(u.pos.add(0, 0.7, 0)).spread(0.5).vel(e.dir().scale(0.35)).stretch(3).size(0.09f, 0.02f).color(BONE, BRASS).glow().life(6).spawn(2); }); });
	}

	private void ray(FxEvent e) {
		Vec3 a = e.dir(), b = e.at(); boolean exact = e.a() > 0; UnitView u = e.on(); if (u != null && exact) state(u).exactAt = World.tick; Vec3 dir = b.subtract(a); double len = dir.length(); if (len < 0.5) return; Vec3 f = dir.scale(1 / len);
		// a bright instant, then the pencil line that stays in the air for a moment
		Fx.paint(exact ? 16 : 11, (d, t) -> {
			float k = 1 - t; if (t < 0.22f) d.beam(Mat.GLOW, "beam_core", a, b, exact ? 0.4f : 0.22f, 1, 0, exact ? TICK : BONE); else Paper.rope(d, a, b, 0.05, 0.045, Draw.alpha(exact ? TICK : BONE, k), Draw.alpha(LEAD, k));
			Vec3 up = d.up.subtract(f.scale(d.up.dot(f))).normalize(); for (int m = 4; m < len; m += 4) { Vec3 p = a.add(f.scale(m)); float h = m % 8 == 0 ? 0.24f : 0.14f; d.beam(Mat.GLOW, "dot", p.subtract(up.scale(h)), p.add(up.scale(h)), 0.045f, 1, 0, Draw.alpha(exact ? TICK : BONE, k * 0.9f)); }
			if (exact) for (int i = -1; i <= 1; i += 2) d.beam(Mat.GLOW, "dot", b, b.subtract(f.scale(0.9)).add(up.scale(0.3 * i)), 0.09f, 1, 0, Draw.alpha(TICK, k));
		});
		Fx.p("spark").at(a).vel(f.scale(0.2)).jitter(0.08).stretch(2).size(0.12f, 0).color(BONE, BRASS).glow().life(5, 3).spawn(5);
		if (!exact) { Fx.p("dust").frames(4).at(b).size(0.3f, 0.6f).color(0xC06B6A75, 0x406B6A75).life(9, 4).spawn(2); splinters(b, 2); }
	}

	private static void pin(Draw d, Vec3 at, float t, float scale) { boolean young = t < 9; d.mesh("sirkiel_szpilka", young ? "spawn" : "idle", (young ? t : (t - 9) % 48) / 20, at, 0, 0, 0, scale, -1, 0); }

	/** Splinters of the lead. */
	private static void splinters(Vec3 at, int n) { Fx.p("dot").mesh("sirkiel_grafit").at(at).jitter(0.12).vel(0, 0.06, 0).gravity(0.035).collide().size(0.8f).spin(24).life(18, 12).spawn(n); }

	private static void dust(Vec3 at, int n, float speed, int c0, int c1) { Fx.p("dust").frames(4).at(at.add(0, 0.12, 0)).each(p -> { if (p.age() == 1) { Vec3 f = Fx.flat(speed); p.speed(new Vec3(f.x, 0.03, f.z)); } }).drag(0.14).size(0.42f, 0.8f).color(Draw.alpha(c0, 0.75f), Draw.alpha(c1, 0.3f)).life(11, 6).spawn(n); }

	// ---------------------------------------------------------------- the closed figure

	private static final class FigureLook implements ZoneLook {
		@Override public void start(ZoneView z) {
			UnitView u = World.unit(z.owner); if (u == null || !(u.data instanceof State s) || s.closed == null) return; Paper.Figure f = s.closed; z.state = f; s.closed = null;
			for (int i = 0; i < f.edge.size(); i += 3) Fx.p("glint").at(f.edge.get(i).add(0, 0.2, 0)).vel(0, 0.05, 0).size(0.4f, 0).color(0xFFFFFFFF, BONE).glow().life(9, 5).delay(i / 3).spawn();
			Fx.p("paper").frames(4).at(f.mid.add(0, 0.2, 0)).spread(f.size * 0.6).vel(0, 0.09, 0).jitter(0.04).gravity(0.005).drag(0.03).size(0.34f).color(0xFFFFFFFF, SHEET).randomRoll().spin(8).life(22, 12).spawn(9);
		}
		@Override public void draw(ZoneView z, Draw d, float pt) {
			float t = z.time(pt), out = Math.min(1, (z.ticks - t) / 14f); if (!(z.state instanceof Paper.Figure f)) { d.ground(Mat.SOFT, "circle", z.at(pt), z.radius, 0, Draw.alpha(0x90EFE4C6, out)); return; }
			f.draw(d, Math.min(1, t / 7), Math.max(0, out), z.enemy() ? WARM : BONE);
			// a bright point runs once around the edge, like the pen closing it
			if (t < 9) { int n = f.edge.size(); for (int i = 0; i < n; i++) { float k = 1 - Math.abs(i / (float) n - t / 8) * 3; if (k > 0) Paper.line(d, Mat.GLOW, f.edge.get((i + n - 1) % n), f.edge.get(i), 0.34, 0.09, Draw.alpha(TICK, k)); } }
		}
	}

	// ---------------------------------------------------------------- half a turn around the needle

	private static final class NeedleLook implements ZoneLook {
		private static Vec3 rim(ZoneView z, Paper.Walker w, double a) { return w.at(z.pos.x + Math.cos(a) * z.radius, z.pos.z + Math.sin(a) * z.radius); }
		@Override public void start(ZoneView z) { UnitView u = World.unit(z.owner); if (u != null) state(u).needle = z.pos; Fx.ring("ring", z.pos, 0.2f, 1.3f, 8, 0xE0F6EFD8); Fx.p("spark").at(z.pos.add(0, 0.1, 0)).vel(0, 0.14, 0).jitter(0.1).stretch(2).size(0.12f, 0).color(BONE, BRASS).glow().life(7, 4).spawn(7); Fx.mark("crack_small", z.pos, 0.7f, Fx.random.nextFloat() * 360, 50, 0xA0202028); }
		@Override public void draw(ZoneView z, Draw d, float pt) {
			float t = z.time(pt), turn = z.b, left = Math.min(1, (z.ticks - t) / 8f); double a0 = Math.toRadians(z.yaw); UnitView u = World.unit(z.owner); Paper.Walker w = new Paper.Walker(d, z.pos.y); int color = z.enemy() ? WARM : BONE, n = 26; if (left <= 0) return;
			pin(d, z.pos, t, 1.15f); boolean more = u != null && u.mine() && World.gauges[5] > 0 && t > turn;
			Vec3 last = rim(z, w, a0); for (int i = 1; i <= n * 2; i++) { Vec3 p = rim(z, w, a0 + z.a * Math.PI * i / n); boolean ahead = i <= n; if ((ahead ? t < turn : more) && i % 2 == 0) { Paper.inked(d, last, p, 0.12, 0.08, 0.05, color, Draw.alpha(LEAD, 0.7f)); Paper.wall(d, last, p, 0.06, 0.4, Draw.alpha(color, 0.4f), Draw.alpha(color, 0)); } last = p; }
			if (t < turn + 1) { Vec3 end = rim(z, w, a0 + Math.PI * z.a); d.ground(Mat.GLOW, "target", end, 1.1f, t * 6, color); }
			if (u == null || t > turn + 5) return;
			// the leg sweeps over the floor: a fading fan behind him and the taut line back to the needle
			Vec3 me = u.at(pt), arm = me.subtract(z.pos); double now = Math.atan2(arm.z, arm.x), r = Math.max(0.5, arm.horizontalDistance()); float fade = t < turn ? 1 : 1 - (t - turn) / 5;
			for (int i = 0; i < 9; i++) { double b0 = now - z.a * i * 0.085, b1 = now - z.a * (i + 1) * 0.085, in = Math.max(0.3, r - 1.7); float k = (1 - i / 9f) * fade * Math.min(1, t / 3); double y = me.y + 0.1; Paper.fill(d, Mat.GLOW, new Vec3(z.pos.x + Math.cos(b0) * in, y, z.pos.z + Math.sin(b0) * in), new Vec3(z.pos.x + Math.cos(b0) * (r + 0.5), y, z.pos.z + Math.sin(b0) * (r + 0.5)), new Vec3(z.pos.x + Math.cos(b1) * (r + 0.5), y, z.pos.z + Math.sin(b1) * (r + 0.5)), new Vec3(z.pos.x + Math.cos(b1) * in, y, z.pos.z + Math.sin(b1) * in), Draw.alpha(color, k * 0.55f), Draw.alpha(color, k * k * 0.4f));
				// the blade itself: an upright curved sheet that thins out behind the lead
				Vec3 p = new Vec3(z.pos.x + Math.cos(b0) * r, me.y, z.pos.z + Math.sin(b0) * r), q = new Vec3(z.pos.x + Math.cos(b1) * r, me.y, z.pos.z + Math.sin(b1) * r); double top = 0.3 + 1.5 * k; Paper.wall(d, p, q, 0.1, top * 0.4, Draw.alpha(LEAD, k * 0.8f), Draw.alpha(LEAD, k * 0.35f)); Paper.wall(d, p, q, top * 0.4, top, Draw.alpha(color, k * 0.9f), Draw.alpha(color, k * 0.15f)); }
			Paper.rope(d, z.pos.add(0, 0.7, 0), me.add(0, 1.9, 0), 0.05, 0.04, Draw.alpha(color, fade), Draw.alpha(LEAD, fade * 0.8f));
		}
		@Override public void tick(ZoneView z) { UnitView u = World.unit(z.owner); if (u != null && z.age < z.b + 1) dust(u.pos, 2, 0.08f, LEAD, 0xFFB8A890); }
	}

	// ---------------------------------------------------------------- the cord

	private static final class ChordLook implements ZoneLook {
		@Override public void draw(ZoneView z, Draw d, float pt) {
			UnitView u = World.unit(z.owner), o = z.a > 0 ? World.unit((int) z.a) : null; if (u == null || z.a > 0 && o == null) return; float t = z.time(pt), tight = SirkielKit.TIGHT, out = Math.min(1, (z.ticks - t) / 6f), tw = World.tick + pt - state(u).twangAt; if (out <= 0) return;
			Vec3 a = u.at(pt).add(0, 0.5, 0), b = (o == null ? z.pos : o.at(pt)).add(0, 0.5, 0); double len = a.distanceTo(b); if (len < 0.5) return; int n = Math.clamp((int) (len * 1.2), 6, 30), color = z.enemy() ? WARM : BONE; Vec3 f = b.subtract(a).scale(1 / len), side = new Vec3(-f.z, 0, f.x);
			// slack at first, then it snaps tight; a trip makes it ring
			double slack = t < tight ? 1.1 * (1 - t / tight) : 0.12 * Math.exp(-(t - tight) * 0.3) * Math.cos((t - tight) * 2), ring = tw < 14 ? 0.28 * Math.exp(-tw * 0.22) * Math.sin(tw * 3.1) : 0; Vec3 last = a;
			for (int i = 1; i <= n; i++) { double s = i / (double) n, h = Math.sin(Math.PI * s); Vec3 p = a.lerp(b, s).add(0, -h * slack * 0.45, 0).add(side.scale(ring * Math.sin(Math.PI * 3 * s))); Paper.rope(d, last, p, 0.09, 0.04, Draw.alpha(color, out), Draw.alpha(LEAD, out)); last = p; }
			// ruler ticks above it and its shadow line on the floor, so that the height can be read
			Paper.Walker w = new Paper.Walker(d, u.at(pt).y); Vec3 g = null; for (int i = 0; i <= (int) len; i++) { Vec3 p = a.add(f.scale(i)), q = w.at(p.x, p.z); if (i > 0 && t > tight) d.beam(Mat.GLOW, "dot", p, p.add(0, i % 5 == 0 ? 0.3 : 0.15, 0), 0.05f, 1, 0, Draw.alpha(color, out)); if (g != null) { Paper.inked(d, g, q, 0.42, 0.06, 0.04, Draw.alpha(0x6027252E, out), Draw.alpha(color, out * (t < tight ? 1 : 0.6f))); } g = q; }
			for (int e = 0; e < 2; e++) { Vec3 p = e == 0 ? a : b, back = f.scale(e == 0 ? 0.8 : -0.8); for (int i = -1; i <= 1; i += 2) d.beam(Mat.GLOW, "dot", p, p.add(back).add(0, 0.22 * i, 0), 0.08f, 1, 0, Draw.alpha(color, out)); }
			if (o == null) pin(d, z.pos, t, 1.3f * out); else d.sprite(Mat.GLOW, "ring", b, 0.5f, t * 4, Draw.alpha(color, out));
		}
		@Override public void start(ZoneView z) { if (z.a <= 0) { dust(z.pos, 6, 0.08f, 0xFFD8CBB0, 0xFFB8A890); Fx.p("spark").at(z.pos.add(0, 0.3, 0)).jitter(0.14).stretch(2).size(0.12f, 0).color(BONE, BRASS).glow().life(6, 3).spawn(6); } }
	}

	// ---------------------------------------------------------------- the rubber

	private static final class RubberLook implements ProjectileLook {
		@Override public void start(ProjectileView p) { Vec3 q = p.pos, v = p.vel; for (int i = 0; i < p.life; i++) { v = v.add(0, -p.gravity, 0); q = q.add(v); } p.state = q; }
		@Override public void draw(ProjectileView p, Draw d, float pt) { d.mesh("sirkiel_gumka", p.at(pt), (p.age + pt) * 9, (p.age + pt) * 31, 0, 1.4f); float t = Math.min(1, (p.age + pt) / Math.max(1, p.data)); UnitView u = p.source(); d.ground(Mat.GLOW, "ring_dashed", (Vec3) p.state, 2.5f, (p.age + pt) * 5, Draw.alpha(u != null && u.enemy() ? WARM : BONE, 0.5f + t * 0.5f)); d.ground(Mat.SOFT, "shadow", (Vec3) p.state, 0.4f + t, 0, 0x90101828); }
		@Override public void tick(ProjectileView p) { Fx.p("bread_crumb").at(p.pos).jitter(0.03).gravity(0.02).size(0.16f, 0.08f).color(0xFFFFFFFF, RUBBER).randomRoll().life(12, 5).spawn(); }
	}

	/** The rubber scrubs left and right over the spot, crumbs fly, the floor stays pale for a while. */
	private static void erase(FxEvent e) {
		Vec3 c = e.at(); float r = e.a(); double turn = Math.toRadians(Fx.random.nextInt(180)); Vec3 f = new Vec3(Math.cos(turn), 0, Math.sin(turn)), side = new Vec3(-f.z, 0, f.x); Fx.shake(c, 0.25f); dust(c, 10, 0.2f, 0xFFFFFFFF, SHEET);
		Fx.mark("circle", c, r, 0, 44, 0x90FFFFFF); Fx.ring("ring", c, 0.6f, r * 1.15f, 9, 0xF0FFFFFF);
		Fx.paint(20, (d, t) -> {
			Paper.Walker w = new Paper.Walker(d, c.y); float run = Math.min(1, t / 0.65f) * 5, a = t > 0.65f ? (1 - t) / 0.35f : 1; Vec3 pen = c;
			for (int i = 0; i < 5 && i < run; i++) { double s = -0.8 + i * 0.4, half = Math.sqrt(1 - s * s) * r * 0.95 * (i % 2 == 0 ? 1 : -1); Vec3 p = c.add(f.scale(s * r)).subtract(side.scale(half)), q = p.add(side.scale(2 * half * Math.min(1, run - i))); int n = 6; Vec3 last = w.at(p.x, p.z); for (int k = 1; k <= n; k++) { Vec3 m = p.lerp(q, k / (double) n), g = w.at(m.x, m.z); Paper.pencil(d, last, g, 2.2, 0.06, i + k, Draw.alpha(0xF8FFFFFF, a)); last = g; } pen = q; }
			if (t < 0.7f) d.mesh("sirkiel_gumka", pen.add(0, 0.25, 0), (float) Math.toDegrees(-turn), 0, 12, 1.5f);
		});
		for (int i = 0; i < 5; i++) Fx.later(i * 3, () -> Fx.p("bread_crumb").at(c.add(0, 0.2, 0)).spread(r * 0.5).vel(0, 0.13, 0).jitter(0.13).gravity(0.03).collide().size(0.2f, 0.12f).color(0xFFFFFFFF, RUBBER).randomRoll().spin(12).life(20, 12).spawn(5));
	}

	// ---------------------------------------------------------------- squaring the circle

	@SuppressWarnings("unchecked") private static List<Paper.Edge> outline(ZoneView z, Draw d) { if (z.state == null) { UnitView u = World.unit(z.owner); z.state = Paper.circle(d, z.pos, z.kind.endsWith("warn") && u != null ? u.yaw : 0); } return (List<Paper.Edge>) z.state; }

	/** While he draws it: thin help line all around, thick line behind the lead. */
	private static final class DrawingLook implements ZoneLook {
		@Override public void draw(ZoneView z, Draw d, float pt) {
			float t = z.progress(pt), k = t * t * (3 - 2 * t); int color = z.enemy() ? WARM : BONE; Vec3 pen = null; d.ground(Mat.SOFT, "circle", z.pos, z.radius, 0, 0x4027252E);
			for (Paper.Edge e : outline(z, d)) { if (e.angle() <= k) { Paper.pencil(d, e.a(), e.b(), 1.1, 0.05, e.angle() * 40, LEAD); Paper.line(d, Mat.GLOW, e.a(), e.b(), 0.1, 0.07, color); Paper.wall(d, e.a(), e.b(), 0.08, 0.9, Draw.alpha(color, 0.6f), Draw.alpha(color, 0)); pen = e.a().lerp(e.b(), 0.5); } else Paper.line(d, Mat.GLOW, e.a(), e.b(), 0.07, 0.06, Draw.alpha(color, 0.45f)); }
			if (pen == null) return; Vec3 hub = z.pos.add(0, 2.3, 0); Paper.rope(d, hub, pen, 0.06, 0.05, color, LEAD); d.sprite(Mat.GLOW, "flash", pen.add(0, 0.15, 0), 0.9f, z.time(pt) * 20, 0xFFF4FFFB); if (!Minecraft.getInstance().isPaused() && Fx.random.nextFloat() < 0.35f) Fx.p("dot").at(pen.add(0, 0.1, 0)).vel(0, 0.09, 0).jitter(0.07).gravity(0.02).size(0.13f, 0.04f).color(LEAD, LEAD_LIGHT).life(12, 6).spawn();
		}
	}

	private static final class CircleLook implements ZoneLook {
		@Override public void draw(ZoneView z, Draw d, float pt) {
			float t = z.time(pt), out = Math.clamp((z.ticks - t) / 16f, 0, 1), wall = t < 8 ? 0.5f + 2.6f * (1 - t / 8) : 0.5f + 0.06f * (float) Math.sin(t * 0.3); int color = z.enemy() ? WARM : BONE;
			for (Paper.Edge e : outline(z, d)) {
				Paper.pencil(d, e.a(), e.b(), 1.15, 0.05, e.angle() * 40, Draw.alpha(LEAD, out)); Paper.line(d, Mat.GLOW, e.a(), e.b(), 0.1, 0.07, Draw.alpha(color, out)); Vec3 up = new Vec3(0, wall, 0);
				Paper.fill(d, Mat.GLOW, e.a(), e.b(), e.b().add(up), e.a().add(up), Draw.alpha(color, out * (t < 8 ? 0.75f - t * 0.05f : 0.34f)), Draw.alpha(color, 0));
			}
			square(z, d, out, Math.min(1, t / 10));
			for (int i = 0; i < 12; i++) { double a = Math.PI * 2 * i / 12, r = 6 + (t * 0.05 + i * 0.37) % 1 * 3; float f = (float) Math.sin((r - 6) / 3 * Math.PI) * out; d.ground(Mat.GLOW, "arrow_up", z.pos.add(Math.cos(a) * r, 0, Math.sin(a) * r), 0.45f, (float) Math.toDegrees(a) + 90, Draw.alpha(color, f * 0.6f)); }
		}
		/** The square with the same area, its diagonals, and the middle he pricked. */
		private static void square(ZoneView z, Draw d, float a, float open) {
			double h = 8.86 * open; Paper.Walker w = new Paper.Walker(d, z.pos.y); int thin = Draw.alpha(LEAD, a * 0.75f), pale = Draw.alpha(BONE, a * 0.5f);
			for (int side = 0; side < 6; side++) { Vec3 p = z.pos.add(side == 1 || side == 2 || side == 5 ? h : -h, 0, side == 2 || side == 3 || side == 5 ? h : -h), q = z.pos.add(side == 0 || side == 1 || side == 4 ? h : -h, 0, side == 1 || side == 2 || side == 4 ? h : -h); if (side == 5) { p = z.pos.add(h, 0, -h); q = z.pos.add(-h, 0, h); } int n = 18; Vec3 last = w.at(p.x, p.z); for (int i = 1; i <= n; i++) { Vec3 m = p.lerp(q, i / (double) n), g = w.at(m.x, m.z); Paper.pencil(d, last, g, side < 4 ? 0.7 : 0.45, 0.04, i + side * 5, thin); if (side < 4) Paper.line(d, Mat.SOFT, last, g, 0.05, 0.05, pale); last = g; } }
			d.ground(Mat.GLOW, "target", z.pos, 0.8f, 0, Draw.alpha(BONE, a));
		}
	}

	// ---------------------------------------------------------------- own aim markers

	@Override public boolean aim(int slot, UnitView u, Draw d, float pt) {
		Vec3 feet = u.at(pt); float t = World.tick + pt;
		if (slot == 0) {
			if (World.gauges[5] > 0) return true; // the needle already shows where the second half goes
			Vec3 c = AimMarker.ground(6, pt); if (Math.hypot(c.x - feet.x, c.z - feet.z) < 2) { double y = Math.toRadians(u.yawAt(pt)); c = feet.add(-Math.sin(y) * 2, 0, Math.cos(y) * 2); }
			var o = Minecraft.getInstance().options; boolean left = o.keyLeft.isDown() && !o.keyRight.isDown() || Controls.scriptMove && Controls.scriptLeft > 0.3f; double r = Math.hypot(feet.x - c.x, feet.z - c.z), a0 = Math.atan2(feet.z - c.z, feet.x - c.x); Paper.Walker w = new Paper.Walker(d, feet.y); Vec3 last = feet; int n = 22;
			for (int i = 1; i <= n; i++) { double a = a0 + (left ? 1 : -1) * Math.PI * i / n; Vec3 p = w.at(c.x + Math.cos(a) * r, c.z + Math.sin(a) * r); if ((i + (int) (t / 3)) % 4 != 0) Paper.inked(d, last, p, 0.16, 0.09, 0.05, BONE, Draw.alpha(LEAD, 0.75f)); last = p; }
			d.ground(Mat.GLOW, "target", last, 1.1f, t * 3, BONE); d.ground(Mat.GLOW, "ring", c, 0.45f, 0, BRASS); d.beam(Mat.GLOW, "dot", c, c.add(0, 1.4, 0), 0.06f, 1, 0, BRASS); return true;
		}
		if (slot == 1) {
			UnitView o = AimMarker.ally(20); Vec3 end; if (o != null) end = o.at(pt); else { Vec3 a = AimMarker.point(20); double dx = a.x - feet.x, dz = a.z - feet.z, len = Math.hypot(dx, dz), k = len < 0.1 ? 0 : Math.clamp(len - 0.2, 5, 20) / len; Paper.Walker w = new Paper.Walker(d, Math.max(a.y, feet.y)); end = w.at(feet.x + dx * k, feet.z + dz * k); }
			Vec3 a = feet.add(0, 0.5, 0), b = end.add(0, 0.5, 0); double len = a.distanceTo(b); for (double s = t * 0.05 % 0.8; s + 0.45 < len; s += 0.8) Paper.rope(d, a.lerp(b, s / len), a.lerp(b, (s + 0.45) / len), 0.07, 0.035, BONE, LEAD);
			d.ground(Mat.GLOW, o != null ? "aim_circle" : "target", end, o != null ? 1.2f : 0.6f, t * 2, o != null ? 0xF0A8FFB8 : BONE); return true;
		}
		if (slot == 3) { for (Paper.Edge e : Paper.circle(d, feet, 0)) { Paper.inked(d, e.a(), e.b(), 0.12, 0.1, 0.05, BONE, Draw.alpha(LEAD, 0.75f)); Paper.wall(d, e.a(), e.b(), 0.06, 0.7, Draw.alpha(BONE, 0.45f), Draw.alpha(BONE, 0)); } return true; }
		return false;
	}

	// ---------------------------------------------------------------- own HUD: a quarter of a protractor beside the crosshair

	/** Angle on the scale: 8 blocks at the bottom right, 36 at the top right. */
	private static float turn(float blocks) { return 138 - (Math.clamp(blocks, SirkielKit.NEAR, SirkielKit.FAR) - SirkielKit.NEAR) / 28 * 96; }

	@Override public boolean hud(HudPen p, UnitView u) {
		State s = state(u); float r = radius(u, s, p.pt), now = World.tick + p.pt; boolean on = measuring(u, s), hot = s.enemy && Math.abs(s.found - r) <= SirkielKit.TOLERANCE; float ping = Math.max(0, 1 - (now - s.exactAt) / 9); int main = hot || ping > 0 ? TICK : BONE; float dim = on ? 1 : 0.55f;
		// crosshair: a small pair of compasses whose legs open with the distance
		int back = 0x90101018; float open = 9 + (r - SirkielKit.NEAR) / 28 * 34; p.rect(-1.5f, -1.5f, 3, 3, back); for (int k = 0; k < 2; k++) { for (int i = -1; i <= 1; i += 2) { p.push(); p.move(0, 5); p.rotate(open * i); if (k == 0) p.rect(-1.2f, -0.6f, 2.4f, 9.4f, back); else p.rect(-0.6f, 0, 1.2f, 8, main); p.pop(); } } p.rect(-0.75f, -0.75f, 1.5f, 1.5f, main); p.rect(-1, 4, 2, 2, main);
		// scale with a tick every four blocks
		float q = 33, from = turn(36) / 360, share = 96 / 360f; p.arc(0, 0, q + 1.2f, 7.5f, from - 0.006f, share + 0.012f, Draw.alpha(0x70101018, dim)); for (int b = 8; b <= 36; b += 4) { p.push(); p.rotate(turn(b)); boolean big = b % 12 == 0; p.rect(-0.45f, -q, 0.9f, big ? 4 : 2.4f, Draw.alpha(BONE, dim)); p.pop(); } p.arc(0, 0, q, 0.8f, from, share, Draw.alpha(BONE, dim * 0.7f));
		// what is under the crosshair: a brass band as wide as the tolerance
		if (s.found > 5 && s.found < 38) { float a = turn(s.found + 1.5f), e = turn(s.found - 1.5f); p.arc(0, 0, q + 2.6f, 3, a / 360, Math.max(2, e - a) / 360, Draw.alpha(hot ? TICK : BRASS, s.enemy ? 1 : 0.3f)); }
		// the set distance
		p.push(); p.rotate(turn(r)); p.rect(-1.5f, -q - 6.2f, 3, 10.4f, Draw.alpha(back, dim)); p.rect(-0.8f, -q - 5.5f, 1.6f, 9, Draw.alpha(main, on ? 1 : 0.7f)); p.pop(); double at = Math.toRadians(turn(r)); float size = 1.15f + ping * 0.5f, tx = (float) Math.sin(at) * (q + 11), ty = (float) -Math.cos(at) * (q + 11) - 4 * size;
		p.text(Math.round(r) + "", tx, ty, size, Draw.alpha(main, on || ping > 0 ? 1 : 0.7f), 0, true);
		// five leads on the left
		int max = Math.max(1, World.ammoMax); float re = World.charge; for (int i = 0; i < max; i++) { p.push(); p.rotate(270 + (i - (max - 1) / 2f) * 9); boolean full = re > 0 ? i < re * max : i < World.ammo; p.rect(-1.3f, -q - 2, 2.6f, 6, Draw.alpha(0xFF15131A, 0.55f)); p.rect(-0.8f, -q - 1.5f, 1.6f, 5, full ? re > 0 ? Draw.alpha(BRASS, 0.8f) : BONE : Draw.alpha(BONE, 0.2f)); p.pop(); }
		float old = World.gauges[4]; if (old < 50 && World.gauges[3] > 0) p.text(I18n.get("hero.niskowoda.sirkiel.area", number(World.gauges[3])), 0, 30 - Math.min(1, old / 6) * 4, 1, Draw.alpha(BONE, old > 38 ? (50 - old) / 12 : 1), 0.5f, true);
		return true;
	}

	private static String number(float v) { return String.format(Locale.getDefault(), "%.1f", v); }

	/** Looks closer the farther he measures. */
	@Override public float zoom(UnitView u) { State s = state(u); return measuring(u, s) ? 1 - (radius(u, s, World.partial) - SirkielKit.NEAR) / 28 * 0.2f : 1; }
}
