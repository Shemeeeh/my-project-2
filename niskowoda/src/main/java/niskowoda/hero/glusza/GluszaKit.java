package niskowoda.hero.glusza;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import net.minecraft.world.phys.Vec3;
import niskowoda.bot.Brain;
import niskowoda.core.Combat;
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
 * Glusza: a drowned bell on stilts that hunts looks. Nobody looking at her = fast, hidden, and the first hit is worse.
 * flags: 1 = the bell is away, 2 = leaping, 4 = nobody looks. hud[0] = number of watchers, [1] = 0..1 how well hidden (1 = unseen), [2..4] = ids of the nearest watchers,
 * [5] = hits in a row on one target (0..2), [6] = share of the beat's cooldown left, [7] = 1 when the next hit is an ambush.
 */
public final class GluszaKit extends Kit {
	public static final HeroDef DEF = HeroDef.of("glusza").hp(700).speed(5.3f).body(0.9f, 2.7f).jump(1.4f).step(1.3f)
		.shapes(HitShape.body(0, 2.2, 0.34), HitShape.sphere(0, 2.3, 0.1, 0.6, false), HitShape.sphere(0, 2.1, 0.42, 0.3, true))
		.muzzle(0, 1.95, 0.55).camera(1.2, 2.5, 4.4).range(11).lane(1).difficulty(3).roles("hunter", "damage").color(0x61947F)
		.ability("a1", 16, AbilityDef.Aim.GROUND, 20, 7)
		.duet("a2", 17, AbilityDef.Aim.GROUND, 14, 1.8f)
		.ability("a3", 14, AbilityDef.Aim.GROUND, 12, 1)
		.ability("ult", 125, AbilityDef.Aim.PRESS, 30, 30);

	private static final List<HitShape> HEADLESS = List.of(HitShape.body(0, 2.3, 0.34));
	private static final double LOOK = Math.cos(Math.toRadians(30)), SIGHT = 40, NIGHT = 30, NIGHT_SIGHT = 9;
	private static final int HIDE = 12, TEAR = 7, FALL = 14, TRAP = 30, FLY_BACK = 10, TOLL = 40, RISE = 22;
	/** The sound of a toll begins with a breath of this many ticks. */
	private static final int BREATH = 7;
	private static final float LASH = 48, AMBUSH = 45;

	private final List<Hero> watchers = new ArrayList<>();
	private int aloneSince, exposedUntil, lastHidden, nextLash, nextBeat, bellBackAt;
	private boolean hidden, headless, leaptUnseen;
	private Unit licked;
	private Zone night;

	public GluszaKit(Hero h) { super(h); }

	@Override protected void onSpawn() { watchers.clear(); aloneSince = m.tick; exposedUntil = 0; lastHidden = -99; hidden = false; licked = null; h.flags = 0; bellBack(); }
	@Override protected void onDeath() { bellBack(); hidden = false; h.flags = 0; h.abilities[3].active = false; if (night != null) night.end(); }

	@Override protected float speedMul() { return hidden ? headless ? 1.4f : 1.3f : headless ? 1.25f : 1; }
	@Override protected float cooldownMul(int slot) { return slot == 2 && leaptUnseen ? 0.5f : 1; }
	@Override protected boolean castWhileBusy(int slot) { return slot == 2 && headless; }

	@Override protected void tick() {
		if (m.tick % 2 == 0) lookForEyes();
		if (!watchers.isEmpty() || m.tick < exposedUntil || h.status.has(Status.Type.REVEAL)) aloneSince = m.tick;
		hidden = m.tick - aloneSince >= HIDE;
		if (hidden) { lastHidden = m.tick; h.flags |= 4; } else h.flags &= ~4;
		if (!h.forced()) h.flags &= ~2;
		if (hidden && m.combat.nearestEnemyHero(h, h.pos, 60) != null) h.status.add(Status.Type.UNSEEN, "glusza.nikt", 1, 3, h); else h.status.remove(Status.Type.UNSEEN, "glusza.nikt");
		if (headless) { h.busy(2); if (bellBackAt > 0 && m.tick >= bellBackAt) { bellBack(); h.play("land"); } }
		hud[0] = watchers.size(); hud[1] = Math.min(1, (m.tick - aloneSince) / (float) HIDE);
		for (int i = 0; i < 3; i++) hud[2 + i] = i < watchers.size() ? watchers.get(i).id : 0;
		hud[5] = licked == null || !licked.alive() ? 0 : licked.status.marks(chain()); hud[6] = Math.max(0, nextBeat - m.tick) / 160f; hud[7] = ambush() ? 1 : 0;
	}

	// ---------------------------------------------------------------- looks

	/** Everybody who has her inside a 60 degree cone, 40 blocks, with a free line. */
	private void lookForEyes() {
		watchers.clear(); if (h.status.has(Status.Type.SMOKED)) return; Vec3 bell = h.pos.add(0, 2.2, 0);
		for (Hero o : m.heroes) {
			if (!o.alive() || !o.team.enemyOf(h.team) || o.status.has(Status.Type.TRAPPED) || o.status.has(Status.Type.SMOKED)) continue;
			Vec3 eye = o.eye(), to = bell.subtract(eye); double d = to.length(); int dark = o.status.marks("sight");
			if (d > (dark > 0 ? dark : SIGHT) || to.dot(o.look()) < d * (d < 2.5 ? 0.2 : LOOK)) continue;
			if (combat.sees(eye, bell) || combat.sees(eye, h.center())) watchers.add(o);
		}
		watchers.sort(Comparator.comparingDouble(o -> o.dist(h)));
	}

	/** A strike that began unseen still counts when somebody turns round at the last moment. */
	private boolean ambush() { return m.tick - lastHidden <= 10; }

	private void expose(int ticks) { exposedUntil = Math.max(exposedUntil, m.tick + ticks); }

	@Override protected void beforeDeal(Dmg d) {
		if (!(d.dst instanceof Hero v) || d.type != Dmg.Type.WEAPON && d.type != Dmg.Type.ABILITY || !ambush()) return;
		lastHidden = -99; expose(50); d.amount += AMBUSH * h.stats.weapon;
		v.status.add(Status.Type.SLOW, "glusza.nikt", 0.3f, 20, h); m.fx("glusza.zza_plecow", v, v.center(), v.center().subtract(h.center()).normalize(), 0, 0); h.sound("glusza.emote", 0.7f, 0.7f);
	}

	// ---------------------------------------------------------------- weapon

	private String chain() { return "glusza.serce" + h.id; }

	@Override protected void weapon() {
		if (h.in.pressed(Input.SECONDARY) && m.tick >= nextBeat) { beat(); return; }
		if (!h.in.held(Input.PRIMARY) || m.tick < nextLash) return;
		nextLash = m.tick + h.fireDelay(0.7f); h.play("primary", h.stats.attackSpeed); h.sound("glusza.primary", 0.8f, 1); h.afterUnlessStunned(1, this::lash);
	}

	/** The tongue needs two ticks to get there, so the hit lands with it. */
	private void lash() {
		if (headless) return;
		Combat.RayResult r = combat.shoot(h, 11 * h.stats.range, 0.3, 0, h::hostile); Combat.Hit hit = r.first(); expose(24);
		m.fx("glusza.jezyk", h, r.end(), Vec3.ZERO, hit != null ? hit.unit().id : 0, r.hitBlock() ? 1 : 0);
		if (hit != null) h.after(2, () -> bite(hit));
	}

	private void bite(Combat.Hit hit) {
		Unit u = hit.unit(); if (!u.alive()) return;
		combat.weapon(h, u, LASH, "glusza.serce", hit.at(), hit.weak()); h.sound("glusza.impact", 0.8f, 1); licked = u;
		int n = u.status.mark(chain(), 1, 3, 90); m.fx("glusza.trafienie", u, hit.at(), Vec3.ZERO, n, 0); if (n < 3) return;
		u.status.clearMark(chain()); Vec3 to = h.pos.subtract(u.pos).multiply(1, 0, 1); if (to.lengthSqr() < 1.5) return;
		u.push(to.normalize().scale(0.38).add(0, 0.16, 0));
	}

	/** One beat of the bell that nobody hears and everybody feels. */
	private void beat() {
		nextBeat = m.tick + Math.round(160 * (1 - Math.min(0.4f, h.stats.cdr))); h.noWeapon(12); expose(30); h.play("secondary");
		h.afterUnlessStunned(6, () -> {
			h.sound("glusza.secondary"); Vec3 at = h.center(); float r = 12 * h.stats.range; m.fx("glusza.bicie", h, h.pos, Vec3.ZERO, r, 0); Set<Unit> felt = new HashSet<>();
			h.repeat(1, 1, 8, i -> {
				for (Unit u : combat.enemiesIn(h, at, r * (i + 1) / 8)) if (felt.add(u) && combat.sees(at, u.center())) { combat.weapon(h, u, 25, "glusza.bicie", u.center(), false); u.status.add(Status.Type.REVEAL, "glusza.bicie", 1, 60, h); m.fx("glusza.poczul", u, u.center()); }
			});
		});
	}

	// ---------------------------------------------------------------- abilities

	@Override protected boolean cast(int slot) {
		return switch (slot) {
			case 0 -> silence();
			case 1 -> throwBell();
			case 2 -> leap();
			default -> threeTolls();
		};
	}

	/** Nothing is heard inside, and using an ability there hurts. */
	private boolean silence() {
		Vec3 at = h.aimGround(20); h.play("a1"); h.busy(8); h.sound("glusza.a1"); Map<Hero, int[]> before = new HashMap<>(); float r = DEF.abilities.get(0).size();
		h.afterUnlessStunned(4, () -> m.zone(h, "glusza.cisza", at, r, 100).onTick(z -> {
			for (Hero o : m.heroes) {
				if (!h.hostile(o) || !Combat.touches(o, at, r)) { before.remove(o); continue; }
				o.status.add(Status.Type.MUFFLED, "glusza.cisza", 1, 4, h); int[] now = new int[4]; for (int i = 0; i < 4; i++) now[i] = o.abilities[i].charges; int[] was = before.put(o, now); if (was == null) continue;
				for (int i = 0; i < 4; i++) if (now[i] < was[i]) { m.fx("glusza.kara", o, o.pos); m.sound("glusza.impact", o.center(), 1, 0.6f); combat.ability(h, o, 40, "glusza.cisza"); }
			}
		}).spawn());
		return true;
	}

	private boolean throwBell() {
		Vec3 to = h.aimGround(14); h.play("a2", 1.17f); h.busy(TEAR + 2); h.sound("glusza.a2");
		h.afterUnlessStunned(TEAR, () -> {
			headless = true; bellBackAt = 0; h.flags |= 1; h.shapes = HEADLESS; h.abilities[1].active = true;
			m.fx("glusza.rzut", h, to, Vec3.ZERO, FALL, 0); m.zone(h, "glusza.dzwon.warn", to, DEF.abilities.get(1).size(), FALL).onTick(z -> { if (z.age == FALL - BREATH) m.sound("glusza.toll", to, 0.8f, 1.1f); }).onEnd(z -> cover(to)).spawn();
		});
		return true;
	}

	/** The bell comes down over everybody there: a cage for enemies, a shelter for friends. */
	private void cover(Vec3 at) {
		float r = DEF.abilities.get(1).size(); Vec3 mid = at.add(0, 1, 0); m.sound("glusza.impact", at, 1.4f, 0.5f); boolean caught = false;
		for (Unit u : combat.enemiesIn(h, mid, r)) {
			combat.ability(h, u, 70, "glusza.dzwon"); if (!u.alive() || u.isBoss() || u.kind == UnitKind.STRUCTURE || u.status.has(Status.Type.UNSTOPPABLE) || u.status.has(Status.Type.INVULNERABLE)) continue;
			u.status.add(Status.Type.STUN, "glusza.dzwon", 1, TRAP, h); u.status.add(Status.Type.TRAPPED, "glusza.dzwon", 1, TRAP, h); caught |= u instanceof Hero;
		}
		boolean friend = !combat.allyHeroesIn(h, mid, r, false).isEmpty();
		m.zone(h, "glusza.dzwon", at, r, caught || friend ? TRAP : 8).data(caught ? 1 : 0, friend ? 1 : 0)
			.onTick(z -> { for (Hero a : combat.allyHeroesIn(h, mid, r, false)) a.status.add(Status.Type.INVULNERABLE, "glusza.dzwon", 1, 3, h); })
			.onEnd(z -> { if (h.alive() && headless) { bellBackAt = m.tick + FLY_BACK; m.fx("glusza.powrot", h, at, Vec3.ZERO, FLY_BACK, 0); } }).spawn();
	}

	private void bellBack() { headless = false; bellBackAt = 0; h.flags &= ~1; h.shapes = DEF.shapes; h.abilities[1].active = false; }

	private boolean leap() {
		Vec3 to = h.aimGround(12); double len = to.distanceTo(h.pos); int t = (int) Math.max(8, Math.min(14, 6 + len * 0.7)); leaptUnseen = hidden;
		h.busy(t + 3); h.hold(3); h.play("a3"); h.sound("glusza.a3", hidden ? 0.25f : 0.8f, 1); m.zone(h, "glusza.ladowanie", to, 1, t + 3).data(hidden ? 1 : 0, 0).spawn();
		h.afterUnlessStunned(3, () -> { h.flags |= 2; m.fx("glusza.skok", h, h.pos, Vec3.ZERO, t, leaptUnseen ? 1 : 0); h.leap(to, t, 0.9 + len * 0.13, () -> m.fx("glusza.laduje", h, h.pos)); });
		return true;
	}

	/** She rises, strikes, and it is night for six seconds with three more tolls; whoever looks towards her on a toll freezes. */
	private boolean threeTolls() {
		h.play("ult", 16f / RISE); h.busy(RISE); h.hold(RISE); h.sound("glusza.ult", 1.6f, 1.36f); h.status.add(Status.Type.UNSTOPPABLE, "glusza.noc", 1, RISE); h.abilities[3].active = true;
		m.fx("glusza.wstaje", h, h.pos, Vec3.ZERO, RISE, 0); h.after(RISE, this::nightFalls);
		return true;
	}

	private void nightFalls() {
		h.play("ult_loop"); m.fx("glusza.uderzenie", h, h.pos); h.status.add(Status.Type.EMPOWER, "glusza.noc", 0.2f, 3 * TOLL, h);
		night = m.zone(h, "glusza.noc", h.pos, (float) NIGHT, 3 * TOLL + 4).data(TOLL, 0).onTick(z -> {
			z.pos = h.pos; List<Hero> in = combat.enemyHeroesIn(h, h.pos, NIGHT); int age = z.age + 1; if (age > 3 * TOLL) return;
			for (Hero o : in) o.status.mark("sight", (int) NIGHT_SIGHT, (int) NIGHT_SIGHT, 6);
			if (age % TOLL == TOLL - 9) for (Hero o : in) if (o.brain != null && m.random.nextFloat() < 0.25f + 0.3f * o.brain.skill) o.brain.avert(h.center(), 13);
			if (age % TOLL == TOLL - BREATH) m.sound("glusza.toll", h.center(), 2, 1);
			if (age % TOLL == TOLL - 6 && !h.isBusy() && h.vel.horizontalDistance() > 0.05) h.play("secondary");
			if (age % TOLL == 0) toll(in);
		}).onEnd(z -> { h.abilities[3].active = false; h.sound("glusza.ult_end", 1.3f, 1); }).spawn();
	}

	private void toll(List<Hero> in) {
		if (!h.isBusy() && h.vel.horizontalDistance() <= 0.05) h.play("ult_loop"); m.fx("glusza.uderzenie", h, h.pos); Vec3 bell = h.pos.add(0, 2.2, 0);
		for (Hero o : in) {
			Vec3 to = bell.subtract(o.eye()); if (to.dot(o.look()) < to.length() * LOOK) continue;
			o.status.add(Status.Type.FROZEN, "glusza.uderzenie", 1, 16, h); if (o.status.has(Status.Type.FROZEN, "glusza.uderzenie")) m.fx("glusza.zastygl", o, o.pos, Vec3.ZERO, 16, 0);
		}
	}

	// ---------------------------------------------------------------- bot: walks round into the back of her prey, strikes, lets go, comes again

	@Override public void think(Brain b) {
		b.wantRange = headless ? 13 : 7; if (b.target == null) return;
		b.aimAt(b.target, 0); boolean near = b.dist < 10.4 * h.stats.range && b.sees && !headless;
		if (!(b.target instanceof Hero foe)) { if (near && b.onTarget(9)) b.hold(Input.PRIMARY); if (nextBeat <= m.tick && b.enemies(9).size() >= 3 && b.feels(1.5)) b.press(Input.SECONDARY); return; }
		boolean looks = watchers.contains(foe); Vec3 back = foe.pos.subtract(foe.lookFlat().scale(4));
		if (!looks && b.dist > 4 && b.dist < 26 && m.nav.safe(back)) b.moveOverride = back;
		if (near && b.onTarget(8) && (!hidden || b.dist < 8)) b.hold(Input.PRIMARY);
		if (b.dist < 10 && nextBeat <= m.tick && !hidden && b.feels(1.2)) b.press(Input.SECONDARY);
		List<Hero> foes = b.foes(20); Hero friend = b.hurtFriend(13, 0.4);
		if (b.can(1) && friend != null && !combat.enemyHeroesIn(h, friend.pos, 9).isEmpty() && b.feels(3)) b.cast(1, friend.pos.add(friend.vel.multiply(16, 0, 16)));
		if (b.can(1) && b.dist < 14 && b.sees && b.feels(0.8)) b.cast(1, foe.pos.add(foe.vel.multiply(14, 0, 14)));
		if (b.can(2) && b.hp() < 0.3 && b.dist < 9 && b.feels(3)) b.cast(2, h.pos.add(h.pos.subtract(foe.pos).multiply(1, 0, 1).normalize().scale(11)));
		if (b.can(2) && b.hp() > 0.4 && !looks && b.dist > 6 && b.dist < 14 && b.feels(1.6)) b.cast(2, foe.pos.subtract(foe.lookFlat().scale(2.5)));
		if (b.can(0) && b.dist < 19 && (foes.size() > 1 || Brain.hp(foe) < 0.6) && b.feels(0.7)) b.cast(0, foe.pos);
		if (b.can(3) && b.dist < 18 && (foes.size() > 1 || Brain.hp(foe) < 0.6) && b.feels(0.9)) b.cast(3);
	}
}
