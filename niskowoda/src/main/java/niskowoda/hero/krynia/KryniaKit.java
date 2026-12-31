package niskowoda.hero.krynia;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.util.Mth;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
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
import niskowoda.hero.Hero;
import niskowoda.hero.HeroDef;
import niskowoda.hero.Input;
import niskowoda.hero.Kit;

/**
 * Krynia: a bucket of water, a bucket of embers. Where the two meet, on the ground or on somebody, there is basalt.
 * aux[0], aux[1] = level of water and embers (1 = full); aux[2] = swing of the yoke in peaks since the last throw (0 at a throw, 1 at the next peak, capped at 9);
 * aux[3] = 1 when the ember bucket strikes next; aux[4] = 1 when it struck last. flags bit 0 = pouring over, bit 1 = level, bit 2 = tipped.
 * hud: [0] = ticks of one swing, [1] = ticks since the last perfect throw, [2] = 1 when this swing is spoiled.
 */
public final class KryniaKit extends Kit {
	public static final HeroDef DEF = HeroDef.of("krynia").hp(620).speed(5.2f).body(0.85f, 1.9f)
		.shapes(HitShape.body(0, 1.6, 0.42), HitShape.sphere(0, 1.62, 0.04, 0.34, true))
		.muzzle(0, 1.1, 0.7).camera(1.15, 1.95, 4.1).range(16).lane(1).difficulty(2).roles("control", "damage").color(0xBA6A49)
		.ability("a1", 11, AbilityDef.Aim.LINE, Rock.WATER_LENGTH, Rock.WIDTH)
		.ability("a2", 11, AbilityDef.Aim.GROUND, 13, Rock.EMBER_HALF)
		.duet("a3", 13, AbilityDef.Aim.PRESS, 3.2f, 3.2f)
		.ability("ult", 120, AbilityDef.Aim.GROUND, 18, Rock.TOWER);

	private static final float FULL = 100, SHOT = 8, STREAM = 25, RICH = 20, LEVEL = 15, TIPPED = 50, TIP_TO = 60, POUR = 30;
	private static final float THROW = 32, HARD = 35, CRACK = 45, SPIN = 45, ARMOUR = 90, TOWER = 120, WALL_HP = 250;
	private static final double SPEED = 1.3, GRAVITY = 0.035;
	private static final int STREAM_TICKS = 120, HARDEN = 8, WALL_TICKS = 160, TOWER_TICKS = 200, POUR_TICKS = 12, CAST = 24;
	private static final String WET = "krynia.woda", HOT = "krynia.zar", CRUST = "krynia.skorupa", ARMOUR_TAG = "krynia.zbroja";

	private float water = FULL, ember = FULL, pourStep;
	private int shotAt, perfectAt, pourUntil; private boolean emberNext, emberLast, spoiled, queued, calmCast;
	private Flow stream; private Zone pool;
	private final Map<Unit, Zone> crusts = new HashMap<>();
	private boolean botGood; private Vec3 botEmber; private int botEmberUntil;

	public KryniaKit(Hero h) { super(h); m.hitWatchers.add(this::onAnyHit); }

	@Override protected void onSpawn() { water = ember = FULL; shotAt = perfectAt = m.tick - 999; pourUntil = 0; emberLast = true; spoiled = queued = false; }

	// ---------------------------------------------------------------- two buckets

	private boolean calm() { return Math.abs(water - ember) < LEVEL; }
	private boolean tipped() { return Math.abs(water - ember) >= TIPPED; }
	private float level(boolean e) { return e ? ember : water; }
	private void take(boolean e, float amount) { if (e) ember = Math.max(0, ember - amount); else water = Math.max(0, water - amount); }
	private void fill(float w, float e) { water = Math.max(water, Math.min(FULL, water + w)); ember = Math.max(ember, Math.min(FULL, ember + e)); }

	@Override protected float speedMul() { return calm() ? 1.12f : tipped() ? 0.9f : 1; }
	@Override protected float cooldownMul(int slot) { return calmCast ? 0.9f : 1; }

	@Override protected void tick() {
		float back = (h.onGround && h.vel.horizontalDistanceSqr() > 0.004 ? 4 : 2) / 20f; fill(back, back);
		Zone tide = m.director.tide(); if (tide != null && tide.inStrip(h.pos, 1.5)) fill(0.6f, 0);
		if (m.inFountain(h)) fill(2, 2);
		if (m.tick < pourUntil) { float d = Math.min(Math.abs(pourStep), level(pourStep < 0)); take(pourStep < 0, d); if (pourStep < 0) fill(d, 0); else fill(0, d); }
		int s = swing(), t = m.tick - shotAt; if (t > s + slack(s)) spoiled = false;
		emberNext = side(Mth.ceil((t - slack(s)) / (float) s));
		h.aux[0] = Math.round(water) / FULL; h.aux[1] = Math.round(ember) / FULL; h.aux[2] = Math.min(9, t / (float) s); h.aux[3] = emberNext ? 1 : 0; h.aux[4] = emberLast ? 1 : 0;
		h.flags = (m.tick < pourUntil ? 1 : 0) | (calm() ? 2 : 0) | (tipped() ? 4 : 0);
		hud[0] = s; hud[1] = Math.min(99, m.tick - perfectAt); hud[2] = spoiled ? 1 : 0;
	}

	/** Uneven buckets are levelled. Level ones are tipped, so that the next one to strike is heavy; what does not fit is spilled. */
	private void pourOver() {
		float d = water - ember, amount; boolean toEmber;
		if (calm()) { toEmber = emberNext; float from = level(!toEmber), to = level(toEmber); amount = (TIP_TO - to + from) / 2; if (to + amount > FULL) amount = from - FULL + TIP_TO; amount = Math.min(from, amount); }
		else { toEmber = d > 0; amount = Math.min(POUR, Math.abs(d) / 2); }
		if (amount <= 0) return;
		pourUntil = m.tick + POUR_TICKS + 1; pourStep = amount / POUR_TICKS * (toEmber ? 1 : -1); h.noWeapon(POUR_TICKS);
		h.play(toEmber ? "secondary" : "secondary_2"); h.sound("krynia.secondary");
	}

	// ---------------------------------------------------------------- weapon: a pendulum, water and embers in turn

	private int swing() { return h.fireDelay(0.65f); }
	private static int slack(int s) { return s >= 10 ? 2 : 1; }

	/** The bucket that is in front at a peak: they take turns, also when a peak is left out. After three the yoke hangs still. */
	private boolean side(int peak) { return Math.max(1, Math.min(3, peak)) % 2 == 1 != emberLast; }

	@Override protected void weapon() {
		if (h.in.pressed(Input.SECONDARY) && m.tick >= pourUntil) { pourOver(); return; }
		int s = swing(), t = m.tick - shotAt, seen = t - h.rewind(), peak = Math.round(seen / (float) s); // what the player saw when he pressed, so ping does not matter
		if (h.in.pressed(Input.PRIMARY)) {
			if (!spoiled && peak >= 1 && peak <= 3 && Math.abs(seen - peak * s) <= slack(s)) { shoot(peak, true); return; }
			queued = true; if (t < s) spoiled = true;
		}
		if (t >= s && (queued || h.in.held(Input.PRIMARY))) shoot(peak, false);
	}

	private void shoot(int peak, boolean perfect) {
		boolean turn = side(peak), e = level(turn) >= SHOT ? turn : !turn; emberLast = e; shotAt = m.tick; spoiled = queued = false;
		if (level(e) < SHOT) { h.sound("krynia.reload", 0.8f, 1.25f); m.fx("krynia.pusto", h, h.muzzle()); return; }
		boolean heavy = tipped() && level(e) > level(!e); take(e, SHOT);
		h.play(e ? "primary_2" : "primary", 1.6f); h.sound("krynia.primary", 0.9f, e ? 0.84f : 1.05f);
		if (perfect) { perfectAt = m.tick; h.sound("krynia.crit"); }
		float dmg = THROW * (perfect ? 1.3f : 1) * (heavy ? 1.4f : 1), range = (perfect ? 22 : 16) * h.stats.range; double v = SPEED * h.stats.projectile;
		Vec3 from = h.offset(e ? 1.05 : -1.05, 1.0, 0.9), to = h.aimPoint(range).subtract(from); double ticks = Math.max(2, to.length() / v);
		m.fx("krynia.rzut", h, from, to.normalize(), e ? 1 : 0, perfect ? 1 : 0);
		m.projectile(h, e ? "krynia.zar" : "krynia.woda", from, to.scale(1 / ticks).add(0, GRAVITY * (ticks + 1) / 2, 0)).radius(0.38).gravity(GRAVITY).life((int) Math.round(range / v) + 2)
			.data((perfect ? 1 : 0) | (heavy ? 2 : 0)).size(heavy ? 1.35f : perfect ? 1.15f : 1)
			.onUnit((p, hit) -> { strike(hit.unit(), dmg, e, perfect || heavy, hit.at(), hit.weak()); splash(hit.unit(), hit.at(), dmg, e); })
			.onBlock((p, b) -> splash(null, b.getLocation(), dmg, e)).spawn();
	}

	private void splash(Unit direct, Vec3 at, float dmg, boolean e) {
		m.sound("krynia.impact", at, 0.8f, e ? 0.8f : 1.1f);
		for (Unit u : combat.enemiesIn(h, at, 1.5)) if (u != direct && combat.sees(at.add(0, 0.3, 0), u.center())) strike(u, dmg * 0.35f, e, false, u.center(), false);
	}

	/** Plain throws only wet and burn; a perfect or heavy one is hard enough to break a crust. */
	private void strike(Unit u, float dmg, boolean e, boolean hard, Vec3 at, boolean weak) {
		boolean was = crusts.containsKey(u); combat.weapon(h, u, dmg, hard ? "krynia.dzyn" : "krynia.chlust", at, weak);
		if (was && !crusts.containsKey(u)) return;
		touch(u, e, 60); u.status.add(e ? Status.Type.BURN : Status.Type.SLOW, e ? HOT : WET, e ? 5 : 0.1f, 60, h);
	}

	// ---------------------------------------------------------------- water and embers on somebody: a crust

	private void touch(Unit u, boolean e, int ticks) {
		if (!u.alive() || u.kind == UnitKind.STRUCTURE || u.kind == UnitKind.DEPLOYABLE || crusts.containsKey(u)) return;
		u.status.mark(e ? HOT : WET, 1, 1, ticks); if (u.status.marks(HOT) > 0 && u.status.marks(WET) > 0) crust(u);
	}

	private void crust(Unit u) {
		if (!u.alive() || u.kind == UnitKind.STRUCTURE || u.kind == UnitKind.DEPLOYABLE || crusts.containsKey(u)) return;
		u.status.clearMark(WET); u.status.clearMark(HOT);
		crusts.put(u, m.zone(h, CRUST, u.pos, 1, 120).data(u.id, 0).onTick(z -> { if (!u.alive()) z.end(); }).onEnd(z -> crusts.remove(u)).spawn());
		m.fx("krynia.krzepnie", u, u.center()); hiss(u.center(), 0.4f);
	}

	/** The one sound that everybody knows: lava meets water. */
	private void hiss(Vec3 at, float volume) { m.level.playSound(null, at.x, at.y, at.z, SoundEvents.LAVA_EXTINGUISH, SoundSource.PLAYERS, volume, 0.9f + m.random.nextFloat() * 0.2f); }

	private void onAnyHit(Dmg d) {
		Zone z = crusts.get(d.dst); if (z == null || d.src == null || d.src.team != h.team || d.amount < HARD || d.tag.equals("krynia.chlust")) return;
		crusts.remove(d.dst); z.cancel(); m.fx("krynia.pek", d.dst, d.dst.center(), Vec3.ZERO, 0, 0); m.sound("krynia.shell_break", d.dst.center(), 1, 1);
		if (d.dst.hp > 0) combat.ability(h, d.dst, CRACK, CRUST);
	}

	// ---------------------------------------------------------------- streams

	/** A poured stream and the height of the floor under it, every half block. */
	private static final class Flow {
		final Zone zone; final boolean ember; final float[] floor; int touched = -1; boolean hard; double wallStart, wallLength;
		Flow(Zone zone, boolean ember, float[] floor) { this.zone = zone; this.ember = ember; this.floor = floor; }
		Vec3 at(double along) { Vec3 p = zone.pos.add(Unit.dir(zone.yaw, 0).scale(along)); return new Vec3(p.x, floorAt(along), p.z); }
		float floorAt(double along) { return floor[Math.clamp(Math.round(along * 2), 0, floor.length - 1)]; }
		/** Feet in the liquid. Jumping over it works. */
		boolean covers(Vec3 p, double spare, int age) {
			double dx = p.x - zone.pos.x, dz = p.z - zone.pos.z; Vec3 f = Unit.dir(zone.yaw, 0); double along = dx * f.x + dz * f.z, side = dx * f.z - dz * f.x, dy = p.y - floorAt(along);
			return along >= -spare && along <= zone.a + spare && Math.abs(side) <= zone.b / 2 + spare && dy > -1.2 && dy < 0.8 && Rock.flowed(ember, along, zone.radius, age);
		}
	}

	/** Floor heights along a line, as far as a liquid gets: down any step, up one block at most, never through a wall. */
	private List<Float> trace(Vec3 from, Vec3 dir, double length) {
		List<Float> l = new ArrayList<>(); Vec3 a = from; l.add((float) a.y);
		for (double s = 0.5; s <= length + 0.01; s += 0.5) {
			Vec3 q = new Vec3(from.x + dir.x * s, a.y + 1.1, from.z + dir.z * s), g = m.ground(q);
			if (g.y > a.y + 1.05 || combat.clip(new Vec3(a.x, a.y + 1.1, a.z), q) != null) break;
			a = g; l.add((float) a.y);
		}
		return l;
	}

	private static float[] join(List<Float> back, List<Float> fwd) {
		float[] y = new float[back.size() + fwd.size() - 1]; for (int i = 0; i < y.length; i++) y[i] = i < back.size() ? back.get(back.size() - 1 - i) : fwd.get(i - back.size() + 1); return y;
	}

	private boolean has(boolean e) { if (level(e) >= STREAM) return true; m.fxTo(h, "ui.deny", h, h.pos, Vec3.ZERO, 0, 0); m.fx("krynia.pusto", h, h.muzzle()); return false; }

	@Override protected boolean cast(int slot) {
		calmCast = calm();
		return switch (slot) {
			case 0 -> pourWater();
			case 1 -> pourEmbers();
			case 2 -> spin();
			default -> pourOut();
		};
	}

	private boolean pourWater() {
		if (!has(false)) return false;
		water -= STREAM; h.busy(9); h.play("a1"); h.sound("krynia.a1");
		Vec3 f = h.lookFlat(), from = m.ground(h.pos.add(0, 0.5, 0)); float[] y = join(List.of((float) from.y), trace(from, f, Rock.WATER_LENGTH));
		Flow s = stream = new Flow(m.zone(h, "krynia.pas_wody", from, 0, STREAM_TICKS).yaw(h.yaw).data((y.length - 1) / 2f, Rock.WIDTH), false, y);
		s.zone.onTick(z -> {
			if (z.age % 4 != 0) return;
			for (Unit u : m.units()) {
				if (!u.alive() || u.kind == UnitKind.STRUCTURE || u.kind == UnitKind.DEPLOYABLE || !s.covers(u.pos, u.width / 2, z.age)) continue;
				if (h.hostile(u)) { u.status.add(Status.Type.SLOW, "krynia.pas", 0.25f, 10, h); touch(u, false, 60); } else if (h.ally(u) || u == h) u.status.remove(Status.Type.BURN);
			}
		}).spawn();
		return true;
	}

	/** Embers fly to the aimed spot and spread to both sides of it: a fence across the way, and a wall where it meets water. */
	private boolean pourEmbers() {
		if (!has(true)) return false;
		ember -= STREAM; h.busy(9); h.play("a2"); h.sound("krynia.a2");
		Vec3 to = h.aimGround(13), across = Unit.dir(h.yaw + 90, 0); List<Float> right = trace(to, across, Rock.EMBER_HALF), left = trace(to, across.scale(-1), Rock.EMBER_HALF);
		float half = (left.size() - 1) / 2f, all = half + (right.size() - 1) / 2f; Vec3 start = to.add(across.scale(-half));
		m.fx("krynia.lej", h, to);
		Flow s = new Flow(m.zone(h, "krynia.pas_zaru.strip", new Vec3(start.x, left.getLast(), start.z), half, STREAM_TICKS).yaw(h.yaw + 90).data(all, Rock.WIDTH), true, join(left, right));
		s.zone.onTick(z -> {
			if (!s.hard) harden(s);
			if (z.age % 5 != 0) return;
			for (Unit u : m.units()) if (h.hostile(u) && u.kind != UnitKind.DEPLOYABLE && s.covers(u.pos, u.width / 2, z.age)) { combat.deal(h, u, 5, Dmg.Type.DOT, "krynia.pas_zaru", u.center(), false); touch(u, true, 60); if (u.kind != UnitKind.STRUCTURE) u.status.add(Status.Type.BURN, HOT, 5, 20, h); }
		}).spawn();
		return true;
	}

	// ---------------------------------------------------------------- the wall

	/** Part of the ember stream that will lie in water some ticks from now: my own, another Krynia's or the tide. Null when dry. */
	private double[] crossing(Flow s, int ahead) {
		double lo = 1e9, hi = -1; Zone tide = m.director.tide();
		for (double a = 0; a <= s.zone.a; a += 0.5) {
			if (!Rock.flowed(true, a, s.zone.radius, s.zone.age + ahead)) continue;
			Vec3 p = s.at(a); boolean wet = tide != null && tide.age > 20 && tide.inStrip(p, 2.5);
			for (Hero o : m.heroes) if (!wet && o.kit instanceof KryniaKit k && k.stream != null && !k.stream.zone.dead) wet = k.stream.covers(p, 0, k.stream.zone.age + ahead);
			if (wet) { lo = Math.min(lo, a); hi = Math.max(hi, a); }
		}
		return hi < 0 ? null : new double[]{lo, hi};
	}

	/** Steam shows the place first, the wall follows. */
	private void harden(Flow s) {
		if (s.touched < 0) {
			if (crossing(s, 0) == null) return;
			double[] c = crossing(s, HARDEN); s.touched = s.zone.age; s.wallLength = Math.min(Rock.WALL_LENGTH, s.zone.a); s.wallStart = Rock.wallStart((c[0] + c[1]) / 2, s.zone.a);
			Vec3 mid = s.at(s.wallStart + s.wallLength / 2); m.fx("krynia.syk", null, mid, Unit.dir(s.zone.yaw, 0), (float) s.wallLength, HARDEN); hiss(mid, 1); return;
		}
		if (s.zone.age < s.touched + HARDEN) return;
		s.hard = true; double len = s.wallLength, start = s.wallStart; Vec3 from = s.at(start), mid = s.at(start + len / 2);
		Cast cast = new Cast(WALL_TICKS); int parts = Math.max(1, (int) Math.ceil(len)); Deployable[] part = new Deployable[parts];
		for (Rock.Column q : Rock.wall(from, s.zone.yaw, len)) {
			int i = Math.min(parts - 1, (int) q.along()); Vec3 at = s.at(start + i + 0.5);
			if (part[i] == null) part[i] = segment(at);
			cast.column(q, s.at(start + q.along()).y, Rock.wallHeight(q, len), (int) Math.abs(q.along() - len / 2), part[i]);
		}
		for (Deployable d : part) if (d != null) d.spawn();
		m.zone(h, "krynia.mur", mid, (float) len / 2, WALL_TICKS).yaw(s.zone.yaw).data((float) len, 0).onTick(cast::tick).onEnd(z -> { for (int k : new int[]{1, 30}) h.after(k, () -> cast.debug(k)); }).spawn(); m.sound("krynia.basalt", mid, 1.3f, 1);
	}

	/** One block of the wall's length with its own health. It has no shape of its own: shots reach it through its blocks. */
	private Deployable segment(Vec3 at) {
		Deployable d = new Deployable(h, "", at, WALL_HP * h.stats.power, WALL_TICKS).size(1, 3).shapes(); d.yaw = 0;
		return d.onHurt(x -> { m.fx("krynia.odprysk", null, x.at, Vec3.ZERO, d.hp / d.maxHp, 0); crackBlocks(d, (int) (9.9f * (1 - d.hp / d.maxHp))); })
			.onKilled(x -> { m.fx("krynia.pada", null, at.add(0, 1.4, 0)); m.sound("krynia.shell_break", at, 1.2f, 0.7f); }).onEnd(x -> crackBlocks(d, -1));
	}

	/** The vanilla cracks of a block being mined. */
	private void crackBlocks(Unit d, int stage) {
		int x = Mth.floor(d.pos.x), y = Mth.floor(d.pos.y), z = Mth.floor(d.pos.z), n = 0;
		for (BlockPos p : BlockPos.betweenClosed(x - 2, y - 1, z - 2, x + 2, y + 4, z + 2)) { n++; if (stage < 0 || m.blocks.unitAt(p) == d) m.level.destroyBlockProgress(-(d.id * 150 + n), p.immutable(), stage); }
	}

	// ---------------------------------------------------------------- casting rock

	private static final class Pillar { Rock.Column c; int y, high, when; Unit part; }

	/** Rock that rises row by row, throws up whoever stands on it and crumbles from the top. Driven by a zone, so it goes on when Krynia dies. */
	private final class Cast {
		final List<Pillar> pillars = new ArrayList<>(); final int life; private final Set<Long> taken = new HashSet<>(); private final Set<Unit> hurt = new HashSet<>(); float damage;
		Cast(int life) { this.life = life; }

		void debug(int k) { int n = 0, own = 0, all = 0; for (Pillar p : pillars) for (int r = 0; r < p.high; r++) { BlockPos q = new BlockPos(p.c.x(), p.y + r, p.c.z()); all++; if (!empty(q)) n++; if (m.blocks.changed(q)) own++; } niskowoda.Niskowoda.LOG.info("[nk-script] DEBUG server {} after the wall: {} of {} still solid, {} still changed, tick {}", k, n, all, own, m.tick); }

		void column(Rock.Column c, double near, int high, int when, Unit part) {
			Vec3 g = m.ground(new Vec3(c.x() + 0.5, near + 1.3, c.z() + 0.5)); if (Math.abs(g.y - near) > 2.2 || !taken.add(BlockPos.asLong(c.x(), 0, c.z()))) return;
			int y = Mth.floor(g.y + 0.01); boolean sunk = g.y - y > 0.05; // a slab or stair is swallowed
			BlockPos p = new BlockPos(c.x(), y, c.z()); if (m.arena.isProtected(p)) return;
			int room = 0; while (room < high + 3 && (room == 0 && sunk || empty(p.above(room)))) room++;
			for (Unit u : m.units()) { if (!over(u, c, y, high)) continue; if (u.kind == UnitKind.STRUCTURE || u.isBoss()) return; room = Math.min(room, room < high + 3 ? room - Mth.ceil(u.height) : high); }
			if (Math.min(room, high) < 1) return;
			Pillar q = new Pillar(); q.c = c; q.y = y; q.high = Math.min(room, high); q.when = when; q.part = part; pillars.add(q);
		}

		private boolean empty(BlockPos p) { return m.level.getBlockState(p).getCollisionShape(m.level, p).isEmpty(); }

		private boolean over(Unit u, Rock.Column c, int y, int high) {
			if (!u.alive() || u.kind == UnitKind.DEPLOYABLE) return false; AABB b = u.box(); return b.maxX > c.x() + 0.05 && b.minX < c.x() + 0.95 && b.maxZ > c.z() + 0.05 && b.minZ < c.z() + 0.95 && b.minY > y - 1.2 && b.minY < y + high + 0.4;
		}

		void tick(Zone z) {
			for (Pillar p : pillars) if (z.age == p.when) toss(p);
			for (Pillar p : pillars) {
				int t = z.age - p.when - 2; if (t < 0 || p.part != null && !p.part.alive()) continue;
				if (t % 2 == 0 && t / 2 < p.high) { int r = t / 2; m.blocks.place(new BlockPos(p.c.x(), p.y + r, p.c.z()), rock(p.c.x(), p.y + r, p.c.z(), r == p.high - 1), life - z.age - 2 * r, p.part); }
				if (t < p.high * 2 + 24) free(p, Math.min(p.high, t / 2 + 1), t > p.high * 2 + 6);
			}
		}

		private void toss(Pillar p) {
			for (Unit u : m.units()) {
				if (!over(u, p.c, p.y, p.high)) continue;
				if (damage > 0 && h.hostile(u) && hurt.add(u)) { combat.ability(h, u, damage, "krynia.wylewka"); if (!u.alive()) continue; }
				Vec3 up = new Vec3(0, HeroDef.jumpPower(p.high + 0.8), 0); if (u instanceof Hero o) { o.stopPath(); o.launch(up); } else if (u.vel.y < 0.3) { u.vel = up; u.onGround = false; }
			}
		}

		/** Nobody may end up inside the rock. Players get some time, because their own client lifts them. */
		private void free(Pillar p, int rows, boolean late) {
			AABB rock = new AABB(p.c.x(), p.y, p.c.z(), p.c.x() + 1, p.y + rows, p.c.z() + 1).deflate(0.06);
			for (Unit u : m.units()) {
				if (!u.alive() || u.kind == UnitKind.DEPLOYABLE || u.kind == UnitKind.STRUCTURE || !u.box().intersects(rock)) continue;
				Vec3 top = new Vec3(u.pos.x, p.y + rows + 0.02, u.pos.z);
				if (u instanceof Hero o && o.player != null) { if (late) o.teleport(top); } else u.pos = top;
			}
		}
	}

	private static BlockState rock(int x, int y, int z, boolean top) {
		int k = Rock.hash(x, z); if (top) return (k % 3 == 0 ? Blocks.SMOOTH_BASALT : Blocks.POLISHED_BASALT).defaultBlockState();
		if (Rock.hash(x * 31 + y, z) % 9 == 0) return Blocks.MAGMA_BLOCK.defaultBlockState();
		Block b = switch (k % 5) { case 0, 1 -> Blocks.BASALT; case 2, 3 -> Blocks.POLISHED_BASALT; default -> Blocks.BLACKSTONE; }; return b.defaultBlockState();
	}

	// ---------------------------------------------------------------- the yoke

	private boolean spin() {
		h.busy(14); h.play("a3"); h.sound("krynia.a3"); m.fx("krynia.zamach", h, h.pos, Vec3.ZERO, DEF.abilities.get(2).range(), 0);
		h.afterUnlessStunned(7, () -> {
			boolean rich = water >= RICH && ember >= RICH; if (rich) { take(false, 10); take(true, 10); }
			m.fx("krynia.nosidlo", h, h.pos, Vec3.ZERO, DEF.abilities.get(2).range(), rich ? 1 : 0); h.sound("krynia.impact", 1, 0.7f);
			for (Unit u : combat.units(u -> u != h && Combat.touches(u, h.pos.add(0, 0.9, 0), DEF.abilities.get(2).range()))) {
				if (!combat.sees(h.center(), u.center()) || u.kind == UnitKind.DEPLOYABLE) continue;
				if (h.hostile(u)) { combat.ability(h, u, SPIN, "krynia.nosidlo"); Hero.knock(u, h.pos, 1.4, 0.2); if (rich) crust(u); }
				else if (rich && u instanceof Hero a && h.ally(a)) armour(a);
			}
		});
		return true;
	}

	private void armour(Hero a) {
		h.giveShield(a, ARMOUR_TAG, ARMOUR, 80); a.sound("krynia.basalt", 0.6f, 1.4f); hiss(a.pos, 0.3f); m.fx("krynia.krzepnie", a, a.center());
		m.zone(h, CRUST, a.pos, 1, 80).data(a.id, 1).onTick(z -> { if (a.shieldOf(ARMOUR_TAG) <= 0) { m.fx("krynia.pek", a, a.center(), Vec3.ZERO, 1, 0); z.end(); } }).spawn();
	}

	// ---------------------------------------------------------------- both buckets at once

	private boolean pourOut() {
		Vec3 to = h.aimGround(DEF.abilities.get(3).range()), back = h.pos.subtract(to); float yaw = back.horizontalDistanceSqr() < 0.5 ? h.yaw : (float) Math.toDegrees(Math.atan2(-back.x, back.z));
		h.busy(CAST + 2); h.hold(CAST); h.play("ult", 1.5f); h.sound("krynia.ult"); pool = m.zone(h, "krynia.wylewka.warn", to, Rock.TOWER, CAST).yaw(yaw).spawn();
		h.afterUnlessStunned(CAST, () -> { pool = null; tower(to, yaw); });
		return true;
	}

	private void tower(Vec3 at, float yaw) {
		Cast cast = new Cast(TOWER_TICKS); cast.damage = TOWER;
		for (int i = 0; i < Rock.PILLARS; i++) { Vec3 p = Rock.pillarAt(at, yaw, i); for (Rock.Column c : Rock.pillar(p)) cast.column(c, at.y, Rock.pillarHeight(i), i * 3, null); }
		m.zone(h, "krynia.slupy", at, Rock.TOWER, TOWER_TICKS).yaw(yaw).onTick(cast::tick).spawn();
		m.fx("krynia.wylewka", h, at, Vec3.ZERO, Rock.TOWER, yaw); m.sound("krynia.ult_end", at, 2, 1); water = ember = FULL; h.sound("krynia.reload"); m.fx("krynia.pelne", h, h.pos);
	}

	private void spillPool() { if (pool == null) return; pool.cancel(); pool = null; h.free(); h.abilities[3].refund(0.6f); }
	@Override protected void onStunned() { spillPool(); }
	@Override protected void onDeath() { spillPool(); }

	// ---------------------------------------------------------------- bot

	@Override public void think(Brain b) {
		b.wantRange = tipped() ? 13 : 10; if (b.target == null) return;
		b.aimAt(b.target, SPEED); if (b.sees && b.dist < (botGood ? 20 : 15)) botThrow(b);
		if (b.can(1) && botEmber != null && m.tick < botEmberUntil && m.tick > botEmberUntil - 34) { b.cast(1, botEmber); botEmber = null; return; }
		if (!calm() && !tipped() && b.feels(1.2) || tipped() && b.hp() < 0.4 && b.feels(2)) b.press(Input.SECONDARY);
		if (!(b.target instanceof Hero foe)) { if (b.can(1) && b.target.kind == UnitKind.MINION && b.dist < 12 && ember > 60 && combat.enemiesIn(h, b.target.pos, 3.5).size() >= 3 && b.feels(0.5)) b.cast(1, b.target.pos); return; }
		if (calm() && water > 45 && Brain.hp(foe) < 0.5 && b.hp() > 0.5 && b.feels(0.4)) b.press(Input.SECONDARY);
		boolean friend = !combat.allyHeroesIn(h, h.pos, 3.2, false).isEmpty();
		if (b.can(2) && (b.dist < 2.8 && b.feels(5) || friend && b.dist < 12 && b.feels(1.5))) { b.cast(2, foe); return; }
		if (b.can(3) && b.dist < 18 && b.sees && (combat.enemyHeroesIn(h, foe.pos, 5).size() >= 2 || Brain.hp(foe) < 0.55 || b.hp() < 0.4) && b.feels(0.9)) { b.cast(3, foe.pos.add(foe.vel.multiply(14, 0, 14))); return; }
		Vec3 to = foe.pos.subtract(h.pos).multiply(1, 0, 1).normalize(); boolean both = b.can(0) && b.can(1) && water >= STREAM && ember >= STREAM;
		if (both && b.dist > 3 && b.dist < 13) {
			boolean flee = b.hp() < 0.45 || b.goal == Brain.Goal.RETREAT; // a wall between us, behind a runner, or right under the foe
			Vec3 spot = flee ? h.pos.add(to.scale(Math.max(2.5, b.dist * 0.45))) : Brain.hp(foe) < 0.4 && b.dist < 9 ? foe.pos.add(to.scale(2.5)) : foe.pos;
			if (b.feels(flee ? 3 : 0.7)) { botEmber = spot; botEmberUntil = m.tick + 40; b.cast(0, foe); }
		} else if (b.can(1) && ember > 40 && b.dist < 12 && (m.director.tide() != null || foe.status.has(Status.Type.SLOW)) && b.feels(0.5)) b.cast(1, foe.pos.add(foe.vel.multiply(8, 0, 8)));
		else if (b.can(0) && water > 40 && b.dist < 10 && b.feels(0.25)) b.cast(0, foe);
	}

	/** Some swings are timed like a person would, the others are just a held button. */
	private void botThrow(Brain b) {
		int t = m.tick - shotAt, s = swing(); if (t == 1) botGood = m.random.nextFloat() < (b.skill == 0 ? 0.2f : b.skill == 1 ? 0.5f : 0.8f);
		if (t > 3 * s || botGood && t >= s) b.press(Input.PRIMARY); else if (!botGood) b.hold(Input.PRIMARY);
	}
}
