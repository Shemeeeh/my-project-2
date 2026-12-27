package niskowoda.client.screen;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.input.MouseButtonEvent;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.network.chat.Component;
import niskowoda.client.hud.HudPen;

/** Base of our screens: no blur, no pause, and simple clickable rectangles that are declared while drawing. */
public abstract class NkScreen extends Screen {
	private record Spot(float x, float y, float w, float h, Runnable click, Runnable right) {}
	private final List<Spot> spots = new ArrayList<>(); protected float mx, my;

	protected NkScreen(String title) { super(Component.translatable(title)); }

	@Override public boolean isPauseScreen() { return false; }
	@Override public void extractBackground(GuiGraphicsExtractor g) {}

	@Override public void extractRenderState(GuiGraphicsExtractor g) { spots.clear(); mx = g.mouseX(); my = g.mouseY(); draw(new HudPen(g, g.partialTicks())); super.extractRenderState(g); }

	protected abstract void draw(HudPen p);

	public static String tr(String key, Object... args) { return I18n.get(key, args); }

	protected boolean over(float x, float y, float w, float h) { return mx >= x && my >= y && mx < x + w && my < y + h; }
	protected boolean spot(float x, float y, float w, float h, Runnable click) { return spot(x, y, w, h, click, null); }
	/** Makes a rectangle clickable for this frame; returns whether the mouse is over it. */
	protected boolean spot(float x, float y, float w, float h, Runnable click, Runnable right) { spots.add(new Spot(x, y, w, h, click, right)); return over(x, y, w, h); }

	protected boolean button(HudPen p, String label, float x, float y, float w, float h, int color, Runnable click) { boolean o = spot(x, y, w, h, click); p.rect(x, y, w, h, o ? 0xF0000000 | color : 0xD0000000 | color & 0xFFFFFF); p.frame(x, y, w, h, 1, o ? 0xFFFFF4D8 : 0x60FFF4D8); p.text(label, x + w / 2, y + h / 2 - 4, 1, 0xFFFFF8E8, 0.5f, true); return o; }

	@Override public boolean mouseClicked(MouseButtonEvent e, boolean twice) {
		for (int i = spots.size() - 1; i >= 0; i--) { Spot s = spots.get(i); if (e.x() < s.x || e.y() < s.y || e.x() >= s.x + s.w || e.y() >= s.y + s.h) continue; Runnable r = e.button() == 0 ? s.click : s.right; if (r != null) { r.run(); return true; } }
		return super.mouseClicked(e, twice);
	}
}
