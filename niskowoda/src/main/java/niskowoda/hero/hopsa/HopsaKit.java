package niskowoda.hero.hopsa;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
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
 * aux[0] = seeds in her cheeks (0..12). flags bit 0 = lying on her back with the foot up. hud[0] = seeds.
 */
public final class HopsaKit extends Kit {
	public static final HeroDef DEF = HeroDef.of("hopsa").hp(560).speed(5.4f).body(0.8f, 1.9f).jump(1.75f).autoHop().step(1.05f)
		.shapes(HitShape.body(0, 1.5, 0.36), HitShape.sphere(0, 1.62, 0.18, 0.3, true))
		.muzzle(0.05, 1.55, 0.5).camera(0.95, 1.9, 3.8).range(18).lane(0).difficulty(2).roles("damage", "mobile").color(0x8FD3B6)
		.duet("a1", 15, AbilityDef.Aim.PRESS, 2, 2)
		.ability("a2", 13, AbilityDef.Aim.GROUND, 14, 3)
		.charged("a3", 12, 2, AbilityDef.Aim.PRESS, 20, 1)
		.ability("ult", 110, AbilityDef.Aim.GROUND, 30, 4);

	private static final int SEEDS = 5, HEAD_SEEDS = 8, CAP_SEEDS = 10;
	private static final float SEED_DAMAGE = 10, STOMP = 35, HEAD_KICK = 30;

	private int seeds = SEEDS, nextSeed, nextStomp, umbrellaUntil;
	private boolean stomping;
	private Zone moon;
	/** Heads bounced on lately, so one touch counts once. */
	private final Map<Unit, Integer> bounced = new HashMap<>();

	public HopsaKit(Hero h) { super(h); }

	@Override protected void onSpawn() { seeds = SEEDS; stomping = false; endUmbrella(false); bounced.clear(); }

	@Override public int ammo() { return seeds; }
	@Override public int ammoMax() { return SEEDS; }
	@Override protected float jumpMul() { return umbrella() ? 0 : 1; }

	private boolean umbrella() { return m.tick < umbrellaUntil; }

	@Override protected void tick() {
		h.aux[0] = seeds; hud[0] = seeds; hud[1] = Math.max(0, nextStomp - m.tick) / 50f;
		if (!h.onGround && !h.forced() && h.vel.y < 0.02) tryHeads();
		if (umbrella()) holdUmbrella(); else if ((h.flags & 1) != 0) endUmbrella(true);
	}

	// ---------------------------------------------------------------- weapon

	@Override protected void weapon() {
		if (h.in.pressed(Input.SECONDARY) && !h.onGround && m.tick >= nextStomp) { stomp(); return; }
		if (!h.in.held(Input.PRIMARY) || h.onGround || seeds <= 0 || m.tick < nextSeed) return;
		nextSeed = m.tick + h.fireDelay(0.125f); seeds--;
		h.play("primary"); h.sound("hopsa.spit", 0.6f, 0.95f + (SEEDS - seeds) * 0.06f);
		Vec3 dir = h.aimDir(20).add((m.random.nextDouble() - 0.5) * 0.03, (m.random.nextDouble() - 0.5) * 0.03, (m.random.nextDouble() - 0.5) * 0.03).normalize();
		Vec3 from = h.muzzle();
		m.projectile(h, "hopsa.pestka", from, dir.scale(2.6)).radius(0.16).gravity(0.012).life(Math.round(8 * h.stats.range))
			.onUnit((p, hit) -> {
				double far = hit.at().distanceTo(from);
				combat.weapon(h, hit.unit(), SEED_DAMAGE * (far > 12 ? 0.6f : 1), "hopsa.pestka", hit.at(), hit.weak());
			}).spawn();
	}

	private void stomp() {
		nextStomp = m.tick + Math.round(50 / h.stats.attackSpeed); stomping = true;
		h.play("secondary"); h.launch(new Vec3(h.vel.x * 0.3, -1.5, h.vel.z * 0.3)); h.sound("hopsa.secondary");
	}

	@Override protected void onLand(double fallSpeed) {
		if (umbrella()) return;
		seeds = Math.max(seeds, Math.round(SEEDS * h.stats.ammo));
		h.sound("hopsa.step", 0.5f, 1);
		if (!stomping) return;
		stomping = false;
		m.fx("hopsa.stomp", h, h.pos, Vec3.ZERO, 2.2f, 0); h.sound("hopsa.impact");
		for (Unit u : combat.enemiesIn(h, h.pos.add(0, 0.5, 0), 2.2)) combat.weapon(h, u, STOMP, "hopsa.plask", u.center(), false);
		bounce(2.6);
	}

	private void bounce(double height) { h.launch(new Vec3(h.vel.x, HeroDef.jumpPower(height), h.vel.z)); }

	/** Feet on somebody's head: hurt enemies, refill the cheeks, fly up. */
	private void tryHeads() {
		bounced.values().removeIf(t -> t < m.tick);
		for (Unit u : m.units()) {
			if (u == h || !u.alive() || bounced.containsKey(u)) continue;
			boolean cap = u instanceof Deployable d && d.model.equals("hopsa_kapsel") && d.owner == h;
			if (!cap && u.kind != UnitKind.HERO && u.kind != UnitKind.MINION && u.kind != UnitKind.NEUTRAL) continue;
			double dy = h.pos.y - (u.pos.y + u.height), dx = h.pos.x - u.pos.x, dz = h.pos.z - u.pos.z, r = u.width / 2 + 0.55;
			if (dy < -0.75 || dy > 0.35 || dx * dx + dz * dz > r * r) continue;
			bounced.put(u, m.tick + 12); stomping = false;
			boolean marked = u.status.marks("hopsa.kapsel") > 0;
			seeds = cap || marked ? CAP_SEEDS : u.kind == UnitKind.HERO ? HEAD_SEEDS : Math.max(seeds, SEEDS);
			if (h.hostile(u)) {
				combat.weapon(h, u, u.kind == UnitKind.HERO ? marked ? HEAD_KICK * 2 : HEAD_KICK : HEAD_KICK * 1.4f, "hopsa.glowa", u.pos.add(0, u.height, 0), false);
				if (marked) { u.status.clearMark("hopsa.kapsel"); m.fx("hopsa.cap_off", u, u.pos.add(0, u.height, 0)); }
			}
			if (cap) ((Deployable) u).finish();
			h.play("bounce"); h.sound("hopsa.bounce"); m.fx("hopsa.bounce", h, h.pos); bounce(2.4);
			return;
		}
	}

	// ---------------------------------------------------------------- abilities

	@Override protected boolean cast(int slot) {
		return switch (slot) {
			case 0 -> umbrellaUp();
			case 1 -> peekLeap();
			case 2 -> cap();
			default -> openMoon();
		};
	}

	private boolean umbrellaUp() {
		umbrellaUntil = m.tick + 40; h.flags |= 1; h.hold(40); h.busy(40); h.abilities[0].active = true;
		h.play("a1"); h.sound("hopsa.a1"); h.launch(new Vec3(0, -0.6, 0));
		return true;
	}

	private void holdUmbrella() {
		if (m.tick < umbrellaUntil - 34) return;
		if (h.in.pressed(Input.A1)) { endUmbrella(true); return; }
		for (Hero a : combat.allyHeroesIn(h, h.pos.add(0, 1, 0), 2.2, false)) {
			a.status.add(Status.Type.RESIST, "hopsa.parasol", 0.6f, 4, h);
			// a partner coming down on the foot is kicked where they look
			if (a.pos.y > h.pos.y + 0.55 && a.vel.y < 0.05 && !a.forced() && a.dist(h) < 1.7) {
				Vec3 f = a.lookFlat(), from = a.pos;
				h.play("a1_end"); h.sound("hopsa.bounce", 1.2f, 0.7f); m.fx("hopsa.kick", a, a.pos, f, 0, 0);
				a.path(22, i -> { double t = (i + 1) / 22.0; return from.add(f.scale(12 * t)).add(0, 8 * (1 - (1 - t) * (1 - t)) , 0); }, 0.6f, null);
				a.status.add(Status.Type.HASTE, "hopsa.kick", 0.2f, 60, h);
				endUmbrella(false); return;
			}
		}
	}

	private void endUmbrella(boolean kick) {
		if ((h.flags & 1) == 0) return;
		h.flags &= ~1; umbrellaUntil = 0; h.abilities[0].active = false; h.free();
		if (kick && h.alive()) { h.play("a1_end"); bounce(1.6); seeds = Math.max(seeds, SEEDS); }
	}

	@Override protected void beforeHurt(Dmg d) {
		if (!umbrella() || d.src == null || d.type == Dmg.Type.TRUE || d.type == Dmg.Type.DOT) return;
		Vec3 to = d.src.center().subtract(h.pos).normalize();
		boolean above = to.y > 0.6, front = new Vec3(to.x, 0, to.z).normalize().dot(h.lookFlat()) > 0.35;
		if (above) d.amount = 0; else if (front) d.amount *= 0.4f;
		if (above || front) { m.fx("hopsa.block", h, d.at); }
	}

	@Override protected void onStunned() { endUmbrella(false); }
	@Override protected void onDeath() { endUmbrella(false); }

	private boolean peekLeap() {
		Vec3 to = h.aimGround(14); double len = to.distanceTo(h.pos); int t = (int) Math.max(8, Math.min(18, 6 + len));
		h.busy(t); h.play("a2"); h.sound("hopsa.a2"); m.zone(h, "hopsa.leap", to, 3, t).spawn();
		h.leap(to, t, 1.2 + len * 0.16, () -> {
			seeds = SEEDS; m.fx("hopsa.land", h, h.pos);
			Hero foe = combat.nearestEnemyHero(h, h.center(), 3.6);
			if (foe != null) {
				foe.status.add(Status.Type.REVEAL, "hopsa.peek", 1, 120, h); foe.status.add(Status.Type.VULNERABLE, "hopsa.peek", 0.1f, 120, h);
				m.fx("hopsa.peek", foe, foe.pos.add(0, foe.height, 0), Vec3.ZERO, 120, 0); h.sound("hopsa.emote", 0.6f, 1.3f);
			}
		});
		return true;
	}

	private boolean cap() {
		h.play("a3"); h.sound("hopsa.a3");
		m.projectile(h, "hopsa.kapsel", h.muzzle(), h.aimDir(20).scale(1.7)).radius(0.3).gravity(0.02).life(16)
			.onUnit((p, hit) -> {
				Unit u = hit.unit(); combat.ability(h, u, 20, "hopsa.kapsel");
				if (u.kind == UnitKind.HERO || u.isBoss()) { u.status.mark("hopsa.kapsel", 1, 1, 120); m.zone(h, "hopsa.cap_worn", u.pos, 1, 120).data(u.id, 0).onTick(z -> { if (!u.alive() || u.status.marks("hopsa.kapsel") == 0) z.end(); else shakeOff(u); }).spawn(); }
			})
			.onBlock((p, b) -> placeStep(b.getLocation().add(new Vec3(b.getDirection().getStepX(), b.getDirection().getStepY(), b.getDirection().getStepZ()).scale(0.35)))).spawn();
		return true;
	}

	private void shakeOff(Unit u) {
		if (!(u instanceof Hero t) || !t.in.held(Input.SNEAK)) { u.status.clearMark("hopsa.crouch"); return; }
		if (u.status.mark("hopsa.crouch", 1, 12, 4) >= 12) { u.status.clearMark("hopsa.kapsel"); m.fx("hopsa.cap_off", u, u.pos.add(0, u.height, 0)); }
	}

	private void placeStep(Vec3 at) { new Deployable(h, "hopsa_kapsel", at, 1, 160).size(0.9, 0.15).ghost().spawn(); }

	private boolean openMoon() {
		Vec3 to = h.aimGround(30), from = h.pos; int up = 12, hang = 14, down = 8, all = up + hang + down;
		h.busy(all + 6); h.play("ult"); h.sound("hopsa.ult"); h.status.add(Status.Type.UNSTOPPABLE, "hopsa.ult", 1, all);
		m.fx("hopsa.ult_up", h, from);
		h.after(up, () -> { h.status.add(Status.Type.INVULNERABLE, "hopsa.ult", 1, hang + down); m.fx("hopsa.moon_hit", h, h.pos); m.sound("hopsa.ult_end", to, 2, 0.6f); });
		h.after(up + hang - 2, () -> h.play("ult_loop"));
		m.zone(h, "hopsa.shadow", to, 4, all).spawn();
		h.path(all, i -> {
			if (i < up) { double t = (i + 1.0) / up; return from.add(0, 34 * t * t * (3 - 2 * t) , 0); }
			if (i < up + hang) { double t = (i - up + 1.0) / hang, k = t * t * (3 - 2 * t); return new Vec3(from.x + (to.x - from.x) * k, from.y + 34 + (to.y - from.y) * k, from.z + (to.z - from.z) * k); }
			double t = (i - up - hang + 1.0) / down; return new Vec3(to.x, to.y + 34 * (1 - t), to.z);
		}, 0, () -> moonLands(to));
		return true;
	}

	private void moonLands(Vec3 at) {
		h.play("ult_end"); h.sound("hopsa.ult_end", 2, 1); m.fx("hopsa.moon_land", h, at, Vec3.ZERO, 4, 0); seeds = CAP_SEEDS;
		combat.blast(h, at.add(0, 0.6, 0), 4, 150, 0.6f, "hopsa.ksiezyc", u -> { if (u.kind != UnitKind.STRUCTURE) Hero.knock(u, at, 1.5, 0.45); });
		if (moon != null) moon.end();
		moon = m.zone(h, "hopsa.moon", at, 5.5f, 120).gravity(0.42f).spawn();
	}

	// ---------------------------------------------------------------- bot

	@Override public void think(Brain b) {
		b.wantRange = seeds > 0 ? 6 : 3;
		if (b.target == null) return;
		b.aimAt(b.target, 2.6);
		if (seeds > 0 && b.dist < 15 && b.sees && !h.onGround) b.hold(Input.PRIMARY);
		if (seeds == 0 && !h.onGround && h.vel.y < 0.05 && b.feels(9)) b.press(Input.SECONDARY);
		if (b.target instanceof Hero foe) {
			if (b.can(1) && b.dist > 6 && b.dist < 14 && Brain.hp(foe) < 0.7 && b.hp() > 0.4 && b.feels(1.2)) b.cast(1, foe.pos);
			if (b.can(2) && b.dist < 15 && foe.status.marks("hopsa.kapsel") == 0 && b.feels(0.8)) b.cast(2, foe);
			if (b.can(0) && b.hp() < 0.6 && b.dist < 12 && b.feels(1)) b.cast(0, foe);
			List<Hero> near = combat.enemyHeroesIn(h, foe.pos, 4);
			if (b.can(3) && b.dist < 28 && (near.size() >= 2 || Brain.hp(foe) < 0.4) && b.feels(0.8)) b.cast(3, foe.pos);
		}
	}
}
