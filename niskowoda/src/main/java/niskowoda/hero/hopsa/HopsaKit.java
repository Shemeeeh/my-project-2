package niskowoda.hero.hopsa;

import java.util.HashMap;
import java.util.Map;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import niskowoda.bot.Brain;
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
 * Hopsa: one leg, always in the air. Landing is her reload, heads are her trampolines.
 * <pre>
 * aux[0] seeds in her cheeks   aux[1] bounce chain 0..5   aux[2] squat before a long leap 0..1
 * flags: 0 on her back with the foot up, 1 carried by the gust, 2 falling foot first
 * hud: 0 seeds, 1 wait for the stomp 0..1, 2 chain, 3 fuse of the chain 0..1, 4 squat 0..1
 * </pre>
 */
public final class HopsaKit extends Kit {
	public static final HeroDef DEF = HeroDef.of("hopsa").hp(560).speed(5.4f).body(0.8f, 1.9f).jump(1.75f).autoHop().step(1.05f)
		.shapes(HitShape.body(0, 1.5, 0.36), HitShape.sphere(0, 1.62, 0.18, 0.3, true))
		.muzzle(0.05, 1.55, 0.5).camera(1.1, 1.75, 4.3).range(18).lane(0).difficulty(2).roles("damage", "mobile").color(0x8FD3B6)
		.duet("a1", 15, AbilityDef.Aim.PRESS, 2, 2)
		.ability("a2", 13, AbilityDef.Aim.GROUND, 14, 3)
		.charged("a3", 12, 2, AbilityDef.Aim.PRESS, 20, 1)
		.ability("ult", 110, AbilityDef.Aim.GROUND, 30, 4);

	private static final int SEEDS = 5, HEAD_SEEDS = 8, CAP_SEEDS = 10, CHAIN = 5, FUSE = 20, SQUAT = 12, STOMP_WAIT = 50;
	private static final float SEED_DAMAGE = 10, STOMP = 35, HEAD_KICK = 30, CAP_KICK = 60;
	private static final double SKY = 34;

	private int seeds = SEEDS, nextStomp, umbrellaUntil, launchedAt;
	private float nextSeed;
	private boolean stomping;
	/** Bounces in a row; the fuse burns after a landing (0 = not lit). */
	private int chain, fuseEnds;
	/** Ticks spent in the squat before a long leap. */
	private int squat;
	private double lastRise;
	private Zone moon;
	/** Heads bounced on lately, so one touch counts once. */
	private final Map<Unit, Integer> bounced = new HashMap<>();
	/** Decisions of the bot: jump for heads until the next landing, squat for a long leap. */
	private boolean botHeads, botLeap;

	public HopsaKit(Hero h) { super(h); }

	@Override protected void onSpawn() { seeds = load(SEEDS); chain = fuseEnds = squat = 0; stomping = botLeap = false; endUmbrella(false); bounced.clear(); }

	@Override public int ammo() { return seeds; }
	@Override public int ammoMax() { return load(SEEDS); }
	@Override public float charge() { return squat / (float) SQUAT; }
	@Override public boolean freezeJump() { return h.in.held(Input.JUMP); }
	@Override protected float jumpMul() { return umbrella() || squat > 0 || wantsLeap() ? 0 : 1; }
	@Override protected float speedMul() { return (1 + 0.1f * chain) * (inGust() ? 1.3f : 1) * (squat > 0 ? 0.3f : 1); }
	@Override protected void beforeDeal(Dmg d) { d.amount *= 1 + 0.06f * chain; }

	private int load(int n) { return Math.round(n * h.stats.ammo); }
	private boolean umbrella() { return m.tick < umbrellaUntil; }
	/** Something keeps her foot on the ground. */
	private boolean held() { return h.rooted() || h.status.has(Status.Type.GROUNDED); }
	private boolean wantsLeap() { return h.player != null ? h.in.held(Input.JUMP) : botLeap; }
	/** The gust on the breakwater carries her further. */
	private boolean inGust() { return m.director.windy() && !h.onGround && h.pos.y > 72 && m.arena.inZone("falochron", h.pos); }

	@Override protected void tick() {
		if (fuseEnds > 0 && m.tick >= fuseEnds) chain = fuseEnds = 0;
		// she touches the ground for a single tick, which the server can miss: turning from falling to rising is a landing too
		if (!h.onGround && !h.forced() && lastRise < -0.12 && h.vel.y > 0.12 && m.tick - launchedAt > 6) onLand(-lastRise);
		lastRise = h.vel.y;
		if (!h.onGround && !h.forced() && h.vel.y < 0.02) tryHeads();
		squat();
		if (umbrella()) holdUmbrella(); else endUmbrella(true);
		h.flags = h.flags & 1 | (inGust() ? 2 : 0) | (stomping ? 4 : 0);
		h.aux[0] = seeds; h.aux[1] = chain; h.aux[2] = charge();
		hud[0] = seeds; hud[1] = Math.max(0, nextStomp - m.tick) * h.stats.attackSpeed / STOMP_WAIT; hud[2] = chain; hud[3] = fuseEnds > 0 ? (fuseEnds - m.tick) / (float) FUSE : 1; hud[4] = charge();
	}

	// ---------------------------------------------------------------- weapon

	@Override protected void weapon() {
		if (h.in.pressed(Input.SECONDARY) && !h.onGround && !stomping && m.tick >= nextStomp) { stomp(); return; }
		if (!h.in.held(Input.PRIMARY) || h.onGround || seeds <= 0 || m.tick < nextSeed) return;
		nextSeed = Math.max(nextSeed, m.tick) + 2.5f / h.stats.attackSpeed; seeds--; // 8 a second
		h.play("primary"); h.sound("hopsa.primary", 0.6f, 1.25f - Math.min(8, seeds) * 0.05f);
		Vec3 from = h.muzzle(), dir = h.aimDir(20).add((m.random.nextDouble() - 0.5) * 0.03, (m.random.nextDouble() - 0.5) * 0.03, (m.random.nextDouble() - 0.5) * 0.03).normalize();
		m.projectile(h, "hopsa.pestka", from, dir.scale(2.6)).radius(0.16).gravity(0.012).life(Math.round(8 * h.stats.range))
			.onUnit((p, hit) -> combat.weapon(h, hit.unit(), SEED_DAMAGE * (hit.at().distanceTo(from) > 12 ? 0.6f : 1), "hopsa.pestka", hit.at(), hit.weak())).spawn();
	}

	private void stomp() {
		nextStomp = m.tick + Math.round(STOMP_WAIT / h.stats.attackSpeed); Vec3 v = h.vel;
		h.play("secondary"); h.sound("hopsa.secondary"); h.launch(new Vec3(v.x * 0.4, 0.2, v.z * 0.4)); // knee to the chin, then down like a nail
		h.afterUnlessStunned(2, () -> { stomping = true; h.launch(new Vec3(v.x * 0.3, -1.6, v.z * 0.3)); });
	}

	private void splat(Vec3 at) {
		stomping = false;
		m.fx("hopsa.stomp", h, at, Vec3.ZERO, 2.2f, chain); h.sound("hopsa.impact");
		for (Unit u : combat.enemiesIn(h, at.add(0, 0.5, 0), 2.2)) combat.weapon(h, u, STOMP, "hopsa.plask", u.center(), false);
	}

	// ---------------------------------------------------------------- hopping

	@Override protected void onLand(double fallSpeed) {
		launchedAt = m.tick; botHeads = h.brain != null && m.random.nextFloat() < 0.35f + 0.28f * h.brain.skill;
		if (umbrella()) return;
		seeds = Math.max(seeds, load(SEEDS));
		if (chain > 0 && fuseEnds == 0) fuseEnds = m.tick + FUSE;
		h.sound("hopsa.step", 0.5f, 1); m.fx("hopsa.step", h, h.pos, Vec3.ZERO, (float) fallSpeed, 0);
		if (stomping) { splat(h.pos); up(2.6); }
	}

	private void up(double height) { launchedAt = m.tick; h.launch(new Vec3(h.vel.x, HeroDef.jumpPower(height), h.vel.z)); }

	/** Holding jump on the ground: squat, then one long leap. Letting go early gives a shorter one. */
	private void squat() {
		boolean can = h.onGround && !h.forced() && !held() && !h.isBusy();
		if (can && wantsLeap() && ++squat < SQUAT) return;
		if (can && squat > 0) {
			float share = squat / (float) SQUAT; double run = h.def.speed * h.stats.speed / 20 * (1 + 0.5 * share);
			launchedAt = m.tick; h.launch(h.in.move.scale(run).add(0, HeroDef.jumpPower(1.75 + 1.75 * share), 0));
			if (share > 0.4f) { h.play("bounce"); h.sound("hopsa.bounce", 0.9f, 0.75f); m.fx("hopsa.leap_off", h, h.pos, Vec3.ZERO, share, 0); }
			botLeap = false;
		}
		squat = 0;
	}

	/** Feet on somebody's head: hurt enemies, refill the cheeks, fly up. Close to a hostile head the fall bends towards it a little. */
	private void tryHeads() {
		bounced.values().removeIf(t -> t < m.tick);
		Vec3 pull = null; double best = 0.9;
		for (Unit u : m.units()) {
			if (!trampoline(u)) continue;
			double over = h.pos.y - u.pos.y - u.height; if (over < -0.75 || over > 2.4) continue;
			Vec3 to = new Vec3(u.pos.x - h.pos.x, 0, u.pos.z - h.pos.z); double off = to.length() - u.width / 2 - 0.6;
			if (off <= 0 && over < 0.35) { bounceOff(u); return; }
			if (off < best && (h.hostile(u) || u instanceof Deployable) && to.dot(h.in.move) > -0.2) { best = off; pull = to; }
		}
		if (pull != null && pull.lengthSqr() > 0.04) h.push(pull.normalize().scale(0.05));
	}

	private boolean trampoline(Unit u) {
		if (u == h || !u.alive() || bounced.containsKey(u)) return false;
		return switch (u.kind) { case HERO, MINION, NEUTRAL -> true; case DEPLOYABLE -> u instanceof Deployable d && d.owner == h && d.model.equals("hopsa_kapsel"); default -> false; };
	}

	private void bounceOff(Unit u) {
		Vec3 head = u.pos.add(0, u.height, 0); boolean step = u instanceof Deployable, foe = h.hostile(u), marked = foe && u.status.marks("hopsa.kapsel") > 0;
		bounced.put(u, m.tick + 12);
		if (stomping) splat(head);
		if (foe) combat.weapon(h, u, marked ? CAP_KICK : u.kind == UnitKind.HERO ? HEAD_KICK : HEAD_KICK * 1.4f, "hopsa.glowa", head, false);
		if (marked) dropCap(u);
		if (step) { ((Deployable) u).finish(); m.fx("hopsa.cap_off", h, head); }
		if (u.model.equals("tarczak")) m.sound("dzwon.trafienie", head, 0.4f, 1.9f);
		seeds = Math.max(seeds, load(step || marked ? CAP_SEEDS : u.kind == UnitKind.HERO ? HEAD_SEEDS : SEEDS));
		chain = Math.min(CHAIN, chain + 1); fuseEnds = 0;
		h.play("bounce"); h.sound("hopsa.bounce", 1, 0.85f + chain * 0.1f); m.fx("hopsa.bounce", h, head, Vec3.ZERO, chain, u.id);
		up(2.4);
	}

	// ---------------------------------------------------------------- abilities

	@Override protected boolean cast(int slot) {
		if (slot == 1 && held()) return false;
		switch (slot) { case 0 -> umbrellaUp(); case 1 -> peekLeap(); case 2 -> cap(); default -> openMoon(); }
		return true;
	}

	// 1: on her back, the foot is an umbrella for everybody near and a catapult for a partner

	private void umbrellaUp() {
		umbrellaUntil = m.tick + 40; h.flags |= 1; h.hold(40); h.busy(40); h.abilities[0].active = true; stomping = false;
		h.play("a1"); h.sound("hopsa.a1"); h.launch(new Vec3(0, -0.6, 0));
	}

	private void holdUmbrella() {
		if (m.tick < umbrellaUntil - 34) return;
		if (h.in.pressed(Input.A1)) { endUmbrella(true); return; }
		for (Hero a : combat.allyHeroesIn(h, h.pos.add(0, 1, 0), 2.2, false)) {
			a.status.add(Status.Type.RESIST, "hopsa.parasol", 0.6f, 4, h);
			if (a.pos.y > h.pos.y + 0.55 && a.vel.y < 0.05 && !a.forced() && a.dist(h) < 1.7) { kick(a, a.lookFlat()); return; }
		}
		if (m.tick % 5 == 0) inviteBot();
	}

	/** A bot partner whose enemy is out of reach hops on the foot by itself; people have to jump. */
	private void inviteBot() {
		for (Hero a : combat.allyHeroesIn(h, h.pos, 4, false)) {
			Hero foe = a.brain == null ? null : a.brain.foe; if (foe == null || a.forced() || a.isBusy() || a.rooted() || a.brain.hp() < 0.5f || a.dist(foe) < 7 || a.dist(foe) > 18) continue;
			Vec3 dir = foe.pos.subtract(h.pos).multiply(1, 0, 1).normalize(); if (!m.nav.safe(m.ground(h.pos.add(dir.scale(13)).add(0, 3, 0)))) continue;
			a.leap(h.pos.add(0, 1.2, 0), 8, 1, () -> { if (umbrella()) kick(a, dir); }); return;
		}
	}

	private void kick(Hero a, Vec3 dir) {
		Vec3 from = a.pos;
		h.play("a1_end"); h.sound("hopsa.bounce", 1.2f, 0.7f); m.fx("hopsa.kick", a, from, dir, 0, 0);
		a.path(22, i -> { double t = (i + 1) / 22.0; return from.add(dir.scale(12 * t)).add(0, 8 * (1 - (1 - t) * (1 - t)), 0); }, 0.6f, null);
		a.status.add(Status.Type.HASTE, "hopsa.kick", 0.2f, 60, h);
		endUmbrella(false);
	}

	private void endUmbrella(boolean hop) {
		if ((h.flags & 1) == 0) return;
		h.flags &= ~1; umbrellaUntil = 0; h.abilities[0].active = false; h.free();
		if (hop && h.alive()) { h.play("a1_end"); up(1.6); seeds = Math.max(seeds, load(SEEDS)); }
	}

	/** Nothing gets through from above, 40 % from the front, everything from the sides and the back. */
	@Override protected void beforeHurt(Dmg d) {
		if (!umbrella() || d.src == null || d.type == Dmg.Type.TRUE || d.type == Dmg.Type.DOT) return;
		Vec3 to = d.src.center().subtract(h.pos).normalize();
		boolean above = to.y > 0.6, front = new Vec3(to.x, 0, to.z).normalize().dot(h.lookFlat()) > 0.35;
		if (!above && !front) return;
		d.amount = above ? 0 : d.amount * 0.4f; m.fx("hopsa.block", h, h.pos, to, above ? 1 : 0, 0);
	}

	@Override protected void onStunned() { endUmbrella(false); squat = chain = fuseEnds = 0; stomping = botLeap = false; }
	@Override protected void onDeath() { onStunned(); }

	// 2: a long leap, then a look into the nearest enemy's pockets

	private void peekLeap() {
		Vec3 to = h.aimGround(14); double len = to.distanceTo(h.pos); int t = (int) Math.clamp(6 + len, 8, 20);
		h.busy(t); h.play("a2", 20f / t); h.sound("hopsa.a2"); m.zone(h, "hopsa.leap", to, 3, t).spawn();
		h.leap(to, t, 1.2 + len * 0.16, () -> {
			seeds = Math.max(seeds, load(SEEDS)); m.fx("hopsa.land", h, h.pos, Vec3.ZERO, 3, 0); h.sound("hopsa.step", 1, 0.8f);
			Hero foe = h.pos.distanceTo(to) < 6 ? combat.nearestEnemyHero(h, to.add(0, 1, 0), 3.4) : null; // her own screen is a few ticks behind, so the place counts, not she if (foe != null) { h.play("a2_end"); peek(foe); }
		});
	}

	private void peek(Hero foe) {
		foe.status.add(Status.Type.REVEAL, "hopsa.peek", 1, 120, h); foe.status.add(Status.Type.VULNERABLE, "hopsa.peek", 0.1f, 120, h);
		m.fx("hopsa.peek", foe, foe.center()); h.sound("hopsa.emote", 0.6f, 1.3f);
		m.zone(h, "hopsa.pocket", foe.pos, 1, 120).data(foe.id, cooldowns(foe)).onTick(z -> {
			if (!foe.alive()) z.end(); else if (z.age % 10 == 0) { z.b = cooldowns(foe); m.sendZone(z); }
		}).spawn();
	}

	/** What is left of the four cooldowns, 6 bits each: 0 = ready, 63 = just used. */
	private static float cooldowns(Hero foe) {
		int all = 0; for (int i = 0; i < 4; i++) all |= (foe.abilities[i].ready() ? 0 : Math.clamp(Math.round(foe.abilities[i].left() * 63), 1, 63)) << i * 6;
		return all;
	}

	// 3: a shiny bottle cap, on a head a better trampoline, on a wall a step

	private void cap() {
		h.play("a3", 1.3f); h.afterUnlessStunned(4, this::flick); // the ears let go
	}

	private void flick() {
		h.sound("hopsa.a3");
		m.projectile(h, "hopsa.kapsel", h.muzzle(), h.aimDir(20).scale(1.7)).radius(0.3).gravity(0.02).life(16)
			.onUnit((p, hit) -> { combat.ability(h, hit.unit(), 20, "hopsa.kapsel"); if (hit.unit().kind == UnitKind.HERO || hit.unit().isBoss()) wear(hit.unit()); })
			.onBlock((p, b) -> { Vec3 n = new Vec3(b.getDirection().getStepX(), b.getDirection().getStepY(), b.getDirection().getStepZ()); new Deployable(h, "hopsa_kapsel", b.getLocation().add(n.scale(0.35)), 1, 160).size(0.9, 0.15).ghost().spawn(); m.sound("hopsa.impact", p.pos, 0.5f, 1.7f); }).spawn();
	}

	private void wear(Unit u) {
		if (!u.alive()) return;
		u.status.mark("hopsa.kapsel", 1, 1, 120);
		m.zone(h, "hopsa.cap_worn", u.pos, 1, 120).data(u.id, 0).onTick(z -> {
			if (!u.alive() || u.status.marks("hopsa.kapsel") == 0) { z.end(); return; }
			boolean ducks = u instanceof Hero t && t.in.held(Input.SNEAK);
			if (ducks != z.b > 0) { z.b = ducks ? 1 : 0; m.sendZone(z); }
			if (!ducks) u.status.clearMark("hopsa.crouch"); else if (u.status.mark("hopsa.crouch", 1, 12, 4) >= 12) dropCap(u);
		}).spawn();
	}

	private void dropCap(Unit u) { u.status.clearMark("hopsa.kapsel"); u.status.clearMark("hopsa.crouch"); m.fx("hopsa.cap_off", u, u.pos.add(0, u.height, 0)); }

	// ultimate: up to the moon, a headbutt, down with a piece of it. 1.7 s in all, the shadow shows where from the start

	private void openMoon() {
		int crouch = 7, up = 14, hang = 10, down = 10, all = up + hang + down; Vec3 from = h.pos, to = h.aimGround(30); double roof = headroom(from), over = headroom(to);
		stomping = false; h.busy(all + 6); h.play("ult", 0.85f); h.sound("hopsa.ult"); h.status.add(Status.Type.UNSTOPPABLE, "hopsa.ult", 1, all);
		m.fx("hopsa.ult_up", h, from, Vec3.ZERO, (float) SKY, 0); m.zone(h, "hopsa.shadow", to, 4, all).spawn();
		h.path(up, i -> { double t = Math.max(0, i + 1.0 - crouch) / (up - crouch); return from.add(0, roof * t * (1.1 - 0.1 * t), 0); }, 0, null); // no step above 6 blocks: her own client would drop the path
		h.after(up, () -> {
			h.status.add(Status.Type.INVULNERABLE, "hopsa.ult", 1, hang + down); m.fx("hopsa.moon_hit", h, from.add(0, SKY + 1.9, 0)); m.sound("hopsa.ult_end", to, 2, 0.6f);
			m.zone(h, "hopsa.bite", from, 1, 1 << 20).spawn(); // stays for the whole match, also for people who join later
			if (roof < SKY || over < SKY) h.teleport(to.add(0, over, 0)); // under a roof the way over the sky is cut short
			h.play("ult_loop"); Vec3 top = h.pos, end = to.add(0, over, 0);
			h.path(hang + down, i -> { if (i >= hang) { double f = (i - hang + 1.0) / down; return to.add(0, over * (1 - f * (0.4 + 0.6 * f)), 0); } double t = (i + 1.0) / hang; return top.lerp(end, t * t * (3 - 2 * t)); }, 0, () -> moonLands(to));
		});
	}

	private double headroom(Vec3 p) { BlockHitResult b = combat.clip(p.add(0, 0.5, 0), p.add(0, SKY + 2.5, 0)); return b == null ? SKY : Math.max(0, b.getLocation().y - p.y - 2.1); }

	private void moonLands(Vec3 at) {
		h.play("ult_end"); h.sound("hopsa.ult_end", 2, 1); m.fx("hopsa.moon_land", h, at, Vec3.ZERO, 4, 0); seeds = load(CAP_SEEDS);
		combat.blast(h, at.add(0, 0.6, 0), 4, 150, 0.6f, "hopsa.ksiezyc", u -> { if (u.kind != UnitKind.STRUCTURE) Hero.knock(u, at, 1.5, 0.45); });
		if (moon != null) moon.end();
		moon = m.zone(h, "hopsa.moon", at, 5.5f, 120).yaw(h.yaw).gravity(0.42f).spawn();
		h.after(8, () -> { if (h.pos.distanceTo(at) > 9) h.teleport(at); }); // something solid was in her way
	}

	// ---------------------------------------------------------------- bot

	@Override public void think(Brain b) {
		Unit t = b.target; Hero foe = b.foe; boolean run = b.goal == Brain.Goal.RETREAT, air = !h.onGround;
		b.wantRange = seeds > 0 ? 6 : 3; b.aimAt(t, 2.6);
		if (seeds > 0 && b.dist < 15 && b.sees && air) b.hold(Input.PRIMARY);
		if (run) { if (b.can(1) && b.dist < 9 && b.feels(2)) away(b); if (b.can(0) && b.hp() > 0.1f && m.tick - h.lastHurtTick < 10 && b.dist > 4 && b.feels(1)) b.cast(0, t); return; }
		Unit head = botHeads ? head(b) : null;
		if (head != null) b.moveOverride = head.pos.add(head.vel.multiply(5, 0, 5));
		boolean below = air && h.vel.y < 0.05 && t.kind != UnitKind.STRUCTURE && h.pos.subtract(t.pos).horizontalDistance() < 2 && h.pos.y > t.pos.y + 0.8;
		if (air && (below && b.feels(5) || seeds == 0 && h.vel.y < 0.05 && b.feels(8))) b.press(Input.SECONDARY);
		if (foe == null) return;
		if (h.onGround && b.dist > 6 && b.dist < 11 && b.sees && b.feels(3)) botLeap = true;
		if (b.can(1) && b.dist > 6 && b.dist < 14 && Brain.hp(foe) < 0.75f && b.hp() > 0.4f && b.feels(1.2)) b.cast(1, foe.pos);
		if (b.can(2) && b.sees && b.dist < 14 && foe.status.marks("hopsa.kapsel") == 0 && b.feels(0.9)) b.cast(2, foe);
		// the umbrella: a ride for a friend whose enemy is out of reach, or cover while hurt
		boolean ride = false; for (Hero a : b.friends(4)) if (Brain.hp(a) > 0.5f && a.dist(foe) > 7 && a.dist(foe) < 18) ride = true;
		if (b.can(0) && b.sees && (ride && b.feels(1.2) || b.hp() < 0.55f && b.dist > 4 && m.tick - h.lastHurtTick < 10 && b.feels(2))) b.cast(0, foe);
		int crowd = combat.enemyHeroesIn(h, foe.pos, 4).size();
		if (b.can(3) && b.dist < 28 && (crowd >= 2 || Brain.hp(foe) < 0.45f && b.dist > 5) && b.feels(0.9)) b.cast(3, foe.pos);
	}

	/** The head to jump for: the enemy hero if near, else the next creature of the lane. */
	private Unit head(Brain b) {
		if (b.foe != null && b.dist < 7 && !(b.foe.height > 2.4f && h.onGround)) return b.foe;
		Unit best = null; double bd = 5; for (Unit u : combat.enemiesIn(h, h.pos, 5)) if (u.kind == UnitKind.MINION && trampoline(u) && u.dist(h) < bd) { bd = u.dist(h); best = u; }
		return best;
	}

	private void away(Brain b) {
		Vec3 dir = h.pos.subtract(b.target.pos).multiply(1, 0, 1).normalize(), to = m.ground(h.pos.add(dir.scale(12)).add(0, 2, 0)); if (m.nav.safe(to)) b.cast(1, to);
	}
}
