package niskowoda.client.screen;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.locale.Language;
import net.minecraft.network.chat.Component;
import niskowoda.client.fx.CommonLooks;
import niskowoda.client.hud.HudPen;

/** Base of our screens: no blur, no pause, and simple clickable rectangles that are declared while drawing. */
public abstract class NkScreen extends Screen {
	protected static final int CREAM = 0xFFF4EAD0, DIM = 0xFFB8AC98, AMBER = 0xFFFFC24A, INK = 0xE0141319;

	private record Spot(float x, float y, float w, float h, Runnable click, Runnable right) {}
	private final List<Spot> spots = new ArrayList<>(); private float unit = 1; private String hovered = "", hoveredNow = ""; protected float mx, my; private Runnable tooltip;

	protected NkScreen(String title) { super(Component.translatable(title)); }

	@Override public boolean isPauseScreen() { return false; }
	@Override public void extractBackground(GuiGraphicsExtractor g) {}

	@Override public void extractRenderState(GuiGraphicsExtractor g) {
		HudPen p = new HudPen(g, g.partialTicks()).begin(); unit = p.k; spots.clear(); tooltip = null; hoveredNow = ""; mx = g.mouseX() / unit; my = g.mouseY() / unit; draw(p); if (tooltip != null) tooltip.run(); p.end();
		if (!hoveredNow.equals(hovered)) { hovered = hoveredNow; if (!hovered.isEmpty()) CommonLooks.ui("ui.hover", 1, 0.35f); } super.extractRenderState(g);
	}

	protected abstract void draw(HudPen p);

	/** Plain texts may hold a single "%"; only texts with arguments go through the formatter. */
	public static String tr(String key, Object... args) { return args.length == 0 ? Language.getInstance().getOrDefault(key) : I18n.get(key, args); }

	protected boolean over(float x, float y, float w, float h) { return mx >= x && my >= y && mx < x + w && my < y + h; }
	protected boolean spot(float x, float y, float w, float h, Runnable click) { return spot(x, y, w, h, click, null); }
	/** Makes a rectangle clickable for this frame; returns whether the mouse is over it. */
	protected boolean spot(float x, float y, float w, float h, Runnable click, Runnable right) { spots.add(new Spot(x, y, w, h, click, right)); boolean o = over(x, y, w, h); if (o) hoveredNow = Math.round(x) + ":" + Math.round(y); return o; }

	/** Button from the kit; big = 120x22, otherwise 70x22. */
	protected boolean button(HudPen p, String label, float x, float y, boolean big, boolean down, Runnable click) {
		float w = big ? 120 : 70; boolean o = spot(x, y, w, 22, click); p.image((big ? "button" : "button_small") + (down ? "_down" : o ? "_hover" : ""), x, y); float s = Math.min(big ? 1 : 0.8f, (w - 16) / p.width(label)); p.text(label, x + w / 2, y + 11 - 4 * s, s, down ? DIM : CREAM, 0.5f, true); return o;
	}

	/** Dark timber board with bronze corners. */
	protected static void board(HudPen p, float x, float y, float w, float h) { p.rect(x + 4, y + 4, w - 8, h - 8, 0xF0201D24); p.nine("board", x, y, w, h, 20, -1); }

	/** Card with a heading and text next to the mouse, drawn above everything. */
	protected void tip(HudPen p, String icon, String title, int color, String line, String text) {
		float width = Math.max(170, p.width(line) * 0.8f + (icon == null ? 18 : 38)), tall = 0; for (var l : p.font.split(Component.literal(text), Math.round((width - 16) / 0.85f))) tall += 8.1f; float height = tall + (line.isEmpty() ? 26 : 36); float x = mx + 12 + width > p.w ? mx - width - 8 : mx + 12, y = Math.max(4, Math.min(p.h - height - 4, my - 10));
		tooltip = () -> { board(p, x, y, width, height); float in = 8; if (icon != null) { p.image(icon, x + 8, y + 8, 16, 16, -1); in = 28; } p.text(title, x + in, y + (line.isEmpty() ? 11 : 8), 1, color, 0, true); if (!line.isEmpty()) p.text(line, x + in, y + 18, 0.8f, DIM, 0, true); p.paragraph(text, x + 8, y + (line.isEmpty() ? 24 : 32), width - 16, 0.85f, CREAM, 20); };
	}

	@Override public boolean mouseClicked(MouseButtonEvent e, boolean twice) {
		double x = e.x() / unit, y = e.y() / unit;
		for (int i = spots.size() - 1; i >= 0; i--) { Spot s = spots.get(i); if (x < s.x || y < s.y || x >= s.x + s.w || y >= s.y + s.h) continue; Runnable r = e.buttonInfo().isLeftMouse() ? s.click : e.buttonInfo().isRightMouse() ? s.right : null; if (r != null) { CommonLooks.ui("ui.click", 1, 0.6f); r.run(); return true; } }
		return super.mouseClicked(e, twice);
	}
}
