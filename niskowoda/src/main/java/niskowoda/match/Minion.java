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

/** Lane creature. Follows the lane track, fights what it meets, never leaves the lane far. */
public final class Minion extends Unit {
	public enum Type {
		TARCZAK("tarczak", 260, 2.3, 20, 24, 110, 0.9f, 1.5f), PROCARZ("procarz", 160, 13, 15, 28, 90, 0.7f, 1.35f), TARAN("taran", 720, 3.4, 42, 38, 240, 1.7f, 2.1f);
		public final String model; final float hp; final double range; final float dmg; final int every; public final int value; final float w, h;
		Type(String m, float hp, double range, float dmg, int every, int value, float w, float h) { model = m; this.hp = hp; this.range = range; this.dmg = dmg; this.every = every; this.value = value; this.w = w; this.h = h; }
	}

	public final Type type; public final int lane;
	private final Arena.Track track; private final double side;
	private Unit target; private int nextAttack, nextLook, stuck; private double best = -1; private Vec3 lastPos;
	private final float power;

	Minion(Match m, Team team, Type type, int lane, Vec3 pos, double side) {
		super(m, UnitKind.MINION, team, type.model, pos);
		this.type = type; this.lane = lane; this.track = m.arena.lanes[lane]; this.side = side;
		float min = m.tick / 1200f; power = 1 + 0.07f * min + (min > 12 ? 0.05f * (min - 12) : 0);
		width = type.w; height = type.h; hp = maxHp = type.hp * power; yaw = team == Team.A ? -90 : 90; lastPos = pos;
		shapes = type == Type.TARAN ? List.of(HitShape.bar(0, 1.1, -0.9, 0, 1.1, 0.9, 0.75)) : List.of(HitShape.body(0, type.h, type.w / 2 + 0.05), HitShape.sphere(0, type.h - 0.2, 0, 0.28, true));
		nextLook = m.tick + m.random.nextInt(10); nextAttack = m.tick + 20;
	}

	@Override public void tick() {
		prevPos = pos;
		if (status.stunned()) { Body.walk(this, Vec3.ZERO, 0, false, 0, 1, 1.05); return; }
		if (match.tick >= nextLook) { nextLook = match.tick + 8; target = pick(); }
		if (target != null && !hostile(target)) target = null;
		Vec3 wish = Vec3.ZERO;
		double s = track.nearest(pos), dir = team == Team.A ? 1 : -1;
		if (target != null) {
			double d = reach(target); face(target.center());
			if (d <= type.range) { if (match.tick >= nextAttack) attack(target); }
			else wish = new Vec3(target.pos.x - pos.x, 0, target.pos.z - pos.z).normalize();
		} else {
			Vec3 a = track.at(s + dir * 3), b = track.at(s + dir * 4); Vec3 along = new Vec3(b.x - a.x, 0, b.z - a.z); along = along.lengthSqr() < 1e-6 ? new Vec3(dir, 0, 0) : along.normalize();
			Vec3 goal = a.add(new Vec3(-along.z, 0, along.x).scale(side));
			wish = new Vec3(goal.x - pos.x, 0, goal.z - pos.z).normalize();
			yaw = (float) Math.toDegrees(Math.atan2(-wish.x, wish.z)); pitch = 0;
		}
		float sp = 4.0f * (1 - Math.min(0.75f, status.sum(Status.Type.SLOW))) * (status.has(Status.Type.ROOT) ? 0 : 1) * (1 + status.sum(Status.Type.HASTE));
		boolean jump = false;
		if (wish != Vec3.ZERO && sp > 0 && match.tick % 10 == id % 10) { if (pos.distanceToSqr(lastPos) < 0.2) stuck++; else stuck = 0; lastPos = pos; }
		if (stuck > 0) jump = true;
		if (stuck > 12) { Vec3 p = match.ground(track.at(s + dir * 3).add(0, 1.5, 0)); pos = p; stuck = 0; }
		Body.walk(this, wish, sp, jump, 0.45, 1, 1.05);
		if (pos.y < match.arena.minY + 2) removed = true;
	}

	private double reach(Unit t) { return Math.max(0, Math.sqrt(Math.pow(t.pos.x - pos.x, 2) + Math.pow(t.pos.z - pos.z, 2)) - t.width / 2 - width / 2); }

	private Unit pick() {
		Unit best = null; double bs = 1e9;
		for (Unit u : match.units()) {
			if (!hostile(u) || u.kind == UnitKind.NEUTRAL || u.model.isEmpty()) continue;
			double d = reach(u); double see = u.kind == UnitKind.STRUCTURE ? type.range + 3 : 13;
			if (d > see || Math.abs(u.pos.y - pos.y) > 8) continue;
			if (u.status.has(Status.Type.INVULNERABLE) || u instanceof Structure st && st.locked()) continue;
			double sc = d + (u.kind == UnitKind.HERO ? 5 : 0) + (type == Type.TARAN && u.kind != UnitKind.STRUCTURE ? 8 : 0) - (u == target ? 2 : 0);
			if (u instanceof Hero h && h.lastDealtTick > match.tick - 40 && h.score != null && hurtingAllyHero(h)) sc -= 6;
			if (sc < bs && (d < 3 || match.combat.sees(eye(), u.center()) || u.kind == UnitKind.STRUCTURE)) { bs = sc; best = u; }
		}
		return best;
	}

	private boolean hurtingAllyHero(Hero h) { for (Hero a : match.heroes) if (a.team == team && a.lastAttacker == h && match.tick - a.lastHurtTick < 40 && a.dist(this) < 14) return true; return false; }

	private void attack(Unit t) {
		nextAttack = match.tick + type.every; play("attack");
		float dmg = type.dmg * power * (t.kind == UnitKind.STRUCTURE ? type == Type.TARAN ? 3.2f : 1.1f : t.kind == UnitKind.HERO ? 0.8f : 1);
		if (type == Type.PROCARZ) afterUnlessStunned(8, () -> {
			if (!hostile(t)) return; Vec3 from = pos.add(0, 1.2, 0).add(lookFlat().scale(0.5)); Vec3 d = t.center().subtract(from); double time = Math.max(4, d.length() / 1.1);
			match.projectile(this, "procarz.kamyk", from, d.scale(1 / time).add(0, 0.03 * time / 2, 0)).gravity(0.03).radius(0.25).life(40)
				.onUnit((p, h) -> match.combat.deal(this, h.unit(), dmg, h.unit().kind == UnitKind.STRUCTURE ? Dmg.Type.STRUCTURE : Dmg.Type.WEAPON, "procarz", h.at(), false)).spawn();
			sound("procarz.strzal", 0.5f, 1);
		});
		else afterUnlessStunned(type == Type.TARAN ? 14 : 8, () -> {
			if (hostile(t) && reach(t) < type.range + 1.2) { match.combat.deal(this, t, dmg, t.kind == UnitKind.STRUCTURE ? Dmg.Type.STRUCTURE : Dmg.Type.WEAPON, type.model, t.center(), false); match.fx(type.model + ".hit", this, pos.add(lookFlat().scale(1.2)).add(0, 0.8, 0)); }
			sound(type.model + ".atak", type == Type.TARAN ? 0.9f : 0.5f, 1);
		});
	}

	@Override public void push(Vec3 v) { if (type == Type.TARAN) v = v.scale(0.35); vel = vel.add(v); if (v.y > 0.05) onGround = false; }

	@Override protected void onDeath(Dmg d) { dead = true; play("death"); after(1, () -> {}); deadAt = match.tick; }
	private int deadAt;
	boolean gone() { return dead && match.tick - deadAt > 34; }
}
