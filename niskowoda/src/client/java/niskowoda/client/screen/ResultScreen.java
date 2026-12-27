package niskowoda.client.screen;

import niskowoda.client.hud.HudPen;
import niskowoda.client.hud.Scoreboard;
import niskowoda.client.input.Controls;
import niskowoda.client.world.World;
import niskowoda.net.Net;

/** After the bell cracks. */
public final class ResultScreen extends NkScreen {
	public ResultScreen() { super("niskowoda.result.title"); }

	@Override protected void draw(HudPen p) { boolean win = World.winner == World.team; p.rect(0, 0, p.w, p.h, 0x90101420); p.text(tr(win ? "niskowoda.result.win" : "niskowoda.result.lose"), p.w / 2f, 20, 3, win ? 0xFFFFD060 : 0xFFA8B8D0, 0.5f, true); Scoreboard.draw(p, 56); button(p, tr("niskowoda.result.again"), p.w / 2f - 60, p.h - 34, 120, 22, 0xB06A28, () -> Controls.send(Net.C_AGAIN)); }
}
