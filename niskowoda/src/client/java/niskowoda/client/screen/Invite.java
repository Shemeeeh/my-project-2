package niskowoda.client.screen;

import java.net.DatagramSocket;
import java.net.InetAddress;
import net.minecraft.client.Minecraft;
import net.minecraft.server.MinecraftServer;
import net.minecraft.util.HttpUtil;

/** Opens the own arena to friends in the same network. */
final class Invite {
	private Invite() {}

	private static String address = "";

	static boolean open() { var s = Minecraft.getInstance().getSingleplayerServer(); return s != null && s.isPublished(); }

	static void start() {
		var s = Minecraft.getInstance().getSingleplayerServer(); if (s == null || s.isPublished()) return; int port = HttpUtil.isPortAvailable(25565) ? 25565 : HttpUtil.getAvailablePort();
		if (s.publishServer(MinecraftServer.MultiplayerScope.LAN, false, port)) address = host() + ":" + port;
	}

	/** "192.168.0.12:25565" */
	static String address() { return address; }

	/** Our address in the home network. Connecting a UDP socket sends nothing, it only makes the system choose the right network card. */
	private static String host() { try (DatagramSocket d = new DatagramSocket()) { d.connect(InetAddress.getByAddress(new byte[]{10, (byte) 255, (byte) 255, (byte) 255}), 1); return d.getLocalAddress().getHostAddress(); } catch (java.io.IOException e) { return "localhost"; } }
}
