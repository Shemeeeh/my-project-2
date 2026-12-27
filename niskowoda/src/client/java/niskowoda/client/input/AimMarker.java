package niskowoda.client.input;

import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Mat;
import niskowoda.client.world.CameraRig;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import niskowoda.hero.AbilityDef;
import niskowoda.hero.HeroDef;

/** Shows where an ability will land while its key is held. Follows the same rules as Hero.aimGround on the server. */
public final class AimMarker {
	private AimMarker() {}

	/** Point under the crosshair. */
	public static Vec3 point(double range) { Minecraft mc = Minecraft.getInstance(); LocalPlayer p = mc.player; Vec3 cam = CameraRig.pos, d = Vec3.directionFromRotation(p.getXRot(), p.getYRot()); Vec3 eye = p.position().add(0, 1.5, 0); Vec3 from = cam.add(d.scale(Math.max(0, eye.subtract(cam).dot(d)))); Vec3 to = from.add(d.scale(range + 2)); HitResult h = mc.level.clip(new ClipContext(from, to, ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, p)); return h.getType() == HitResult.Type.MISS ? to : h.getLocation(); }

	public static Vec3 ground(double range, float pt) { Minecraft mc = Minecraft.getInstance(); LocalPlayer pl = mc.player; Vec3 feet = pl.getPosition(pt), p = point(range + 12); Vec3 d = new Vec3(p.x - feet.x, 0, p.z - feet.z); if (d.length() > range) { d = d.normalize().scale(range); p = new Vec3(feet.x + d.x, p.y, feet.z + d.z); } Vec3 top = p.add(0, 0.6, 0); HitResult h = mc.level.clip(new ClipContext(top, top.add(0, -14, 0), ClipContext.Block.COLLIDER, ClipContext.Fluid.NONE, pl)); return h.getType() == HitResult.Type.MISS ? p : h.getLocation(); }

	public static UnitView ally(double range) { UnitView best = null; double bc = Math.cos(Math.toRadians(22)); LocalPlayer p = Minecraft.getInstance().player; Vec3 d = Vec3.directionFromRotation(p.getXRot(), p.getYRot()); for (UnitView u : World.all()) { if (!u.hero() || u.mine() || !u.ally() || u.dead() || u.pos.distanceTo(p.position()) > range) continue; double c = u.center(1).subtract(CameraRig.pos).normalize().dot(d); if (c > bc) { bc = c; best = u; } } return best; }

	public static void draw(Draw d, float pt) {
		int s = World.aiming; UnitView u = World.self(); HeroDef def = World.def(); if (s < 0 || s > 3 || u == null || u.dead() || def == null) return; if (u.client() != null && u.client().aim(s, u, d, pt)) return; AbilityDef a = def.abilities.get(s); Vec3 feet = u.at(pt); float yaw = u.yawAt(pt); int col = 0xD0FFF0C0, soft = 0x50FFF0C0; float spin = (World.tick + pt) * 1.5f;
		switch (a.aim()) {
			case GROUND -> { d.ground(Mat.GLOW, "aim_range", feet, a.range() + 0.4f, 0, 0x50FFFFFF); Vec3 g = ground(a.range(), pt); d.ground(Mat.GLOW, "aim_circle", g, a.size(), spin, col); }
			case LINE -> d.strip(Mat.GLOW, "aim_line", feet, yaw, a.range(), a.size(), col);
			case CONE -> d.ground(Mat.GLOW, a.size() < 25 ? "aim_cone_40" : a.size() < 40 ? "aim_cone_60" : "aim_cone_90", feet, a.range(), yaw + 180, col);
			case SELF -> d.ground(Mat.GLOW, "aim_circle", feet, a.size(), spin, col);
			case ALLY -> { d.ground(Mat.GLOW, "aim_range", feet, a.range() + 0.4f, 0, 0x50FFFFFF); UnitView t = ally(a.range()); if (t != null) { d.ground(Mat.GLOW, "aim_circle", t.at(pt), 1.2f, spin, 0xE0A8FFB8); d.beam(Mat.GLOW, "streak", u.center(pt), t.center(pt), 0.12f, 1, 0, soft); } }
			default -> {}
		}
	}
}
