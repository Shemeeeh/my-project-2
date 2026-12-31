package niskowoda.client.world;

import java.util.HashMap;
import java.util.Map;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.hero.HeroClients;
import niskowoda.client.model.Animator;
import niskowoda.client.model.Models;
import niskowoda.client.model.NkModel;

/** The picked heroes standing on the pier behind the hero select screen. */
public final class LobbyStage {
	private LobbyStage() {}

	/** Hero shown big in front; set by the lobby screen. */
	public static String shown = ""; public static float turn; private static String last = ""; private static Animator anim; private static int generation; private static long lastTime; private static final Map<Integer, Animator> OTHERS = new HashMap<>(); private static final Map<Integer, String> OTHER_ID = new HashMap<>();

	public static void draw(Draw d, float pt) {
		Vec3 dir = World.lobbyLook.subtract(World.lobbyCamera).multiply(1, 0, 1).normalize(), right = new Vec3(-dir.z, 0, dir.x); float face = (float) Math.toDegrees(Math.atan2(dir.x, -dir.z)); long now = System.nanoTime(); float dt = lastTime == 0 ? 0.016f : Math.min(0.1f, (now - lastTime) / 1e9f); lastTime = now;
		if (generation != Models.generation) { anim = null; OTHERS.clear(); OTHER_ID.clear(); generation = Models.generation; }
		if (!shown.isEmpty()) { if (!shown.equals(last) || anim == null) { NkModel m = Models.get(shown); anim = m == null ? null : new Animator(m); last = shown; if (anim != null) anim.play(m.clips.containsKey("select") ? "select" : "idle", 1); } if (anim != null) show(d, anim, World.lobbyLook, face + turn, dt); }
		// team mates further back on both sides
		int team = World.seat < 0 ? 0 : World.seat / 4, k = 0; for (int i = team * 4; i < team * 4 + 4; i++) { if (i == World.seat) continue; World.Seat s = World.seats[i]; int slot = k++; if (s.hero.isEmpty()) continue; if (!s.hero.equals(OTHER_ID.get(i))) { NkModel m = Models.get(s.hero); if (m == null) continue; Animator a = new Animator(m); if (m.clips.containsKey("select")) a.play("select", 1); OTHERS.put(i, a); OTHER_ID.put(i, s.hero); } double side = slot == 0 ? -3.4 : slot == 1 ? 3.4 : 5.6; Vec3 at = World.lobbyLook.add(right.scale(side)).add(dir.scale(3 + slot)); show(d, OTHERS.get(i), new Vec3(at.x, World.lobbyLook.y, at.z), face, dt); }
	}

	private static void show(Draw d, Animator a, Vec3 at, float yaw, float dt) { if (a.onEvent == null) a.onEvent = e -> { if (e.startsWith("show ") || e.startsWith("hide ")) a.pose.show(e.substring(5), e.charAt(0) == 's'); }; a.update(dt); a.pose.build(at, yaw, 0, 0, 1, dt); d.submit(a.pose, at, -1, d.light(at.add(0, 1, 0)), OverlayTexture.NO_OVERLAY); HeroClients.get(a.pose.model.id).stage(d, a.pose, at); }
}
