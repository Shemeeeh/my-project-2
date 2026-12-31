package niskowoda.hero.pomalu;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import niskowoda.core.Unit;

/** Which pieces of ground Pomalu takes, and how they move. The client uses the same rules to draw them. */
public final class Ground {
	private Ground() {}

	/** Dywan: starts this far from his feet, ends there, half as wide, and slides this far. */
	public static final double NEAR = 2, FAR = 11, HALF = 1.5, SLIDE = 6;
	public static final int TELL = 10, PULL = 8, STAY = 50, BACK = 11;
	/** Duża pożyczka: rises, hangs, falls. */
	public static final int UP = 9, HANG = 50, FALL = 5;

	/** Wyrwa: 3x3 and two deep, with shallow corners to climb out. {@code top} is the middle block of the surface. */
	public static List<BlockPos> small(BlockPos top) {
		List<BlockPos> l = new ArrayList<>();
		for (int x = -1; x <= 1; x++) for (int z = -1; z <= 1; z++) for (int y = 1; y >= (x != 0 && z != 0 ? 0 : -1); y--) l.add(top.offset(x, y, z));
		return l;
	}

	/** Duża pożyczka: 9x9 and three deep, with stairs in the middle of each side. */
	public static List<BlockPos> large(BlockPos top) {
		List<BlockPos> l = new ArrayList<>();
		for (int x = -4; x <= 4; x++) for (int z = -4; z <= 4; z++) {
			int out = Math.max(Math.abs(x), Math.abs(z)), side = Math.min(Math.abs(x), Math.abs(z)); if (out == 4 && side == 4) continue;
			int depth = side <= 1 && out >= 3 ? 5 - out : 3;
			for (int y = 1; y > -depth; y--) l.add(top.offset(x, y, z));
		}
		return l;
	}

	/** Dywan: the surface blocks of the strip in front of the feet. */
	public static List<BlockPos> strip(BlockGetter level, Vec3 feet, float yaw) {
		List<BlockPos> l = new ArrayList<>(); BlockPos o = BlockPos.containing(feet.x, feet.y - 0.4, feet.z);
		for (int x = -12; x <= 12; x++) for (int z = -12; z <= 12; z++) {
			BlockPos c = o.offset(x, 0, z); if (!onStrip(feet, yaw, new Vec3(c.getX() + 0.5, feet.y, c.getZ() + 0.5), 0)) continue;
			for (int y = 1; y >= -2; y--) if (loose(level, c.above(y))) { l.add(c.above(y)); break; }
		}
		return l;
	}

	/** Is the point on the strip, after the strip has moved towards him by {@code moved} blocks? */
	public static boolean onStrip(Vec3 feet, float yaw, Vec3 p, double moved) {
		double s = along(feet, yaw, p) + moved, side = p.subtract(feet).dot(Unit.dir(yaw + 90, 0)); return s >= NEAR && s <= FAR && Math.abs(side) <= HALF;
	}

	public static double along(Vec3 feet, float yaw, Vec3 p) { return p.subtract(feet).dot(Unit.dir(yaw, 0)); }

	/** 0..1 how far the strip has come to him, some ticks after the ability started. */
	public static double pulled(double age) {
		double in = Math.clamp((age - TELL) / PULL, 0.0, 1.0), out = Math.clamp((age - TELL - PULL - STAY) / BACK, 0.0, 1.0);
		return 1 - Math.pow(1 - in, 2.6) - out * out * (3 - 2 * out);
	}

	/** A whole block with free space above: something one can pull out. */
	public static boolean loose(BlockGetter level, BlockPos p) {
		BlockState s = level.getBlockState(p); BlockPos up = p.above();
		return s.getRenderShape() == RenderShape.MODEL && s.isCollisionShapeFullBlock(level, p) && !s.hasBlockEntity() && level.getBlockState(up).getCollisionShape(level, up).isEmpty();
	}
}
