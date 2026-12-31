package niskowoda.client.screen;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.KeyEvent;
import niskowoda.client.hud.HudPen;
import niskowoda.client.input.Keys;

/** How to play on one page. */
public final class HelpScreen extends NkScreen {
	private final Screen back;

	public HelpScreen(Screen back) { super("niskowoda.help.title"); this.back = back; }

	@Override protected void draw(HudPen p) {
		var o = Minecraft.getInstance().options; float w = 480, h = 292, x = (p.w - w) / 2, y = 22; p.rect(0, 0, p.w, p.h, 0x70141319); board(p, x, y, w, h); p.text(tr("niskowoda.help.title"), p.w / 2f, y + 12, 1.6f, AMBER, 0.5f, true);
		String[] icons = {"icon_wave_north", "icon_amber", "map_bell", "map_boss", "icon_speed", "icon_shield"}; float ty = y + 38; for (int i = 0; i < icons.length; i++) { p.image(icons[i], x + 16, ty, 16, 16, -1); p.text(tr("niskowoda.help." + i), x + 40, ty, 1, CREAM, 0, true); ty += 12 + p.paragraph(tr("niskowoda.help." + i + ".desc"), x + 40, ty + 11, 230, 0.8f, DIM, 4) + 7; }
		Object[][] keys = {{o.keyAttack, "primary"}, {o.keyUse, "secondary"}, {Keys.A1, "a1"}, {Keys.A2, "a2"}, {Keys.A3, "a3"}, {Keys.ULT, "ult"}, {Keys.DODGE, "dodge"}, {Keys.RELOAD, "reload"}, {o.keyJump, "jump"}, {Keys.ITEM1, "item"}, {Keys.SHOP, "shop"}, {Keys.SCORE, "score"}, {Keys.MAP, "map"}, {Keys.PING, "ping"}, {Keys.SHOULDER, "shoulder"}, {Keys.EMOTE, "emote"}};
		float kx = x + 296, ky = y + 38; for (Object[] k : keys) { String n = Keys.name((net.minecraft.client.KeyMapping) k[0]); float kw = Math.max(16, p.width(n) * 0.85f + 8); p.rect(kx + 50 - kw, ky, kw, 12, 0xFF3A3444); p.frame(kx + 50 - kw, ky, kw, 12, 1, 0xFF6A6070); p.text(n, kx + 50 - kw / 2, ky + 2.5f, 0.85f, CREAM, 0.5f, false); p.text(tr("niskowoda.key." + k[1]), kx + 58, ky + 2.5f, 0.85f, DIM, 0, true); ky += 14.4f; }
		button(p, tr("niskowoda.help.close"), p.w / 2f - 60, y + h + 6, true, false, this::onClose);
	}

	@Override public void onClose() { Minecraft.getInstance().gui.setScreen(back); }
	@Override public boolean keyPressed(KeyEvent e) { if (Keys.HELP.matches(e)) { onClose(); return true; } return super.keyPressed(e); }
}
