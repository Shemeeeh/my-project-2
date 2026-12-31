package niskowoda.client.world;

import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Fx;
import niskowoda.client.input.Motion;
import niskowoda.core.Status;
import niskowoda.hero.HeroDef;

/** Where the camera is: over the shoulder in a match, on the pier in the lobby, around an ally while dead. */
public final class CameraRig {
	private CameraRig() {}

	/** 1 = right shoulder, -1 = left. */
	public static int side = 1;
	public static Vec3 pos = Vec3.ZERO; public static float yaw, pitch; private static float sideNow = 1, zoomNow = 1, distNow = 4, frame = 0.016f; private static long last; private static double smoothY = Double.NaN;
	/** Set by test scripts: fixed camera. */
	public static Vec3 fixedPos; public static float fixedYaw, fixedPitch;

	public static boolean active() { return World.arena && Minecraft.getInstance().player != null && (World.lobby || World.joined && !World.spectator || fixedPos != null); }

	/** Camera position relative to the feet, sent to the server for aiming. */
	public static Vec3 aimFrom(LocalPlayer p) { Vec3 feet = p.position(); return compute(p, feet, p.getYRot(), p.getXRot(), World.def(), false).subtract(feet); }

	private static Vec3 clip(ClientLevel l, LocalPlayer p, Vec3 a, Vec3 b, double margin) { HitResult h = l.clip(new ClipContext(a, b, ClipContext.Block.VISUAL, ClipContext.Fluid.NONE, p)); if (h.getType() == HitResult.Type.MISS) return b; Vec3 d = b.subtract(a); double len = d.length(); if (len < 1e-4) return a; return a.add(d.scale(Math.max(0, h.getLocation().distanceTo(a) - margin) / len)); }

	private static Vec3 compute(LocalPlayer p, Vec3 feet, float yaw, float pitch, HeroDef def, boolean smooth) {
		ClientLevel l = Minecraft.getInstance().level; Vec3 c = def == null ? new Vec3(0.9, 1.75, 3.6) : def.camera; UnitView u = World.self(); if (u != null && u.client() != null) c = c.add(u.client().camera(u));
		Vec3 look = Vec3.directionFromRotation(pitch, yaw), r = Vec3.directionFromRotation(0, yaw + 90); Vec3 pivot = feet.add(0, c.y, 0); Vec3 sh = clip(l, p, pivot, pivot.add(r.scale(c.x * (smooth ? sideNow : side))), 0.22);
		// closer when looking up, a little further when looking down
		double back = c.z * (pitch < 0 ? 1 + pitch / 90 * 0.45 : 1 + pitch / 90 * 0.15); Vec3 want = sh.subtract(look.scale(back)); Vec3 got = clip(l, p, sh, want, 0.25); Vec3 up = clip(l, p, sh.add(0, 0.18, 0), want.add(0, 0.18, 0), 0.25), dn = clip(l, p, sh.add(0, -0.18, 0), want.add(0, -0.18, 0), 0.25); double d = Math.min(got.distanceTo(sh), Math.min(up.distanceTo(sh.add(0, 0.18, 0)), dn.distanceTo(sh.add(0, -0.18, 0))));
		if (smooth) { if (d < distNow) distNow = (float) d; else distNow += (float) (d - distNow) * (1 - (float) Math.exp(-frame * 7.5f)); d = Math.min(d, distNow); } return sh.subtract(look.scale(d));
	}

	/** Called every frame from the camera mixin. */
	public static void update(float pt) {
		Minecraft mc = Minecraft.getInstance(); LocalPlayer p = mc.player; long now = System.nanoTime(); float dt = last == 0 ? 0.016f : Math.min(0.4f, (now - last) / 1e9f); last = now; frame = dt;
		if (fixedPos != null) { pos = fixedPos; yaw = fixedYaw; pitch = fixedPitch; return; }
		if (World.lobby) { double t = now / 1e9; Vec3 d = World.lobbyLook.add(0, 1.15, 0).subtract(World.lobbyCamera); pos = World.lobbyCamera.add(Math.sin(t * 0.23) * 0.12, Math.sin(t * 0.31) * 0.06, 0); yaw = (float) Math.toDegrees(Math.atan2(-d.x, d.z)) + (float) Math.sin(t * 0.17) * 0.6f; pitch = (float) -Math.toDegrees(Math.atan2(d.y, Math.hypot(d.x, d.z))); return; }
		UnitView self = World.self(); yaw = p.getViewYRot(pt); pitch = p.getViewXRot(pt); sideNow += (side - sideNow) * (1 - (float) Math.exp(-dt * 12));
		if (self != null && self.dead()) { UnitView t = self; if (World.tick - self.deadTick > 50) for (UnitView u : World.all()) if (u.hero() && u.ally() && !u.dead() && u != self) { t = u; break; } Vec3 c = t.at(pt).add(0, 1.6, 0); pos = clip(mc.level, p, c, c.subtract(Vec3.directionFromRotation(Math.max(5, pitch), yaw).scale(6)), 0.3); return; }
		Vec3 feet = new Vec3(Mth.lerp(pt, p.xo, p.getX()), Mth.lerp(pt, p.yo, p.getY()), Mth.lerp(pt, p.zo, p.getZ()));
		// steps of stairs and slabs: follow the height softly while walking
		if (Double.isNaN(smoothY) || Math.abs(smoothY - feet.y) > 1.6 || !p.onGround() || Motion.forced()) smoothY = feet.y; else smoothY += (feet.y - smoothY) * (1 - Math.exp(-dt * 16)); feet = new Vec3(feet.x, smoothY, feet.z);
		pos = compute(p, feet, yaw, pitch, World.def(), true); if (self != null && self.client() != null) pitch = Math.clamp(pitch + self.client().tilt(self), -89, 89); float s = Fx.shakeNow(); if (s > 0) { double t = now / 1e9 * 38; yaw += (float) Math.sin(t * 1.1) * s * 1.6f; pitch += (float) Math.cos(t * 1.37) * s * 1.6f; }
	}

	public static float fov(float base) {
		if (World.lobby || fixedPos != null) return fixedPos != null ? 70 : 50; UnitView u = World.self(); if (u == null) return base; float z = World.def().fov * (u.client() == null ? 1 : u.client().zoom(u)); if (u.has(Status.Type.HASTE)) z *= 1.05f; if (Motion.forced()) z *= 1.04f; zoomNow += (z - zoomNow) * (1 - (float) Math.exp(-frame * 12)); return base * zoomNow;
	}
}
