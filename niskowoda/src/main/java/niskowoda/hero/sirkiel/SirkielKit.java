package niskowoda.hero.sirkiel;

import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;
import net.minecraft.world.phys.Vec3;
import niskowoda.bot.Brain;
import niskowoda.core.Combat;
import niskowoda.core.Deployable;
import niskowoda.core.Dmg;
import niskowoda.core.HitShape;
import niskowoda.core.Status;
import niskowoda.core.Unit;
import niskowoda.core.UnitKind;
import niskowoda.core.Zone;
import niskowoda.hero.AbilityDef;
import niskowoda.hero.Clip;
import niskowoda.hero.Hero;
import niskowoda.hero.HeroDef;
import niskowoda.hero.Input;
import niskowoda.hero.Kit;
import niskowoda.match.TempBlocks;

/**
 * Sir Kiel: a pair of compasses. His damage depends on the exact distance he has set, and his walking draws figures.
 * aux[0] = radius set in blocks, aux[1] = length of the lead 0..1. flags: 1 = opening his legs, 2 = shooting with a fixed radius, 4 = pen down.
 * hud: 0 radius, 1 ticks since the legs began to open (-1 = closed), 2 wait for the next figure 0..1, 3 area of the last figure, 4 ticks since it was closed, 5 ticks the needle still waits for a second turn, 6 ticks to the next shot.
 */
public final class SirkielKit extends Kit {
	public static final HeroDef DEF = HeroDef.of("sirkiel").hp(520).speed(5.0f).body(0.8f, 2.7f).jump(0).step(1.55f)
		.shapes(HitShape.bar(0.58, 0.15, -0.28, 0.05, 2.3, 0, 0.17), HitShape.bar(-0.62, 0.15, 0.3, -0.05, 2.3, 0, 0.17), HitShape.sphere(0, 2.55, 0, 0.3, false), HitShape.sphere(0, 3.08, 0.05, 0.36, true))
		.muzzle(0.1, 2.35, 0.45).camera(1.1, 2.5, 4.3).range(34).lane(0).difficulty(3).roles("damage", "control").color(0xD8C48C)
		.gauges("radius", "opening", "figure wait", "area", "area age", "needle", "next shot")
		.charged("a1", 13, 2, AbilityDef.Aim.GROUND, 6, 1.5f)
		.duet("a2", 16, AbilityDef.Aim.ALLY, 20, 1)
		.ability("a3", 18, AbilityDef.Aim.GROUND, 16, 2.5f)
		.ability("ult", 115, AbilityDef.Aim.SELF, 10, 10);

	public static final float NEAR = 8, FAR = 36, TOLERANCE = 1.5f, RIM = 10;
	/** Ticks from the nearest to the farthest distance: one block a tick, so a set distance is always a whole number. */
	public static final int SWEEP = 28;
	/** The drawn line: longest length in blocks, life in ticks. */
	public static final double LINE = 46; public static final int LINE_LIFE = 200;
	private static final float EXACT = 84, MISSED = 30, FIXED_EXACT = 50, FIXED_MISSED = 18;
	private static final int SHOT_RANGE = 40, TURN = 12, NEEDLE_WAIT = 26, FIGURE = 100;
	/** Ticks until the cord is tight. */
	public static final int TIGHT = 11;
	/** How near he must come to his own line to close it. */
	private static final double GAP = 1.4;
	private static final double MIN_AREA = 12, MAX_AREA = 150;
	/** Zones that somebody has put on the floor and that a rubber takes away. Other zones only show a state or a warning. */
	private static final Set<String> SMALL = Set.of("kafel.dym", "kafel.kromka", "glusza.cisza", "krynia.pas_wody", "krynia.pas_zaru.strip", "pomalu.dol", "sirkiel.figura", "sirkiel.cieciwa");
	/** Ultimates that live as zones. The rubber only shortens them. */
	private static final Set<String> GREAT = Set.of("hopsa.moon", "sirkiel.kolo");

	/** One point of the drawn line; joined = the pen did not leave the paper since the previous one. */
	private record Dot(int id, Vec3 p, int born, boolean joined) {}

	private final Clip leads = new Clip(h, 5, 36);
	private final List<Dot> line = new ArrayList<>();
	private float radius = 14;
	/** Value of {@link Input#firePackets} when the legs began to open, -1 = closed. */
	private int openAt = -1; private int nextShot, lastShot = -999, nextFigure, figureAt = -999, dotIds;
	private double area;
	private Vec3 needle; private int needleUntil, penUntil; private double spin = -1;
	private Zone needleZone, chord, circle;
	private float botError; private boolean botFixed;

	public SirkielKit(Hero h) { super(h); }

	@Override protected void onSpawn() { leads.fill(); openAt = -1; line.clear(); needle = null; circle = null; chord = null; h.flags = 0; radius = 14; }

	@Override public int ammo() { return leads.left; }
	@Override public int ammoMax() { return leads.size(); }
	@Override public float charge() { return leads.progress(); }

	/** How long the legs have been opening, in ticks of the one who holds the button. */
	private int opened() { return h.in.firePackets - openAt; }

	/** Distance after the legs have been opening for some ticks: out in 1.4 s, then back. */
	public static float sweep(float ticks) { float k = ticks / SWEEP % 2; return NEAR + (FAR - NEAR) * (k <= 1 ? k : 2 - k); }

	/** The circle of the ultimate is made of whole blocks. */
	public static boolean inCircle(Vec3 c, double x, double z) { double dx = Math.floor(x) - Math.floor(c.x), dz = Math.floor(z) - Math.floor(c.z); return dx * dx + dz * dz <= 108; }

	@Override protected void tick() {
		leads.tick();
		if (h.isBusy() || leads.reloading()) openAt = -1;
		boolean pen = h.inCombat() || m.tick - lastShot < 100 || m.tick < penUntil;
		if (pen) draw();
		fadeLine(pen);
		if (needle != null && m.tick >= needleUntil) needle = null;
		boolean fixed = openAt < 0 && h.in.held(Input.SECONDARY) && !leads.reloading() && !h.status.stunned();
		h.flags = (openAt >= 0 ? 1 : 0) | (fixed ? 2 : 0) | (pen ? 4 : 0);
		h.aux[0] = radius; h.aux[1] = leads.reloading() ? leads.progress() : leads.left / (float) leads.size();
		hud[0] = radius; hud[1] = openAt < 0 ? -1 : opened(); hud[2] = Math.max(0, nextFigure - m.tick) / 120f; hud[3] = (float) area; hud[4] = m.tick - figureAt;
		hud[5] = needle != null && h.abilities[0].charges > 0 ? needleUntil - m.tick : 0; hud[6] = Math.max(0, nextShot - m.tick);
		h.abilities[1].active = chord != null && !chord.dead;
	}

	// ---------------------------------------------------------------- weapon: the distance is the damage

	@Override protected void weapon() {
		boolean first = h.in.held(Input.PRIMARY), second = h.in.held(Input.SECONDARY);
		if (openAt >= 0) {
			radius = sweep(opened());
			if (second) { openAt = -1; lock(); }
			else if (!first) { openAt = -1; nextShot = m.tick + h.fireDelay(0.35f); shoot(EXACT, MISSED); }
			return;
		}
		if (m.tick < nextShot || !leads.has()) return;
		if (h.in.pressed(Input.SECONDARY)) lock();
		else if (second) { nextShot = m.tick + h.fireDelay(0.75f); shoot(FIXED_EXACT, FIXED_MISSED); }
		else if (first) { openAt = h.in.pressed(Input.PRIMARY) ? 0 : h.in.firePackets; radius = sweep(opened()); }
	}

	/** Tightens the screw: the distance stays as it is. */
	private void lock() { nextShot = m.tick + 6; h.play("secondary"); h.sound("sirkiel.secondary"); }

	/** A line from the hinge. It goes through lane creatures and stops at the first hero, wall or exact hit. */
	private void shoot(float exact, float missed) {
		lastShot = m.tick; h.play("primary"); h.sound("sirkiel.primary");
		Combat.RayResult r = combat.shoot(h, SHOT_RANGE * h.stats.range, 0.12, 4, h::hostile);
		Vec3 end = r.end(); boolean hit = false;
		for (Combat.Hit x : r.hits()) {
			Unit u = x.unit(); double far = Math.hypot(x.at().x - h.pos.x, x.at().z - h.pos.z) + (u.kind == UnitKind.STRUCTURE ? 0 : u.width * 0.35);
			hit = Math.abs(far - radius) <= TOLERANCE;
			combat.weapon(h, u, hit ? exact / Combat.WEAK_MULT : missed, "sirkiel.promien", x.at(), hit);
			if (hit) { m.fx("sirkiel.exact", u, x.at(), Vec3.ZERO, (float) far, 0); m.sound("sirkiel.exact", x.at(), 1, 1); } else m.sound("sirkiel.impact", x.at(), 1, 1);
			if (hit || u.kind != UnitKind.MINION) { end = x.at(); break; }
		}
		m.fx("sirkiel.ray", h, end, r.from(), hit ? 1 : 0, radius);
		leads.use();
	}

	// ---------------------------------------------------------------- passive: the pen stays on the paper

	private void draw() {
		Vec3 p = h.onGround ? h.pos : m.ground(h.pos.add(0, 0.5, 0)); Dot last = line.isEmpty() ? null : line.getLast();
		if (last != null && flat(last.p, p) < 0.45) return;
		boolean joined = last != null && m.tick - last.born < 60 && Math.abs(last.p.y - p.y) < 3 && flat(last.p, p) < 4;
		Dot d = new Dot(++dotIds, p, m.tick, joined); line.add(d);
		m.fx("sirkiel.dot", h, p, Vec3.ZERO, d.id, joined ? 1 : 0);
		if (joined && m.tick >= nextFigure) findFigure();
	}

	private static double flat(Vec3 a, Vec3 b) { return Math.hypot(a.x - b.x, a.z - b.z); }

	private void fadeLine(boolean pen) {
		double length = 0; int keep = 0;
		for (int i = line.size() - 1; i > 0; i--) { if (line.get(i).joined) length += flat(line.get(i).p, line.get(i - 1).p); if (length > LINE) { keep = i; break; } }
		while (keep < line.size() && m.tick - line.get(keep).born > LINE_LIFE) keep++;
		if (keep > 0) line.subList(0, keep).clear();
		if (!line.isEmpty() && m.tick % 2 == 0) for (Hero u : m.heroes) if (h.hostile(u) && u.onGround) smudge(u);
	}

	/** An enemy who stands on the line for half a second rubs it out. */
	private void smudge(Hero u) {
		boolean on = false; for (Dot d : line) if (flat(d.p, u.pos) < 0.6 && Math.abs(d.p.y - u.pos.y) < 1) { on = true; break; }
		if (!on || u.status.mark("sirkiel.smudge", 2, 10, 5) < 10) return;
		u.status.clearMark("sirkiel.smudge"); boolean cut = false;
		for (int i = 0; i < line.size(); i++) {
			Dot d = line.get(i);
			if (flat(d.p, u.pos) < 1) { line.remove(i--); cut = true; } else if (cut) { line.set(i, new Dot(d.id, d.p, d.born, false)); cut = false; }
		}
		m.fx("sirkiel.smudge", h, u.pos, Vec3.ZERO, 1, 0);
	}

	/** Looks for the largest figure that the newest piece of line closes, by crossing the old line or by coming near it. */
	private void findFigure() {
		int n = line.size(), start = n - 1; while (start > 0 && line.get(start).joined) start--;
		Vec3 a = line.get(n - 2).p, b = line.get(n - 1).p; List<Vec3> best = null; double most = MIN_AREA; int from = 0;
		for (int i = start; i < n - 6; i++) {
			Vec3 p = line.get(i).p, q = line.get(i + 1).p, x = cross(a, b, p, q); int first = i + 1;
			if (x == null) { if (flat(p, b) > GAP) continue; x = b; first = i; }
			List<Vec3> poly = new ArrayList<>(); for (int k = first; k < n - 1; k++) poly.add(line.get(k).p); poly.add(x);
			double s = area(poly); if (s >= most && s <= MAX_AREA) { most = s; best = poly; from = first; }
		}
		if (best != null) close(best, most, line.get(from).id);
	}

	/** Where the pieces ab and pq cross, or null. */
	private static Vec3 cross(Vec3 a, Vec3 b, Vec3 p, Vec3 q) {
		double rx = b.x - a.x, rz = b.z - a.z, sx = q.x - p.x, sz = q.z - p.z, den = rx * sz - rz * sx; if (Math.abs(den) < 1e-9) return null;
		double t = ((p.x - a.x) * sz - (p.z - a.z) * sx) / den, u = ((p.x - a.x) * rz - (p.z - a.z) * rx) / den;
		return t < 0 || t > 1 || u < 0 || u > 1 ? null : a.lerp(b, t);
	}

	private static double area(List<Vec3> p) { double s = 0; for (int i = 0, j = p.size() - 1; i < p.size(); j = i++) s += p.get(j).x * p.get(i).z - p.get(i).x * p.get(j).z; return Math.abs(s) / 2; }

	private static boolean inside(List<Vec3> p, double x, double z) {
		boolean in = false;
		for (int i = 0, j = p.size() - 1; i < p.size(); j = i++) { Vec3 a = p.get(i), b = p.get(j); if (a.z > z != b.z > z && x < (b.x - a.x) * (z - a.z) / (b.z - a.z) + a.x) in = !in; }
		return in;
	}

	private void close(List<Vec3> poly, double size, int firstId) {
		area = size; figureAt = m.tick; nextFigure = m.tick + 120;
		Vec3 c = Vec3.ZERO; for (Vec3 p : poly) c = c.add(p); Vec3 mid = c.scale(1.0 / poly.size()); double r = 0; for (Vec3 p : poly) r = Math.max(r, flat(p, mid));
		m.fx("sirkiel.close", h, poly.getLast(), mid, firstId, line.getLast().id); h.sound("sirkiel.ult_end", 0.8f, 1.5f);
		m.zone(h, "sirkiel.figura", mid, (float) r, FIGURE).data((float) size, 0).onTick(z -> mark(z, poly)).spawn();
		Dot last = line.getLast(); line.clear(); line.add(new Dot(last.id, last.p, last.born, false));
	}

	/** Caught inside when it closes: the whole 5 s. Walking in later: as long as they stay. */
	private void mark(Zone z, List<Vec3> poly) {
		if (z.age % 5 != 0) return;
		for (Unit u : m.units()) {
			if (!h.hostile(u) || u.kind == UnitKind.STRUCTURE || u.kind == UnitKind.DEPLOYABLE || Math.abs(u.pos.y - z.pos.y) > 4 || flat(u.pos, z.pos) > z.radius || !inside(poly, u.pos.x, u.pos.z)) continue;
			if (!u.status.has(Status.Type.VULNERABLE, "sirkiel.figura")) m.fx("sirkiel.marked", u, u.pos);
			u.status.add(Status.Type.VULNERABLE, "sirkiel.figura", 0.12f, z.age == 0 ? FIGURE : 8, h);
		}
	}

	// ---------------------------------------------------------------- abilities

	@Override protected boolean cast(int slot) {
		openAt = -1;
		return switch (slot) { case 0 -> turn(); case 1 -> stretchChord(); case 2 -> throwRubber(); default -> squareCircle(); };
	}

	/** Half a circle around the needle. A second one within a second goes on around the same needle and closes the circle. */
	private boolean turn() {
		boolean again = needle != null; Vec3 f = h.lookFlat(), from = h.pos;
		if (!again) {
			Vec3 p = h.aimGround(6); double d = flat(p, from); if (d < 2) p = m.ground(from.add(f.scale(2)).add(0, 1.6, 0)); needle = p;
			spin = h.in.move.dot(Unit.dir(h.yaw + 90, 0)) < -0.3 ? 1 : -1;
		} else if (needleZone != null) needleZone.cancel();
		Vec3 c = needle; double r = flat(c, from), a0 = Math.atan2(from.z - c.z, from.x - c.x), dir = spin;
		Vec3 far = new Vec3(2 * c.x - from.x, from.y, 2 * c.z - from.z), floor = m.ground(far.add(0, 1.6, 0)); double y1 = floor.y > from.y - 8 && floor.y < from.y + 1.65 ? floor.y : from.y;
		Vec3[] way = new Vec3[TURN];
		for (int i = 0; i < TURN; i++) {
			double t = (i + 1.0) / TURN, k = t * 0.45 + t * t * (3 - 2 * t) * 0.55, a = a0 + dir * Math.PI * k, y = from.y + (y1 - from.y) * t; Vec3 p = new Vec3(c.x + Math.cos(a) * r, y, c.z + Math.sin(a) * r);
			double g = m.ground(p.add(0, 1.6, 0)).y; if (g > y && g < y + 1.65) y = g; way[i] = new Vec3(p.x, y + Math.sin(Math.PI * t) * 0.35, p.z);
		}
		h.busy(TURN); h.play("a1"); h.sound("sirkiel.a1"); needleUntil = m.tick + TURN + NEEDLE_WAIT; penUntil = m.tick + TURN + 8;
		needleZone = m.zone(h, "sirkiel.needle", c, (float) r, TURN + NEEDLE_WAIT).yaw((float) Math.toDegrees(a0)).data((float) dir, TURN).spawn();
		h.path(TURN, i -> way[i], 0.15f, null);
		Set<Unit> cut = new HashSet<>();
		h.repeat(1, 1, TURN + 3, i -> { for (Unit u : combat.enemiesIn(h, h.pos.add(0, 0.9, 0), 1.5)) if (cut.add(u)) { combat.ability(h, u, 50, "sirkiel.obrot"); m.fx("sirkiel.cut", u, u.center()); } });
		return true;
	}

	/** A cord to an ally, or to a pin when there is nobody to hold the other end. */
	private boolean stretchChord() {
		Hero ally = h.aimAlly(20, 22); Vec3 pin = Vec3.ZERO;
		if (ally == null) {
			Vec3 a = h.aimPoint(20), d = a.subtract(h.pos).multiply(1, 0, 1); double len = Math.min(20, Math.max(5, d.length() - 0.2)); d = d.lengthSqr() < 0.01 ? h.lookFlat() : d.normalize();
			pin = m.ground(new Vec3(h.pos.x + d.x * len, Math.max(a.y, h.pos.y) + 0.6, h.pos.z + d.z * len));
		}
		Vec3 end = pin; Set<Unit> tripped = new HashSet<>();
		h.play("a2"); h.sound("sirkiel.a2"); h.busy(9);
		chord = m.zone(h, "sirkiel.cieciwa", ally == null ? pin : h.pos, 1, 80 + TIGHT).data(ally == null ? 0 : ally.id, 0).onTick(z -> {
			Vec3 a = h.pos, b = ally == null ? end : ally.pos;
			if (!h.alive() || ally != null && !ally.alive() || flat(a, b) > 25) { m.fx("sirkiel.snap", h, a.lerp(b, 0.5), b, 0, 0); z.cancel(); return; }
			if (z.age < TIGHT) return; // it is still being pulled out of the floor
			for (Unit u : m.units()) if (h.hostile(u) && u.kind != UnitKind.STRUCTURE && u.kind != UnitKind.DEPLOYABLE && !tripped.contains(u) && touches(u, a, b)) { tripped.add(u); trip(u); }
		}).spawn();
		return true;
	}

	/** The cord hangs half a block above the floor; whoever is higher has jumped over it. */
	private static boolean touches(Unit u, Vec3 a, Vec3 b) {
		double dx = b.x - a.x, dz = b.z - a.z, l2 = dx * dx + dz * dz; if (l2 < 1) return false;
		double t = ((u.pos.x - a.x) * dx + (u.pos.z - a.z) * dz) / l2; if (t < 0.02 || t > 0.98) return false;
		double y = a.y + (b.y - a.y) * t + 0.5, feet = u.pos.y;
		return Math.hypot(a.x + dx * t - u.pos.x, a.z + dz * t - u.pos.z) < u.width / 2 + 0.2 && feet < y - 0.05 && feet > y - 1.8;
	}

	private void trip(Unit u) {
		combat.ability(h, u, 40, "sirkiel.cieciwa"); u.status.add(Status.Type.ROOT, "sirkiel.cieciwa", 1, 12, h);
		m.fx("sirkiel.trip", u, u.pos.add(0, 0.5, 0), Vec3.ZERO, h.id, 0); m.sound("sirkiel.secondary", u.pos, 1, 0.7f);
	}

	private boolean throwRubber() {
		Vec3 to = h.aimGround(16); h.busy(7); h.play("a3"); h.sound("sirkiel.a3");
		h.afterUnlessStunned(5, () -> {
			Vec3 from = h.offset(0.2, 2.6, 0.6), d = to.subtract(from); int t = (int) Math.max(8, Math.min(18, 6 + d.horizontalDistance() * 0.75)); double g = 0.055;
			m.projectile(h, "sirkiel.gumka", from, new Vec3(d.x / t, d.y / t + g * (t + 1) / 2, d.z / t)).gravity(g).life(t).filter(u -> false).data(t)
				.onBlock((p, b) -> rub(b.getLocation())).onExpire(p -> rub(to)).spawn();
		});
		return true;
	}

	private boolean drawn(Zone z) { return !z.dead && z.team == h.team.opposite() && (SMALL.contains(z.kind) || GREAT.contains(z.kind)); }

	/** Rubs out everything the enemy has made here. */
	private void rub(Vec3 at) {
		float r = 2.5f; int n = 0; Vec3 c = at.add(0, 0.5, 0);
		for (Zone z : m.zones()) {
			if (!drawn(z) || Math.abs(z.pos.y - at.y) > 5 || flat(z.pos, at) > r + z.radius * 0.7 && !(z.b >= 1 && z.a >= z.b && z.a <= 40 && z.inStrip(at, 4))) continue;
			n++; m.fx("sirkiel.erased", null, z.pos, Vec3.ZERO, Math.min(4, z.radius), 0);
			if (SMALL.contains(z.kind)) z.cancel(); else if (z.ticks - z.age > 45) { z.ticks -= 40; m.sendZone(z); } else z.cancel();
		}
		for (TempBlocks.Group g : m.blocks.near(c, r)) {
			if (g.by == null || g.by.team != h.team.opposite()) continue;
			if (g.unit instanceof Deployable d && d.alive()) { rubOut(d); n++; } else { m.fx("sirkiel.erased", null, Vec3.atCenterOf(g.cells.getFirst()), Vec3.ZERO, 1.5f, 0); m.blocks.remove(g); n++; }
		}
		for (Unit u : m.units()) if (u instanceof Deployable d && d.alive() && d.team == h.team.opposite() && Combat.touches(d, c, r + 0.3)) { rubOut(d); n++; }
		for (Hero a : combat.allyHeroesIn(h, c, r, true)) if (a.status.cleanse()) m.fx("sirkiel.cleanse", a, a.pos);
		for (Unit u : combat.enemiesIn(h, c, r)) if (u.kind != UnitKind.STRUCTURE && u.kind != UnitKind.DEPLOYABLE) { combat.ability(h, u, 30, "sirkiel.poprawka"); u.status.add(Status.Type.SLOW, "sirkiel.poprawka", 0.3f, 30, h); }
		m.fx("sirkiel.erase", h, at, Vec3.ZERO, r, n); m.sound("sirkiel.a3", at, 1, n > 0 ? 0.8f : 1.2f);
	}

	/** Ultimates are too well drawn for one rub. */
	private void rubOut(Deployable d) {
		m.fx("sirkiel.erased", null, d.center(), Vec3.ZERO, Math.max(0.6f, d.width), 0);
		if (d.maxHp >= 500) combat.deal(h, d, 100, Dmg.Type.TRUE, "sirkiel.poprawka", d.center(), false); else d.finish();
	}

	private boolean squareCircle() {
		Vec3 c = h.pos; h.hold(24); h.busy(26); h.play("ult"); h.sound("sirkiel.ult", 1.6f, 1);
		circle = m.zone(h, "sirkiel.kolo.warn", c, RIM + 0.5f, 24).spawn();
		h.afterUnlessStunned(24, () -> {
			circle = null; radius = RIM; leads.fill(); h.sound("sirkiel.ult_end", 1.6f, 1); m.fx("sirkiel.square", h, c, Vec3.ZERO, RIM, 0);
			Vec3 mid = c.add(0, 1.4, 0);
			for (Unit u : m.units()) if (caught(u, c) && (combat.sees(mid, u.center()) || combat.sees(mid, u.eye()))) toRim(u, c);
			m.zone(h, "sirkiel.kolo", c, RIM + 0.5f, 120).onTick(z -> { for (Unit u : m.units()) if (caught(u, c) && inwards(u, c)) u.status.add(Status.Type.SLOW, "sirkiel.kolo", 0.4f, 4, h); }).spawn();
		});
		return true;
	}

	private boolean caught(Unit u, Vec3 c) { return h.hostile(u) && (u.kind == UnitKind.HERO || u.kind == UnitKind.MINION) && Math.abs(u.pos.y - c.y) < 5 && inCircle(c, u.pos.x, u.pos.z); }

	private static boolean inwards(Unit u, Vec3 c) { Vec3 v = u instanceof Hero o ? o.in.move : u.vel; return v.x * (c.x - u.pos.x) + v.z * (c.z - u.pos.z) > 0.01; }

	/** Half a second to the rim, which is exactly his distance. */
	private void toRim(Unit u, Vec3 c) {
		if (u.status.has(Status.Type.UNSTOPPABLE) || u.status.has(Status.Type.INVULNERABLE)) return;
		Vec3 d = u.pos.subtract(c).multiply(1, 0, 1), dir = d.lengthSqr() < 0.04 ? h.lookFlat() : d.normalize(), from = u.pos; double way = RIM - d.length();
		m.fx("sirkiel.pushed", u, u.pos, dir, 0, 0);
		if (way < 0.3) return;
		if (!(u instanceof Hero o)) { Hero.knock(u, c, way, 0.15); return; }
		o.path(10, i -> { double t = (i + 1) / 10.0, k = 1 - (1 - t) * (1 - t); Vec3 p = from.add(dir.scale(way * k)); double g = m.ground(p.add(0, 1.6, 0)).y; return new Vec3(p.x, Math.abs(g - from.y) < 3 ? g : from.y, p.z); }, 0, null);
	}

	@Override protected void onStunned() { openAt = -1; if (circle != null) { circle.cancel(); circle = null; } }
	@Override protected void onDeath() { onStunned(); needle = null; if (needleZone != null) needleZone.cancel(); }

	// ---------------------------------------------------------------- bot

	@Override public void think(Brain b) {
		if (b.target == null) return;
		b.aimAt(b.target, 0); b.wantRange = b.foe != null ? 17 : 14;
		double far = b.target.kind == UnitKind.STRUCTURE ? b.dist : flat(h.pos, b.target.pos);
		if (openAt >= 0) { // lets go when the arc runs over the target, a little early or late
			boolean now = far < NEAR - TOLERANCE || Math.abs(sweep(opened() + 1) - far - botError) < 0.6 || opened() > SWEEP * 3;
			if (!now || !b.onTarget(4)) b.hold(Input.PRIMARY);
		} else if (leads.has() && b.sees && b.dist < 37 && m.tick >= nextShot) {
			botError = (float) (m.random.nextGaussian() * (b.skill == 0 ? 2.4 : b.skill == 1 ? 1.4 : 0.8));
			if (Math.abs(far - radius) < TOLERANCE * 0.8) { if (!botFixed) botFixed = b.feels(6); } else botFixed = false;
			if (botFixed) { b.wantRange = radius; if (b.onTarget(3)) b.hold(Input.SECONDARY); } else b.hold(Input.PRIMARY);
		} else if (botFixed && leads.has()) { b.hold(Input.SECONDARY); b.wantRange = radius; }
		if (leads.left <= 2 && !leads.reloading() && b.dist > 24 && b.feels(1)) b.press(Input.RELOAD);
		if (!(b.target instanceof Hero foe)) return;
		// too close to shoot: walk around the enemy and draw
		if (b.dist < 6.5 && b.hp() > 0.35) { Vec3 d = h.pos.subtract(foe.pos).multiply(1, 0, 1).normalize(); double a = Math.toRadians(50); Vec3 p = foe.pos.add(new Vec3(d.x * Math.cos(a) - d.z * Math.sin(a), 0, d.x * Math.sin(a) + d.z * Math.cos(a)).scale(3.6)); if (m.nav.safe(p)) b.moveOverride = p; }
		if (b.can(0)) {
			Vec3 mid = h.pos.lerp(foe.pos, 0.5), away = h.pos.add(h.pos.subtract(foe.pos).multiply(1, 0, 1).normalize().scale(5.8));
			if (needle != null) { if (b.feels(9) && b.hp() > 0.35) b.cast(0, needle); }
			else if (b.dist < 7 && b.hp() < 0.5 && b.feels(2.5) && m.nav.safe(h.pos.lerp(away, 2))) b.cast(0, away);
			else if (b.dist > 4 && b.dist < 11 && b.hp() > 0.5 && h.abilities[0].charges > 1 && b.feels(0.9)) b.cast(0, mid);
		}
		if (b.can(1) && b.dist < 18) {
			Hero mate = null; for (Hero o : b.friends(19)) if (o.dist(h) > 4 && between(foe.pos, h.pos, o.pos) < 4.5) mate = o;
			if (mate != null && b.feels(1.6)) b.cast(1, mate); else if (b.dist < 11 && b.feels(0.35)) b.cast(1, foe.pos.add(foe.pos.subtract(h.pos).multiply(1, 0, 1).normalize().scale(3)));
		}
		if (b.can(2)) { Vec3 at = worthRubbing(b); if (at != null && b.feels(2)) b.cast(2, at); else if (b.dist < 15 && b.feels(0.12)) b.cast(2, foe.pos); }
		if (b.can(3) && b.hp() > 0.25) { int n = 0; for (Hero o : b.foes(10)) if (combat.sees(h.eye(), o.center())) n++; if ((n >= 2 || n == 1 && b.dist < 8 && Brain.hp(foe) < 0.6) && b.feels(1.2)) b.cast(3); }
	}

	private static double between(Vec3 p, Vec3 a, Vec3 b) { Vec3 d = b.subtract(a); double t = Math.max(0, Math.min(1, p.subtract(a).dot(d) / Math.max(0.01, d.lengthSqr()))); return flat(p, a.add(d.scale(t))); }

	/** A friend in trouble or something the enemy has built, within throwing distance. */
	private Vec3 worthRubbing(Brain b) {
		for (Hero o : combat.allyHeroesIn(h, h.pos, 14, true)) if (o.status.stunned() || o.status.has(Status.Type.ROOT) || o.status.has(Status.Type.SILENCE)) return o.pos;
		for (Unit u : m.units()) if (u instanceof Deployable d && d.alive() && d.team == h.team.opposite() && d.dist(h) < 15) return d.pos;
		for (Zone z : m.zones()) if (drawn(z) && z.ticks - z.age > 40 && z.pos.distanceTo(h.pos) < 15) return z.pos;
		return null;
	}
}
