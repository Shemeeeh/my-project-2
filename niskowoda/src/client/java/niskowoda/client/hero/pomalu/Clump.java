package niskowoda.client.hero.pomalu;

import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/** The clump of Wyrwa: a ragged model below, the real blocks he has taken as its crust. */
final class Clump {
	private Clump() {}

	/** Turned like {@link Draw#mesh}. */
	static Quaternionf turn(float yaw, float pitch, float roll) { return new Quaternionf().rotateY(rad(180 - yaw)).rotateX(rad(pitch)).rotateZ(rad(roll)); }

	/** @param foot middle of the underside */
	static void draw(Draw d, Turf t, Vec3 foot, Quaternionf turn, float scale, float share) {
		Vector3f e = turn.getEulerAnglesYXZ(new Vector3f()), up = turn.transform(new Vector3f(0, 2 * scale, 0)); d.mesh("pomalu_bryla", foot, 180 - deg(e.y), deg(e.x), deg(e.z), scale * 0.995f);
		if (t != null) t.crust(d, foot.add(up.x, up.y, up.z), turn, scale, share, d.light(foot.add(0, 1.5, 0)));
	}

	private static float rad(float a) { return (float) Math.toRadians(a); }
	private static float deg(float a) { return (float) Math.toDegrees(a); }
}
