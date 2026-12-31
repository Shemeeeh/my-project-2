package niskowoda.client.hero.zefka;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.util.Mth;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Fx;
import niskowoda.client.fx.Mat;
import niskowoda.client.hero.HeroClient;
import niskowoda.client.hud.HudPen;
import niskowoda.client.input.AimMarker;
import niskowoda.client.model.Animator;
import niskowoda.client.model.Pose;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import niskowoda.hero.zefka.ZefkaKit;

/** One model, two bodies: the bone "kite" is lifted to the replicated height, the bone "gruda" is hidden while the stone is a unit of his own (same model, variant 1). */
public final class ZefkaClient extends HeroClient {
	static final int NIGHT = 0xFF1B1624, FUCHSIA = 0xFFD12F85, PINK = 0xFFF27DB4, LIME = 0xFFA6C938, CREAM = 0xFFEDDFBF, APRICOT = 0xFFEC9A3C, STONE = 0xFFA29E99, CORD = 0xFFD3BA8A, CORD_DARK = 0xFF9C7F55, KNOT = 0xFFE6FF9E;

	/** Per unit: everything that has to move more softly than 20 steps a second. */
	static final class State {
		float height = 1.5f, drift, fear, power, fly, ride, letting, bank, lean, side, shut, turn, dip, lastYaw; long frame; int noStone;
		final Deque<Vec3> tipL = new ArrayDeque<>(), tipR = new ArrayDeque<>(), loose = new ArrayDeque<>(); Vec3 land, landPrev;
	}
	static State state(UnitView u) { if (!(u.data instanceof State)) u.data = new State(); return (State) u.data; }

	private static boolean stone(UnitView u) { return u.variant == 1; }
	private static boolean flying(UnitView u) { return u.flag(ZefkaKit.P_FLY) || u.flag(ZefkaKit.P_HOME); }
	/** Is Gruda somewhere else? */
	private static boolean apart(UnitView u) { return flying(u) || u.flag(ZefkaKit.P_RIDE); }

	@Override public void register() { ZefkaLooks.register(); }

	/** Every frame, whether she is on the screen or not: the camera needs these values too. */
	private static void ease(UnitView u, State s) {
		long now = System.nanoTime(); float dt = s.frame == 0 ? 1 : Math.min(0.1f, (now - s.frame) / 1e9f); s.frame = now; float fast = 1 - (float) Math.exp(-dt * 16), slow = 1 - (float) Math.exp(-dt * 6);
		float before = s.height; s.height += (u.aux[0] - s.height) * fast; if (dt > 0) s.letting += ((s.height - before) / dt - s.letting) * slow; s.drift += (u.aux[1] - s.drift) * slow; s.fear += (u.aux[2] - s.fear) * slow; s.power += (u.aux[4] - s.power) * slow;
		s.fly += ((flying(u) ? 1 : 0) - s.fly) * slow; s.ride += ((u.flag(ZefkaKit.P_RIDE) ? 1 : 0) - s.ride) * slow; s.shut += ((u.flag(ZefkaKit.P_PANIC) ? 1 : 0) - s.shut) * slow;
		float turn = Mth.wrapDegrees(u.yawAt(World.partial) - s.lastYaw); s.lastYaw = u.yawAt(World.partial); s.bank += (Math.clamp(-turn / Math.max(dt, 0.004f) * 0.22f, -48, 48) - s.bank) * slow;
		Vec3 v = u.velocity(); boolean home = u.flag(ZefkaKit.P_HOME) && v.lengthSqr() > 0.01; float look = u.pitchAt(World.partial);
		// free flight follows the look, on the way home the string decides where she is going
		s.turn += Mth.wrapDegrees((home ? Mth.wrapDegrees((float) Math.toDegrees(Math.atan2(-v.x, v.z)) - u.bodyYaw()) : 0) - s.turn) * fast; s.dip += ((home ? (float) -Math.toDegrees(Math.atan2(v.y, v.horizontalDistance())) : look) - s.dip) * (home ? fast : 1);
		double a = Math.toRadians(u.bodyYaw()); s.lean += ((float) (-Math.sin(a) * v.x + Math.cos(a) * v.z) - s.lean) * slow; s.side += ((float) (-Math.cos(a) * v.x - Math.sin(a) * v.z) - s.side) * slow;
	}

	// ---------------------------------------------------------------- body

	@Override public void animate(UnitView u, Animator a, float dt) {
		if (stone(u)) { a.loop("carried", u.aux[0] == 0 ? 1 : 0); a.loop("cling", u.aux[0] == 2 ? 1 : 0); return; }
		boolean fly = flying(u), panic = u.flag(ZefkaKit.P_PANIC); if (fly) a.lookYaw = a.lookPitch = 0; // the whole kite points where she flies
		a.loop("gruda_fly", u.flag(ZefkaKit.P_LEAP) && u.is(UnitView.S_FORCED) ? 1 : 0); a.loop("glide", fly ? 1 : 0); a.loop("dive", fly ? dive(state(u).dip) : 0); a.loop("scared", !fly && !panic && u.aux[2] > 0.55f ? 1 : 0); a.loop("blind", panic ? 1 : 0);
	}

	/** Share of the clip "dive" for a flight that points down by so many degrees. */
	private static float dive(float down) { return Math.clamp((down - 22) / 26, 0, 1); }

	@Override public void pose(UnitView u, Pose p, float dt) {
		State s = state(u); float t = (World.tick + World.partial) / 20f;
		if (stone(u)) {
			p.show("kite", false);
			// on somebody's back he follows that back as it is drawn, not as the server saw it
			UnitView host = u.aux[0] == 2 ? hostOf(u) : null; if (host != null) { double y = Math.toRadians(host.yawAt(World.partial)); move(p, "gruda", host.at(World.partial).add(Math.sin(y) * 0.42, host.height * 0.75 - 0.35, -Math.cos(y) * 0.42).subtract(u.at(World.partial)), u.bodyYaw()); }
			return;
		}
		p.show("gruda", !apart(u) && World.tick >= s.noStone);
		float shake = Math.max(0, s.fear - 0.45f) * 1.8f * (1 - s.fly), y = (s.height - 1.5f) * 16; boolean dead = u.dead(); if (dead) { shake = 0; y = Math.min(y, 0); }
		double r = Math.toRadians(u.bodyYaw()); float dx = (float) (-Math.sin(r) * s.drift) * 16, dz = (float) (-Math.cos(r) * s.drift) * 16, free = 1 - s.fly;
		// she trails a little behind the one who pulls her, and shakes when it gets high
		p.addPos("kite", dx + free * (Math.clamp(-s.side * 14, -4, 4) + Mth.sin(t * 1.3f) * 1.2f) + Mth.sin(t * 61) * shake * 0.7f, y + free * Mth.sin(t * 1.9f) * 0.8f + Mth.sin(t * 73) * shake * 0.4f, dz + free * Math.clamp(s.lean * 16, -4, 4));
		p.addRot("kite", free * Math.clamp(s.letting * 3 - s.lean * 26, -22, 22), 0, free * (Math.clamp(s.side * 40, -16, 16) + Mth.sin(t * 1.3f + 0.6f) * 3 + s.drift * 5) + Mth.sin(t * 57) * shake * 3);
		if (s.fly > 0.01f) p.addRot("kite", s.fly * -Math.clamp(s.dip - dive(s.dip) * 56, -60, 40), s.fly * -s.turn, s.fly * (u.flag(ZefkaKit.P_HOME) ? 0 : s.bank));
		p.show("knot_glow", u.aux[2] > 0.7f && !dead); float beat = 1 + 0.25f * Mth.sin(t * 14); p.scale("knot_glow", beat, beat, beat);
	}

	/** Moves a root bone by a distance given in the world. */
	private static void move(Pose p, String bone, Vec3 w, float yaw) { double a = Math.toRadians(yaw - 180), c = Math.cos(a), s = Math.sin(a); p.addPos(bone, (float) (w.x * c + w.z * s) * 16, (float) w.y * 16, (float) (-w.x * s + w.z * c) * 16); }

	private static UnitView hostOf(UnitView stone) { UnitView best = null; double d = 9; for (UnitView u : World.all()) if (u.hero() && u.team == stone.team && !u.dead() && !(u.model.equals("zefka") && apart(u)) && u.pos.distanceToSqr(stone.pos) < d) { d = u.pos.distanceToSqr(stone.pos); best = u; } return best; }

	@Override public float top(UnitView u) { return stone(u) ? 1.3f : u.dead() ? 2 : state(u).height + 2.35f; }

	// ---------------------------------------------------------------- every tick

	@Override public void tick(UnitView u) {
		if (stone(u)) return; State s = state(u);
		if (flying(u)) { push(s.tipL, u.socket("wingtip_l"), 9); push(s.tipR, u.socket("wingtip_r"), 9); push(s.loose, u.socket("line_top"), 7); if (Fx.random.nextInt(3) == 0) ZefkaLooks.scraps(u.socket("chest"), 1, 0.03, 0.15f); }
		else { s.tipL.clear(); s.tipR.clear(); s.loose.clear(); if (s.fear > 0.6f && Fx.random.nextFloat() < s.fear - 0.5f) Fx.p("drop").at(u.socket("head").add(Fx.ball(0.5))).vel(0, 0.03, 0).gravity(0.02).size(0.13f, 0.06f).color(0xE0D8F4FF, 0x60D8F4FF).life(9, 4).spawn(); }
		if (!u.mine()) return;
		if (u.flag(ZefkaKit.P_FLY)) {
			s.landPrev = s.land; s.land = World.gauges[6] > 0.5f ? landing(u) : null; Vec3 v = u.velocity();
			if (v.lengthSqr() > 0.05) Fx.p("streak").at(u.pos.add(v.scale(14)).add(Fx.ball(4))).vel(v.scale(-0.35)).stretch(5).size(0.05f, 0.03f).color(0x70FFFFFF).fade(0.3f, 0.5f).glow().life(9).spawn();
		} else s.land = s.landPrev = null;
	}

	private static void push(Deque<Vec3> q, Vec3 p, int max) { q.addLast(p); if (q.size() > max) q.removeFirst(); }

	/** Where a cut-out let go now would come down; the same sum as in ZefkaKit.stamp. */
	private static Vec3 landing(UnitView u) {
		var mc = Minecraft.getInstance(); Vec3 v = u.velocity().multiply(0.75, 0.4, 0.75).add(0, -0.3, 0), p = u.pos.add(0, 0.2, 0);
		for (int i = 0; i < 70; i++) { v = v.add(0, -0.05, 0); BlockHitResult h = mc.level.clip(new ClipContext(p, p.add(v), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, mc.player)); if (h.getType() != HitResult.Type.MISS) return h.getLocation(); p = p.add(v); }
		return null;
	}

	// ---------------------------------------------------------------- the line and the trails

	@Override public void draw(UnitView u, Draw d, float pt) {
		State s = state(u); if (stone(u)) { if (u.aux[0] != 0) loose(d, u.socket("line_hand"), List.of(), pt); return; }
		ease(u, s); if (World.tick < s.noStone) return; Vec3 top = u.socket("line_top"); float t = World.tick + pt, shake = Math.max(0, s.fear - 0.5f) * 0.09f;
		if (u.flag(ZefkaKit.P_FLY)) loose(d, top, s.loose, pt);
		else if (u.flag(ZefkaKit.P_HOME)) { UnitView g = World.unit((int) u.aux[3]); if (g != null) line(d, g.socket("line_hand"), top, 0, 0.02f, t); }
		else if (u.flag(ZefkaKit.P_RIDE)) { UnitView a = World.unit((int) u.aux[3]); if (a != null) line(d, a.at(pt).add(0, a.height * 0.72, 0), top, 0.12, shake, t); }
		else line(d, u.socket("line_hand"), top, Math.clamp(0.1 - s.letting * 0.09, 0, 0.7), shake, t);
		if (s.tipL.size() > 1) { trail(d, s.tipL, u.socket("wingtip_l"), 0xB0A6C938); trail(d, s.tipR, u.socket("wingtip_r"), 0xB0F27DB4); }
		if (u.mine() && s.land != null) { Vec3 g = s.landPrev == null ? s.land : s.landPrev.lerp(s.land, pt); d.ground(Mat.GLOW, "aim_circle", g, 2, t * 2, 0xE0FFE0F0); d.ground(Mat.GLOW, "ring", g, 0.5f, 0, 0xC0F27DB4); d.beam(Mat.GLOW, "beam_soft", g, g.add(0, 2.2, 0), 0.5f, 0.1f, 1, 0, 0x70F27DB4, 0x00F27DB4); }
	}

	@Override public void stage(Draw d, Pose p, Vec3 at) { Vec3 hand = p.socket("line_hand"), top = p.socket("line_top"); if (hand != null && top != null) line(d, at.add(hand), at.add(top), 0.06, 0, 0); }

	private static void trail(Draw d, Deque<Vec3> q, Vec3 now, int color) { List<Vec3> l = new ArrayList<>(q); l.add(now); d.ribbon(Mat.GLOW, "streak", l, 0.16f, color); }

	/** The kite string: two-coloured twist of short pieces, hanging through by {@code sag} blocks, trembling with her fear. */
	static void line(Draw d, Vec3 a, Vec3 b, double sag, float shake, float time) {
		double len = a.distanceTo(b); if (len < 0.05) return; int n = (int) Math.clamp(len * 5, 6, 44); Vec3 last = a;
		for (int i = 1; i <= n; i++) {
			double t = i / (double) n, belly = 4 * t * (1 - t); Vec3 p = a.lerp(b, t).add(0, -sag * belly, 0); if (shake > 0) p = p.add(Math.sin(time * 2.9 + t * 19) * shake * belly, 0, Math.cos(time * 3.3 + t * 17) * shake * belly);
			piece(d, last, p, i); last = p;
		}
	}

	private static void piece(Draw d, Vec3 a, Vec3 b, int i) {
		Vec3 mid = a.add(b).scale(0.5), side = b.subtract(a).cross(d.cam.subtract(mid)); if (side.lengthSqr() < 1e-9) return; side = side.normalize().scale(Math.max(0.026, d.cam.distanceTo(mid) * 0.0019));
		int c = (i & 1) == 0 ? CORD : 0xFFEBD8AC; d.quad(Mat.CUTOUT, Draw.tex("streak"), a.add(side), a.subtract(side), b.subtract(side), b.add(side), 0.2f, 0.46f, 0.8f, 0.54f, c, c);
	}

	/** A torn end: follows its owner's way and hangs down. */
	private static void loose(Draw d, Vec3 from, Iterable<Vec3> way, float pt) {
		List<Vec3> back = new ArrayList<>(); for (Vec3 p : way) back.add(0, p); Vec3 last = from; float t = World.tick + pt;
		for (int i = 1; i <= 9; i++) { double k = i / 9.0; Vec3 on = back.isEmpty() ? from : back.get(Math.min(back.size() - 1, i * back.size() / 10)); Vec3 p = on.lerp(from, 0.25).add(Math.sin(t * 0.5 + k * 5) * 0.09 * k, -k * k * 0.9, Math.cos(t * 0.43 + k * 4) * 0.09 * k); piece(d, last, p, i); last = p; }
	}

	/** Points of light along the way the stone will fly. */
	static void arc(Draw d, Vec3 a, Vec3 b, double from, float time, int color) {
		double apex = 2.4 + a.distanceTo(b) * 0.12; int n = 15; for (int i = 1; i <= n; i++) { double t = (i - 1 + (time * 0.12) % 1) / n; if (t < from) continue; Vec3 p = a.lerp(b, t).add(0, 0.6 + apex * 4 * t * (1 - t), 0); d.sprite(Mat.GLOW, "dot", p, 0.24f, 45, Draw.alpha(color, (float) Math.min(1, t * 6))); }
	}

	// ---------------------------------------------------------------- owner: aim, camera, gauges

	@Override public boolean aim(int slot, UnitView u, Draw d, float pt) {
		if (slot != 1) return false; Vec3 feet = u.at(pt), g = AimMarker.ground(12, pt); float t = World.tick + pt;
		d.ground(Mat.GLOW, "aim_range", feet, 12.4f, 0, 0x40FFFFFF); arc(d, feet, g, 0, t, 0xE0FFE0A8); d.ground(Mat.GLOW, "aim_circle", g, 2.5f, t * 1.5f, 0xE0FFE0A8); d.ground(Mat.GLOW, "target", g, 0.9f, 0, 0xC0FFE0A8); return true;
	}

	@Override public Vec3 camera(UnitView u) {
		State s = state(u); double up = Math.max(0, s.height - 1.5) * (1 - s.fly), t = World.tick + World.partial, nerve = Math.max(0, s.fear - 0.55) * 0.07 * (1 - s.fly);
		return new Vec3(-1.45 * s.fly + Math.sin(t * 1.7) * nerve, up * 0.7 + s.fly * 1.1 + s.ride * 0.6 + Math.cos(t * 2.1) * nerve, up * 0.42 + s.fly * 1.9 + s.ride * 0.9);
	}

	@Override public float zoom(UnitView u) { State s = state(u); return 1 - 0.07f * s.power * (1 - s.fly) + s.fly * (float) Math.min(0.2, 0.06 + u.velocity().length() * 0.14); }

	@Override public boolean hud(HudPen p, UnitView u) {
		State s = state(u); boolean fly = u.flag(ZefkaKit.P_FLY); float fear = World.gauges[1], hug = World.gauges[2], load = World.gauges[4], left = World.gauges[5], t = World.tick + World.partial;
		if (!fly) wings(p, s, t);
		if (fly) {
			p.rect(-0.75f, -0.75f, 1.5f, 1.5f, -1); int n = Math.round(World.gauges[6]); for (int i = 0; i < 5; i++) { p.push(); p.rotate((i - 2) * 13); p.move(0, 24); p.rotate(45); float k = i < n ? 2.6f : 1.6f; p.rect(-k, -k, 2 * k, 2 * k, i < n ? (i & 1) == 0 ? PINK : LIME : 0x60FFFFFF); p.pop(); }
			p.arc(0, 0, 18, 1.1f, 0.5f - left * 0.16f, left * 0.32f, 0xB0EDDFBF); return true;
		}
		// four paper corners: far apart when low and quick, tight when high and strong
		float gap = 7.5f - 4.5f * s.power, len = 2.6f + 2 * s.power, th = 1.1f + 0.5f * s.power; int c = load >= 1 ? 0xF4FFFFFF : 0x80FFFFFF;
		for (int i = 0; i < 4; i++) { p.push(); p.rotate(45 + i * 90); p.rect(-th / 2, -gap - len, th, len, c); p.pop(); } p.rect(-0.6f, -0.6f, 1.2f, 1.2f, -1);
		if (load < 1 && s.power > 0.2f) p.rect(-6, 13, 12 * load, 1.1f, 0xC0FFFFFF);
		// left: the line. Stone below, kite where she hangs, the fuchsia stretch frightens her, the lime one calms her
		float r = 25; for (int i = 0; i < 16; i++) { float h = 1.5f + (i + 0.5f) / 16 * 4.5f; int q = h > World.gauges[7] + 0.1f ? 0x30FFFFFF : h > 4.5f ? FUCHSIA : h < 2.5f ? LIME : CREAM; tick(p, r, h, h < s.height ? 1.7f : 0.8f, 2.1f, h < s.height ? q : Draw.alpha(q, 0.5f)); }
		knob(p, r, 1.35f, 2, STONE); knob(p, r, World.gauges[0], 2.9f, 0xE01B1624); knob(p, r, World.gauges[0], 2, fear > 0.7f && (int) t % 6 < 3 ? -1 : PINK);
		// right: fear, filling upwards
		p.arc(0, 0, r, 0.8f, 0.17f, 0.16f, 0x40FFFFFF); if (fear > 0.01f) p.arc(0, 0, r, 2, 0.33f - 0.16f * fear, 0.16f * fear, Draw.mix(LIME, FUCHSIA, fear * 1.35f));
		// a heart when a hug is ready; it knocks when she needs one
		float need = hug <= 0 && fear > 0.6f ? 1 + 0.28f * Math.max(0, Mth.sin(t * 0.9f)) : 1, hs = 8 * need; p.image(Draw.tex("heart"), -hs / 2, 27 - hs / 2, hs, hs, 0, 0, 1, 1, hug <= 0 ? PINK : 0x50FFFFFF); if (hug > 0) p.arc(0, 27, 6, 0.8f, 0, 1 - hug, 0xA0F27DB4);
		if (left > 0) p.arc(0, 0, 19, 1.1f, 0.5f - left * 0.1f, left * 0.2f, 0xD0A6C938);
		return true;
	}

	/** Mark on the left arc at a height between 1.5 and 6. */
	private static void at(HudPen p, float r, float height) { p.push(); p.rotate(-(150 - (height - 1.5f) / 4.5f * 120) + 30 - 0); p.move(0, -r); }
	private static void tick(HudPen p, float r, float height, float w, float len, int color) { at(p, r, height); p.rect(-len / 2, -w / 2, len, w, color); p.pop(); }
	private static void knob(HudPen p, float r, float height, float size, int color) { at(p, r, height); p.rotate(45); p.rect(-size / 1.4f, -size / 1.4f, size * 1.4f, size * 1.4f, color); p.pop(); }

	/** Her own wings in front of her eyes: cut paper closing in from both sides, shut for a moment when fear wins. */
	private static void wings(HudPen p, State s, float t) {
		float close = Math.max(0, s.fear - 0.3f) * 0.32f + s.shut * (0.16f + 0.16f * Math.max(0, World.gauges[3] * 5 - 4)); if (close < 0.01f) return;
		float half = p.w / 2f, tall = p.h / 2f, reach = half * close * 1.55f, step = p.h / 7f, nerve = Math.max(0, s.fear - 0.6f) * 5;
		for (int layer = 0; layer < 3; layer++) for (int side = -1; side <= 1; side += 2) {
			float in = reach - layer * 5; int c = layer == 0 ? 0xD0D12F85 : layer == 1 ? 0xE0A6C938 : 0xF01B1624; if (in < 1) continue; float edge = side * (half - in * 0.45f); if (layer != 1) p.rect(side < 0 ? -half : edge, -tall, in * 0.45f, p.h, c);
			for (int i = -4; i <= 4; i++) { float y = i * step + Mth.sin(t * 1.7f + i * 2 + side) * nerve, bow = in * (0.55f + 0.35f * Math.abs(i) / 4f); p.push(); p.move(edge, y); p.scale(1); p.g.pose().scale(bow * 2 / step, 1); p.rotate(45); float q = step / 1.4142f; p.rect(-q / 2, -q / 2, q, q, c); p.pop(); }
		}
	}
}
