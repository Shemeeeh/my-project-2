package niskowoda.client.screen;

import niskowoda.client.hud.HudPen;
import niskowoda.client.hud.Scoreboard;
import niskowoda.client.input.Controls;
import niskowoda.client.world.World;
import niskowoda.net.Net;

/** After the bell cracks. */
public final class ResultScreen extends NkScreen {
	private final long opened = System.currentTimeMillis();

	public ResultScreen() { super("niskowoda.result.title"); }

	@Override protected void draw(HudPen p) {
		boolean win = World.winner == World.team; float t = Math.min(1, (System.currentTimeMillis() - opened) / 500f), k = 1 - (1 - t) * (1 - t); p.rect(0, 0, p.w, p.h, Math.round(0x90 * k) << 24 | 0x141319); p.image("panel_event", p.w / 2f - 216, 8, 432, 42, -1); p.text(tr(win ? "niskowoda.result.win" : "niskowoda.result.lose"), p.w / 2f, 18, 2.4f, win ? AMBER : 0xFFB4C4D8, 0.5f, true);
		int s = World.match.time / 20; p.text(tr("niskowoda.result.sum", String.format("%d:%02d", s / 60, s % 60), World.match.kills[World.team.ordinal()], World.match.kills[1 - World.team.ordinal()]), p.w / 2f, 56, 1, CREAM, 0.5f, true);
		Scoreboard.draw(p, 72); button(p, tr("niskowoda.result.again"), p.w / 2f - 60, p.h - 30, true, false, () -> Controls.send(Net.C_AGAIN));
	}
}
