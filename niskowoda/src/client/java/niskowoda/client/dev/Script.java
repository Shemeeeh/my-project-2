package niskowoda.client.dev;

import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.AccessibilityOnboardingScreen;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.world.phys.Vec3;
import niskowoda.Niskowoda;
import niskowoda.client.fx.Fx;
import niskowoda.client.hud.Hud;
import niskowoda.client.input.Controls;
import niskowoda.client.screen.ArenaWorlds;
import niskowoda.client.world.CameraRig;
import niskowoda.client.world.UnitRenderer;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import niskowoda.hero.Input;

/** Runs a text file of commands inside the real game; see tools/README.md. Only active with -Dniskowoda.script. */
public final class Script {
	private Script() {}

	private static final String FILE = System.getProperty("niskowoda.script"), SHOTS = System.getProperty("niskowoda.shots", "."); private static Deque<String> lines; private static int wait, start, frames; private static long frameStart; private static boolean started; private static final Deque<int[]> RELEASE = new ArrayDeque<>();

	private static void say(String s) { Niskowoda.LOG.info("[nk-script] {}", s); }

	public static void tick(Minecraft mc) {
		if (FILE == null) return; if (lines == null) { lines = new ArrayDeque<>(); try { for (String l : Files.readAllLines(Path.of(FILE))) { l = l.strip(); if (!l.isEmpty() && !l.startsWith("#")) lines.add(l); } } catch (Exception e) { say("cannot read script " + e); mc.stop(); } }
		start++; for (int i = RELEASE.size(); i > 0; i--) { int[] r = RELEASE.poll(); if (--r[1] <= 0) Controls.scripted &= ~r[0]; else RELEASE.add(r); }
		if (mc.gui.screen() instanceof AccessibilityOnboardingScreen) { mc.gui.setScreen(new TitleScreen()); return; }
		if (!started) { if (!(mc.gui.screen() instanceof TitleScreen) || mc.gui.overlay() != null) { if (start > 4000) { say("no title screen"); mc.stop(); } return; } if (lines.peek() != null && lines.peek().equals("title")) { lines.poll(); started = true; } else { started = true; say("creating world"); ArenaWorlds.open(); wait = 5; return; } }
		if (wait > 0) { wait--; return; }
		while (!lines.isEmpty() && wait <= 0) { String l = lines.peek(); try { if (!run(mc, l)) return; } catch (Throwable e) { say("FAILED: " + l + " -> " + e); } lines.poll(); }
		if (lines.isEmpty()) { say("done"); lines.add("quit"); }
	}

	private static int waited, built;
	/** False = not finished, try again next tick. */
	private static boolean run(Minecraft mc, String line) {
		String[] a = line.split("\\s+"); int n = a.length;
		switch (a[0]) {
			case "lobby" -> { if (!World.lobby) return timeout(2400, "lobby"); say("in the lobby after " + start + " ticks"); wait = 20; }
			case "joined" -> { if (!World.joined || World.self() == null || mc.gui.screen() != null) return timeout(1200, "match"); wait = 10; }
			// two games on one machine: "host 25577" in the first, "title" and "join 127.0.0.1:25577" in the second
			case "host" -> { var srv = mc.getSingleplayerServer(); boolean ok = srv.publishServer(net.minecraft.server.MinecraftServer.MultiplayerScope.LAN, false, Integer.parseInt(a[1])); srv.setUsesAuthentication(false); say("open to others: " + ok); }
			case "join" -> { if (World.arena) { say("joined " + a[1]); return true; } if (mc.level == null && start % 200 == 0) net.minecraft.client.gui.screens.ConnectScreen.startConnecting(new TitleScreen(), mc, net.minecraft.client.multiplayer.resolver.ServerAddress.parseString(a[1]), new net.minecraft.client.multiplayer.ServerData("test", a[1], net.minecraft.client.multiplayer.ServerData.Type.LAN), false, null); return timeout(9000, "server"); }
			// built: wait until the terrain in view is drawn completely
			case "built" -> { if (++built < 30 || !mc.levelRenderer.hasRenderedAllSections()) { if (built < 2400) return false; say("terrain never got complete"); } else say("terrain complete after " + built + " ticks"); built = 0; }
			// real click 0.5 0.95 [1|3] | real hold 1 seconds | real key e | real turn dx dy: true mouse and keyboard events from outside the game (tools/realinput.py)
			case "real" -> { List<String> cmd = new ArrayList<>(List.of("python3", System.getProperty("niskowoda.tools", "tools") + "/realinput.py")); cmd.addAll(List.of(a).subList(1, n)); Process pr; try { pr = new ProcessBuilder(cmd).redirectErrorStream(true).start(); } catch (java.io.IOException x) { say("real input " + x); break; } pr.onExit().thenAccept(q -> { try { String t = new String(q.getInputStream().readAllBytes()).strip(); say("real " + line.substring(5) + " exit " + q.exitValue() + (t.isEmpty() ? "" : " " + t)); } catch (java.io.IOException x) { say("real input " + x); } }); wait = 16; }
			case "wait" -> wait = Integer.parseInt(a[1]);
			case "shot" -> shot(mc, a[1]);
			case "cmd" -> { Controls.dev(line.substring(4)); wait = 2; }
			case "log" -> say(line.substring(4));
			// look yaw pitch
			case "look" -> { mc.player.setYRot(f(a[1])); mc.player.setXRot(f(a[2])); mc.player.yRotO = mc.player.getYRot(); mc.player.xRotO = mc.player.getXRot(); }
			// face <hero id|index>: turn the crosshair to a unit
			case "face" -> { UnitView u = find(a[1]); if (u != null) { Vec3 d = u.center(1).subtract(CameraRig.pos); mc.player.setYRot((float) Math.toDegrees(Math.atan2(-d.x, d.z))); mc.player.setXRot((float) -Math.toDegrees(Math.atan2(d.y, Math.hypot(d.x, d.z)))); } }
			// hold <button> [ticks]
			case "hold" -> { int b = button(a[1]); Controls.scripted |= b; if (n > 2) RELEASE.add(new int[]{b, Integer.parseInt(a[2])}); }
			case "release" -> { if (a[1].equals("all")) { Controls.scripted = 0; RELEASE.clear(); } else Controls.scripted &= ~button(a[1]); }
			case "tap" -> { int b = button(a[1]); Controls.scripted |= b; RELEASE.add(new int[]{b, 3}); wait = 1; }
			// move forward left (-1..1), "move off" gives control back
			case "move" -> { if (a[1].equals("off")) { Controls.scriptMove = false; Controls.scriptForward = Controls.scriptLeft = 0; } else { Controls.scriptMove = true; Controls.scriptForward = f(a[1]); Controls.scriptLeft = f(a[2]); } }
			// cam x y z yaw pitch | cam around <unit> dist height yaw | cam off
			case "cam" -> { if (a[1].equals("off")) CameraRig.fixedPos = null; else if (a[1].equals("around")) { UnitView u = find(a[2]); float dist = f(a[3]), h = f(a[4]), yaw = u.yaw + 180 + f(a[5]); Vec3 c = u.center(1), p = c.subtract(Vec3.directionFromRotation(0, yaw).scale(dist)).add(0, h, 0), d = c.subtract(p); CameraRig.fixedPos = p; CameraRig.fixedYaw = yaw; CameraRig.fixedPitch = (float) -Math.toDegrees(Math.atan2(d.y, Math.hypot(d.x, d.z))); } else { CameraRig.fixedPos = new Vec3(f(a[1]), f(a[2]), f(a[3])); CameraRig.fixedYaw = f(a[4]); CameraRig.fixedPitch = f(a[5]); } }
			case "hud" -> { Hud.hidden = a[1].equals("off"); }
			case "screen" -> { switch (a[1]) { case "shop" -> niskowoda.client.screen.Screens.shop(); case "none" -> { mc.gui.setScreen(null); niskowoda.client.screen.Screens.bigMap = false; } case "map" -> niskowoda.client.screen.Screens.bigMap = !niskowoda.client.screen.Screens.bigMap; default -> say("no screen " + a[1]); } }
			case "pick" -> { if (mc.gui.screen() instanceof niskowoda.client.screen.LobbyScreen s) s.show(a[1]); }
			// play <unit> <clip>: only on this screen
			case "play" -> { UnitView u = find(a[1]); if (u != null) u.playLocal(a[2], 1); }
			case "fps" -> { frames = 0; int secs = n > 1 ? Integer.parseInt(a[1]) : 5; if (frameStart == 0) { frameStart = System.nanoTime(); fpsAt = mc.getFps(); waited = 0; UnitRenderer.cost = 0; UnitRenderer.costs = 0; } if (++waited < secs * 20) return false; frameStart = 0; waited = 0; say("fps " + mc.getFps() + ", units drawn " + UnitRenderer.drawn + ", particles " + Fx.count() + String.format(java.util.Locale.ROOT, ", own drawing %.2f ms per frame", UnitRenderer.cost / Math.max(1, UnitRenderer.costs))); }
			// units: list everything the client knows
			case "units" -> { for (UnitView u : World.all()) if (n < 2 || u.kind.name().equalsIgnoreCase(a[1])) say(String.format(java.util.Locale.ROOT, "%d %s %s %s hp %.0f/%.0f at %.1f %.1f %.1f state %x flags %x clip %s", u.id, u.kind, u.team, u.model, u.hp, u.maxHp, u.pos.x, u.pos.y, u.pos.z, u.state, u.flags, u.animator() == null ? "-" : u.animator().current())); }
			case "self" -> { UnitView u = World.self(); say(String.format(java.util.Locale.ROOT, "self %s hp %.0f/%.0f pos %.2f %.2f %.2f ammo %d charge %.2f gauges %s cooldowns %d %d %d %d", u.model, u.hp, u.maxHp, mc.player.getX(), mc.player.getY(), mc.player.getZ(), World.ammo, World.charge, java.util.Arrays.toString(World.gauges), World.abilities[0].left, World.abilities[1].left, World.abilities[2].left, World.abilities[3].left)); }
			case "score" -> { say("time " + World.match.time / 20 + " levels " + World.match.levels[0] + "/" + World.match.levels[1] + " kills " + World.match.kills[0] + "/" + World.match.kills[1] + (World.winner == null ? "" : " winner " + World.winner)); for (World.Row r : World.score) say(String.format("%s %-8s lvl %d  %d/%d/%d  cs %d  amber %d  dmg %d  struct %d  heal %d  items %s", r.team, r.hero, r.level, r.kills, r.deaths, r.assists, r.lastHits, r.earned, r.damage, r.structure, r.healing, r.items)); }
			case "until_over" -> { if (World.winner == null && (n < 2 || World.match.time < Integer.parseInt(a[1]) * 20)) return false; }
			case "quit" -> { say("quit"); lines.clear(); lines.add("noop"); wait = 1000; mc.stop(); }
			case "noop", "title" -> {}
			default -> say("unknown command " + a[0]);
		}
		return true;
	}
	private static int fpsAt;

	private static boolean timeout(int max, String what) { if (++waited > max) { say("timeout waiting for " + what + ", screen " + Minecraft.getInstance().gui.screen()); waited = 0; return true; } return false; }
	private static float f(String s) { return Float.parseFloat(s); }

	private static UnitView find(String s) { if (s.equals("me")) return World.self(); if (Character.isDigit(s.charAt(0))) { int i = Integer.parseInt(s); List<UnitView> h = new ArrayList<>(); for (UnitView u : World.all()) if (u.hero()) h.add(u); return i < h.size() ? h.get(i) : World.unit(i); } UnitView ally = null; for (UnitView u : World.all()) if (u.model.equals(s) && !u.mine()) { if (u.enemy()) return u; ally = u; } return ally; }

	private static int button(String s) { return switch (s) { case "p" -> Input.PRIMARY; case "s" -> Input.SECONDARY; case "1" -> Input.A1; case "2" -> Input.A2; case "3" -> Input.A3; case "4" -> Input.ULT; case "d" -> Input.DODGE; case "r" -> Input.RELOAD; case "i1" -> Input.ITEM1; case "i2" -> Input.ITEM2; case "j" -> Input.JUMP; case "c" -> Input.SNEAK; default -> throw new IllegalArgumentException("button " + s); }; }

	private static void shot(Minecraft mc, String name) { Screenshot.takeScreenshot(mc.gameRenderer.mainRenderTarget(), img -> { try (img) { File f = new File(SHOTS, name + ".png"); f.getParentFile().mkdirs(); img.writeToFile(f); say("shot " + name); } catch (Exception e) { say("shot failed " + e); } }); wait = 1; }
}
