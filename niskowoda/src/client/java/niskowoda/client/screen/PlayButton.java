package niskowoda.client.screen;

import net.minecraft.client.gui.components.Button;
import net.minecraft.network.chat.Component;

/** Title screen entry to the arena. */
public final class PlayButton extends Button.Plain {
	public PlayButton(int x, int y) { super(x, y, 92, 44, Component.translatable("niskowoda.title.play"), b -> ArenaWorlds.open(), DEFAULT_NARRATION); }
}
