package niskowoda.match;

import java.util.List;
import net.minecraft.world.phys.Vec3;
import niskowoda.core.Body;
import niskowoda.core.Combat;
import niskowoda.core.Dmg;
import niskowoda.core.HitShape;
import niskowoda.core.Status;
import niskowoda.core.Team;
import niskowoda.core.Unit;
import niskowoda.core.UnitKind;
import niskowoda.hero.Hero;

/**
 * Pustelnik, a house-sized hermit crab with the cathedral tower on its back. Neutral in the cathedral; after it falls, the
 * team that rings an altar bell gets it as an ally that walks down a lane. aux[0] = phase (0 neutral, 1 summoned), aux[1] = shell spin.
 */
public final class Boss extends Unit {
	public final boolean summoned; private final Vec3 post; private final int lane; private Unit target; private int next, deadAt, hold, pattern, roars;

	Boss(Match m, Team team, Vec3 pos, int lane) {
		super(m, UnitKind.NEUTRAL, team, "pustelnik", pos); summoned = team != Team.NEUTRAL; post = pos; this.lane = lane; width = 4.5f; height = 6f; aux[0] = summoned ? 1 : 0;
		float min = m.tick / 1200f; hp = maxHp = summoned ? 5000 + 250 * min : 7000 + 450 * min;
		shapes = List.of(HitShape.bar(0, 1.6, -1.2, 0, 1.6, 1.6, 1.6), HitShape.body(1.5, 6.5, 1.6), HitShape.sphere(0, 1.9, 2.9, 0.75, true)); next = m.tick + 60; yaw = summoned ? team == Team.A ? -90 : 90 : 180;
		play("spawn"); hold = m.tick + 40;
	}

	@Override public boolean isBoss() { return true; }
	boolean gone() { return dead && match.tick - deadAt > 96; }

	@Override public void tick() {
		prevPos = pos; if (match.tick < hold) { Body.walk(this, Vec3.ZERO, 0, false, 0, 1, 1.6); return; }
		if (match.tick % 10 == 0 || target != null && !hostile(target)) target = pick();
		if (target instanceof Hero && (roars == 0 || roars == 1 && hp < maxHp * 0.5f)) { roar(); return; }
		Vec3 wish = Vec3.ZERO;
		if (target != null) {
			double d = Math.max(0, Math.hypot(target.pos.x - pos.x, target.pos.z - pos.z) - target.width / 2); turn(target.pos);
			if (d > 4.2) wish = new Vec3(target.pos.x - pos.x, 0, target.pos.z - pos.z).normalize();
			if (match.tick >= next && d < 13) attack(d);
		} else if (summoned) {
			Arena.Track t = match.arena.lanes[lane]; double s = t.nearest(pos), dir = team == Team.A ? 1 : -1; Vec3 g = t.at(s + dir * 5); wish = new Vec3(g.x - pos.x, 0, g.z - pos.z).normalize(); turn(g);
		} else { if (pos.distanceTo(post) > 2) { wish = post.subtract(pos).multiply(1, 0, 1).normalize(); turn(post); } else hp = Math.min(maxHp, hp + maxHp * 0.03f / 20); }
		float sp = (summoned ? 2.6f : 2.9f) * (1 - Math.min(0.4f, status.sum(Status.Type.SLOW))); Body.walk(this, wish, sp, false, 0, 1, 1.6);
	}

	private void turn(Vec3 at) { float want = (float) Math.toDegrees(Math.atan2(-(at.x - pos.x), at.z - pos.z)), d = net.minecraft.util.Mth.wrapDegrees(want - yaw); yaw += Math.max(-5, Math.min(5, d)); }

	private Unit pick() {
		Unit best = null; double bs = 1e9;
		for (Unit u : match.units()) {
			if (!hostile(u) || u.kind == UnitKind.DEPLOYABLE || u.kind == UnitKind.NEUTRAL) continue; double d = u.dist(this);
			if (u instanceof Structure s) { if (!summoned || s.locked() || d > 12) continue; d -= 6; } else if (!summoned && (u.pos.distanceTo(post) > 24 || !(u instanceof Hero h) || match.tick - h.lastDealtTick > 200 && lastHurtTick < match.tick - 200)) continue; else if (d > 16) continue;
			if (d < bs) { bs = d; best = u; }
		}
		return best;
	}

	/** When it first notices a hero and once more at half health; the wind throws back whoever stands close. */
	private void roar() {
		roars++; play("roar"); hold = match.tick + 48; next = Math.max(next, hold + 8); turn(target.pos); match.zone(this, "warn.circle", pos, 6.5f, 13).spawn();
		after(13, () -> { if (dead) return; for (Unit u : match.combat.enemiesIn(this, pos.add(0, 1, 0), 6.5)) if (u.kind != UnitKind.STRUCTURE) Hero.knock(u, pos, 9, 0.4); match.fx("boss.roar", this, pos, Vec3.ZERO, 6.5f, 0); sound("pustelnik.ryk", 2, 1); });
	}

	private void attack(double d) {
		float k = (1 + 0.05f * match.tick / 1200f) * (summoned ? 0.8f : 1); int p = d > 6 ? 2 : pattern++ % 3;
		if (p == 0) { // claw slam in front
			play("attack"); next = match.tick + 54; hold = match.tick + 30; Vec3 at = match.ground(pos.add(lookFlat().scale(4.2)).add(0, 1, 0)); match.zone(this, "warn.circle", at, 3.6f, 18).spawn();
			after(18, () -> { if (dead) return; hit(match.combat.enemiesIn(this, at.add(0, 1, 0), 3.6), 130 * k, 3, 0.35); match.fx("boss.slam", this, at, Vec3.ZERO, 3.6f, 0); sound("pustelnik.uderzenie", 1.6f, 1); });
		} else if (p == 1) { // shell spin, bell rings
			play("attack_2"); next = match.tick + 74; hold = match.tick + 46; match.zone(this, "warn.circle", pos, 7, 24).spawn();
			after(24, () -> { if (dead) return; hit(match.combat.enemiesIn(this, pos.add(0, 1, 0), 7), 95 * k, 6, 0.5); match.fx("boss.spin", this, pos, Vec3.ZERO, 7, 0); sound("pustelnik.dzwon", 2, 1); });
		} else { // digs up a boulder and throws it; it breaks into three in the air
			play("throw"); next = match.tick + 84; hold = match.tick + 38; Unit t = target;
			after(23, () -> {
				if (dead) return; match.fx("boss.throw", this, pos.add(lookFlat().scale(3)).add(0, 4, 0));
				for (int i = 0; i < 3; i++) { int wait = 17 + i * 5; Vec3 at = match.ground(t.pos.add(t.vel.multiply(1, 0, 1).scale(wait * 0.6)).add((match.random.nextDouble() - .5) * 4.5 * i, 1, (match.random.nextDouble() - .5) * 4.5 * i));
					match.zone(this, "boss.rock", at, 2.4f, wait).onEnd(z -> { if (dead) return; hit(match.combat.enemiesIn(this, at.add(0, 0.6, 0), 2.4), 75 * k, 1, 0.2); match.fx("boss.rock", this, at, Vec3.ZERO, 2.4f, 0); match.sound("pustelnik.kamien", at, 1.2f, 1); }).spawn(); }
			});
		}
	}

	private void hit(List<Unit> l, float dmg, double push, double lift) { for (Unit u : l) { match.combat.deal(this, u, u.kind == UnitKind.STRUCTURE ? dmg * 2.6f : u.kind == UnitKind.MINION ? dmg * 2 : dmg, u.kind == UnitKind.STRUCTURE ? Dmg.Type.STRUCTURE : Dmg.Type.ABILITY, "pustelnik", u.center(), false); if (u.kind != UnitKind.STRUCTURE) Hero.knock(u, pos, push, lift); } }

	@Override protected void onDeath(Dmg d) { dead = true; deadAt = match.tick; play("death"); sound("pustelnik.smierc", 2, 1); }
}
