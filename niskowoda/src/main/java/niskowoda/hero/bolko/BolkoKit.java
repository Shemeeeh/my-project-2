package niskowoda.hero.bolko;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.world.phys.Vec3;
import niskowoda.bot.Brain;
import niskowoda.core.Body;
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
 * Bolko blows glass. His big bubbles hang in the air until somebody of his team shoots them; one burst sets off the next.
 * aux[0] = size of the bubble on the pipe 0..1, aux[1] = breath 0..1. flags bit 0 = hanging under a balloon.
 * hud: 0 breath, 1 bubble on the pipe, 2 bubbles in the air, 3 wait for the tap 0..1, 4 unit id of the bubble the tap would break, 5 balloon time left 0..1, 6 breath too low for a shot.
 */
public final class BolkoKit extends Kit {
	public static final HeroDef DEF = HeroDef.of("bolko").hp(580).speed(5.4f).body(0.8f, 2.2f).jump(1.25f)
		.shapes(HitShape.body(0, 1.7, 0.34), HitShape.sphere(0, 1.93, 0.05, 0.29, true))
		.muzzle(0.05, 1.7, 1).camera(1.0, 2.1, 4.1).range(28).lane(1).difficulty(2).roles("control", "support").color(0x8FCDBB)
		.duet("a1", 15, AbilityDef.Aim.ALLY, 18, 3.5f)
		.ability("a2", 13, AbilityDef.Aim.CONE, 9, 32)
		.ability("a3", 16, AbilityDef.Aim.PRESS, 6, 3.5f)
		.ability("ult", 120, AbilityDef.Aim.GROUND, 18, 7);

	private static final int TAP = 4, FULL = 24, MOST = 4, LIFE = 130, UNFOLD = 17, DOME = 120, FLOAT = 60;
	private static final float PELLET = 22, TOUCH = 40, SHARDS = 60, PELLET_COST = 6, BUBBLE_COST = 25;
	private static final double LIPS = 1.72, PIPE = 2.3, BALLOON_Y = 4.05;

	/** A big bubble in the air. Size 0..1 is how long it was blown. */
	private final class Bubble {
		final float size; final double r; final int born = m.tick; Deployable body; Vec3 v; Vec3 goal; boolean cracked;
		Bubble(float size) { this.size = size; r = 0.5 + 0.65 * size; }
		Vec3 mid() { return body.pos.add(0, r, 0); }
	}

	private final List<Bubble> bubbles = new ArrayList<>();
	private final Map<Unit, Zone> splinters = new HashMap<>();
	private float breath = 100, charge;
	private int held, nextShot, nextTap, restAt;
	private boolean spit;
	private Deployable balloon; private double roof; private boolean shotDown; private Zone below, omen;
	/** Bots: how big a bubble it is blowing, 0 = none. */
	private float wish;

	public BolkoKit(Hero h) { super(h); }

	private float fullBreath() { return 100 * h.stats.ammo; }

	@Override protected void onSpawn() { breath = fullBreath(); held = 0; charge = 0; wish = 0; spit = false; }

	@Override protected float speedMul() { return charge > 0 ? 0.85f : 1; }

	@Override protected void tick() {
		if (m.tick >= restAt && charge == 0) breath = Math.min(fullBreath(), breath + 26 * h.stats.reload / 20);
		if (balloon != null && h.in.pressed(Input.A3) && m.tick - balloon.bornTick > 8) h.detach();
		splinters.keySet().removeIf(u -> splinters.get(u).dead);
		Bubble pick = picked();
		h.aux[0] = Math.round(charge * 50) / 50f; h.aux[1] = Math.round(breath / fullBreath() * 40) / 40f;
		hud[0] = breath / fullBreath(); hud[1] = charge; hud[2] = bubbles.size(); hud[3] = Math.max(0, nextTap - m.tick) / 60f; hud[4] = pick == null ? 0 : pick.body.id;
		hud[5] = balloon == null ? 0 : 1 - (m.tick - balloon.bornTick) / (float) FLOAT; hud[6] = breath < PELLET_COST ? 1 : 0;
	}

	// ---------------------------------------------------------------- weapon: a tap spits a marble, holding blows a bubble

	@Override protected void weapon() {
		if (h.in.pressed(Input.SECONDARY)) tap();
		if (h.in.held(Input.PRIMARY)) { if (++held > TAP) blow(); }
		else if (held > 0) { if (charge >= 0.15f) letGo(); else spit = true; held = 0; charge = 0; }
		if (spit && m.tick >= nextShot) { spit = false; marble(); }
	}

	private void blow() {
		if (held == TAP + 1) h.sound("bolko.inflate", 0.8f, 1.1f);
		float step = Math.min(1 - charge, h.stats.attackSpeed / (FULL - TAP)), cost = step * BUBBLE_COST; restAt = m.tick + 8;
		if (step <= 0 || breath < cost) return;
		charge += step; breath -= cost;
		if (charge >= 1) m.fxTo(h, "bolko.pelna", h, h.muzzle(), Vec3.ZERO, 0, 0);
	}

	private void marble() {
		if (breath < PELLET_COST) { h.sound("bolko.reload", 0.4f, 1.8f); m.fx("bolko.pff", h, h.muzzle()); return; }
		breath -= PELLET_COST; restAt = m.tick + 9; nextShot = m.tick + h.fireDelay(0.35f);
		h.play(balloon == null ? "primary" : "float_primary"); h.sound("bolko.primary", 0.9f, 1);
		m.projectile(h, "bolko.kulka", h.muzzle(), h.aimDir(28).scale(3)).radius(0.16).life(Math.round(h.stats.range * 9))
			.onUnit((p, hit) -> { combat.weapon(h, hit.unit(), PELLET, "bolko.kulka", hit.at(), hit.weak()); m.sound("bolko.impact", hit.at(), 0.5f, 1.5f); }).spawn();
	}

	private void letGo() {
		Bubble b = new Bubble(charge); charge = 0; held = 0; wish = 0;
		if (bubbles.size() >= MOST) fizzle(bubbles.getFirst());
		Vec3 lips = h.pos.add(0, LIPS, 0), dir = h.aimDir(22);
		// a wall or an enemy closer than the end of the pipe: the bubble starts right there
		double free = combat.sight(h, lips, dir, PIPE + 2 * b.r, 0.3, 0, 0, this::creature).end().distanceTo(lips), far = Math.max(0.5, Math.min(PIPE + b.r, free - b.r));
		b.v = dir.scale(0.62);
		b.body = new Deployable(h, "bolko_banka", lips.add(dir.scale(far)).subtract(0, b.r, 0), 1, 0).size(b.r * 2, b.r * 2)
			.onFriendlyShot(by -> shatter(b)).onKilled(d -> shatter(b)).onTick(d -> drift(b));
		b.body.aux[0] = h.id; b.body.aux[1] = (float) b.r;
		b.body.spawn(); bubbles.add(b);
		h.play(balloon == null ? "primary_2" : "float_primary"); h.sound("bolko.pop", 0.7f, 0.7f);
	}

	private boolean creature(Unit u) { return h.hostile(u) && u.kind != UnitKind.STRUCTURE && u.kind != UnitKind.DEPLOYABLE; }

	private void drift(Bubble b) {
		if (m.tick - b.born > LIFE && b.goal == null) { fizzle(b); return; }
		Deployable d = b.body; Vec3 c = b.mid();
		if (b.goal != null) {
			Vec3 left = b.goal.subtract(c), step = left.normalize().scale(1.2);
			if (left.length() < Math.max(1.2, b.r) || combat.clip(c, c.add(step).add(step.scale(b.r * 0.5))) != null) { shatter(b); return; }
			d.pos = d.pos.add(step);
		} else {
			b.v = b.v.scale(0.95);
			for (Bubble o : bubbles) { Vec3 s = c.subtract(o.mid()); double gap = b.r + o.r - s.length(); if (o != b && gap > 0 && s.lengthSqr() > 1e-4) b.v = b.v.add(s.normalize().scale(gap * 0.04)); }
			Vec3 v = b.v, got = Body.move(d, v, 0);
			b.v = new Vec3(got.x == v.x ? v.x : -v.x * 0.25, got.y == v.y ? v.y : -v.y * 0.25, got.z == v.z ? v.z : -v.z * 0.25);
		}
		c = b.mid();
		for (Unit u : m.units()) if (creature(u) && Combat.touches(u, c, b.r)) {
			u.status.add(Status.Type.SLOW, "bolko.banka", 0.3f, 20, h);
			if (b.goal != null) shatter(b); else burst(b, b.r + 0.6, TOUCH);
			return;
		}
	}

	/** Shot, tapped or crashed: glass flies far. */
	private void shatter(Bubble b) { burst(b, 2.2 + 1.3 * b.size, SHARDS); }

	private void burst(Bubble b, double r, float dmg) {
		if (!bubbles.remove(b)) return;
		Vec3 c = b.mid(); b.body.finish(); breathe(c);
		m.fx("bolko.pop", null, c, Vec3.ZERO, (float) r, (float) b.r); m.sound("bolko.shatter", c, 1.2f, 1.25f - 0.35f * b.size);
		shards(c, r, dmg * (0.4f + 0.6f * b.size), Dmg.Type.WEAPON, "bolko.odlamki");
	}

	/** Time is up: it only sighs. */
	private void fizzle(Bubble b) { if (!bubbles.remove(b)) return; Vec3 c = b.mid(); b.body.finish(); breathe(c); m.fx("bolko.koniec", null, c, Vec3.ZERO, 0, (float) b.r); m.sound("bolko.pop", c, 0.6f, 1.2f); }

	/** Glass hits everybody around. Bursts in quick succession hurt the same target less and less. Bubbles in reach crack and follow. */
	private void shards(Vec3 c, double r, float dmg, Dmg.Type type, String tag) {
		for (Unit u : combat.enemiesIn(h, c, r)) {
			if (!combat.open(c, u.center()) && !combat.open(c, u.eye())) continue;
			combat.deal(h, u, dmg * (float) Math.pow(0.75, u.status.mark("bolko.seria", 1, 6, 16) - 1), type, tag, u.center(), false);
		}
		for (Bubble o : bubbles) if (!o.cracked && o.mid().distanceTo(c) < r + o.r) {
			o.cracked = true; m.fx("bolko.zaraz", null, c, o.mid().subtract(c), (float) o.r, 0); o.body.after(3, () -> shatter(o));
		}
	}

	/** Passive, second half: air from a bubble that broke close by goes back into his lungs. */
	private void breathe(Vec3 c) {
		if (!h.alive() || c.distanceTo(h.center()) > 4) return;
		breath = Math.min(fullBreath(), breath + 15); m.fx("bolko.oddech", h, c);
	}

	// ---------------------------------------------------------------- second attack: a tap on the pipe breaks one bubble

	/** The own bubble nearest to the crosshair. */
	private Bubble picked() {
		Bubble best = null; double bs = -2; Vec3 from = h.isBot() ? h.eye() : h.pos.add(h.camPos), look = h.look();
		for (Bubble b : bubbles) { double s = b.cracked ? -1.5 : b.mid().subtract(from).normalize().dot(look); if (s > bs) { bs = s; best = b; } }
		return best;
	}

	private void tap() {
		Bubble b = picked(); if (b == null || b.cracked || m.tick < nextTap) return;
		nextTap = m.tick + Math.round(60 / h.stats.attackSpeed); b.cracked = true;
		if (balloon == null) h.play("secondary"); h.sound("bolko.secondary"); m.fx("bolko.stuk", h, b.mid(), Vec3.ZERO, (float) b.r, 0);
		b.body.after(4, () -> shatter(b));
	}

	// ---------------------------------------------------------------- passive: splinters

	private static boolean glass(Dmg d) { return d.tag.startsWith("bolko."); }

	@Override protected void beforeDeal(Dmg d) { if (glass(d)) d.amount *= 1 + 0.04f * d.dst.status.marks("bolko.odprysk"); }

	@Override protected void afterDeal(Dmg d) {
		Unit u = d.dst; if (!glass(d) || !creature(u)) return;
		int n = u.status.mark("bolko.odprysk", 1, 5, 120);
		if (u.kind != UnitKind.HERO && !u.isBoss()) return;
		Zone z = splinters.get(u);
		if (z == null || z.dead) { z = m.zone(h, "bolko.odprysk", u.pos, 1, 12000).data(u.id, n).onTick(q -> { if (!u.alive() || u.status.marks("bolko.odprysk") == 0) q.end(); }).spawn(); splinters.put(u, z); }
		else if (z.b != n) { z.b = n; z.pos = u.pos; m.sendZone(z); }
	}

	// ---------------------------------------------------------------- abilities

	@Override protected boolean cast(int slot) {
		if (charge >= 0.15f) letGo(); held = 0; charge = 0; spit = false;
		return switch (slot) {
			case 0 -> bell();
			case 1 -> exhale();
			case 2 -> balloon();
			default -> aquarium();
		};
	}

	/** A glass bell over a friend (or himself): drinks 200 damage, then bursts outwards. */
	private boolean bell() {
		Hero a = h.aimAlly(18, 22), t = a == null ? h : a;
		h.busy(8); h.play("a1"); h.sound("bolko.a1"); if (t != h) { h.face(t.center()); t.sound("bolko.a1", 0.8f, 1.2f); m.fx("bolko.lot", h, t.center()); }
		h.giveShield(t, "bolko.klosz", 200, 50);
		m.zone(h, "bolko.klosz", t.pos, 3.5f, 50).data(t.id, 0).onTick(z -> { z.pos = t.pos; if (t.shieldOf("bolko.klosz") <= 0) z.end(); }).onEnd(z -> {
			if (!t.alive()) return;
			t.clearShield("bolko.klosz"); Vec3 c = t.center(); m.fx("bolko.klosz_pop", t, c, Vec3.ZERO, 3.5f, 0); m.sound("bolko.shatter", c, 1.3f, 0.8f);
			shards(c, 3.5, 50, Dmg.Type.ABILITY, "bolko.klosz");
		}).spawn();
		return true;
	}

	/** Every bubble rushes to the crosshair; whoever stands in front of him is blown back. */
	private boolean exhale() {
		Vec3 to = h.aimPoint(28); h.busy(10); h.play("a2"); h.sound("bolko.a2");
		for (Bubble b : bubbles) { Vec3 c = b.mid(); m.fx("bolko.tor", null, c, to.subtract(c), (float) b.r, 6 + (float) (to.distanceTo(c) / 1.2)); }
		h.afterUnlessStunned(6, () -> {
			m.fx("bolko.wydech", h, h.pos.add(0, LIPS, 0), h.look(), 9, 0);
			for (Unit u : combat.enemiesInCone(h, h.eye(), h.look(), 9, 32)) if (creature(u)) Hero.knock(u, h.pos, 3, 0.24);
			for (Bubble b : bubbles) b.goal = to;
		});
		return true;
	}

	/** Holds on to a bubble and floats. The balloon is a unit that starts at his feet, so its box covers both of them. */
	private boolean balloon() {
		if (balloon != null || h.status.has(Status.Type.GROUNDED)) return false;
		Bubble own = null; for (Bubble b : bubbles) if (!b.cracked && b.mid().distanceTo(h.center()) < 7 && (own == null || b.r > own.r)) own = b;
		if (own != null) { Vec3 c = own.mid(); bubbles.remove(own); own.body.finish(); m.fx("bolko.chwyt", h, c, Vec3.ZERO, (float) own.r, 0); }
		var over = combat.clip(h.pos.add(0, 0.2, 0), h.pos.add(0, BALLOON_Y + 1.3, 0)); double tall = over == null ? BALLOON_Y + 1.2 : Math.max(h.height, over.getLocation().y - h.pos.y - 0.1);
		shotDown = false; roof = h.pos.y + 6;
		balloon = new Deployable(h, "bolko_balon", h.pos, 120 * h.stats.maxHp / DEF.hp, 0).size(0.8, tall).shapes(HitShape.sphere(0, BALLOON_Y, 0, 1.15, false))
			.onTick(this::rise).onKilled(d -> shotDown = true);
		balloon.aux[0] = h.id; balloon.spawn();
		h.flags |= 1; h.abilities[2].active = true; h.play("a3"); h.sound("bolko.a3"); h.attach(balloon, Vec3.ZERO, FLOAT + 1, this::dropDown);
		below = m.zone(h, "bolko.deszcz.mark", m.ground(h.pos), 3.5f, FLOAT + 20).spawn();
		return true;
	}

	private void rise(Deployable d) {
		Vec3 w = h.in.move.scale(0.24);
		d.vel = new Vec3(d.vel.x * 0.85 + w.x * 0.15, Math.clamp((m.tick - d.bornTick - 3) / 5.0, 0, 1) * Math.min(0.34, (roof - d.pos.y) * 0.13), d.vel.z * 0.85 + w.z * 0.15); Body.move(d, d.vel, 0);
		if (m.tick % 2 == 0 && below != null) below.moveTo(m.ground(d.pos.add(0, 0.3, 0)));
	}

	private void endBalloon() { h.flags &= ~1; h.abilities[2].active = false; if (below != null) below.cancel(); below = null; if (balloon != null) balloon.finish(); balloon = null; }

	/** Time, a push or a stun ended the flight: the balloon breaks and rains down. Shot down: nothing but bits. */
	private void dropDown() {
		if (balloon == null) return;
		Vec3 top = balloon.pos.add(0, BALLOON_Y, 0), floor = m.ground(h.pos.add(0, 0.3, 0)); boolean rain = !shotDown; int t = rain ? (int) Math.max(4, Math.min(12, (top.y - floor.y) * 0.9)) : 0; endBalloon();
		m.fx("bolko.deszcz", h, top, floor.subtract(top), 3.5f, t); m.sound("bolko.pop", top, 1.2f, 0.8f); m.sound("bolko.shatter", top, 0.9f, 1.15f);
		if (rain) h.after(t, () -> { m.fx("bolko.deszcz_hit", null, floor, Vec3.ZERO, 3.5f, 0); m.sound("bolko.shatter", floor, 1, 1.1f); shards(floor.add(0, 0.8, 0), 3.5, 60, Dmg.Type.ABILITY, "bolko.balon"); });
	}

	/** A dome no shot can cross. It breaks at 700 damage, or closes in on whoever stayed. */
	private boolean aquarium() {
		Vec3 at = h.aimGround(18); float r = DEF.abilities.get(3).size();
		h.busy(20); h.hold(20); h.play("ult"); h.sound("bolko.ult", 1.6f, 1);
		omen = m.zone(h, "bolko.kopula.mark", at, r, UNFOLD).spawn();
		h.afterUnlessStunned(UNFOLD, () -> { dome(at, r); h.after(4, () -> h.play("ult_end")); });
		return true;
	}

	private void dome(Vec3 at, float r) {
		// the unit only carries the health; its height puts the health bar above the top
		Deployable wall = new Deployable(h, "bolko_kopula", at, 700 * h.stats.maxHp / DEF.hp, 0).size(0.2, r).ghost();
		Zone z = m.zone(h, "bolko.kopula", at, r, DOME).data(wall.id, 0).gravity(0.6f).barrier(wall).onTick(q -> {
			if (q.age % 4 == 0) for (Unit u : inside(at, r)) u.status.add(Status.Type.SLOW, "bolko.akwarium", 0.2f, 6, h);
		}).onEnd(q -> { wall.finish(); implode(at, r); });
		wall.onKilled(d -> { z.cancel(); m.fx("bolko.kopula_pop", null, at, Vec3.ZERO, r, 0); m.sound("bolko.ult_end", at, 2, 1.3f); });
		wall.spawn(); z.spawn(); m.fx("bolko.kopula_up", null, at, Vec3.ZERO, r, 0);
	}

	private List<Unit> inside(Vec3 at, float r) { return combat.units(u -> creature(u) && u.center().distanceTo(at) < r); }

	private void implode(Vec3 at, float r) {
		m.fx("bolko.kopula_end", null, at, Vec3.ZERO, r, 0); m.sound("bolko.ult_end", at, 2, 1);
		for (Unit u : inside(at, r)) { Vec3 in = at.subtract(u.pos).multiply(1, 0, 1); u.push(in.scale(Math.min(0.12, 0.5 / Math.max(0.1, in.length()))).add(0, 0.15, 0)); combat.ability(h, u, 160, "bolko.akwarium"); }
		for (Bubble b : bubbles) if (!b.cracked && b.mid().distanceTo(at) < r) { b.cracked = true; b.body.after(3, () -> shatter(b)); }
	}

	@Override protected void onStunned() {
		if (charge > 0) m.fx("bolko.pff", h, h.muzzle());
		held = 0; charge = 0; wish = 0; spit = false; if (omen != null && !omen.dead) omen.cancel();
	}

	@Override protected void onDeath() { onStunned(); endBalloon(); }

	// ---------------------------------------------------------------- bot

	@Override public void think(Brain b) {
		Unit t = b.target; if (t == null) return; Hero foe = b.foe;
		b.wantRange = balloon != null ? 4 : foe == null ? 15 : breath < 25 ? 17 : 11;
		Bubble ripe = null; for (Bubble o : bubbles) if (!o.cracked && Combat.touches(t, o.mid(), 1.6 + 1.3 * o.size)) ripe = o;
		if (wish > 0) { b.aimAt(t, 0.45); if (charge < wish && breath > 2 || !b.onTarget(9)) b.hold(Input.PRIMARY); else wish = 0; }
		else if (ripe != null && b.feels(14)) { b.aimAt(ripe.mid()); if (b.onTarget(8)) b.press(m.tick >= nextTap ? Input.SECONDARY : Input.PRIMARY); }
		else {
			b.aimAt(t, 3); boolean room = bubbles.size() < (foe == null ? 2 : MOST);
			if (room && breath > 32 && b.dist < 15 && b.dist > 3 && b.sees && t.kind != UnitKind.STRUCTURE && b.feels(foe == null ? 0.5 : 1.3)) wish = b.dist < 7 ? 0.5f : 1;
			else if (b.sees && b.dist < h.def.range && breath > 12 && b.onTarget(10)) b.press(Input.PRIMARY);
		}
		if (foe == null) return;
		Hero friend = b.hurtFriend(17, 0.7);
		if (b.can(0) && friend != null && !combat.enemyHeroesIn(h, friend.pos, 9).isEmpty() && b.feels(2)) b.cast(0, friend);
		else if (b.can(0) && b.hp() < 0.5 && b.dist < 13 && b.feels(1.2)) b.cast(0, foe);
		if (b.can(1) && b.sees && (bubbles.size() >= 2 && b.dist < 24 && b.feels(1.6) || b.dist < 4.5 && b.feels(1.5))) b.cast(1, foe.center().add(foe.vel.scale(10)));
		if (b.can(2) && b.sees && (b.dist < 6 && b.hp() < 0.65 && b.feels(1.8) || b.dist < 13 && b.hp() > 0.4 && b.feels(0.2))) b.cast(2, foe);
		if (b.can(3) && b.dist < 17 && (combat.enemyHeroesIn(h, foe.pos, 6).size() >= 2 || Brain.hp(foe) < 0.55) && b.feels(0.9)) b.cast(3, foe.pos);
	}
}
