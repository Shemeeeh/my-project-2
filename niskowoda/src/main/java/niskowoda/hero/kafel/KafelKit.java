package niskowoda.hero.kafel;

import java.util.HashSet;
import java.util.Set;
import java.util.function.DoubleFunction;
import net.minecraft.world.phys.Vec3;
import niskowoda.bot.Brain;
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

/**
 * Kafel: a tiled stove that feeds everybody. His bread heals friends and stuffs enemies until they fall asleep.
 * aux[0] = loaves ready (0..3), aux[1] = popcorn in the pot (0..1), aux[2] = heroes warming him (0..4), aux[3] = 1 while the pot erupts.
 * flags: 1 = bench free, 2 = somebody rides, 4 = fire drowned by the tide.
 * hud: 0 baking progress, 1 popcorn share, 2 heroes near, 3 invitation left, 4 ride left.
 */
public final class KafelKit extends Kit {
	public static final HeroDef DEF = HeroDef.of("kafel").hp(880).speed(4.6f).body(1.2f, 2.4f).jump(1.1f).step(1.05f)
		.shapes(HitShape.bar(-0.42, 1.2, 0, 0.42, 1.2, 0, 0.92), new HitShape(0.69, 2.35, -0.39, 0.8, 3, -0.39, 0.27, true))
		.muzzle(0.08, 2.2, 0.38).camera(2.3, 2.75, 4.8).range(14).lane(1).difficulty(1).roles("tank", "support").color(0xC9876B)
		.ability("a1", 17, AbilityDef.Aim.GROUND, 14, 5)
		.duet("a2", 20, AbilityDef.Aim.PRESS, 7, 7)
		.ability("a3", 14, AbilityDef.Aim.PRESS, 3.4f, 50)
		.ability("ult", 130, AbilityDef.Aim.GROUND, 9, 4);

	/** Mark on the eater: how many loaves are in there. */
	private static final String FED = "kafel.fed", SLEPT = "kafel.slept";
	private static final int LOAVES = 3, BAKE = 130, CORN = 12, FED_TICKS = 130, NAP = 30, INVITE = 90, RIDE = 80, KEEP = 100000;
	private static final int BENCH = 1, RIDER = 2, DROWNED = 4;
	public static final double TABLE_RANGE = 9;
	private static final float KERNEL = 9, LOAF_HEAL = 55, SLAM = 70, RUN_OFF = 20;
	private static final Vec3 SEAT = new Vec3(0.34, 2.4, -0.34);

	private int loaves = LOAVES, corn, burst, nextCorn, nextLoaf, crumbs; private float bake, popped;
	private int near, snapUntil, shoveUntil; private final Set<Unit> shoved = new HashSet<>();
	private int inviteAt, inviteUntil, seatedAt; private Zone sign; private Hero rider;
	/** Bot: whom it is about to throw a loaf at. */
	private Hero guest; private int guestUntil;

	public KafelKit(Hero h) { super(h); }

	@Override protected void onSpawn() { loaves = LOAVES; bake = 0; corn = burst = 0; guest = null; closeBench(); }
	@Override protected void onDeath() { corn = burst = 0; closeBench(); }
	@Override protected void onStunned() { corn = burst = 0; }

	@Override public int ammo() { return loaves; }
	@Override public int ammoMax() { return LOAVES; }
	@Override public float charge() { return corn / (float) pot(); }
	@Override protected float speedMul() { return (rider != null ? 0.85f : 1) * (m.tick < snapUntil ? 0.45f : 1); }

	private int pot() { return Math.max(4, Math.round(CORN * h.stats.ammo)); }

	@Override protected void tick() {
		Zone tide = m.director.tide(); boolean drowned = tide != null && tide.inStrip(h.pos, 2.5);
		if (loaves < LOAVES && !drowned && (bake += h.stats.reload / BAKE) >= 1) { bake = 0; loaves++; h.sound("kafel.clack", 0.35f, 1.5f); if (corn == 0 && !h.isBusy() && m.tick > nextCorn + 16 && m.tick > nextLoaf) h.play("reload"); m.fx("kafel.gotowe", h, h.pos); }
		if (loaves == LOAVES) bake = 0;
		if (m.tick % 5 == 0) { near = 0; for (Hero o : m.heroes) if (o != h && o.alive() && o.dist(h) < 5.5) near++; near = Math.min(4, near); }
		erupt(); bench(); if (m.tick < shoveUntil) shove();
		h.flags = (m.tick < inviteUntil && rider == null ? BENCH : 0) | (rider != null ? RIDER : 0) | (drowned ? DROWNED : 0);
		h.aux[0] = loaves; h.aux[1] = charge(); h.aux[2] = near; h.aux[3] = burst > 0 ? 1 : 0;
		hud[0] = bake; hud[1] = charge(); hud[2] = near; hud[3] = Math.max(0, inviteUntil - m.tick) / (float) INVITE; hud[4] = rider == null ? 0 : Math.max(0, seatedAt + RIDE - m.tick) / (float) RIDE;
	}

	/** Always cold: every hero close to him, friend or enemy, makes him tougher. */
	@Override protected void beforeHurt(Dmg d) { if (d.type != Dmg.Type.TRUE) d.amount *= 1 - 0.07f * near; }

	// ---------------------------------------------------------------- popcorn

	@Override protected void weapon() {
		if (h.in.pressed(Input.SECONDARY) && loaves > 0 && m.tick >= nextLoaf) { throwLoaf(); return; }
		if (burst > 0 || m.tick < nextCorn) return;
		if (h.in.held(Input.PRIMARY)) {
			if (corn >= pot()) return;
			if (corn == 0) { corn = 1; h.sound("kafel.reload", 0.8f, 1.15f); }
			corn++; nextCorn = m.tick + h.fireDelay(0.1f);
			if (corn >= pot()) m.fx("kafel.pelny", h, h.muzzle());
		} else if (corn > 0) {
			burst = corn; corn = 0; popped = 1; nextCorn = m.tick + 6;
			h.play("primary"); h.sound("kafel.primary", 1, 1.1f - burst * 0.012f); m.fx("kafel.salwa", h, h.muzzle(), h.look(), burst, 0);
		}
	}

	private void erupt() {
		for (popped += 0.9f * h.stats.attackSpeed; popped >= 1 && burst > 0; popped--) {
			burst--; Vec3 from = h.muzzle(), v = lob(from, h.aimPoint(14 * h.stats.range), 1.15 * h.stats.projectile, 0.045);
			v = v.add((m.random.nextGaussian()) * 0.055, m.random.nextGaussian() * 0.045, m.random.nextGaussian() * 0.055);
			m.projectile(h, "kafel.ziarno", from, v).radius(0.24).gravity(0.045).life(Math.round(17 * h.stats.range)).data(m.random.nextInt(360))
				.onUnit((p, hit) -> { combat.weapon(h, hit.unit(), KERNEL, "kafel.prazona", hit.at(), hit.weak()); keepFull(hit.unit()); }).spawn();
			if (burst % 3 == 0) h.sound("kafel.popcorn", 0.6f, 0.9f + m.random.nextFloat() * 0.3f);
		}
		if (burst == 0) popped = 0;
	}

	/** Start speed of a throw that comes down exactly at {@code to}. */
	private static Vec3 lob(Vec3 from, Vec3 to, double speed, double gravity) {
		Vec3 d = to.subtract(from); double t = Math.max(2, d.length() / speed);
		return d.scale(1 / t).add(0, gravity * (t + 1) / 2, 0);
	}

	// ---------------------------------------------------------------- bread

	private void throwLoaf() {
		loaves--; nextLoaf = m.tick + 10; h.noWeapon(9); h.play("secondary"); h.sound("kafel.secondary");
		Hero friend = h.aimAlly(18, 6);
		Vec3 to = friend != null && hungry(friend) && h.aimEnemy(18, 5) == null ? friend.center().add(friend.vel.x * 9, 0, friend.vel.z * 9) : h.aimPoint(18);
		h.afterUnlessStunned(4, () -> {
			Vec3 from = h.offset(0.75, 2.3, 0.8);
			m.projectile(h, "kafel.bochenek", from, lob(from, to, 1.2 * h.stats.projectile, 0.05)).radius(0.45).gravity(0.05).life(50).filter(this::hungry)
				.onTick(p -> { for (Hero a : h.allies()) if (!p.dead && hungry(a) && a.center().distanceToSqr(p.pos) < 3.2) { eat(a, p.pos); p.end(p.pos, 1); } })
				.onUnit((p, hit) -> { if (hit.unit() instanceof Hero o) eat(o, hit.at()); })
				.onBlock((p, b) -> lay(b.getLocation().add(new Vec3(b.getDirection().getStepX(), 0, b.getDirection().getStepZ()).scale(0.5)))).onExpire(p -> lay(p.pos)).spawn();
		});
	}

	/** Who takes a loaf: every enemy hero, and friends who are not at full health. Never the baker himself. */
	private boolean hungry(Unit u) { return u instanceof Hero o && o != h && o.alive() && (h.hostile(o) || h.ally(o) && o.hp < o.maxHp * 0.98f); }

	private void lay(Vec3 at) {
		m.zone(h, "kafel.kromka", m.ground(at.add(0, 0.3, 0)), 1.2f, 160).yaw(m.random.nextInt(360)).onTick(z -> {
			if (z.age < 5) return;
			for (Hero o : m.heroes) if (hungry(o) && Math.abs(o.pos.y - z.pos.y) < 1.6 && Math.hypot(o.pos.x - z.pos.x, o.pos.z - z.pos.z) < 0.8 + o.width / 2) { eat(o, z.pos.add(0, 0.4, 0)); z.end(); return; }
		}).spawn();
	}

	private void eat(Hero o, Vec3 at) {
		boolean foe = h.hostile(o); m.fx("kafel.chrup", o, at, Vec3.ZERO, foe ? 1 : 0, 0); m.sound("kafel.eat", o.center(), 1, 1);
		if (foe) { combat.heal(h, o, 15); feed(o); }
		else o.status.add(Status.Type.REGEN, "kafel.loaf" + crumbs++ % 3, LOAF_HEAL / 2 * h.stats.healDone, 41, h);
	}

	/** One more helping: slower and heavier each time, and the fourth puts them to sleep. */
	private void feed(Hero o) {
		if (o.status.marks(SLEPT) > 0 || o.status.has(Status.Type.INVULNERABLE)) return;
		int n = o.status.mark(FED, 1, 4, KEEP); Zone z = stomach(o);
		if (n >= 4) {
			if (z != null) z.end(); else o.status.clearMark(FED);
			o.status.mark(SLEPT, 1, 1, 200 + NAP); o.status.add(Status.Type.SLEEP, "kafel.nap", 1, NAP, h);
			if (o.status.has(Status.Type.SLEEP)) { m.sound("kafel.a2", o.center(), 1, 0.75f); m.zone(h, "kafel.drzemka", o.pos, 1, NAP).data(o.id, 0).onTick(q -> { if (!o.status.has(Status.Type.SLEEP)) q.end(); }).spawn(); }
		} else if (z != null) z.ticks = z.age + FED_TICKS;
		else { double[] ran = {0}; m.zone(h, "kafel.syty", o.pos, 1, FED_TICKS).data(o.id, n).onTick(q -> digest(q, o, ran)).onEnd(q -> { o.status.clearMark(FED); o.status.remove(Status.Type.SLOW, FED); }).spawn(); }
	}

	private Zone stomach(Unit o) { for (Zone z : m.zones()) if (!z.dead && z.kind.equals("kafel.syty") && z.a == o.id) return z; return null; }

	/** z.b = loaves left, with the part that was already run off taken away. */
	private void digest(Zone z, Hero o, double[] ran) {
		int n = o.status.marks(FED); if (!o.alive() || n == 0) { z.end(); return; }
		double step = Math.hypot(o.pos.x - o.prevPos.x, o.pos.z - o.prevPos.z); if (step < 1) ran[0] += step;
		if (ran[0] >= RUN_OFF) { ran[0] = 0; n = o.status.mark(FED, -1, 4, KEEP); if (n <= 0) { z.end(); return; } }
		float left = n - (int) (ran[0] / RUN_OFF * 4) / 4f;
		if (left != z.b) { z.b = left; z.moveTo(o.pos); }
		if (z.age % 5 == 0) { o.status.remove(Status.Type.SLOW, FED); o.status.add(Status.Type.SLOW, FED, 0.08f * n, 9, h); }
	}

	/** Popcorn on a full stomach: the helping lasts longer. */
	private void keepFull(Unit u) {
		if (u.status.marks(FED) == 0) return;
		Zone z = stomach(u); if (z != null && z.ticks - z.age < FED_TICKS - 10) { z.ticks = z.age + FED_TICKS; z.moveTo(u.pos); }
	}

	// ---------------------------------------------------------------- abilities

	@Override protected boolean cast(int slot) {
		return switch (slot) {
			case 0 -> smoke();
			case 1 -> invite();
			case 2 -> snap();
			default -> layTable();
		};
	}

	@Override protected boolean castWhileBusy(int slot) { return slot == 1; }

	private boolean smoke() {
		Vec3 to = h.aimGround(14); h.play("a1"); h.sound("kafel.a1"); h.noWeapon(13);
		h.afterUnlessStunned(9, () -> {
			Vec3 from = h.offset(-0.7, 3.2, -0.4), d = to.add(0, 1.2, 0).subtract(from); int t = (int) Math.max(8, Math.min(16, d.horizontalDistance() * 1.1)); double g = 0.07;
			m.fx("kafel.komin", h, from);
			m.projectile(h, "kafel.klab", from, new Vec3(d.x / t, d.y / t + g * (t + 1) / 2, d.z / t)).radius(0.4).gravity(g).life(t).filter(u -> false).onBlock((p, b) -> bloom(p.pos)).onExpire(p -> bloom(p.pos)).spawn();
		});
		return true;
	}

	private void bloom(Vec3 at) {
		Vec3 c = m.ground(at).add(0, 1, 0); m.sound("kafel.a1", c, 0.8f, 0.7f); int[] wind = {0};
		m.zone(h, "kafel.dym", c, 5, 110).opaque().onTick(z -> {
			if (m.director.windy() && m.arena.inZone("falochron", z.pos) && ++wind[0] > 25) { z.end(); return; }
			if (z.age % 5 != 0) return;
			for (Hero o : m.heroes) {
				if (!o.alive() || !niskowoda.core.Combat.touches(o, z.pos, z.radius)) continue;
				o.status.add(Status.Type.SMOKED, "kafel.dym", 1, 7, h);
				if (o.team == h.team) o.status.add(Status.Type.REGEN, "kafel.dym", 12 * h.stats.healDone, 7, h);
			}
		}).spawn();
	}

	/** The warm bench on top: the first friend near who jumps gets it. */
	private boolean invite() {
		boolean anybody = false; for (Hero a : h.allies()) anybody |= a.dist(h) < 14;
		if (!anybody || rider != null) { m.fxTo(h, "ui.deny", h, h.center(), Vec3.ZERO, 0, 0); return false; }
		inviteAt = m.tick; inviteUntil = m.tick + INVITE; h.abilities[1].active = true; h.play("a2"); h.sound("kafel.a2");
		sign = m.zone(h, "kafel.zaproszenie", h.pos, 7, INVITE).spawn();
		return true;
	}

	private void bench() {
		if (rider != null) { ride(); return; }
		if (inviteUntil == 0) return;
		if (m.tick >= inviteUntil) { closeBench(); h.abilities[1].refund(0.7f); return; }
		for (Hero a : h.allies()) if (a.dist(h) < 7 && !a.forced() && !a.status.stunned() && accepts(a)) { board(a); return; }
	}

	private boolean accepts(Hero a) {
		if (a.brain == null) return a.in.pressed(Input.JUMP);
		int waited = m.tick - inviteAt; return waited > 8 && (a.hp < a.maxHp * 0.8f || waited > 30 && m.random.nextInt(12) == 0);
	}

	private void board(Hero a) {
		inviteUntil = 0; if (sign != null) sign.end(); sign = null; rider = a; seatedAt = m.tick + 9; m.sound("kafel.a2", h.center(), 0.7f, 1.3f);
		Vec3 r = Unit.dir(h.yaw + 90, 0); a.in.consume(Input.JUMP);
		a.leap(h.pos.add(r.scale(SEAT.x)).add(h.lookFlat().scale(SEAT.z)).add(0, SEAT.y, 0), 9, 1.1, () -> { if (rider == a && h.alive()) { a.attach(h, SEAT, RIDE + 20, null); m.fx("kafel.siad", h, a.pos); h.sound("kafel.step", 1, 1.2f); } });
	}

	private void ride() {
		if (m.tick <= seatedAt + 1) { if (!rider.alive()) closeBench(); return; }
		boolean jump = rider.in.pressed(Input.JUMP) && rider.brain == null && m.tick > seatedAt + 6;
		if (rider.carrier == h && !jump && m.tick < seatedAt + RIDE) { if (m.tick % 5 == 0) rider.status.add(Status.Type.REGEN, "kafel.zapiecek", 30 * h.stats.healDone, 7, h); return; }
		Hero a = rider; boolean sat = a.carrier == h; closeBench(); if (!a.alive()) return;
		a.status.remove(Status.Type.SLOW); a.status.add(Status.Type.SLOW_IMMUNE, "kafel.zapiecek", 1, 60, h);
		if (sat) { a.detach(); a.launch(a.lookFlat().scale(0.38).add(0, 0.42, 0)); }
		m.fx("kafel.zeskok", a, a.pos);
	}

	private void closeBench() { rider = null; inviteUntil = 0; if (sign != null) sign.end(); sign = null; h.abilities[1].active = false; }

	/** Creak, then the oven door bites. */
	private boolean snap() {
		snapUntil = m.tick + 8; h.busy(15); corn = burst = 0; h.play("a3"); h.sound("kafel.creak");
		m.zone(h, "kafel.trzask.warn", h.pos.add(h.lookFlat().scale(1.7)), 2, 8).onTick(z -> { z.pos = h.pos.add(h.lookFlat().scale(1.7)); if (h.status.stunned()) z.end(); }).spawn();
		h.afterUnlessStunned(8, () -> {
			boolean bit = false;
			for (Unit u : combat.enemiesInCone(h, h.pos.add(0, 1.1, 0), h.lookFlat(), 3.4, 50)) {
				bit = true; combat.ability(h, u, SLAM, "kafel.trzask");
				if (u.alive()) u.status.add(Status.Type.ROOT, "kafel.trzask", 1, Math.min(30, 18 + 4 * u.status.marks(FED)), h);
			}
			m.fx("kafel.trzask", h, h.offset(0, 0.9, 1.3), h.lookFlat(), bit ? 1 : 0, 0); h.sound("kafel.clack", bit ? 1.3f : 0.9f, bit ? 0.9f : 1.15f);
		});
		return true;
	}

	// ---------------------------------------------------------------- the table

	/** Where the table ends up. {@code ground} gives the aimed spot for a maximal distance; whatever is too high for his guests (crates, roofs) is skipped by coming closer. */
	public static Vec3 tableSpot(DoubleFunction<Vec3> ground, double feet, float yaw) {
		Vec3 p = ground.apply(TABLE_RANGE); for (double r = TABLE_RANGE - 0.5; r > 2 && p.y > feet + 1.7; r -= 0.5) p = ground.apply(r); return Table.snap(p, yaw);
	}

	private boolean layTable() {
		float yaw = Math.round(h.yaw / 90) * 90f; Vec3 at = tableSpot(h::aimGround, h.pos.y, yaw);
		h.busy(18); h.hold(12); corn = burst = 0; h.play("ult"); h.sound("kafel.ult");
		m.zone(h, "kafel.stol.warn", at, 4.5f, 13).yaw(yaw).spawn();
		h.after(13, () -> {
			new Table(h, at, yaw).land();
			for (Hero o : combat.enemyHeroesIn(h, at.add(0, 0.5, 0), 2)) feed(o);
		});
		return true;
	}

	/** Called by the table every second and a half. */
	void serve(Vec3 at, float radius) {
		m.fx("kafel.danie", null, at, Vec3.ZERO, radius, 0);
		for (Hero o : combat.enemyHeroesIn(h, at, radius)) { m.fx("kafel.chrup", o, o.center(), Vec3.ZERO, 1, 0); feed(o); }
	}

	// ---------------------------------------------------------------- legs like a wardrobe

	/** No real dodge: he shoves himself a short way and whoever stands there gives way. */
	@Override protected boolean dodge() {
		h.play("dodge"); h.sound("kafel.step", 1.6f, 0.75f); m.fx("kafel.szur", h, h.pos);
		h.dash(h.in.move.lengthSqr() > 0.01 ? h.in.move : h.lookFlat(), 3.2, 9, 0.1f); shoveUntil = m.tick + 9; shoved.clear();
		return true;
	}

	private void shove() {
		for (Unit u : combat.enemiesIn(h, h.pos.add(0, 0.8, 0), 1.6)) if (u.kind != UnitKind.STRUCTURE && shoved.add(u)) { combat.ability(h, u, 15, "kafel.szur"); Hero.knock(u, h.pos, 2.2, 0.28); }
	}

	// ---------------------------------------------------------------- bot

	@Override public void think(Brain b) {
		b.wantRange = b.foe != null ? loaves > 0 ? 7 : 3.5 : 8;
		if (b.target == null) return;
		Hero foe = b.foe, hurt = b.hurtFriend(16, 0.75);
		int fed = foe == null ? 0 : foe.status.marks(FED);
		if (guest == null && loaves > 0 && m.tick >= nextLoaf && corn == 0) {
			if (hurt != null && !hurt.forced() && b.feels(3)) guest = hurt;
			else if (foe != null && b.sees && b.dist < 15 && foe.status.marks(SLEPT) == 0 && (fed > 0 || loaves > 1) && b.feels(fed > 0 ? 4 : 1)) guest = foe;
			guestUntil = m.tick + 16;
		}
		if (guest != null) {
			b.aimAt(guest, 1.2); boolean ready = b.onTarget(5);
			if (ready) b.press(Input.SECONDARY);
			if (ready || m.tick > guestUntil || !guest.alive()) guest = null;
			return;
		}
		b.aimAt(b.target, 1.15);
		boolean sleeping = foe != null && foe.status.has(Status.Type.SLEEP);
		if (corn < (b.dist < 5 ? 7 : pot()) || b.dist > 13 || !b.sees || sleeping) b.hold(Input.PRIMARY);
		if (b.can(1) && b.hurtFriend(6, 0.7) != null && b.feels(2)) b.cast(1);
		if (foe == null) return;
		if (b.can(2) && b.dist < 3 && !sleeping && b.feels(fed > 1 ? 6 : 2.5)) b.cast(2, foe);
		if (b.can(0) && b.sees && (b.dist > 8 && b.dist < 17 && b.hp() > 0.5 && b.feels(0.5) || b.hp() < 0.45 && b.dist < 12 && b.feels(1.5))) b.cast(0, b.hp() < 0.45 ? h.pos : h.pos.lerp(foe.pos, 0.6));
		if (b.can(3) && b.dist < 16) {
			boolean missing = false; for (Hero a : m.heroes) missing |= a.team == h.team && a.dead && a.respawnAt - m.tick > 130;
			if ((missing || b.foes(9).size() >= 2 && b.friends(9).size() >= 1 && b.hp() < 0.6) && b.feels(2)) b.cast(3, h.pos.add(foe.pos.subtract(h.pos).normalize().scale(3)));
		}
	}
}
