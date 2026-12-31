package niskowoda.client.hero.pomalu;

import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.model.Models;
import niskowoda.client.model.NkModel;
import niskowoda.client.model.Pose;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/** The clump of Wyrwa: a ragged model below, the real blocks he has taken as its crust. */
final class Clump {
	private Clump() {}

	/** Turned like {@link Draw#mesh}. */
	static Quaternionf turn(float yaw, float pitch, float roll) { return new Quaternionf().rotateY(rad(180 - yaw)).rotateX(rad(pitch)).rotateZ(rad(roll)); }

	/** @param foot middle of the underside */
	static void draw(Draw d, Turf t, Vec3 foot, Quaternionf turn, float scale, float share) {
		Vector3f up = turn.transform(new Vector3f(0, 2 * scale, 0)); Vec3 top = foot.add(up.x, up.y, up.z); int light = brighter(d.light(foot.add(0, 0.5, 0)), brighter(d.light(top), d.light(foot.add(0, 2.8, 0))));
		earth(d, foot, turn, scale * 0.995f, light); if (t != null) t.crust(d, top, turn, scale, share, light);
	}

	/** The ragged model alone, lit as the caller says: its feet are often still inside the ground. */
	static void earth(Draw d, Vec3 foot, Quaternionf turn, float scale, int light) {
		NkModel m = Models.get("pomalu_bryla"); if (m == null) return; Vector3f e = turn.getEulerAnglesYXZ(new Vector3f()); Pose p = new Pose(m); p.build(foot, 180 - deg(e.y), deg(e.x), deg(e.z), scale, 0); d.submit(p, foot, -1, light, OverlayTexture.NO_OVERLAY);
	}

	private static int brighter(int a, int b) { return Math.max(a & 0xFFFF, b & 0xFFFF) | Math.max(a >>> 16, b >>> 16) << 16; }

	private static float rad(float a) { return (float) Math.toRadians(a); }
	private static float deg(float a) { return (float) Math.toDegrees(a); }
}
