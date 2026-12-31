package niskowoda.client.world;

import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Fx;
import niskowoda.client.fx.StatusFx;
import niskowoda.client.hero.HeroClient;
import niskowoda.client.input.AimMarker;
import niskowoda.client.model.Animator;
import niskowoda.core.Status;
import niskowoda.core.UnitKind;
import niskowoda.client.fx.Faults;

/** Draws every unit, projectile, zone and effect of the match. */
public final class UnitRenderer {
	private static final Draw DRAW = new Draw(); public static int drawn; /** Milliseconds this mod spent on drawing its things and the number of frames, for tests. */ public static double cost; public static int costs;

	private UnitRenderer() {}

	public static void render(net.minecraft.client.renderer.SubmitNodeCollector out, com.mojang.blaze3d.vertex.PoseStack stack, float pt) {
		if (!World.arena) return; long t0 = System.nanoTime(); Draw d = DRAW; d.begin(out, stack, pt); World.partial = pt; Frustum fr = Minecraft.getInstance().gameRenderer.mainCamera().getCullFrustum(); drawn = 0;
		if (World.lobby) LobbyStage.draw(d, pt); else for (UnitView u : World.units.values()) try { unit(u, d, fr, pt); } catch (RuntimeException e) { Faults.note("unit " + u.model, e); }
		for (ZoneView z : World.zones.values()) if (z.look != null) try { z.look.draw(z, d, pt); } catch (RuntimeException e) { Faults.note("zone " + z.kind, e); }
		for (ProjectileView p : World.projectiles.values()) if (p.look != null) try { p.look.draw(p, d, pt); } catch (RuntimeException e) { Faults.note("projectile " + p.kind, e); }
		 if (World.playing()) AimMarker.draw(d, pt); niskowoda.client.fx.Flood.draw(d, pt); Fx.draw(d, pt); d.end(); cost += (System.nanoTime() - t0) / 1e6; costs++;
	}

	/** How long a fallen unit stays to be seen, in ticks. */
	private static int fade(UnitView u) { return u.hero() ? 70 : u.model.equals("pustelnik") ? 96 : 34; }

	private static void unit(UnitView u, Draw d, Frustum fr, float pt) {
		if (u.model.isEmpty()) return; // a bare hit box, something else draws it
		Vec3 at = u.at(pt); double far = at.distanceTo(d.cam); if (far > 150 && u.kind != UnitKind.STRUCTURE) return; boolean gone = u.dead() && u.deadTick >= 0 && World.tick - u.deadTick > fade(u); if (gone && u.kind != UnitKind.STRUCTURE) return; double r = Math.max(u.width, u.height) * 0.9 + (u.kind == UnitKind.NEUTRAL ? 4 : 1.5); boolean seen = fr == null || fr.isVisible(new AABB(at.x - r, at.y - 1, at.z - r, at.x + r, at.y + u.top() + (u.hero() ? 2 : 5), at.z + r)); HeroClient hc = u.client(); if (hc != null && !u.dead()) hc.draw(u, d, pt);
		if (!seen) return; niskowoda.client.fx.UnitLook look = niskowoda.client.fx.Looks.unit(u.model); if (look != null) { drawn++; if (!u.dead()) look.draw(u, d, pt); return; } float alpha = u.has(Status.Type.UNSEEN) ? u.enemy() ? 0 : 0.35f : 1; if (hc != null) alpha = hc.alpha(u, alpha); if (alpha < 0.03f) return; boolean near = far < 55; Animator a = u.frame(pt, near); drawn++; if (a == null) { d.sprite(niskowoda.client.fx.Mat.GLOW, "dot", at.add(0, 0.9, 0), 1, 0, u.ally() ? 0xC05B6CFF : 0xC0FF5A4F); return; }
		if (u.mine()) { double c = d.cam.distanceTo(at.add(0, u.height * 0.7, 0)); if (c < 2.6) alpha = Math.min(alpha, (float) Math.max(0.12, (c - 1.3) / 1.3)); } if (gone) alpha = 1; else if (u.dead() && u.deadTick >= 0 && u.kind != UnitKind.STRUCTURE) { float t = World.tick - u.deadTick + pt, end = fade(u); if (t > end - 14) alpha = Math.max(0, (end - t) / 14); } if (alpha < 0.03f) return;
		int overlay = u.flash > 0 ? OverlayTexture.pack(0.55f, false) : OverlayTexture.NO_OVERLAY; int color = Math.round(alpha * 255) << 24 | StatusFx.tint(u); d.submit(a.pose, at, color, d.light(at.add(0, Math.min(1.2, u.height * 0.6), 0)), overlay); StatusFx.draw(u, a.pose, at, d, pt); if (far < 60 && !u.dead() && u.kind != UnitKind.STRUCTURE && (alpha > 0.4f || u.mine())) shadow(u, at, d);
	}

	private static void shadow(UnitView u, Vec3 at, Draw d) { double y = d.floor((int) Math.floor(at.x), at.y, (int) Math.floor(at.z)); if (Double.isNaN(y)) { for (int i = 1; i < 4 && Double.isNaN(y); i++) y = d.floor((int) Math.floor(at.x), at.y - i * 3, (int) Math.floor(at.z)); if (Double.isNaN(y)) return; } float h = (float) (at.y - y), a = Math.max(0, 1 - h / 7); if (a > 0) d.ground(niskowoda.client.fx.Mat.SOFT, "shadow", new Vec3(at.x, y, at.z), Math.max(0.45f, u.width * 0.85f) * (1 + h * 0.06f), 0, Math.round(a * 130) << 24 | 0x101828); }
}
