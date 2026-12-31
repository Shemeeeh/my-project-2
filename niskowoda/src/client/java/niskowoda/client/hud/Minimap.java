package niskowoda.client.hud;

import net.minecraft.world.phys.Vec3;
import niskowoda.client.screen.Screens;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import niskowoda.core.Team;
import niskowoda.core.UnitKind;

/** Top view of the arena with everything our team may see. Own base is always on the left. */
public final class Minimap {
	private Minimap() {}

	/** The part of the 336 x 240 picture that is shown: the town without the open sea bed. */
	private static final float HALF_X = 140, HALF_Z = 75;
	private static float px(double x, float w) { return (float) ((x / HALF_X + 1) / 2 * w); }
	private static float pz(double z, float h) { return (float) ((z / HALF_Z + 1) / 2 * h); }

	/** Set every tick by effects that blind the map (Głusza's silence). */
	public static int blindUntil;

	public static void draw(HudPen p, float pt) {
		boolean big = Screens.bigMap; float w = big ? Math.min(p.w - 60, 520) : 140, h = w * HALF_Z / HALF_X, x = big ? (p.w - w) / 2 : p.w - w - 10, y = big ? (p.h - h) / 2 : p.h - 60 - h; int flip = World.team == Team.B ? -1 : 1;
		p.rect(x - 3, y - 3, w + 6, h + 6, 0xFF141319); p.rect(x - 2, y - 2, w + 4, h + 4, 0xFF4A3C38); p.rect(x - 1, y - 1, w + 2, h + 2, 0xFF141319); p.image(HudPen.gui("minimap"), x, y, w, h, 0.5f - flip * HALF_X / 336, 0.5f - HALF_Z / 240, 0.5f + flip * HALF_X / 336, 0.5f + HALF_Z / 240, -1);
		if (World.tick < blindUntil) { p.rect(x, y, w, h, 0xF00C1414); return; }
		for (int pass = 0; pass < 3; pass++) for (UnitView u : World.all()) {
			int want = u.hero() ? 2 : u.kind == UnitKind.STRUCTURE ? 1 : 0; if (want != pass || u.dead() || u.kind == UnitKind.DEPLOYABLE || u.hero() && u.enemy() && !u.is(UnitView.S_SEEN)) continue; Vec3 at = u.at(pt); float px = x + px(at.x * flip, w), py = y + pz(at.z, h); int c = u.team == Team.NEUTRAL ? 0xFFF0C868 : u.ally() ? Hud.ALLY : Hud.FOE;
			if (pass == 1) { float s = big ? 16 : 9; p.image(u.model.equals("dzwon") ? "map_bell" : u.model.equals("brama") ? "map_gate" : "map_tower", px - s / 2, py - s / 2, s, s, u.ally() ? Hud.ALLY_TEXT : Hud.FOE_TEXT); continue; }
			if (pass == 0) { String icon = switch (u.model) { case "pustelnik" -> "map_boss"; case "slimak" -> "map_snail"; case "dzwoniak", "meduza" -> "map_camp"; case "bursztyn" -> "map_amber"; default -> null; }; float s = icon == null ? big ? 3 : 2 : icon.equals("map_boss") ? big ? 20 : 12 : big ? 11 : 7; if (icon != null) p.image(icon, px - s / 2, py - s / 2, s, s, c); else p.rect(px - s / 2, py - s / 2, s, s, c); continue; }
			float s = big ? 18 : 11; if (u.mine()) { p.push(); p.move(px, py); p.rotate(u.yawAt(pt) * flip + 180); p.rect(-1.5f, -s / 2 - 4, 3, 5, -1); p.pop(); } p.rect(px - s / 2 - 1, py - s / 2 - 1, s + 2, s + 2, u.mine() ? -1 : c); p.rect(px - s / 2, py - s / 2, s, s, 0xFF1C2230); p.image("portrait/" + u.model, px - s / 2, py - s / 2, s, s, -1);
		}
		for (World.Ping q : World.pings) { float t = (World.tick - q.tick() + pt) % 20 / 20f, px = x + px(q.at().x * flip, w), py = y + pz(q.at().z, h); p.arc(px, py, 2 + t * 6, 1, 0, 1, Math.round((1 - t) * 255) << 24 | 0xFFE070); }
	}
}
