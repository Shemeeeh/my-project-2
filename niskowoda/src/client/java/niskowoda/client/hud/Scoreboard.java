package niskowoda.client.hud;

import net.minecraft.client.resources.language.I18n;
import niskowoda.client.world.World;

/** Table of both teams, used by the Tab overlay and the result screen. */
public final class Scoreboard {
	private Scoreboard() {}

	private static final float[] COLS = {178, 224, 258, 296, 336, 372}; private static final String[] HEADS = {"kda", "last", "amber", "damage", "structure", "healing"};

	public static void draw(HudPen p, float top) {
		float w = 536, x = (p.w - w) / 2; p.rect(x + 4, top + 4, w - 8, 222, 0xE8201D24); p.nine("board", x, top, w, 230, 20, -1);
		for (int i = 0; i < COLS.length; i++) p.text(I18n.get("niskowoda.score." + HEADS[i]), x + COLS[i], top + 10, 0.7f, Hud.DIM, 0.5f, true); p.text(I18n.get("niskowoda.score.items"), x + 462, top + 10, 0.7f, Hud.DIM, 0.5f, true);
		for (int t = 0; t < 2; t++) {
			boolean mine = t == World.team.ordinal(); float y = top + 20 + (mine ? 0 : 102); int c = mine ? Hud.ALLY : Hud.FOE; p.text(I18n.get(mine ? "niskowoda.lobby.allies" : "niskowoda.lobby.enemies"), x + 14, y, 0.9f, mine ? Hud.ALLY_TEXT : Hud.FOE_TEXT, 0, true); int i = 0;
			for (World.Row r : World.score) {
				if (r.team.ordinal() != t) continue; float ry = y + 11 + i++ * 22; p.rect(x + 10, ry, w - 20, 21, r.id == World.selfId ? 0xFF3A3444 : 0xFF17161C); p.rect(x + 10, ry, 2, 21, c); p.image("portrait/" + r.hero, x + 14, ry + 1.5f, 18, 18, r.respawn > 0 ? 0xFF585860 : -1); if (r.respawn > 0) p.text((r.respawn + 19) / 20 + "", x + 23, ry + 7, 1, -1, 0.5f, true);
				p.text(r.level + "", x + 42, ry + 7, 1, Hud.AMBER, 0.5f, true); p.text(r.name, x + 52, ry + 7, Math.min(1, 96f / p.width(r.name)), r.human ? Hud.CREAM : Hud.DIM, 0, true); String[] v = {r.kills + " / " + r.deaths + " / " + r.assists, r.lastHits + "", r.earned + "", r.damage + "", r.structure + "", r.healing + ""}; for (int k = 0; k < v.length; k++) p.text(v[k], x + COLS[k], ry + 7, 0.9f, k == 2 ? Hud.AMBER : Hud.CREAM, 0.5f, true);
				for (int k = 0; k < 6; k++) { p.rect(x + 404 + k * 20, ry + 1.5f, 18, 18, 0xFF0E0D12); if (k < r.items.size()) p.image("item/" + r.items.get(k), x + 405 + k * 20, ry + 2.5f, 16, 16, -1); }
			}
		}
	}
}
