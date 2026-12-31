package niskowoda.match;

import java.util.List;
import net.minecraft.world.phys.Vec3;
import niskowoda.core.Body;
import niskowoda.core.Dmg;
import niskowoda.core.HitShape;
import niskowoda.core.Status;
import niskowoda.core.Team;
import niskowoda.core.Unit;
import niskowoda.core.UnitKind;
import niskowoda.hero.Hero;

/** Neutral creature that guards a place. "dzwoniak" slams the ground, "meduza" floats and shoots slow orbs. */
public final class Camp extends Unit {
	public final Arena.Spot home; public final int value; private final Vec3 post; private final boolean floats; private Unit target; private int next, deadAt; private double phase;

	Camp(Match m, Arena.Spot home, Vec3 post) {
		super(m, UnitKind.NEUTRAL, Team.NEUTRAL, home.type(), post); this.home = home; this.post = post; floats = home.type().equals("meduza"); float k = 1 + 0.08f * m.tick / 1200f;
		hp = maxHp = (floats ? 260 : 620) * k; value = floats ? 80 : 170; width = floats ? 1.0f : 1.4f; height = floats ? 1.4f : 1.9f; yaw = m.random.nextInt(360); phase = m.random.nextDouble() * 6;
		shapes = floats ? List.of(HitShape.sphere(0, 1.0, 0, 0.65, false), HitShape.sphere(0, 1.05, 0, 0.3, true)) : List.of(HitShape.body(0, 1.9, 0.75), HitShape.sphere(0, 0.45, 0.45, 0.35, true));
	}

	boolean gone() { return dead && match.tick - deadAt > 34; }

	@Override public void tick() {
		prevPos = pos; if (status.stunned()) return;
		if (target != null && (!hostile(target) || target.pos.distanceTo(post) > 16)) { target = null; next = match.tick + 20; }
		Vec3 goal = target == null ? post : target.pos; double d = Math.hypot(goal.x - pos.x, goal.z - pos.z);
		if (target == null) { if (d < 1) hp = Math.min(maxHp, hp + maxHp * 0.08f / 20); } else face(target.center());
		double keep = target == null ? 0.6 : floats ? 9 : 2.0; Vec3 wish = d > keep ? new Vec3(goal.x - pos.x, 0, goal.z - pos.z).normalize() : Vec3.ZERO;
		if (target == null && wish != Vec3.ZERO) yaw = (float) Math.toDegrees(Math.atan2(-wish.x, wish.z));
		float sp = 3.6f * (1 - Math.min(0.75f, status.sum(Status.Type.SLOW))) * (status.has(Status.Type.ROOT) ? 0 : 1);
		if (floats) {
			phase += 0.08; Vec3 g = match.ground(pos.add(0, 0.5, 0)); double wantY = g.y + 1.0 + Math.sin(phase) * 0.25;
			vel = vel.scale(0.8).add(wish.scale(sp / 20 * 0.2)).add(0, (wantY - pos.y) * 0.03, 0); Body.move(this, vel, 0);
		} else Body.walk(this, wish, sp, false, 0, 1, 1.05);
		if (target != null && match.tick >= next && d < (floats ? 14 : 3.2)) attack();
	}

	private void attack() {
		Unit t = target; float k = 1 + 0.06f * match.tick / 1200f; play("attack");
		if (floats) { next = match.tick + 34; afterUnlessStunned(8, () -> { if (!hostile(t)) return; Vec3 from = pos.add(0, 0.9, 0); match.projectile(this, "meduza.kula", from, t.center().subtract(from).normalize().scale(0.55)).radius(0.35).life(40).onUnit((p, h) -> { match.combat.deal(this, h.unit(), 24 * k, Dmg.Type.ABILITY, "meduza", h.at(), false); h.unit().status.add(Status.Type.SLOW, "meduza", 0.15f, 20, this); }).spawn(); sound("meduza.strzal", 0.6f, 1); }); }
		else { next = match.tick + 44; match.zone(this, "warn.circle", pos, 3.2f, 16).spawn(); afterUnlessStunned(16, () -> { for (Unit u : match.combat.enemiesIn(this, pos.add(0, 0.5, 0), 3.2)) { match.combat.deal(this, u, 55 * k, Dmg.Type.ABILITY, "dzwoniak", u.center(), false); Hero.knock(u, pos, 1.5, 0.2); } match.fx("dzwoniak.slam", this, pos, Vec3.ZERO, 3.2f, 0); sound("dzwoniak.uderzenie", 1, 1); }); }
	}

	@Override protected void afterHurt(Dmg d) { if (d.src != null && d.src.kind == UnitKind.HERO) { if (target == null) for (Unit u : match.units()) if (u instanceof Camp c && c.home == home && c.target == null) c.target = d.src; target = d.src; } }
	@Override public void push(Vec3 v) { vel = vel.add(v.scale(0.5)); }
	@Override protected void onDeath(Dmg d) { dead = true; deadAt = match.tick; play("death"); }
}
