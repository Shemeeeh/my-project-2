package niskowoda.client.fx;

import net.minecraft.resources.Identifier;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.world.World;
import niskowoda.match.Director;

/** The sea that rises in the crypt after 18:00: a moving surface around the camera, drawn from small tiles. */
public final class Flood {
	private Flood() {}

	private static final Identifier[] WATER = {tex("wave_mid"), tex("wave_mid_1"), tex("wave_deep"), tex("wave_mid_2"), tex("wave_pale")};
	private static Identifier tex(String n) { return Identifier.fromNamespaceAndPath("niskowoda", "textures/block/" + n + ".png"); }
	private static final int X0 = -84, X1 = 84, Z0 = -54, Z1 = 30, REACH = 26;

	private static double level() { return World.joined ? Director.seaLevel(World.match.time) : -100; }
	/** The camera is in the crypt and below the surface. */
	public static boolean under(Vec3 c) { return c.y < level() && c.x > X0 && c.x < X1 && c.z > Z0 && c.z < Z1; }

	private static double wave(double x, double z, float t) { return Math.sin(x * 0.55 + t * 0.07) * 0.09 + Math.sin(z * 0.8 - t * 0.05) * 0.07; }

	public static void draw(Draw d, float pt) {
		double y = level(); Vec3 c = d.cam; if (y < 0 || c.y > 66 || c.x < X0 - REACH || c.x > X1 + REACH || c.z < Z0 - REACH || c.z > Z1 + REACH) return; float t = World.tick + pt;
		for (int x = Math.max(X0, (Mth.floor(c.x) - REACH) & ~1); x < Math.min(X1, c.x + REACH); x += 2) for (int z = Math.max(Z0, (Mth.floor(c.z) - REACH) & ~1); z < Math.min(Z1, c.z + REACH); z += 2) {
			double far = Math.hypot(x + 1 - c.x, z + 1 - c.z); if (far > REACH) continue; int pick = Math.floorMod(x * 31 + z * 17 + (int) (t / 14), 11); Identifier tex = WATER[pick == 0 ? 4 : pick % 4];
			d.quad(Mat.SOFT, tex, new Vec3(x, y + wave(x, z, t), z), new Vec3(x, y + wave(x, z + 2, t), z + 2), new Vec3(x + 2, y + wave(x + 2, z + 2, t), z + 2), new Vec3(x + 2, y + wave(x + 2, z, t), z), 0, 0, 1, 1, Draw.alpha(0xFFCFF4EC, 0.62f * (float) Math.min(1, (REACH - far) / 6)), Draw.alpha(0xFFCFF4EC, 0.62f * (float) Math.min(1, (REACH - far) / 6)));
		}
	}
}
