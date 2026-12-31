package niskowoda.client.input;

import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import niskowoda.core.Body;
import niskowoda.net.Net;

/** Movement of our own hero that the server orders: pushes, dashes, leaps, riding on somebody. */
public final class Motion {
	private static Vec3[] path; private static int at; private static float keep; private static int carrier; private static Vec3 seat = Vec3.ZERO; private static Vec3 lastPoint; private static double fly;

	private Motion() {}

	public static void clear() { path = null; carrier = 0; fly = 0; }
	public static boolean forced() { return path != null || carrier != 0 || fly > 0; }
	public static boolean carried() { return carrier != 0; }

	public static void force(int kind, int id, Vec3 v) {
		LocalPlayer p = Minecraft.getInstance().player; if (p == null) return;
		switch (kind) {
			case Net.FORCE_ADD -> { path = null; carrier = 0; p.setDeltaMovement(p.getDeltaMovement().add(v)); }
			case Net.FORCE_SET -> { clear(); p.setDeltaMovement(v); }
			case Net.FORCE_STOP -> clear();
			case Net.FORCE_FLY -> { clear(); fly = v.x; }
			case Net.FORCE_ATTACH -> { clear(); carrier = id; seat = v; }
			default -> {}
		}
	}

	public static void path(Vec3[] p, float k) { path = p.length == 0 ? null : p; at = 0; keep = k; carrier = 0; fly = 0; LocalPlayer pl = Minecraft.getInstance().player; lastPoint = pl == null ? null : pl.position(); }

	public static void face(float yaw) { LocalPlayer p = Minecraft.getInstance().player; if (p != null) { p.setYRot(yaw); p.yRotO = yaw; p.setXRot(0); p.xRotO = 0; } }

	/** Called instead of vanilla walking. Returns true when the step was done here. */
	public static boolean travel(LocalPlayer p) {
		if (!World.playing()) return false; p.fallDistance = 0;
		if (carrier != 0) { UnitView u = World.unit(carrier); if (u == null) { carrier = 0; return false; } double a = Math.toRadians(u.yaw), c = Math.cos(a), s = Math.sin(a); Vec3 to = u.pos.add(-c * seat.x - s * seat.z, seat.y, -s * seat.x + c * seat.z); p.setPos(to); p.setDeltaMovement(Vec3.ZERO); return true; }
		if (path != null) { Vec3 to = path[at], d = to.subtract(p.position()); if (d.lengthSqr() > 36) { path = null; return false; } p.move(MoverType.SELF, d); Vec3 step = lastPoint == null ? d : to.subtract(lastPoint); lastPoint = to; if (++at >= path.length) { path = null; p.setDeltaMovement(step.scale(keep)); } else p.setDeltaMovement(step); return true; }
		if (fly > 0) { Vec3 v = Body.glide(p.getDeltaMovement(), p.getYRot(), p.getXRot(), fly); p.setDeltaMovement(v); p.move(MoverType.SELF, v); return true; }
		return false;
	}
}
