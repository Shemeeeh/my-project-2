package niskowoda.client.hud;

import java.util.HashMap;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.GuiPipeline;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.Identifier;

/** Small drawing helper over the vanilla GUI. Units are GUI pixels; colours are 0xAARRGGBB. */
public final class HudPen {
	private static final Map<String, Identifier> IDS = new HashMap<>();
	public final GuiGraphicsExtractor g; public final Font font = Minecraft.getInstance().font; public final int w, h; public final float pt;

	public HudPen(GuiGraphicsExtractor g, float pt) { this.g = g; this.pt = pt; w = g.guiWidth(); h = g.guiHeight(); }

	/** {@code textures/gui/<name>.png} */
	public static Identifier gui(String name) { return IDS.computeIfAbsent(name, n -> Identifier.fromNamespaceAndPath("niskowoda", "textures/gui/" + n + ".png")); }

	public void push() { g.pose().pushMatrix(); }
	public void pop() { g.pose().popMatrix(); }
	public void move(float x, float y) { g.pose().translate(x, y); }
	public void scale(float s) { g.pose().scale(s, s); }
	public void rotate(float deg) { g.pose().rotate((float) Math.toRadians(deg)); }

	public void rect(float x, float y, float w, float h, int color) { if (w <= 0 || h <= 0) return; push(); move(x, y); g.pose().scale(w / 16f, h / 16f); g.fill(0, 0, 16, 16, color); pop(); }
	public void frame(float x, float y, float w, float h, float t, int color) { rect(x, y, w, t, color); rect(x, y + h - t, w, t, color); rect(x, y + t, t, h - 2 * t, color); rect(x + w - t, y + t, t, h - 2 * t, color); }
	public void gradient(int x, int y, int w, int h, int top, int bottom) { g.fillGradient(x, y, x + w, y + h, top, bottom); }

	/** Whole texture stretched to a rectangle. */
	public void image(String gui, float x, float y, float w, float h, int color) { image(gui(gui), x, y, w, h, 0, 0, 1, 1, color); }
	public void image(Identifier t, float x, float y, float w, float h, float u0, float v0, float u1, float v1, int color) { if ((color >>> 24) == 0 || w <= 0 || h <= 0) return; push(); move(x, y); g.pose().scale(w / 256f, h / 256f); int size = 4096; g.blit(GuiPipeline.TEXTURED, t, 0, 0, u0 * size, v0 * size, 256, 256, Math.round((u1 - u0) * size), Math.round((v1 - v0) * size), size, size, color); pop(); }

	public int width(String s) { return font.width(s); }
	public void text(String s, float x, float y, int color) { text(s, x, y, 1, color, 0, true); }
	/** align: 0 left, 0.5 centre, 1 right */
	public void text(String s, float x, float y, float scale, int color, float align, boolean shadow) { if ((color >>> 24) < 4) return; push(); move(x, y); scale(scale); g.pose().translate(-font.width(s) * align, 0); g.text(font, s, 0, 0, color, shadow); pop(); }
	public void text(Component s, float x, float y, float scale, int color, float align, boolean shadow) { if ((color >>> 24) < 4) return; push(); move(x, y); scale(scale); g.pose().translate(-font.width(s) * align, 0); g.text(font, s, 0, 0, color, shadow); pop(); }

	/** Horizontal gauge with a dark back. */
	public void bar(float x, float y, float w, float h, float share, int color) { rect(x - 1, y - 1, w + 2, h + 2, 0xB0101420); rect(x, y, w * Math.max(0, Math.min(1, share)), h, color); }

	/** Ring segment around a point, from 0 (top) clockwise by share of a circle. */
	public void arc(float cx, float cy, float r, float thick, float from, float share, int color) { int n = Math.max(1, Math.round(share * 48)); for (int i = 0; i < n; i++) { push(); move(cx, cy); rotate((from + (i + 0.5f) / n * share) * 360); float len = (float) (2 * Math.PI * r * share / n) + 0.4f; rect(-len / 2, -r - thick / 2, len, thick, color); pop(); } }
}
