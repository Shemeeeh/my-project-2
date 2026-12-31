package niskowoda.hero.pomalu;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import niskowoda.core.Unit;
import niskowoda.core.UnitKind;
import niskowoda.hero.Hero;
import niskowoda.match.Match;
import niskowoda.match.TempBlocks;

/** Real holes in the arena. When the ground comes back, whoever is still inside is lifted out. */
final class Pit {
	private Pit() {}

	static TempBlocks.Group dig(Match m, List<BlockPos> cells, int ticks) {
		Map<BlockPos, BlockState> air = new HashMap<>(); for (BlockPos p : cells) air.put(p, null); return replace(m, air, ticks);
	}

	static TempBlocks.Group replace(Match m, Map<BlockPos, BlockState> what, int ticks) {
		TempBlocks.Group g = m.blocks.place(what, ticks, null); g.onEnd = () -> { for (Unit u : m.units()) if (walks(u)) lift(m, u, g.cells); }; return g;
	}

	static boolean walks(Unit u) { return u.alive() && u.kind != UnitKind.STRUCTURE && u.kind != UnitKind.DEPLOYABLE; }

	private static void lift(Match m, Unit u, List<BlockPos> cells) {
		boolean in = false; var box = u.box().deflate(0.05); for (BlockPos p : cells) if (box.intersects(p.getX(), p.getY(), p.getZ(), p.getX() + 1, p.getY() + 1, p.getZ() + 1)) { in = true; break; }
		if (!in || m.level.noCollision(box)) return;
		for (int i = 1; i <= 6; i++) {
			Vec3 to = new Vec3(u.pos.x, Math.floor(u.pos.y) + i, u.pos.z); if (!m.level.noCollision(u.box(to).deflate(0.05))) continue;
			if (u instanceof Hero h) { h.teleport(to.add(0, 0.05, 0)); h.launch(new Vec3(0, 0.34, 0)); } else { u.pos = to; u.vel = new Vec3(0, 0.34, 0); } return;
		}
	}
}
