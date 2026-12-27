package niskowoda.core;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.function.Consumer;
import java.util.function.Predicate;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.CollisionContext;
import niskowoda.hero.Hero;
import niskowoda.match.Match;

/** Damage, healing, ray tests and area queries for one match. */
public final class Combat {
	public static final float WEAK_MULT = 1.4f;

	public record Hit(Unit unit, Vec3 at, double dist, boolean weak) {}

	public record RayResult(Vec3 from, Vec3 end, List<Hit> hits, boolean hitBlock, Vec3 normal) {
		public Hit first() { return hits.isEmpty() ? null : hits.get(0); }
	}

	private final Match m;

	public Combat(Match m) { this.m = m; }

	// ---------------------------------------------------------------- damage

	/** Deals damage and returns what the target really lost (health plus shields). */
	public float deal(Unit src, Unit dst, float amount, Dmg.Type type, String tag, Vec3 at, boolean weak) {
		if (dst == null || !dst.alive() || amount <= 0 || !m.canFight()) return 0;
		if (dst.status.has(Status.Type.INVULNERABLE)) { m.fx("hit.immune", dst, at == null ? dst.center() : at, Vec3.ZERO, 0, 0); return 0; }
		Dmg d = new Dmg(src, dst, type, tag, amount, at == null ? dst.center() : at, weak);
		if (weak && type == Dmg.Type.WEAPON) d.amount *= WEAK_MULT;
		if (src != null) {
			if (type != Dmg.Type.TRUE) d.amount *= 1 + src.status.sum(Status.Type.EMPOWER) - Math.min(0.6f, src.status.sum(Status.Type.WEAKEN));
			src.beforeDeal(d);
		}
		if (type != Dmg.Type.TRUE) {
			d.amount *= 1 + dst.status.sum(Status.Type.VULNERABLE);
			d.amount *= 1 - Math.min(0.6f, dst.status.sum(Status.Type.RESIST));
		}
		dst.beforeHurt(d);
		if (d.amount <= 0) return 0;
		float before = d.amount;
		float left = dst.absorb(d.amount);
		float taken = Math.min(dst.hp, left);
		dst.hp -= left;
		d.dealt = before - left + taken;
		dst.lastHurtTick = m.tick; dst.status.remove(Status.Type.SLEEP);
		if (src != null && src != dst) { dst.lastAttacker = src; src.lastDealtTick = m.tick; }
		dst.afterHurt(d);
		if (src != null) src.afterDeal(d);
		m.onDamage(d);
		if (dst.hp <= 0 && !dst.dead) { dst.hp = 0; dst.onDeath(d); m.onUnitDeath(dst, d); }
		return d.dealt;
	}

	public float weapon(Unit src, Unit dst, float amount, String tag, Vec3 at, boolean weak) { return deal(src, dst, amount, Dmg.Type.WEAPON, tag, at, weak); }

	public float ability(Unit src, Unit dst, float amount, String tag) { return deal(src, dst, amount, Dmg.Type.ABILITY, tag, dst.center(), false); }

	public float heal(Unit src, Unit dst, float amount) {
		if (dst == null || !dst.alive() || amount <= 0) return 0;
		if (dst instanceof Hero h) amount *= h.stats.healTaken;
		float a = Math.min(amount, dst.maxHp - dst.hp);
		if (a <= 0) return 0;
		dst.hp += a;
		if (src instanceof Hero h && src != dst) h.score.healing += a;
		return a;
	}

	// ---------------------------------------------------------------- queries

	public List<Unit> units(Predicate<Unit> p) { List<Unit> r = new ArrayList<>(); for (Unit u : m.units()) if (u.alive() && p.test(u)) r.add(u); return r; }

	/** Enemies of {@code src} whose body touches the sphere. */
	public List<Unit> enemiesIn(Unit src, Vec3 c, double r) { return units(u -> src.hostile(u) && touches(u, c, r)); }

	public List<Unit> alliesIn(Unit src, Vec3 c, double r, boolean self) { return units(u -> (self && u == src || u != src && src.ally(u)) && touches(u, c, r)); }

	public List<Hero> enemyHeroesIn(Unit src, Vec3 c, double r) {
		List<Hero> l = new ArrayList<>(); for (Hero h : m.heroes) if (src.hostile(h) && touches(h, c, r)) l.add(h); return l;
	}

	public List<Hero> allyHeroesIn(Unit src, Vec3 c, double r, boolean self) {
		List<Hero> l = new ArrayList<>(); for (Hero h : m.heroes) if (h.alive() && h.team == src.team && (self || h != src) && touches(h, c, r)) l.add(h); return l;
	}

	public static boolean touches(Unit u, Vec3 c, double r) {
		AABB b = u.box();
		double dx = Math.max(0, Math.max(b.minX - c.x, c.x - b.maxX)), dy = Math.max(0, Math.max(b.minY - c.y, c.y - b.maxY)), dz = Math.max(0, Math.max(b.minZ - c.z, c.z - b.maxZ));
		return dx * dx + dy * dy + dz * dz <= r * r;
	}

	/** Enemies inside a cone in front of {@code src}. {@code halfAngle} in degrees. Needs line of sight. */
	public List<Unit> enemiesInCone(Unit src, Vec3 from, Vec3 dir, double range, double halfAngle) {
		double cos = Math.cos(Math.toRadians(halfAngle));
		Vec3 d = dir.normalize();
		return units(u -> {
			if (!src.hostile(u)) return false;
			Vec3 to = u.center().subtract(from); double len = to.length();
			if (len > range + u.width / 2) return false;
			if (len > 1.2 && to.scale(1 / len).dot(d) < cos) return false;
			return open(from, u.center());
		});
	}

	/** Hits every enemy in the sphere once; damage may fall off to {@code edge} (share of full damage) at the rim. */
	public List<Unit> blast(Unit src, Vec3 c, double r, float dmg, float edge, String tag, Consumer<Unit> also) {
		List<Unit> l = enemiesIn(src, c, r);
		for (Unit u : l) {
			if (!open(c.add(0, 0.3, 0), u.center()) && !open(c.add(0, 0.3, 0), u.eye())) continue;
			double k = Math.min(1, u.center().distanceTo(c) / Math.max(0.01, r));
			deal(src, u, (float) (dmg * (1 - (1 - edge) * k)), Dmg.Type.ABILITY, tag, u.center(), false);
			if (also != null && u.alive()) also.accept(u);
		}
		return l;
	}

	public Hero nearestEnemyHero(Unit src, Vec3 from, double r) {
		Hero best = null; double bd = r * r;
		for (Hero h : m.heroes) if (src.hostile(h)) { double d = h.center().distanceToSqr(from); if (d < bd) { bd = d; best = h; } }
		return best;
	}

	// ---------------------------------------------------------------- rays

	/** Blocks only. Returns null when nothing is in the way. */
	public BlockHitResult clip(Vec3 a, Vec3 b) {
		BlockHitResult r = m.level.clip(new ClipContext(a, b, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, CollisionContext.empty()));
		return r.getType() == HitResult.Type.MISS ? null : r;
	}

	/** Free line between two points: no solid block. */
	public boolean open(Vec3 a, Vec3 b) { return clip(a, b) == null; }

	/** Free line between two points: no solid block and no smoke wall. */
	public boolean sees(Vec3 a, Vec3 b) {
		for (Zone z : m.zones()) if (z.opaque && !z.dead && Zone.inside(a, b, z.pos, z.radius) > Zone.SMOKE_DEPTH) return false;
		return open(a, b);
	}

	/**
	 * Shoots a ray from the hero's camera and then from its muzzle, with lag compensation for human shooters.
	 * @param pierce how many units it may pass through (0 = stops at the first)
	 */
	public RayResult shoot(Hero src, double range, double radius, int pierce, Predicate<Unit> filter) {
		Vec3 aim = src.aimPoint(range);
		Vec3 from = src.muzzle();
		Vec3 d = aim.subtract(from);
		Vec3 dir = d.lengthSqr() < 0.25 ? src.look() : d.normalize();
		RayResult r = ray(src, from, dir, range, radius, pierce, src.rewind(), filter);
		for (Hit x : r.hits) x.unit.touched(x.at);
		return r;
	}

	public RayResult ray(Unit src, Vec3 from, Vec3 dir, double range, double radius, int pierce, int rewind, Predicate<Unit> filter) { return trace(src, from, dir, range, radius, pierce, rewind, filter, true); }

	/** The same ray for aiming only: sees through {@link Zone#barrier} walls and leaves friendly glass whole. */
	public RayResult sight(Unit src, Vec3 from, Vec3 dir, double range, double radius, int pierce, int rewind, Predicate<Unit> filter) { return trace(src, from, dir, range, radius, pierce, rewind, filter, false); }

	private RayResult trace(Unit src, Vec3 from, Vec3 dir, double range, double radius, int pierce, int rewind, Predicate<Unit> filter, boolean shot) {
		Vec3 end = from.add(dir.scale(range));
		BlockHitResult b = clip(from, end);
		if (b != null) end = b.getLocation();
		Wall glass = shot ? wall(from, end) : null;
		if (glass != null) { end = glass.at; b = null; }
		double max = end.distanceTo(from);
		List<Hit> hits = new ArrayList<>();
		for (Unit u : m.units()) {
			if (u == src || !u.alive() || !u.targetable() || filter != null && !filter.test(u)) continue;
			Vec3 p = u.posAt(rewind); float yaw = u.yawAt(rewind);
			if (p.distanceToSqr(from) > (range + 10) * (range + 10)) continue;
			Hit h = test(u, u.shapesAt(rewind), p, yaw, from, dir, max, radius);
			if (h != null) hits.add(h);
		}
		hits.sort(Comparator.comparingDouble(Hit::dist));
		if (hits.size() > pierce + 1) hits = new ArrayList<>(hits.subList(0, pierce + 1));
		if (shot) breakFriendly(src, from, dir, hits.size() == pierce + 1 ? hits.get(pierce).dist : max, radius);
		if (glass != null && hits.size() <= pierce) {
			Unit w = glass.zone.barrier; if (src != null && src.team.enemyOf(w.team)) hits.add(new Hit(w, end, max, false));
			return new RayResult(from, end, hits, true, end.subtract(glass.zone.pos).normalize());
		}
		boolean block = b != null;
		if (b != null && hits.size() <= pierce) { Unit w = m.blocks.unitAt(b.getBlockPos()); if (w != null && w != src && (filter == null || filter.test(w))) { hits.add(new Hit(w, end, max, false)); if (hits.size() == pierce + 1) return new RayResult(from, end, hits, true, new Vec3(b.getDirection().getStepX(), b.getDirection().getStepY(), b.getDirection().getStepZ())); } }
		if (hits.size() == pierce + 1) { end = hits.get(hits.size() - 1).at; block = false; }
		return new RayResult(from, end, hits, block, b == null ? Vec3.ZERO : new Vec3(b.getDirection().getStepX(), b.getDirection().getStepY(), b.getDirection().getStepZ()));
	}

	public record Wall(Zone zone, Vec3 at, double dist) {}

	/** Nearest ball-shaped wall ({@link Zone#barrier}) whose surface lies between two points, or null. */
	public Wall wall(Vec3 a, Vec3 b) {
		Wall best = null; Vec3 d = b.subtract(a); double len = d.length(); if (len < 1e-6) return null; d = d.scale(1 / len);
		for (Zone z : m.zones()) {
			if (z.barrier == null || z.dead || !z.barrier.alive()) continue;
			Vec3 o = a.subtract(z.pos); double half = o.dot(d), c = o.dot(o) - (double) z.radius * z.radius, q = half * half - c; if (q <= 0) continue;
			double root = Math.sqrt(q), t = -half - root; if (t < 0.02) t = -half + root;
			if (t >= 0.02 && t <= len && (best == null || t < best.dist)) best = new Wall(z, a.add(d.scale(t)), t);
		}
		return best;
	}

	/** Shots of heroes fly through glass of their own team ({@link Deployable#onFriendlyShot}) and break it. */
	void breakFriendly(Unit src, Vec3 from, Vec3 dir, double max, double radius) {
		if (!(src instanceof Hero)) return;
		for (Unit u : m.units()) if (u instanceof Deployable d && d.breaksForFriends() && d.team == src.team && d.alive() && test(d, d.pos, d.yaw, from, dir, max, radius + 0.3) != null) d.friendlyShot(src);
	}

	/** Ray against the unit's capsules. A weak point wins when the ray passes through it. */
	public static Hit test(Unit u, Vec3 p, float yaw, Vec3 from, Vec3 dir, double max, double radius) { return test(u, u.shapes, p, yaw, from, dir, max, radius); }

	private static Hit test(Unit u, List<HitShape> shapes, Vec3 p, float yaw, Vec3 from, Vec3 dir, double max, double radius) {
		Hit best = null; boolean weak = false;
		for (HitShape s : shapes) {
			double t = rayCapsule(from, dir, max, s.a(p, yaw), s.b(p, yaw), s.r() + radius);
			if (t < 0) continue;
			if (s.weak()) weak = true;
			if (best == null || t < best.dist) best = new Hit(u, from.add(dir.scale(t)), t, false);
		}
		return best == null || !weak ? best : new Hit(best.unit, best.at, best.dist, true);
	}

	/** Distance along the ray at which it enters the capsule, or -1. */
	public static double rayCapsule(Vec3 o, Vec3 d, double max, Vec3 a, Vec3 b, double r) {
		Vec3 ab = b.subtract(a), ao = o.subtract(a);
		double dd = d.dot(d), dab = d.dot(ab), abab = ab.dot(ab), dao = d.dot(ao), abao = ab.dot(ao);
		double den = dd * abab - dab * dab;
		double t = abab < 1e-9 ? -dao / dd : den < 1e-9 ? -dao / dd : (dab * abao - abab * dao) / den;
		t = Math.max(0, Math.min(max, t));
		double s = abab < 1e-9 ? 0 : Math.max(0, Math.min(1, (abao + t * dab) / abab));
		t = Math.max(0, Math.min(max, (s * dab - dao) / dd)); // best t for that s
		Vec3 q = o.add(d.scale(t)), c = a.add(ab.scale(s));
		double dist2 = q.distanceToSqr(c);
		if (dist2 > r * r) return -1;
		return Math.max(0, t - Math.sqrt(r * r - dist2));
	}
}
