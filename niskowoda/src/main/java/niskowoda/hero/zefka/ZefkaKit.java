package niskowoda.hero.zefka;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import niskowoda.bot.Brain;
import niskowoda.core.Deployable;
import niskowoda.core.Dmg;
import niskowoda.core.HitShape;
import niskowoda.core.Projectile;
import niskowoda.core.Status;
import niskowoda.core.Unit;
import niskowoda.core.UnitKind;
import niskowoda.core.Zone;
import niskowoda.hero.AbilityDef;
import niskowoda.hero.Hero;
import niskowoda.hero.HeroDef;
import niskowoda.hero.Input;
import niskowoda.hero.Kit;
import niskowoda.net.Net;

/**
 * Zefka the kite and Gruda the stone. The hero's position is Gruda; the kite hangs {@link #height} blocks above him.
 * Jump lets the line out, crouch reels it in, and the height decides everything: fire rate, damage, range, fear.
 * While she rides on a friend or glides free, the position is hers and the stone is a unit of his own ({@link Gruda}).
 *
 * aux: 0 = bridle knot above the position, 1 = drift by the wind along z, 2 = fear 0..1, 3 = unit at the other end of the line, 4 = power of the weapon 0..1.
 * flags: bits P_*. hud: 0 height, 1 fear, 2 hug cooldown, 3 panic left, 4 next shot, 5 time left of a ride or flight, 6 big cut-outs, 7 highest possible height.
 */
public final class ZefkaKit extends Kit {
	public static final double LOW = 1.5, TOP = 6, SCARY = 4.5, CALM = 2.5;
	public static final int P_PANIC = 0, P_RIDE = 1, P_FLY = 2, P_HOME = 3, P_LEAP = 4;
	/** Middle of the sail above the knot. */
	public static final double SAIL = 1.1;

	public static final HeroDef DEF = HeroDef.of("zefka").hp(540).speed(4.8f).body(0.8f, 1.3f).jump(0).step(1.3f)
		.muzzle(0, 2.4, 0.4).camera(1.45, 2, 4.4).range(26).lane(0).difficulty(3).roles("sniper", "damage").color(0xD12F85)
		.duet("a1", 16, AbilityDef.Aim.ALLY, 15, 1.2f)
		.ability("a2", 14, AbilityDef.Aim.GROUND, 12, 2.5f)
		.ability("a3", 12, AbilityDef.Aim.CONE, 8, 35)
		.ability("ult", 120, AbilityDef.Aim.PRESS, 0, 0)
		.gauges("height", "fear", "hug", "panic", "load", "time", "bombs", "roof");

	private static final double SEAT = 2, FLAT = -0.4;
	private static final float STONE = 0.5f, FLING = 80, FLAP = 30, STAMP = 45, SHIELD = 120;
	private static final int PANIC = 60, HUG = 160, RIDE = 100, HITCH = 8, SLING = 8, LEAP = 14, FLAPS = 6, RISE = 9, FLY = 140;

	private enum Mode { LINE, LEAP, HITCH, RIDE, RISE, FLY, HOME }

	private Mode mode = Mode.LINE; private int since;
	/** Above the ground under Gruda, or above the feet of the friend who carries her. */
	private double height = LOW;
	/** How much of that height is already in the position (the seat above a friend). */
	private double seat;
	/** Knot above the position. */
	private double rel = LOW;
	private double drift, homeLift; private float fear, load, relay = -1;
	private final double[] roofs = {99, 99, 99}; private double roof = TOP;
	private int panicUntil, hugAt, hugUntil, bombs, nextBomb, modeTicks = 1;
	private Hero friend; private Gruda gruda; private Zone lift, mark;
	private double shapeRel = -99, shapeX, shapeZ; private int shapeKind;
	private boolean resting; private int passUntil;

	public ZefkaKit(Hero h) { super(h); }

	@Override protected void onSpawn() {
		drop(); mode = Mode.LINE; height = rel = 2.2; seat = drift = 0; fear = 0; load = 1; panicUntil = hugAt = hugUntil = 0; bombs = 0; resting = false; h.flags = 0; roofs[0] = roofs[1] = roofs[2] = 99; shapes();
	}

	@Override public boolean freezeJump() { return true; }
	@Override public double eyeHeight() { return rel + SAIL; }
	@Override public int ammo() { return mode == Mode.FLY ? bombs : -1; }
	@Override public int ammoMax() { return 5; }

	private boolean panic() { return m.tick < panicUntil; }
	private float power() { return (float) Math.clamp((height - 2) / (TOP - 2), 0, 1); }
	private float range() { return (20 + 25 * power()) * h.stats.range; }
	private Vec3 knot() { return h.pos.add(0, rel, drift); }
	private Vec3 sail() { return h.pos.add(0, rel + SAIL, drift); }
	private void mode(Mode to, int ticks) { mode = to; since = m.tick; modeTicks = Math.max(1, ticks); }
	private int age() { return m.tick - since; }

	// ---------------------------------------------------------------- every tick

	@Override protected void tick() {
		if (mode != Mode.LINE && !h.forced() && age() > SLING + 3) settle();
		switch (mode) {
			case RISE -> { double t = Math.min(1, age() / (double) RISE); rel = Mth.lerp(t * t * (3 - 2 * t), height, FLAT); }
			case FLY -> { rel = FLAT; fear = 0; if (age() > 10 && (h.in.pressed(Input.ULT) || h.in.pressed(Input.SECONDARY))) h.stopFly(); }
			case HOME -> { double t = Math.clamp((age() - modeTicks + 7) / 7.0, 0, 1); height = LOW; rel = Mth.lerp(t, FLAT, LOW); }
			default -> line();
		}
		load = Math.min(1, load + h.stats.attackSpeed / (20 * Mth.lerp(power(), 0.2f, 0.91f)));
		if (mode == Mode.RIDE) { if (lift != null) lift.pos = friend.pos; if (age() > 10 && h.in.pressed(Input.A1)) h.detach(); }
		shapes();
		h.aux[0] = (float) rel; h.aux[1] = (float) drift; h.aux[2] = Math.round(fear) / 100f; h.aux[3] = mode == Mode.RIDE || mode == Mode.HITCH ? friend.id : gruda != null ? gruda.id : 0; h.aux[4] = Math.round(power() * 50) / 50f;
		h.flags = (panic() ? 1 << P_PANIC : 0) | (mode == Mode.RIDE || mode == Mode.HITCH ? 1 << P_RIDE : 0) | (mode == Mode.FLY || mode == Mode.RISE ? 1 << P_FLY : 0) | (mode == Mode.HOME ? 1 << P_HOME : 0) | (mode == Mode.LEAP ? 1 << P_LEAP : 0);
		hud[0] = (float) height; hud[1] = fear / 100; hud[2] = Math.max(0, hugAt - m.tick) / (float) HUG; hud[3] = Math.max(0, panicUntil - m.tick) / (float) PANIC; hud[4] = load; hud[5] = mode == Mode.RIDE || mode == Mode.FLY ? 1 - age() / (float) modeTicks : 0; hud[6] = bombs; hud[7] = (float) Math.min(TOP, roof);
	}

	/** The line out and in, ceilings, wind and fear. */
	private void line() {
		boolean ride = mode == Mode.RIDE || mode == Mode.HITCH; Vec3 base = ride ? friend.pos : h.pos;
		if (mode == Mode.HITCH) { double t = Math.min(1, (age() + 1) / (double) HITCH); seat = seat(t); } else if (ride) seat = SEAT;
		float wind = m.arena.inZone("falochron", h.pos) ? m.director.wind() : 0;
		int way = panic() || h.status.stunned() || mode == Mode.LEAP ? 0 : wish();
		double want = way > 0 ? height + 0.15 : way < 0 ? height - 0.25 : height;
		if (m.tick < hugUntil) want = height - 1.2; else if (panic() || mode == Mode.LEAP) want = height - 0.35;
		want = Math.clamp(want, ride ? Math.max(LOW, friend.height + 0.4) : LOW, TOP);
		// three columns above the sail, one per tick
		int c = Math.floorMod(m.tick, 3); Vec3 side = Unit.dir(h.yaw + 90, 0).scale((c - 1) * 0.8), from = base.add(side.x, 1.25, side.z + drift);
		BlockHitResult b = combat.clip(from, from.add(0, TOP + 1.2, 0)); roofs[c] = b == null ? 99 : Math.max(0.7, b.getLocation().y - base.y - 2.3); roof = Math.min(roofs[0], Math.min(roofs[1], roofs[2]));
		height = want > roof ? Math.max(roof, height - 0.5) : want;
		double blown = wind * Math.min(2, height * 0.4); BlockHitResult w = Math.abs(blown) < 0.1 ? null : combat.clip(base.add(0, height + SAIL, 0), base.add(0, height + SAIL, blown + Math.signum(blown)));
		if (w != null) blown = 0; drift += (blown - drift) * 0.07; if (Math.abs(drift) < 0.01) drift = 0;
		rel = height - seat;
		if (height > SCARY && wind == 0) fear = Math.min(100, fear + 100 / 120f); else if (height < CALM) fear = Math.max(0, fear - 100 / 60f);
		if (fear >= 100 && !panic()) scare();
	}

	private int wish() {
		if (h.brain != null && h.brain.target == null) return height > 2.8 ? -1 : height < 2.2 ? 1 : 0;
		return h.in.held(Input.SNEAK) ? -1 : h.in.held(Input.JUMP) ? 1 : 0;
	}

	private void scare() { fear = 100; panicUntil = m.tick + PANIC; h.play("panic"); h.sound("zefka.scared"); m.fx("zefka.panic", h, sail()); }

	/** The hit shapes follow the kite: a cross in the sail, the stone at the bottom, and the glowing knot of a very frightened kite as the weak spot. */
	private void shapes() {
		double a = Math.toRadians(h.yaw), x = drift * Math.sin(a), z = drift * Math.cos(a); boolean stone = mode == Mode.LINE || mode == Mode.LEAP; int kind = (stone ? 1 : 0) + (fear > 70 ? 2 : 0) + (mode == Mode.FLY ? 4 : 0);
		if (kind == shapeKind && Math.abs(rel - shapeRel) < 0.02 && Math.abs(x - shapeX) + Math.abs(z - shapeZ) < 0.03) return;
		shapeKind = kind; shapeRel = rel; shapeX = x; shapeZ = z; double y = rel + SAIL; List<HitShape> l = new ArrayList<>(4);
		l.add(HitShape.bar(x - 0.7, y, z - 0.3, x + 0.7, y, z - 0.3, 0.36));
		if (mode == Mode.FLY) l.add(HitShape.bar(x, y, z - 0.8, x, y, z + 0.6, 0.36)); else l.add(HitShape.bar(x, y - 0.7, z - 0.15, x, y + 0.65, z - 0.5, 0.36));
		if (fear > 70) l.add(HitShape.sphere(x, rel, z, 0.3, true));
		if (stone) l.add(HitShape.body(0, 1.25, 0.46));
		h.shapes = List.copyOf(l);
	}

	// ---------------------------------------------------------------- weapon

	@Override protected void weapon() {
		if (mode == Mode.FLY) { if (h.in.held(Input.PRIMARY) && bombs > 0 && m.tick >= nextBomb) stamp(); return; }
		if (mode != Mode.LINE && mode != Mode.RIDE) return;
		if (h.in.pressed(Input.SECONDARY) && m.tick >= hugAt) { hug(); return; }
		if (h.in.held(Input.PRIMARY) && load > 0.999f) cutout();
	}

	/** Low she just flicks; high up the whole kite bends like a bow first. */
	private void cutout() {
		load = 0; boolean big = power() > 0.55f; h.play(big ? "primary_2" : "primary", big ? 1.7f : 1);
		if (big) h.afterUnlessStunned(2, this::shoot); else shoot();
	}

	private void shoot() {
		if (mode != Mode.LINE && mode != Mode.RIDE) return;
		float k = power(), range = range(), wild = panic() ? 0.09f : 0.02f * (1 - k); Vec3 from = beak(); Vec3 to = h.aimPoint(range).subtract(from);
		Vec3 dir = (to.lengthSqr() < 0.5 ? h.look() : to.normalize()).add(m.random.nextGaussian() * wild * 0.6, m.random.nextGaussian() * wild * 0.6, m.random.nextGaussian() * wild * 0.6).normalize();
		h.sound("zefka.primary", 0.5f + 0.5f * k, 1.25f - 0.5f * k);
		m.projectile(h, "zefka.wycinanka", from, dir.scale(4)).radius(0.16 + 0.12 * k).life((int) Math.ceil(range / 4)).size(0.55f + 0.75f * k).data(Math.round(k * 100))
			.onUnit((p, hit) -> { combat.weapon(h, hit.unit(), 11 + 41 * k, "zefka.wycinanka", hit.at(), hit.weak()); if (k > 0.55f) h.sound("zefka.impact", 0.7f, 1); }).spawn();
	}

	/** In front of the sail, or its middle when a wall is there. */
	private Vec3 beak() { Vec3 c = sail(), f = c.add(h.lookFlat().scale(0.45)); return combat.clip(c, f) == null ? f : c; }

	private void hug() {
		hugAt = m.tick + HUG; hugUntil = m.tick + 4; fear = Math.max(0, fear - 40); load = 1;
		h.play("secondary"); h.sound("zefka.secondary"); m.fx("zefka.hug", h, knot());
	}

	// ---------------------------------------------------------------- abilities

	@Override protected boolean cast(int slot) {
		if (mode != Mode.LINE && !(slot == 2 && mode == Mode.RIDE)) return false;
		return switch (slot) {
			case 0 -> hitch();
			case 1 -> fling();
			case 2 -> flap();
			default -> snap();
		};
	}

	private double seat(double t) { return t < 0.25 ? height * t * 4 : t < 0.75 ? height : Mth.lerp((t - 0.75) * 4, height, SEAT); }

	/** Ties the line to a friend. The body goes over there at the height of the kite, the stone stays behind as a unit. */
	private boolean hitch() {
		Hero a = h.aimAlly(15, 26); if (a == null) { m.fxTo(h, "ui.deny", h, h.center(), Vec3.ZERO, 0, 0); return false; }
		friend = a; leaveStone(false); mode(Mode.HITCH, HITCH); h.busy(HITCH); h.play("a1"); h.sound("zefka.a1"); h.abilities[0].active = true;
		Vec3 from = h.pos, to = a.pos.add(a.vel.multiply(6, 0, 6));
		h.path(HITCH, i -> { double t = (i + 1.0) / HITCH; return from.lerp(to, t).add(0, seat(t), 0); }, 0, () -> {
			mode(Mode.RIDE, RIDE); seat = SEAT; h.attach(a, new Vec3(0, SEAT, 0), RIDE, this::unhitch); m.fx("zefka.tied", a, a.pos, Vec3.ZERO, h.id, 0);
			lift = m.zone(h, "zefka.lift", a.pos, 1.3f, RIDE).data(a.id, h.id).gravity(0.55f).spawn();
		});
		return true;
	}

	private void unhitch() {
		if (mode != Mode.RIDE) return; boolean fell = !friend.alive(); Vec3 at = fell ? m.ground(h.pos) : friend.pos;
		settle(); h.teleport(at); h.sound("zefka.flap", 1, 0.9f);
		if (fell) scare();
	}

	private void leaveStone(boolean runs) { gruda = m.add(new Gruda(h, this, runs)); }

	/** Back to one hero on a line, wherever she is now. */
	private void settle() {
		mode(Mode.LINE, 1); seat = 0; if (lift != null) { lift.end(); lift = null; } h.abilities[0].active = h.abilities[3].active = false; roofs[0] = roofs[1] = roofs[2] = 99;
		if (gruda == null) return;
		if (gruda.spot().distanceToSqr(h.pos) > 4) { m.fx("zefka.yank", h, gruda.pos); h.sound("zefka.secondary", 0.8f, 1.1f); }
		drop();
	}

	private void drop() { if (gruda != null) { gruda.remove(); gruda = null; } if (mark != null) { mark.cancel(); mark = null; } }

	/** Gruda finally flies. */
	private boolean fling() {
		Vec3 to = h.aimGround(12); int all = SLING + LEAP; mode(Mode.LEAP, all); h.busy(all + 2); h.hold(SLING); h.play("a2"); h.sound("zefka.a2");
		mark = m.zone(h, "zefka.lece.mark", to, 2.5f, all).data(h.id, SLING).spawn();
		h.afterUnlessStunned(SLING, () -> h.leap(to, LEAP, 2.4 + to.distanceTo(h.pos) * 0.12, () -> {
			mode(Mode.LINE, 1); mark = null; h.play("a2_end"); h.sound("common.land", 1, 0.8f); h.sound("zefka.step", 1, 0.7f); m.fx("zefka.crash", h, h.pos, Vec3.ZERO, 2.5f, 0);
			combat.blast(h, h.pos.add(0, 0.5, 0), 2.6, FLING, 1, "zefka.lece", u -> { if (u.kind != UnitKind.STRUCTURE) Hero.knock(u, h.pos, 1, 0.34); });
		}));
		return true;
	}

	private boolean flap() {
		h.busy(FLAPS + 5); h.play("a3", 0.8f); h.sound("zefka.a3");
		m.zone(h, "zefka.flap", h.pos, 8, FLAPS).yaw(h.yaw).data(h.id, 35).spawn();
		h.afterUnlessStunned(FLAPS, this::gust);
		return true;
	}

	private boolean inGust(Vec3 p, Vec3 f, double extra) {
		Vec3 d = new Vec3(p.x - h.pos.x, 0, p.z - h.pos.z); double len = d.length();
		return len < 8 + extra && p.y > h.pos.y - 5 && p.y < h.pos.y + rel + 5 && (len < 1.2 || d.dot(f) / len > 0.8);
	}

	private void gust() {
		Vec3 f = h.lookFlat(), blow = f.scale(0.86).add(0, 0.3, 0); m.fx("zefka.gust", h, h.pos, f, 8, (float) rel);
		for (Unit u : combat.units(u -> u != h && u != gruda && u != friendNow() && inGust(u.center(), f, u.width / 2))) {
			if (u instanceof Deployable) u.push(f.scale(0.7).add(0, 0.25, 0));
			if (!h.hostile(u) || !combat.sees(sail(), u.center()) && !combat.sees(h.center().add(0, 0.4, 0), u.center())) continue;
			combat.ability(h, u, FLAP, "zefka.trzepot"); u.push(blow);
		}
		for (Projectile p : m.projectiles()) if (!p.dead && p.pushable && p.src != null && h.hostile(p.src) && p.vel.lengthSqr() < 4.5 && inGust(p.pos, f, 0)) { p.vel = f.scale(Math.max(0.9, p.vel.length())).add(0, 0.12, 0); p.age = Math.min(p.age, Math.max(0, p.life - 16)); p.resync(); }
		for (Zone z : new ArrayList<>(m.zones())) if (!z.dead && z.team != h.team && (z.kind.contains("dym") || z.kind.contains("smoke")) && inGust(z.pos, f, z.radius)) z.end();
	}

	private Unit friendNow() { return mode == Mode.RIDE ? friend : null; }

	// ---------------------------------------------------------------- the free flight

	private boolean snap() {
		leaveStone(true); bombs = 5; nextBomb = 0; fear = 0; panicUntil = 0; mode(Mode.RISE, RISE); h.abilities[3].active = true; h.play("ult"); h.sound("zefka.ult"); m.fx("zefka.snap", h, knot());
		h.status.add(Status.Type.UNSTOPPABLE, "zefka.ult", 1, RISE + FLY);
		Vec3 from = h.pos, ahead = h.lookFlat(); double up = height + 2.6 - FLAT;
		h.path(RISE, i -> { double t = (i + 1.0) / RISE; return from.add(ahead.scale(3 * t * t)).add(0, up * t * (2 - t), 0); }, 1, () -> { mode(Mode.FLY, FLY); height = LOW; h.fly(9, FLY, this::home); });
		return true;
	}

	/** A swoop instead of the ordinary dodge. */
	@Override protected boolean dodge() {
		if (mode == Mode.LINE) return false;
		if (mode == Mode.RIDE) { h.detach(); return false; }
		if (mode == Mode.FLY) { Vec3 v = h.look().scale(0.55); if (h.player != null) Net.force(h, Net.FORCE_ADD, 0, v); else h.vel = h.vel.add(v); h.play("dodge"); h.sound("zefka.flap", 1, 1.25f); m.fx("zefka.swoop", h, h.pos); }
		else h.dodgeReadyAt = m.tick + 4;
		return true;
	}

	void clung(Hero to) { h.giveShield(to, "zefka.gruda", SHIELD, Math.max(60, RISE + FLY - age() + 40)); }

	private void stamp() {
		bombs--; nextBomb = m.tick + 7; h.play("ult_drop"); h.sound("zefka.flap", 1, 0.8f); double g = 0.05;
		Vec3 from = h.pos.add(0, 0.2, 0), v = h.vel.multiply(0.75, 0.4, 0.75).add(0, -0.3, 0), p = from, s = v; int t = 0;
		for (; t < 70; t++) { s = s.add(0, -g, 0); BlockHitResult b = combat.clip(p, p.add(s)); if (b != null) { p = b.getLocation(); break; } p = p.add(s); }
		Zone z = m.zone(h, "zefka.stamp.mark", p, 2, t + 2).spawn();
		m.projectile(h, "zefka.duza", from, v).gravity(g).radius(0.45).life(70)
			.onUnit((q, hit) -> burst(hit.at(), z)).onBlock((q, b) -> burst(b.getLocation(), z)).spawn();
	}

	private void burst(Vec3 at, Zone z) {
		z.cancel(); m.fx("zefka.stamp", h, at, Vec3.ZERO, 2, 0); m.sound("zefka.impact", at, 1, 0.6f); m.sound("common.land", at, 1, 0.9f);
		combat.blast(h, at.add(0, 0.3, 0), 2, STAMP, 1, "zefka.duza", null);
	}

	/** Straight back to Gruda, so that everybody knows where to wait for her. */
	private void home() {
		if (gruda == null) { settle(); return; }
		Vec3 from = h.pos, to = gruda.spot(); int n = (int) Math.clamp(Math.ceil(from.distanceTo(to) / 1.15), 9, 60); mode(Mode.HOME, n); h.busy(n); h.play("ult_end"); h.sound("zefka.ult_end"); m.fx("zefka.home", h, from, to, n, 0);
		h.path(n, i -> from.lerp(to, (i + 1.0) / n), 0, () -> {
			Vec3 spot = gruda == null ? h.pos : gruda.spot(); if (spot.distanceToSqr(h.pos) > 2) h.teleport(spot);
			settle(); height = rel = LOW; h.play("land"); m.fx("zefka.back", h, h.pos); h.sound("common.land", 0.8f, 1.2f);
		});
	}

	// ---------------------------------------------------------------- being hurt

	/** Damage dealt to the stone while he is a unit of his own. */
	void hurtThroughStone(Dmg d, float amount) { relay = amount; combat.deal(d.src, h, amount, d.type, d.tag, gruda == null ? h.center() : gruda.center(), false); relay = -1; }

	@Override protected void beforeHurt(Dmg d) {
		if (d.type == Dmg.Type.TRUE) return;
		if (relay >= 0) { d.amount = relay * STONE * (1 + h.status.sum(Status.Type.VULNERABLE)) * (1 - Math.min(0.6f, h.status.sum(Status.Type.RESIST))) * (1 - Math.min(0.5f, h.stats.resist)); return; }
		if (d.type == Dmg.Type.DOT || d.src == null || mode == Mode.FLY || mode == Mode.RISE || mode == Mode.HOME) return;
		// a shot knows its point; a blast or a swing does not, then the kite is hit when she hangs within reach
		Vec3 at = d.at.distanceToSqr(h.center()) > 1e-4 ? d.at : h.touchTick == m.tick ? h.touchAt : null;
		boolean kite = at == null ? height < 2.7 : at.y > h.pos.y + rel - 0.15 && rel > 1 || at.y > h.pos.y + 1.35;
		if (kite) return;
		if (mode == Mode.RIDE || mode == Mode.HITCH) { d.amount = 0; return; }
		d.amount *= STONE; m.fx("zefka.clunk", h, at == null ? h.center() : at);
	}

	@Override protected void onStunned() {
		if (mode == Mode.LEAP) { mode(Mode.LINE, 1); drop(); }
		else if (mode == Mode.HOME || mode == Mode.HITCH) { Vec3 g = m.ground(h.pos); settle(); height = LOW; h.teleport(g); }
	}

	@Override protected void onDeath() {
		boolean air = mode != Mode.LINE && mode != Mode.LEAP; Vec3 g = m.ground(h.pos); settle(); fear = 0; panicUntil = 0; h.flags = 0; h.aux[0] = (float) LOW; h.aux[2] = h.aux[3] = 0;
		if (air) h.teleport(g);
	}

	// ---------------------------------------------------------------- bot

	@Override public void think(Brain b) {
		if (b.target == null || mode == Mode.HOME || mode == Mode.RISE) return;
		if (mode == Mode.FLY) { glide(b); return; }
		if (fear > 74) resting = true; else if (fear < 20) resting = false;
		boolean near = b.dist < 7; double want = mode == Mode.RIDE ? 4.4 : near ? 1.6 : resting ? 2.2 : b.dist > 17 ? 5.7 : b.dist > 11 ? 4.4 : 3.2;
		if (height < want - 0.35) b.hold(Input.JUMP); else if (height > want + 0.35) b.hold(Input.SNEAK);
		b.wantRange = resting ? 14 : b.target.kind == UnitKind.HERO ? 18 : 15; b.aimAt(b.target, 4);
		if (b.dist < range() * 0.95 && (b.sees || combat.sees(sail(), b.target.eye())) && b.onTarget(power() > 0.5f ? 2.5 : 6)) b.hold(Input.PRIMARY);
		if (m.tick >= hugAt && (fear > 80 && b.feels(3) || near && height > 3.2 && b.feels(4))) b.press(Input.SECONDARY);
		if (b.can(2) && b.dist < 7 && b.feels(1.6)) b.cast(2, b.target);
		if (mode == Mode.RIDE || !(b.target instanceof Hero foe)) return;
		if (b.can(1) && b.hp() < 0.45 && near && b.feels(2.5)) { Vec3 away = h.pos.subtract(foe.pos).multiply(1, 0, 1).normalize().scale(11); Vec3 p = m.ground(h.pos.add(away).add(0, 1.5, 0)); if (m.nav.safe(p)) b.cast(1, p); }
		else if (b.can(1) && Brain.hp(foe) < 0.4 && b.dist > 4 && b.dist < 12.5 && b.hp() > 0.5 && b.feels(1.2)) b.cast(1, foe.pos.add(foe.vel.scale(10)));
		if (b.can(0) && b.dist < 26 && b.feels(b.hp() < 0.5 ? 0.9 : 0.35)) { Hero best = null; for (Hero a : b.friends(14)) if ((best == null || Brain.hp(a) > Brain.hp(best)) && combat.sees(sail(), a.center())) best = a; if (best != null) b.cast(0, best); }
		if (b.can(3) && b.dist < 26 && b.hp() > 0.25 && (b.foes(24).size() >= 2 || Brain.hp(foe) < 0.55) && b.feels(0.8)) b.cast(3);
	}

	/** Bombing runs: over the target, past it, around again. */
	private void glide(Brain b) {
		Vec3 t = b.target.pos.add(b.target.vel.scale(12)), to = new Vec3(t.x - h.pos.x, 0, t.z - h.pos.z); double d = to.length(), over = h.pos.y - t.y;
		if (d < 3) passUntil = m.tick + 14;
		b.aimAt(m.tick < passUntil ? h.pos.add(h.lookFlat().scale(12)).add(0, 1.5, 0) : t.add(0, 6.5, 0));
		double fall = Math.sqrt(Math.max(0.5, over) * 2 / 0.05) * 0.62, reach = h.vel.horizontalDistance() * 0.75 * fall;
		if (over > 2 && over < 16 && d < reach + 1.6 && d > reach - 1.8 && h.vel.normalize().dot(to.normalize()) > 0.7) b.hold(Input.PRIMARY);
		if (bombs == 0 && age() > 40) b.press(Input.SECONDARY);
	}
}
