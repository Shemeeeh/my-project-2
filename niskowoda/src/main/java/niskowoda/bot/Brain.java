package niskowoda.bot;

import java.util.List;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import niskowoda.core.Deployable;
import niskowoda.core.Dmg;
import niskowoda.core.Projectile;
import niskowoda.core.Status;
import niskowoda.core.Team;
import niskowoda.core.Unit;
import niskowoda.core.UnitKind;
import niskowoda.core.Zone;
import niskowoda.hero.AbilityDef;
import niskowoda.hero.Hero;
import niskowoda.hero.Input;
import niskowoda.item.ItemDef;
import niskowoda.item.ItemList;
import niskowoda.match.Amber;
import niskowoda.match.Arena;
import niskowoda.match.Boss;
import niskowoda.match.Camp;
import niskowoda.match.Director;
import niskowoda.match.Manta;
import niskowoda.match.Match;
import niskowoda.match.Minion;
import niskowoda.match.Snail;
import niskowoda.match.Structure;

/**
 * Plays a hero by pressing the same buttons a person would. The Brain decides where to go and whom to fight;
 * the hero's {@code Kit.think} decides how to shoot and when to use abilities.
 */
public final class Brain {
	public enum Goal { LANE, RETREAT, FIGHT, SIEGE, CAMP, SNAIL, RING, BOSS, DEFEND, GROUP }

	public final Hero h; public final Match m;
	/** 0 easy, 1 normal, 2 hard. */
	public final int skill;
	public Goal goal = Goal.LANE;
	/** What the bot is attacking now; may be a minion or a building. */
	public Unit target;
	/** {@link #target} as a hero, or null. */
	public Hero foe;
	/** Distance to the target. */
	public double dist;
	/** The kit sets how far it likes to stand from the target. */
	public double wantRange = 12;
	/** The kit may set this to walk somewhere special during a fight. */
	public Vec3 moveOverride;
	/** True when the bot can see the target. */
	public boolean sees;

	private int bits, keepBits; private Vec3 aim; private double lead; private boolean aimed;
	private final List<Vec3>[] pathBox = box(); private int pathAt, repathAt, thinkAt, stuckTicks, strafeUntil; private Vec3 pathGoal, lastPos; private double strafe = 1;
	/** Where it was when it last got somewhere, to notice walking on the spot. */
	private Vec3 mark = Vec3.ZERO; private int markAt;
	/** Test runs write down every bot that cannot get on. */
	public static boolean trace;
	private double errX, errY; private int castSlot = -1, castTick; private Vec3 castAt; private int seenAt; private Unit lastTarget; private int buyAt;
	private Vec3 dodgeDir = Vec3.ZERO; private int dodgeUntil; private int campAvoid;

	@SuppressWarnings("unchecked") private static List<Vec3>[] box() { return new List[]{List.<Vec3>of()}; }

	public Brain(Hero h, int skill) { this.h = h; this.m = h.match; this.skill = skill; thinkAt = m.random.nextInt(10); lastPos = h.pos; }

	// ================================================================ tools for kits

	/** Buttons to hold this tick. */
	public void hold(int button) { bits |= button; }
	/** One tap. */
	public void press(int button) { if ((h.in.bits() & button) == 0) bits |= button; }
	/** Chance that depends on skill, for "should I bother" decisions: hard bots nearly always, easy ones seldom. */
	public boolean feels(double chancePerSecond) { return m.random.nextDouble() < chancePerSecond / 20 * (skill == 0 ? 0.35 : skill == 1 ? 0.8 : 1.4); }
	public boolean can(int slot) { return h.abilities[slot].ready() && !h.isBusy() && !h.status.has(Status.Type.SILENCE) && castSlot < 0; }

	/** Uses an ability at a point (or towards it). Handles hold-to-aim abilities. */
	public void cast(int slot, Vec3 at) { if (!can(slot)) return; castSlot = slot; castAt = at; castTick = 0; }
	public void cast(int slot, Unit at) { cast(slot, at.center()); }
	public void cast(int slot) { cast(slot, target != null ? target.center() : h.eye().add(h.look().scale(8))); }

	/** Aims at a unit, leading it for a projectile of the given speed in blocks per tick (0 = instant). */
	public void aimAt(Unit u, double projectileSpeed) { Vec3 c = u.kind == UnitKind.STRUCTURE ? u.pos.add(0, Math.min(3, u.height / 2), 0) : skill > 0 && u.eye().y > u.pos.y + u.height + 0.3 && u.dist(h) > 6 && m.combat.sees(h.eye(), u.eye()) ? u.eye() : u.center(); if (projectileSpeed > 0) { double t = c.distanceTo(h.muzzle()) / projectileSpeed; Vec3 v = u.vel; c = c.add(v.x * t, u.onGround ? 0 : v.y * t * 0.4, v.z * t); } aim = c; aimed = true; }
	/** Same, for shots that fall: gravity in blocks per tick squared. */
	public void aimArc(Unit u, double speed, double gravity) { aimAt(u, speed); double t = aim.distanceTo(h.muzzle()) / speed; aim = aim.add(0, 0.5 * gravity * t * t, 0); }
	public void aimAt(Vec3 p) { aim = p; aimed = true; }
	/** Looks away from a point for some ticks (something there must not be looked at). */
	public void avert(Vec3 from, int ticks) { avertFrom = from; avertUntil = m.tick + ticks; }
	private Vec3 avertFrom; private int avertUntil;
	/** Is the crosshair on the target closely enough to shoot? */
	public boolean onTarget(double degrees) { if (aim == null) return false; Vec3 d = aim.subtract(h.eye()).normalize(); return d.dot(h.look()) > Math.cos(Math.toRadians(degrees)); }
	public float hp() { return h.hp / h.maxHp; }
	public static float hp(Unit u) { return u.hp / u.maxHp; }
	public List<Hero> foes(double r) { return m.combat.enemyHeroesIn(h, h.center(), r); }
	public List<Hero> friends(double r) { return m.combat.allyHeroesIn(h, h.center(), r, false); }
	public List<Unit> enemies(double r) { return m.combat.enemiesIn(h, h.center(), r); }
	/** Ally hero with the lowest health within range, below the given share; may be null. */
	public Hero hurtFriend(double r, double below) { Hero b = null; double s = below; for (Hero o : friends(r)) if (hp(o) < s) { s = hp(o); b = o; } return b; }

	public void onHurt(Dmg d) { if (d.src instanceof Hero e && (foe == null || e.dist(h) < foe.dist(h) - 4)) thinkAt = 0; }

	// ================================================================ tick

	public void tick() {
		bits = 0; aimed = false; moveOverride = null; h.in.move = Vec3.ZERO;
		m.nav.body(h.def.width, h.def.height); if (!m.running()) { idle(); return; }
		buy();
		if (h.carrier instanceof Manta mt) { h.in.receive(0); look(mt.pos.add(mt.lookFlat().scale(20))); return; }
		if (m.tick >= thinkAt) { thinkAt = m.tick + (skill == 0 ? 16 : 9); decide(); }
		if (target != null && !h.hostile(target)) { target = null; foe = null; }
		Vec3 go = null;
		if (target != null) {
			dist = Math.max(0, h.pos.distanceTo(target.pos) - target.width / 2); foe = target instanceof Hero f ? f : null; sees = m.combat.sees(h.eye(), target.eye()) || m.combat.sees(h.eye(), target.center()) || target.kind == UnitKind.STRUCTURE && dist < 14;
			if (target != lastTarget) { lastTarget = target; seenAt = m.tick; }
			wantRange = Math.min(h.def.range * 0.7, 14);
			boolean reacted = m.tick - seenAt > (skill == 0 ? 14 : skill == 1 ? 7 : 3);
			if (reacted && castSlot < 0) h.kit.think(this);
		} else foe = null;
		if (castSlot >= 0) runCast();
		go = where();
		walk(go);
		avoid();
		steer(go);
		h.in.receive(bits);
	}

	private void idle() { Vec3 s = m.arena.spawn(h); if (h.pos.distanceTo(s) > 3) walk(s); h.yaw += 0; h.in.receive(0); buy(); }

	private void runCast() {
		AbilityDef.Aim a = h.abilities[castSlot].def.aim(); int bit = Input.ability(castSlot); aimAt(castAt); castTick++;
		boolean ready = onTarget(7) || castTick > 8;
		if (a == AbilityDef.Aim.PRESS || a == AbilityDef.Aim.HOLD) { if (ready) { bits |= bit; castSlot = -1; } }
		else if (castTick <= 2 || !ready) bits |= bit; else castSlot = -1; // releasing the button casts
		if (castTick > 20) castSlot = -1;
	}

	// ================================================================ decisions

	private void decide() {
		Director d = m.director; double health = hp(); boolean seenFoe = false;
		List<Hero> foes = foes(34); int f = 0, a = 1; for (Hero e : foes) if (e.dist(h) < 26) f++; for (Hero o : friends(24)) a++;
		// choose somebody to fight
		Unit best = null; double bs = 1e9;
		int sight = h.status.marks("sight"); // darkness: how many blocks this hero can see, 0 = normal
		for (Hero e : foes) { if (sight > 0 && e.dist(h) > sight || e.status.has(Status.Type.UNSEEN) && e.dist(h) > 5) continue; if (!m.combat.sees(h.eye(), e.eye()) && e.seenUntil < m.tick) continue; if (e.status.has(Status.Type.INVULNERABLE)) continue; double s = e.dist(h) + hp(e) * 14 - (e == target ? 4 : 0) - (e == h.lastAttacker && m.tick - h.lastHurtTick < 40 ? 6 : 0); if (underTower(e.pos) && hp(e) > 0.35) s += 12; if (s < bs) { bs = s; best = e; } seenFoe = true; }
		float power = health > 0.9 ? 1 : (float) health; boolean brave = a * (0.4 + power) >= f * 0.95 || best != null && hp(best) < 0.3;
		if (goal == Goal.RETREAT) { if (health > 0.85 || health > 0.65 && m.inFountain(h) == false && m.tick - h.lastHurtTick > 200) goal = Goal.LANE; else { target = best != null && best.dist(h) < 14 ? best : null; return; } }
		if (health < (skill == 0 ? 0.2 : 0.3) && (f > 0 || m.tick - h.lastHurtTick < 100) || health < 0.22) { goal = Goal.RETREAT; target = best != null && best.dist(h) < 12 ? best : null; return; }
		// something of theirs that must not stand for long: nearly as good as a hero
		if (health > 0.4 && (best == null || best.dist(h) > 6)) for (Unit u : m.units()) if (u instanceof Deployable x && x.bait && h.hostile(x) && x.dist(h) < 18) { goal = Goal.FIGHT; target = x; return; }
		if (best != null && brave && best.dist(h) < Math.max(18, h.def.range + 5) && !(underTower(h.pos) && underTower(best.pos) && hp(best) > 0.4 && health < 0.8)) { goal = Goal.FIGHT; target = best; return; }
		int time = d.time;
		// objectives
		Snail sn = null; Boss boss = null, enemyBoss = null, ownBoss = null; for (Unit u : m.units()) { if (u instanceof Snail x) sn = x; else if (u instanceof Boss b && !b.dead) { if (!b.summoned) boss = b; else if (b.team == h.team) ownBoss = b; else enemyBoss = b; } }
		int nr = index();
		if (!m.zones().isEmpty()) for (Zone z : m.zones()) if (z.kind.equals("altar") && !z.dead && (time > 14400 || nr < 3)) { goal = Goal.RING; target = near(best, 16); return; }
		if (sn != null && nr % 2 == 0 && time < Director.SEA) { goal = Goal.SNAIL; target = near(best, 18); return; }
		if (enemyBoss != null && enemyBoss.dist(h) < 90) { goal = Goal.DEFEND; target = enemyBoss.dist(h) < 24 ? enemyBoss : null; return; }
		if (boss != null && health > 0.6 && time > Director.BOSS_FIRST + 300 && (nr < 3 || boss.hp < boss.maxHp * 0.8) && aliveFriends() >= aliveFoes()) { goal = Goal.BOSS; target = boss.dist(h) < 22 ? boss : near(best, 18); return; }
		// defend a building under attack
		for (Structure s : d.structures()) if (s.team == h.team && !s.dead && !s.locked() && m.tick - s.lastHurtTick < 60 && (s.lane == h.lane || s.type == Structure.Type.BELL || time > 14400) && s.dist(h) < 90 && s.lastAttacker != null && s.lastAttacker.kind == UnitKind.HERO) { goal = Goal.DEFEND; target = near(best, 24); if (target == null) target = lane(); return; }
		// lane work
		Structure front = d.front(h.team, h.lane); boolean siege = front != null && front.dist(h) < 30 && ownMinionsNear(front) ;
		if (time > 15600 && nr != 3) { int l = m.arena.lanes[0] != null ? pushLane() : 0; h.lane = l; }
		if (siege && f <= a) { goal = Goal.SIEGE; target = front.dist(h) < 24 ? front : lane(); Unit mm = lane(); if (mm != null && mm.dist(h) < 9) target = mm; return; }
		Unit mm = lane(); if (mm != null) { goal = Goal.LANE; target = mm; return; }
		// quiet lane: take a camp
		if (time > Director.CAMP_START && health > 0.6 && m.tick > campAvoid) { Camp c = null; double cd = 44; for (Unit u : m.units()) if (u instanceof Camp x && !x.dead && x.dist(h) < cd) { cd = x.dist(h); c = x; } if (c != null) { goal = Goal.CAMP; target = c.dist(h) < 20 ? c : null; campSpot = c.pos; return; } }
		goal = Goal.LANE; target = null;
	}
	private Vec3 campSpot;

	private Unit near(Unit u, double r) { return u != null && u.dist(h) < r ? u : null; }
	private int index() { int i = 0; for (Hero o : m.heroes) { if (o == h) return i; if (o.team == h.team) i++; } return i; }
	private int aliveFriends() { int n = 0; for (Hero o : m.heroes) if (o.team == h.team && !o.dead) n++; return n; }
	private int aliveFoes() { int n = 0; for (Hero o : m.heroes) if (o.team != h.team && !o.dead) n++; return n; }
	private int pushLane() { float[] hp = new float[2]; for (Structure s : m.director.structures()) if (s.team != h.team && !s.dead && s.lane >= 0) hp[s.lane] += s.hp; return hp[0] <= hp[1] ? 0 : 1; }
	private boolean ownMinionsNear(Structure s) { int n = 0; for (Unit u : m.units()) if ((u instanceof Minion || u instanceof Boss) && u.team == h.team && u.alive() && u.dist(s) < 18) n++; return n >= 1; }
	private boolean underTower(Vec3 p) { for (Structure s : m.director.structures()) if (s.team != h.team && !s.dead && s.type.attacks() && s.pos.distanceToSqr(p) < 25 * 25) return true; return false; }

	/** Best enemy lane creature to shoot. */
	private Unit lane() { Unit b = null; double bs = 1e9; for (Unit u : m.units()) { if (!(u instanceof Minion) || !h.hostile(u)) continue; double d = u.dist(h); if (d > 26 || !m.combat.sees(h.eye(), u.center())) continue; double s = d + hp(u) * 10; if (s < bs) { bs = s; b = u; } } return b; }

	// ================================================================ where to go

	private Vec3 where() {
		if (moveOverride != null) return moveOverride;
		if (goal == Goal.RETREAT) return retreat();
		Vec3 amber = amber(); if (amber != null) return amber;
		if (goal == Goal.RING) { Vec3 b = null; for (Vec3 a : m.arena.altars) if (b == null || a.distanceToSqr(h.pos) < b.distanceToSqr(h.pos)) b = a; if (b != null && (foe == null || h.pos.distanceTo(b) < 3)) return b; }
		if (goal == Goal.SNAIL) for (Unit u : m.units()) if (u instanceof Snail) { if (foe == null || dist > 12) return u.pos.add(u.lookFlat().scale(-2.5)); }
		if (target != null) return fight();
		if (goal == Goal.BOSS && m.arena.boss != null) return m.arena.boss;
		if (goal == Goal.CAMP && campSpot != null) return campSpot;
		if (goal == Goal.DEFEND) for (Structure s : m.director.structures()) if (s.team == h.team && !s.dead && m.tick - s.lastHurtTick < 80) return m.arena.lanes[Math.max(0, s.lane)].at(m.arena.lanes[Math.max(0, s.lane)].nearest(s.pos) + (h.team == Team.A ? -4 : 4));
		return lanePost();
	}

	/** A little behind the own front creatures, or by the own building. */
	private Vec3 lanePost() {
		Arena.Track t = m.arena.lanes[h.lane]; double dir = h.team == Team.A ? 1 : -1, len = t.length(), me = t.nearest(h.pos);
		// far from the lane and still in the base: fly
		if (m.inFountain(h)) for (Unit u : m.units()) if (u instanceof Manta x && x.team == h.team && x.lane == h.lane && (x.docked() || x.dist(h) < 6)) return x.pos;
		double front = -1; for (Unit u : m.units()) if (u instanceof Minion x && x.team == h.team && x.lane == h.lane && x.alive()) { double s = t.nearest(x.pos); s = dir > 0 ? s : len - s; front = Math.max(front, s); }
		double home = 0; for (Structure s : m.director.structures()) if (s.team == h.team && !s.dead && s.lane == h.lane) { double q = t.nearest(s.pos); q = dir > 0 ? q : len - q; home = Math.max(home, q + 5); }
		double limit = len; for (Structure s : m.director.structures()) if (s.team != h.team && !s.dead && s.lane == h.lane && s.type.attacks()) { double q = t.nearest(s.pos); q = dir > 0 ? q : len - q; limit = Math.min(limit, q - 27); }
		double want = front < 0 ? home : Math.max(home, front - 5); boolean backed = false; for (Unit u : m.units()) if (u instanceof Minion x && x.team == h.team && x.lane == h.lane && x.alive()) { double s = t.nearest(x.pos); s = dir > 0 ? s : len - s; if (s > limit + 5) { backed = true; break; } }
		if (!backed) want = Math.min(want, Math.max(home, limit)); Vec3 p = t.at(dir > 0 ? want : len - want); Vec3 q = t.at(dir > 0 ? want + 1 : len - want - 1); Vec3 d = q.subtract(p).multiply(1, 0, 1); d = d.lengthSqr() < 1e-6 ? new Vec3(1, 0, 0) : d.normalize(); double side = (index() % 2 == 0 ? -3 : 3); return p.add(-d.z * side, 0, d.x * side);
	}

	private Vec3 retreat() {
		Vec3 home = m.arena.rest[h.team.ordinal()]; if (home == null) return h.pos;
		return home;
	}

	private Vec3 amber() {
		if (goal == Goal.FIGHT && hp() < 0.7) return null; Vec3 b = null; double bd = goal == Goal.FIGHT ? 36 : 196;
		for (Unit u : m.units()) if (u instanceof Amber a && !a.removed) { double d = a.pos.distanceToSqr(h.pos); if (m.tick - a.bornTick < 34 && d > 9) d *= 1.2; if (d < bd && !(underTower(a.pos) && goal != Goal.SIEGE)) { bd = d; b = a.pos; } }
		return b;
	}

	private Vec3 fight() {
		Vec3 t = target.pos; double want = target.kind == UnitKind.STRUCTURE ? Math.min(20, Math.max(6, Math.max(wantRange, h.def.range * 0.8))) : wantRange;
		if (target.kind == UnitKind.MINION && underTower(h.pos) && !ownNearTower()) return lanePost();
		if (m.tick >= strafeUntil) { strafeUntil = m.tick + 14 + m.random.nextInt(skill == 0 ? 50 : 26); strafe = m.random.nextBoolean() ? 1 : -1; if (skill == 0 && m.random.nextInt(3) == 0) strafe = 0; }
		if (!sees) return t;
		Vec3 to = new Vec3(t.x - h.pos.x, 0, t.z - h.pos.z); double d = to.length(); if (d < 0.1) return t; to = to.scale(1 / d); Vec3 side = new Vec3(-to.z, 0, to.x).scale(strafe * 3); double err = d - want; Vec3 p = h.pos.add(side).add(to.scale(Math.max(-3.5, Math.min(4, err))));
		if (!m.nav.safe(p)) { strafe = -strafe; p = h.pos.add(side.scale(-1)).add(to.scale(Math.max(0, Math.min(3, err)))); if (!m.nav.safe(p)) return err > 1 ? t : null; }
		return p;
	}

	private boolean ownNearTower() { for (Unit u : m.units()) if (u instanceof Minion x && x.team == h.team && x.alive() && x.dist(h) < 14) return true; return false; }

	// ================================================================ legs

	private void walk(Vec3 goal) {
		if (goal == null) return; Vec3 d = new Vec3(goal.x - h.pos.x, 0, goal.z - h.pos.z); double len = d.length(); boolean near = len < 7 && Math.abs(goal.y - h.pos.y) < 2 && m.nav.straight(h.pos, goal);
		if (len < 0.5 && Math.abs(goal.y - h.pos.y) < 2) { stuckTicks = 0; return; }
		if (len < 6 || h.pos.distanceToSqr(mark) > 16 || h.inCombat() || h.forced() || m.tick - markAt > 400) { mark = h.pos; markAt = m.tick; }
		else if (m.tick - markAt > 160) { lost(goal); return; }
		Vec3 dir;
		if (near) { dir = d.normalize(); pathBox[0] = List.of(); }
		else {
			List<Vec3> p = pathBox[0];
			if (p.isEmpty() || m.tick >= repathAt || pathGoal == null || pathGoal.distanceToSqr(goal) > Math.max(9, len * len * 0.02)) { if (m.nav.budget > 0 || p.isEmpty() && m.nav.budget > -3) { m.nav.budget--; p = pathBox[0] = m.nav.path(h.pos, goal, 60000); if (!m.nav.reached && this.goal == Goal.CAMP) { campAvoid = m.tick + 1200; thinkAt = 0; } pathAt = 0; pathGoal = goal; repathAt = m.tick + 60 + m.random.nextInt(30); } }
			if (p.isEmpty()) { dir = d.normalize(); }
			else {
				while (pathAt < p.size() - 1) { Vec3 q = p.get(pathAt); double far = Math.hypot(q.x - h.pos.x, q.z - h.pos.z); if (Math.abs(q.y - h.pos.y) < 1.6 && (far < 0.45 || far < 1.2 && m.nav.straight(h.pos, p.get(pathAt + 1)))) pathAt++; else break; }
				int look = Math.min(p.size() - 1, pathAt + 6); while (look > pathAt && !m.nav.straight(h.pos, p.get(look))) look--; Vec3 q = p.get(look); dir = new Vec3(q.x - h.pos.x, 0, q.z - h.pos.z);
				if (dir.lengthSqr() < 0.04) { pathAt = Math.min(p.size() - 1, pathAt + 1); return; } dir = dir.normalize(); if (q.y > h.pos.y + 1.02 && Math.hypot(q.x - h.pos.x, q.z - h.pos.z) < 2) bits |= Input.JUMP;
			}
		}
		h.in.move = dir; if (m.tick - markAt > 70 && m.tick - markAt < 82 && len > 6 && !h.inCombat()) { h.in.move = dir.scale(-1); pathBox[0] = List.of(); } // back off and look again
		if (trace && m.tick - markAt > 30 && m.tick - markAt < 36) niskowoda.Niskowoda.LOG.info("[nk-script] SLOW {} {} at {} vel {} move {} to {} ({}) near {} path {}/{} next {} stuck {} dodge {} clip {} speed {}", h.team, h.def.id, h.pos, h.vel, h.in.move, goal, this.goal, near, pathAt, pathBox[0].size(), pathBox[0].isEmpty() ? "-" : pathBox[0].get(Math.min(pathAt, pathBox[0].size() - 1)), stuckTicks, m.tick < dodgeUntil, h.action, h.moveSpeed);
		if (m.tick % 8 == 0) { if (h.pos.distanceToSqr(lastPos) < 0.12 && h.moveSpeed > 1 && !h.forced()) stuckTicks++; else stuckTicks = 0; lastPos = h.pos; }
		if (stuckTicks > 0) bits |= Input.JUMP; if (stuckTicks > 2) { pathBox[0] = List.of(); h.in.move = Unit.dir(m.random.nextInt(360), 0); } if (stuckTicks > 14 && !h.inCombat()) { h.teleport(m.arena.lanes[h.lane].at(m.arena.lanes[h.lane].nearest(h.pos))); stuckTicks = 0; }
	}

	/** Eight seconds of walking and still in the same place: back to the lane. */
	private void lost(Vec3 goal) {
		Vec3 to = m.ground(m.arena.lanes[h.lane].at(m.arena.lanes[h.lane].nearest(h.pos)).add(0, 1, 0));
		if (trace) niskowoda.Niskowoda.LOG.info("[nk-script] LOST {} {} at {} on its way to {} ({}), path {} steps, sent to {}", h.team, h.def.id, h.pos, goal, this.goal, pathBox[0].size(), to);
		h.teleport(to); mark = to; markAt = m.tick; pathBox[0] = List.of(); stuckTicks = 0;
	}

	/** Steps out of marked circles and away from incoming shots; uses the dodge when it is worth it. */
	private void avoid() {
		if (m.tick < dodgeUntil) { h.in.move = dodgeDir; return; }
		if ((m.tick + h.id) % (skill == 0 ? 8 : skill == 1 ? 4 : 2) != 0) return;
		for (Zone z : m.zones()) {
			if (z.dead || z.team == h.team && z.src != null || !(z.kind.startsWith("warn") || z.kind.endsWith(".mark") || z.kind.endsWith(".warn"))) continue; if (z.src != null && !z.src.team.enemyOf(h.team)) continue;
			double d = Math.hypot(h.pos.x - z.pos.x, h.pos.z - z.pos.z); if (d > z.radius + 0.8 || Math.abs(h.pos.y - z.pos.y) > 4) continue;
			Vec3 out = d < 0.1 ? Unit.dir(m.random.nextInt(360), 0) : new Vec3(h.pos.x - z.pos.x, 0, h.pos.z - z.pos.z).normalize(); if (!m.nav.safe(h.pos.add(out.scale(2)))) out = new Vec3(-out.z, 0, out.x); dodgeDir = out; dodgeUntil = m.tick + 8; h.in.move = out; if (z.ticks - z.age < 9 && d < z.radius - 1 && skill > 0) bits |= Input.DODGE; return;
		}
		if (skill == 0 || h.def.dodge == false || m.tick < h.dodgeReadyAt) return;
		for (Projectile p : m.projectiles()) { if (p.src == null || !p.src.hostile(h) || p.radius < 0.3 && p.src.kind == UnitKind.HERO && !h.status.has(Status.Type.SLOW)) continue; Vec3 to = h.center().subtract(p.pos); double d = to.length(); if (d > 9 || d < 2 || p.vel.lengthSqr() < 0.01 || p.vel.normalize().dot(to.scale(1 / d)) < 0.96) continue; if (m.random.nextInt(skill == 1 ? 10 : 4) != 0) continue; Vec3 v = p.vel.normalize(); dodgeDir = new Vec3(-v.z, 0, v.x).scale(strafe == 0 ? 1 : strafe); if (!m.nav.safe(h.pos.add(dodgeDir.scale(4)))) dodgeDir = dodgeDir.scale(-1); dodgeUntil = m.tick + 6; h.in.move = dodgeDir; bits |= Input.DODGE; return; }
		if (goal == Goal.RETREAT && m.tick - h.lastHurtTick < 10 && h.in.move.lengthSqr() > 0.1) bits |= Input.DODGE;
	}

	private void steer(Vec3 go) {
		if (m.tick < avertUntil) { look(h.eye().add(h.eye().subtract(avertFrom).multiply(1, 0.2, 1))); return; }
		if (!aimed) { Vec3 f = h.in.move.lengthSqr() > 0.01 ? h.in.move : h.lookFlat(); look(h.eye().add(f.scale(12))); return; }
		// smooth, distance-dependent error; hard bots miss a little, easy bots a lot
		double e = (skill == 0 ? 0.085 : skill == 1 ? 0.042 : 0.02) * (target != null && target.kind == UnitKind.HERO ? 1 : 0.5) * (target == null ? 1 : 0.6 + Math.min(1.4, target.vel.horizontalDistance() * 3)); double k = 0.12; errX = errX * (1 - k) + (m.random.nextGaussian()) * e * k * 3; errY = errY * (1 - k) + (m.random.nextGaussian()) * e * k * 2;
		Vec3 d = aim.subtract(h.eye()); double len = d.length(); Vec3 side = new Vec3(-d.z, 0, d.x); if (side.lengthSqr() > 1e-6) side = side.normalize(); look(aim.add(side.scale(errX * len)).add(0, errY * len, 0));
	}

	private void look(Vec3 at) {
		Vec3 d = at.subtract(h.eye()); float wy = (float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90, wp = (float) -(Mth.atan2(d.y, Math.sqrt(d.x * d.x + d.z * d.z)) * Mth.RAD_TO_DEG); float max = skill == 0 ? 14 : skill == 1 ? 22 : 34; float dy = Mth.wrapDegrees(wy - h.yaw), dp = wp - h.pitch;
		h.yaw = Mth.wrapDegrees(h.yaw + Math.clamp(dy * 0.55f, -max, max)); h.pitch = Math.clamp(h.pitch + Math.clamp(dp * 0.55f, -max, max), -80, 80); double len = d.length(); h.botAim = h.eye().add(h.look().scale(len));
	}

	// ================================================================ shop

	private void buy() {
		if (m.tick < buyAt) return; buyAt = m.tick + 40; if (!h.dead && !m.inShop(h)) return; if (h.items.slots.size() >= 6) return;
		int have = h.items.slots.size(); int tier = have < 2 ? 1 : have < 4 ? 2 : 3; ItemDef best = null; double bs = -1; java.util.Random r = new java.util.Random(h.id * 31L + have);
		for (ItemDef d : ItemList.ALL.values()) { if (d.tier > tier || d.tier < tier - (h.amber > 2500 ? 0 : 1) || h.items.whyNot(d) != null) continue; double s = d.tier * 2 + r.nextDouble() * 2; if (h.def.roles.contains("tank") && d.cat == ItemDef.Cat.BODY || h.def.roles.contains("damage") && d.cat == ItemDef.Cat.WEAPON || h.def.roles.contains("control") && d.cat == ItemDef.Cat.ABILITY) s += 1.5; if (s > bs) { bs = s; best = d; } }
		if (best != null) h.items.buy(best);
	}
}
