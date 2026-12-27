package niskowoda.core;

import net.minecraft.world.phys.Vec3;

/** A capsule in the unit's own space: +Z is where the unit faces at yaw 0, y is up, origin at the feet. */
public record HitShape(double ax, double ay, double az, double bx, double by, double bz, double r, boolean weak) {
	/** Upright body capsule from y0 to y1. */
	public static HitShape body(double y0, double y1, double r) { return new HitShape(0, y0 + r, 0, 0, Math.max(y0 + r, y1 - r), 0, r, false); }

	public static HitShape sphere(double x, double y, double z, double r, boolean weak) { return new HitShape(x, y, z, x, y, z, r, weak); }

	public static HitShape bar(double ax, double ay, double az, double bx, double by, double bz, double r) { return new HitShape(ax, ay, az, bx, by, bz, r, false); }

	public static Vec3 rotate(double x, double y, double z, float yawDeg) {
		double a = Math.toRadians(yawDeg), c = Math.cos(a), s = Math.sin(a);
		return new Vec3(x * c - z * s, y, x * s + z * c);
	}

	public Vec3 a(Vec3 base, float yaw) { return base.add(rotate(ax, ay, az, yaw)); }

	public Vec3 b(Vec3 base, float yaw) { return base.add(rotate(bx, by, bz, yaw)); }
}
