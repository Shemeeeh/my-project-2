package niskowoda.hero.krynia;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import niskowoda.core.Unit;

/** Shapes of the streams, the wall and the pillars. Server and client use the same ones, so the marker on the ground never lies. */
public final class Rock {
	private Rock() {}

	/** One column of blocks. {@code along} runs on the axis of the wall, {@code side} across it. */
	public record Column(int x, int z, double along, double side) {}

	public static final float WATER_LENGTH = 12, EMBER_HALF = 5, WIDTH = 2, WALL_LENGTH = 5, WALL_HALF = 0.95f;
	/** Ticks before a stream reaches the ground, and how fast it runs then. */
	private static final float WATER_DELAY = 4, WATER_SPEED = 1.3f, EMBER_DELAY = 8, EMBER_SPEED = 0.9f;
	/** The middle pillar first, then a stair around it, lowest step on the caster's side. */
	public static final int PILLARS = 6;
	private static final int[] STEPS = {5, 1, 2, 3, 4, 5};
	public static final float PILLAR = 1.95f, RING = 3.9f, TOWER = 6;

	/** How far a liquid has run after some ticks. */
	public static float run(boolean ember, float age) { return ember ? (age - EMBER_DELAY) * EMBER_SPEED + 0.6f : (age - WATER_DELAY) * WATER_SPEED; }

	/** Has the liquid come this far? Water runs from its start, embers spread from the middle to both ends. */
	public static boolean flowed(boolean ember, double along, float middle, float age) {
		return Math.abs(along - (ember ? middle : 0)) <= run(ember, age);
	}

	/** Start of a wall as long as possible around {@code middle} on a stream of the given length. */
	public static double wallStart(double middle, double length) { return Math.max(0, Math.min(middle - WALL_LENGTH / 2, length - WALL_LENGTH)); }

	public static List<Column> wall(Vec3 start, float yaw, double length) {
		Vec3 f = Unit.dir(yaw, 0), r = Unit.dir(yaw + 90, 0);
		return pick(start.add(f.scale(length / 2)), length / 2 + 1, (dx, dz) -> {
			double along = dx * f.x + dz * f.z + length / 2, side = dx * r.x + dz * r.z; return along < 0 || along > length || Math.abs(side) > WALL_HALF ? null : new double[]{along, side};
		});
	}

	public static int wallHeight(Column c, double length) { return c.along < 0.8 || c.along > length - 0.8 ? 3 - hash(c.x, c.z) % 2 : 3 + (hash(c.x, c.z) % 4 == 0 ? 1 : 0); }

	/** @param yaw direction from the middle to the lowest step */
	public static Vec3 pillarAt(Vec3 middle, float yaw, int i) { return i == 0 ? middle : middle.add(Unit.dir(yaw + (i - 1) * 72, 0).scale(RING)); }

	public static List<Column> pillar(Vec3 at) { return pick(at, PILLAR + 0.5, (dx, dz) -> dx * dx + dz * dz > PILLAR * PILLAR ? null : new double[]{0, 0}); }

	public static int pillarHeight(int i) { return STEPS[i]; }

	private interface Test { double[] at(double dx, double dz); }

	private static List<Column> pick(Vec3 mid, double r, Test t) {
		List<Column> l = new ArrayList<>();
		for (int x = Mth.floor(mid.x - r); x <= Mth.floor(mid.x + r); x++) for (int z = Mth.floor(mid.z - r); z <= Mth.floor(mid.z + r); z++) { double[] q = t.at(x + 0.5 - mid.x, z + 0.5 - mid.z); if (q != null) l.add(new Column(x, z, q[0], q[1])); }
		return l;
	}

	public static int hash(int a, int b) { int h = a * 73428767 ^ b * 912931; h ^= h >>> 13; h *= 1274126177; return (h ^ h >>> 16) & 0x7FFFFFFF; }
}
