package niskowoda.match;

import net.minecraft.world.phys.Vec3;
import niskowoda.core.Team;
import niskowoda.core.Unit;
import niskowoda.core.UnitKind;
import niskowoda.hero.Hero;

/** Giant sea snail with amber in its body. Walks towards the pond of the team that stands next to it, faster with two. aux[0] = progress -1 (pond A) .. 1 (pond B), aux[1] = who leads it (0 nobody, 1 A, 2 B, 3 contested). */
public final class Snail extends Unit {
	private double s; private final double la, lb; boolean done;
	Snail(Match m) { super(m, UnitKind.NEUTRAL, Team.NEUTRAL, "slimak", m.arena.snail[0].at(0)); la = m.arena.snail[0].length(); lb = m.arena.snail[1].length(); width = 2.6f; height = 2.8f; hp = maxHp = 1; play("spawn"); }
	@Override public boolean targetable() { return false; }
	@Override public void tick() {
		prevPos = pos; if (done) return; int a = 0, b = 0;
		for (Hero h : match.heroes) if (!h.dead && h.pos.distanceToSqr(pos) < 42) { if (h.team == Team.A) a++; else b++; }
		aux[1] = a > 0 && b > 0 ? 3 : a > 0 ? 1 : b > 0 ? 2 : 0;
		double sp = (a > 0 && b == 0 ? -1 : b > 0 && a == 0 ? 1 : 0) * (Math.max(a, b) > 1 ? 3.6 : 2.4) / 20;
		s = Math.max(-la, Math.min(lb, s + sp)); Vec3 p = s <= 0 ? match.arena.snail[0].at(-s) : match.arena.snail[1].at(s);
		if (sp != 0) { Vec3 d = p.subtract(pos); if (d.horizontalDistanceSqr() > 1e-6) { float w = (float) Math.toDegrees(Math.atan2(-d.x, d.z)); yaw += Math.max(-4, Math.min(4, net.minecraft.util.Mth.wrapDegrees(w - yaw))); } pos = p; }
		aux[0] = (float) Math.round((s < 0 ? s / la : s / lb) * 100) / 100f;
		if (s <= -la + 0.05 || s >= lb - 0.05) { done = true; Team t = s < 0 ? Team.A : Team.B; play("death"); match.director.onSnail(t, pos); after(40, () -> removed = true); }
		else if (match.tick - bornTick > 20 * 75 && a + b == 0) { done = true; play("death"); after(40, () -> removed = true); }
	}
}
