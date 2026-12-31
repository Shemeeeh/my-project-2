package niskowoda.match;

import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import niskowoda.core.Unit;

/**
 * Every change of the arena goes through here and is always undone. A change belongs to a group; a group ends by time,
 * by {@link #remove(Group)}, or when its unit dies (walls with health).
 */
public final class TempBlocks {
	public static final class Group {
		public final List<BlockPos> cells = new ArrayList<>();
		public int until;
		/** Unit that takes the damage when somebody shoots these blocks; may be null. */
		public Unit unit;
		/** Who made it; may be null. */
		public Unit by;
		public Runnable onEnd;
		boolean gone;
		public boolean alive() { return !gone; }
	}

	private static final class Cell { BlockState original; Group group; }

	private static final int FLAGS = Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE | Block.UPDATE_SUPPRESS_DROPS;
	private final Match m;
	private final Long2ObjectOpenHashMap<Cell> cells = new Long2ObjectOpenHashMap<>();
	private final List<Group> groups = new ArrayList<>();

	TempBlocks(Match m) { this.m = m; }

	/** Places blocks for some ticks. A null state means air (a hole). Cells already changed by someone else, and protected cells, are skipped. */
	public Group place(Map<BlockPos, BlockState> what, int ticks, Unit unit) {
		Group g = new Group(); g.until = m.tick + ticks; g.unit = unit; g.by = unit != null ? unit : m.acting;
		for (Map.Entry<BlockPos, BlockState> e : what.entrySet()) {
			BlockPos p = e.getKey().immutable();
			if (cells.containsKey(p.asLong()) || m.arena.isProtected(p)) continue;
			Cell c = new Cell(); c.original = m.level.getBlockState(p); c.group = g;
			BlockState s = e.getValue() == null ? net.minecraft.world.level.block.Blocks.AIR.defaultBlockState() : e.getValue();
			if (c.original == s) continue;
			cells.put(p.asLong(), c); g.cells.add(p); m.level.setBlock(p, s, FLAGS);
		}
		groups.add(g); return g;
	}

	public Group place(BlockPos p, BlockState s, int ticks, Unit unit) { return place(new HashMap<>(Map.of(p, s)), ticks, unit); }

	/** The block that is there when nobody changes anything. */
	public BlockState original(BlockPos p) { Cell c = cells.get(p.asLong()); return c == null ? m.level.getBlockState(p) : c.original; }

	public boolean changed(BlockPos p) { return cells.containsKey(p.asLong()); }

	/** Wall unit behind a block, or null. */
	public Unit unitAt(BlockPos p) { Cell c = cells.get(p.asLong()); return c == null || c.group.unit == null || !c.group.unit.alive() ? null : c.group.unit; }

	/** Groups with at least one block within r of a point. */
	public List<Group> near(Vec3 c, double r) { List<Group> l = new ArrayList<>(); for (Group g : groups) for (BlockPos p : g.cells) if (p.distToCenterSqr(c) <= r * r) { l.add(g); break; } return l; }

	public void remove(Group g) {
		if (g.gone) return; g.gone = true;
		for (BlockPos p : g.cells) { Cell c = cells.remove(p.asLong()); if (c != null) m.level.setBlock(p, c.original, FLAGS); }
		groups.remove(g);
		if (g.onEnd != null) g.onEnd.run();
	}

	void tick() { for (Group g : new ArrayList<>(groups)) if (m.tick >= g.until || g.unit != null && !g.unit.alive()) remove(g); }

	public void clear() { for (Group g : new ArrayList<>(groups)) { g.onEnd = null; remove(g); } }
}
