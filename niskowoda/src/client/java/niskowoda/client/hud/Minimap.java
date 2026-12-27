package niskowoda.client.hud;

import net.minecraft.client.Minecraft;
import niskowoda.client.screen.Screens;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import niskowoda.core.UnitKind;

/** Top view of the arena with everything our team may see. Own base is always on the left. */
public final class Minimap {
	private Minimap() {}

	public static void draw(HudPen p, float pt) {
		boolean big = Screens.bigMap; float w = big ? Math.min(p.w - 60, 420) : 120, h = w * 240 / 336, x = big ? (p.w - w) / 2 : p.w - w - 8, y = big ? (p.h - h) / 2 : p.h - 52 - h; int flip = World.team == niskowoda.core.Team.B ? -1 : 1;
		p.rect(x - 1, y - 1, w + 2, h + 2, 0xC0101420); p.image(HudPen.gui("minimap"), x, y, w, h, flip > 0 ? 0 : 1, 0, flip > 0 ? 1 : 0, 1, 0xFFFFFFFF);
		for (int pass = 0; pass < 3; pass++) for (UnitView u : World.all()) {
			int want = u.hero() ? 2 : u.kind == UnitKind.STRUCTURE ? 1 : 0; if (want != pass || u.dead() || u.kind == UnitKind.DEPLOYABLE) continue; if (u.hero() && u.enemy() && !u.is(UnitView.S_SEEN)) continue; double ux = u.at(pt).x * flip, uz = u.at(pt).z; float px = x + (float) ((ux + 168) / 336 * w), py = y + (float) ((uz + 120) / 240 * h); int c = u.team == niskowoda.core.Team.NEUTRAL ? 0xFFE8C060 : u.ally() ? Hud.ALLY : Hud.FOE; float s = pass == 2 ? big ? 14 : 9 : pass == 1 ? 5 : 2;
			p.rect(px - s / 2, py - s / 2, s, s, c); if (pass == 2) { p.image("portrait/" + u.model, px - s / 2 + 1, py - s / 2 + 1, s - 2, s - 2, -1); if (u.mine()) { p.push(); p.move(px, py); p.rotate(u.yawAt(pt) * flip + (flip > 0 ? 180 : 180)); p.rect(-1, -s / 2 - 4, 2, 4, 0xFFFFFFFF); p.pop(); p.frame(px - s / 2 - 1, py - s / 2 - 1, s + 2, s + 2, 1, -1); } }
		}
		for (World.Ping q : World.pings) { float t = (World.tick - q.tick() + pt) % 20 / 20f, px = x + (float) ((q.at().x * flip + 168) / 336 * w), py = y + (float) ((q.at().z + 120) / 240 * h); p.arc(px, py, 2 + t * 6, 1, 0, 1, Math.round((1 - t) * 255) << 24 | 0xFFE070); }
	}
}
