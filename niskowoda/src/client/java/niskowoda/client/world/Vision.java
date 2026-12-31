package niskowoda.client.world;

import java.util.HashMap;
import java.util.Map;
import net.minecraft.client.renderer.fog.FogData;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import niskowoda.core.Zone;

/**
 * Shortens how far this player can see (smoke, darkness, thick water). Call {@link #limit} every client tick or frame while it lasts;
 * it fades in and out by itself. The shortest limit wins. Works through the normal fog, so Sodium shows the same.
 */
public final class Vision {
	private Vision() {}

	private static final class Veil { double blocks; int rgb; float in; long seen; }
	private static final Map<String, Veil> VEILS = new HashMap<>(); private static long last;

	/** blocks = where nothing is visible any more, rgb = colour of the haze. */
	public static void limit(String tag, double blocks, int rgb) { Veil v = VEILS.computeIfAbsent(tag, k -> new Veil()); v.blocks = blocks; v.rgb = rgb; v.seen = System.nanoTime(); }

	/** Distance beyond which names, health bars and markers must be hidden. */
	public static double range() { double r = 1e9; for (Veil v : VEILS.values()) if (v.in > 0.5f) r = Math.min(r, v.blocks); return r; }

	/** Is there smoke between two points? */
	public static boolean smoky(Vec3 a, Vec3 b) { for (ZoneView z : World.zones.values()) if (z.look != null && z.look.opaque() && Zone.inside(a, b, z.pos, z.radius) > Zone.SMOKE_DEPTH) return true; return false; }

	public static void clear() { VEILS.clear(); }

	public static void apply(FogData f) {
		long now = System.nanoTime(), hold = Math.max(150_000_000L, 2 * (now - last)); float dt = last == 0 ? 0 : Math.min(0.1f, (now - last) / 1e9f); last = now; if (VEILS.isEmpty()) return;
		VEILS.values().removeIf(v -> { boolean on = now - v.seen < hold; v.in = Math.clamp(v.in + (on ? dt * 3 : -dt * 2), 0f, 1f); return !on && v.in <= 0; });
		for (Veil v : VEILS.values()) {
			float k = v.in * v.in * (3 - 2 * v.in); float end = (float) v.blocks / Math.max(0.02f, k); if (end >= f.environmentalEnd && end >= 200) continue;
			f.environmentalEnd = Math.min(f.environmentalEnd, end); f.environmentalStart = Math.min(f.environmentalStart, f.environmentalEnd * 0.25f); f.skyEnd = Math.min(f.skyEnd, f.environmentalEnd); f.cloudEnd = Math.min(f.cloudEnd, f.environmentalEnd);
			f.color.set(Mth.lerp(k, f.color.x, (v.rgb >> 16 & 255) / 255f), Mth.lerp(k, f.color.y, (v.rgb >> 8 & 255) / 255f), Mth.lerp(k, f.color.z, (v.rgb & 255) / 255f), 1);
		}
	}
}
