package niskowoda.client.hud;

import net.minecraft.client.resources.language.I18n;
import niskowoda.client.world.World;

/** Table of both teams, used by the Tab overlay and the result screen. */
public final class Scoreboard {
	private Scoreboard() {}

	public static void draw(HudPen p, float top) {
		float w = Math.min(420, p.w - 20), x = (p.w - w) / 2;
		for (int t = 0; t < 2; t++) { boolean mine = t == World.team.ordinal(); float y = top + (mine ? 0 : 82); p.rect(x, y, w, 12, mine ? 0xC05B6CFF : 0xC0FF5A4F); p.text(I18n.get(mine ? "niskowoda.lobby.allies" : "niskowoda.lobby.enemies"), x + 4, y + 2, 1, -1, 0, true); int i = 0;
			for (World.Row r : World.score) { if (r.team.ordinal() != t) continue; float ry = y + 13 + i++ * 16; p.rect(x, ry, w, 15, r.id == World.selfId ? 0xC0384060 : 0xA0101420); p.image("portrait/" + r.hero, x + 1, ry + 1, 13, 13, r.respawn > 0 ? 0xFF606060 : -1); p.text(r.level + "", x + 18, ry + 4, 1, 0xFFFFD060, 0, true); p.text(r.name, x + 34, ry + 4, 1, r.human ? 0xFFFFF0D0 : 0xFFB0A898, 0, true); p.text(r.kills + " / " + r.deaths + " / " + r.assists, x + w * 0.44f, ry + 4, 1, -1, 0.5f, true); p.text(r.lastHits + "", x + w * 0.56f, ry + 4, 1, 0xFFC8C0B0, 0.5f, true); p.text(r.earned + "", x + w * 0.65f, ry + 4, 1, 0xFFFFC040, 0.5f, true); int k = 0; for (String it : r.items) p.image("item/" + it, x + w * 0.72f + k++ * 15, ry + 1, 13, 13, -1); } }
	}
}
