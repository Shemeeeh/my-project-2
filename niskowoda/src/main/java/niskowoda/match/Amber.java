package niskowoda.match;

import net.minecraft.world.phys.Vec3;
import niskowoda.core.Body;
import niskowoda.core.Team;
import niskowoda.core.Unit;
import niskowoda.core.UnitKind;
import niskowoda.hero.Hero;

/** Resin dropped by a creature: soft at first (half value), hard after 2.5 s. Anybody can take it. aux[0] = hardened 0..1, aux[1] = value. */
public final class Amber extends Unit {
	private final int value; private final Team dropper;

	/** @param killers team that earned it */
	Amber(Match m, Team killers, Vec3 pos, int value) {
		super(m, UnitKind.DEPLOYABLE, Team.NEUTRAL, "bursztyn", pos); this.value = value; this.dropper = killers; width = 0.4f; height = 0.4f;
		vel = new Vec3((m.random.nextDouble() - 0.5) * 0.18, 0.28, (m.random.nextDouble() - 0.5) * 0.18); aux[1] = value; scale = value > 100 ? 1.5f : 1;
	}

	@Override public boolean targetable() { return false; }

	@Override public void tick() {
		prevPos = pos; int age = match.tick - bornTick;
		vel = vel.add(0, -0.05, 0).scale(0.98); if (vel.lengthSqr() > 1e-5 && !(onGround && Math.abs(vel.y) < 0.06)) { Body.move(this, vel, 0); if (onGround) vel = new Vec3(vel.x * 0.5, 0, vel.z * 0.5); }
		aux[0] = Math.round(Math.min(1, age / 50f) * 10) / 10f;
		if (age < 8) return;
		for (Hero h : match.heroes) {
			if (h.dead) continue; double d = h.pos.distanceToSqr(pos); boolean mine = h.team == dropper; double r = mine ? age < 50 ? 1.6 : 3 : 2;
			if (d > r * r) continue;
			boolean hard = age >= 50; int v = hard ? value : value / 2;
			match.director.reward(h.team, h.pos, v, h); match.fx("amber.take", h, pos, Vec3.ZERO, v, hard ? 1 : 0); match.sound(hard ? "bursztyn.twardy" : "bursztyn.miekki", pos, 0.7f, 1);
			if (!mine) { h.score.stolen += v; match.fx("amber.steal", h, pos, Vec3.ZERO, v, 0); }
			removed = true; return;
		}
		if (age > 300 || pos.y < match.arena.minY) removed = true;
	}
}
