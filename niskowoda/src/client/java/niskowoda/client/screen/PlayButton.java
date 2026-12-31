package niskowoda.client.screen;

import net.minecraft.client.gui.GuiGraphicsExtractor;
import net.minecraft.client.gui.components.Button;
import net.minecraft.network.chat.Component;
import niskowoda.client.hud.HudPen;

/** Title screen entry to the arena. */
public final class PlayButton extends Button.Plain {
	public PlayButton(int x, int y) { super(x, y, 92, 44, Component.translatable("niskowoda.title.play"), b -> ArenaWorlds.open(), DEFAULT_NARRATION); }

	@Override protected void extractContents(GuiGraphicsExtractor g) {
		HudPen p = new HudPen(g, 0); p.image(isHovered() ? "title_button_hover" : "title_button", getX(), getY()); p.text(getMessage().getString(), getX() + 46, getY() + 31, 1, isHovered() ? 0xFFFFE08A : 0xFFF4EAD0, 0.5f, true);
	}
}
