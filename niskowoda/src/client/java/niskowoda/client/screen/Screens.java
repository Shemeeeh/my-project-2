package niskowoda.client.screen;

import net.minecraft.client.Minecraft;
import niskowoda.client.world.World;

/** Opens and closes our screens at the right time. */
public final class Screens {
	public static boolean bigMap;
	private Screens() {}

	public static void tick(Minecraft mc) {
		if (!World.arena || mc.player == null) return; var s = mc.gui.screen(); boolean ours = s instanceof LobbyScreen || s instanceof ShopScreen || s instanceof ResultScreen;
		if (World.lobby && s == null) mc.gui.setScreen(new LobbyScreen()); else if (!World.lobby && s instanceof LobbyScreen) mc.gui.setScreen(null); else if (World.winner != null && World.joined && s == null && resultDelay++ > 80) mc.gui.setScreen(new ResultScreen()); else if (World.winner == null) { resultDelay = 0; if (s instanceof ResultScreen) mc.gui.setScreen(null); } if (!World.joined && s instanceof ShopScreen) mc.gui.setScreen(null);
	}
	private static int resultDelay;

	public static void shop() { if (World.playing() && World.winner == null) Minecraft.getInstance().gui.setScreen(new ShopScreen()); }
	public static void help() { Minecraft.getInstance().gui.setScreen(new HelpScreen(null)); }
}
