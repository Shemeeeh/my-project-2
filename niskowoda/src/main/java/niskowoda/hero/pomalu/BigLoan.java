package niskowoda.hero.pomalu;

import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.world.phys.Vec3;
import niskowoda.core.Deployable;
import niskowoda.core.HitShape;
import niskowoda.core.Status;
import niskowoda.core.Unit;
import niskowoda.core.Zone;
import niskowoda.hero.Hero;
import niskowoda.match.Match;
import niskowoda.match.TempBlocks;

/** Duża pożyczka: the slab hangs in the air above its hole and then comes back down. It returns even when he dies meanwhile. */
final class BigLoan {
	static final float DAMAGE = 240, HP = 700;
	private final PomaluKit kit; private final Hero h; private final Match m; private final BlockPos top; private final Vec3 rim; private final TempBlocks.Group pit; private Deployable slab; private boolean rubble;

	BigLoan(PomaluKit kit, BlockPos top) {
		this.kit = kit; h = kit.h; m = kit.m; this.top = top; rim = Vec3.atBottomCenterOf(top).add(0, 1, 0);
		List<BlockPos> cells = Ground.large(top); int high = 10; while (high > 4 && m.combat.clip(rim.add(0, 2.2, 0), rim.add(0, high + 3, 0)) != null) high--;
		Zone z = m.zone(h, "pomalu.plat", rim, 4.5f, Ground.UP + Ground.HANG + Ground.FALL).data(high, 0).onTick(this::tick).onEnd(q -> slam()).spawn();
		pit = Pit.dig(m, cells, 20 * 20); m.sound("pomalu.ult", rim, 2, 1);
		for (Unit u : inside()) if (h.hostile(u)) u.status.add(Status.Type.GROUNDED, "pomalu.dol", 1, 16, h);
		slab = new Deployable(h, "", rim.add(0, high - 1.5, 0), HP * (1 + 0.06f * (h.level - 1)), 0).size(9, 3).shapes(HitShape.bar(-3, 1.5, -3, -3, 1.5, 3, 1.6), HitShape.bar(0, 1.5, -3, 0, 1.5, 3, 1.6), HitShape.bar(3, 1.5, -3, 3, 1.5, 3, 1.6))
			.onKilled(d -> { rubble = true; z.b = 1; z.ticks = z.age + Ground.FALL; m.sendZone(z); m.fx("pomalu.peka", null, slab.pos.add(0, 1.5, 0), Vec3.ZERO, 0, 0); }).spawn(); slab.yaw = 0;
	}

	private List<Unit> inside() { return kit.combat.units(u -> Pit.walks(u) && Math.abs(u.pos.x - rim.x) < 4.6 && Math.abs(u.pos.z - rim.z) < 4.6 && u.pos.y < rim.y + 0.4 && u.pos.y > rim.y - 4); }

	private void tick(Zone z) {
		if (z.age == z.ticks - Ground.FALL && !rubble) { slab.finish(); m.sound("pomalu.a1", rim, 1.6f, 0.6f); }
		for (Unit u : inside()) if (h.team.enemyOf(u.team) && u.pos.y < rim.y - 0.6) u.status.add(Status.Type.SLOW, "pomalu.dol", 0.25f, 5, h);
	}

	private void slam() {
		if (!slab.removed) slab.finish(); m.sound("pomalu.ult_end", rim, 2, 1); m.fx("pomalu.oddane", null, rim, Vec3.ZERO, 4.5f, rubble ? 1 : 0);
		List<Unit> hit = kit.combat.units(u -> h.hostile(u) && Pit.walks(u) && u.pos.y < rim.y - 0.5 && u.pos.y > rim.y - 4 && Math.abs(u.pos.x - rim.x) < 4.7 && Math.abs(u.pos.z - rim.z) < 4.7);
		m.blocks.remove(pit); // lifts everybody out first
		for (Unit u : hit) { kit.combat.ability(h, u, rubble ? DAMAGE / 2 : DAMAGE, "pomalu.plat"); if (!rubble && u.alive()) u.status.add(Status.Type.STUN, "pomalu.plat", 1, 20, h); }
	}
}
