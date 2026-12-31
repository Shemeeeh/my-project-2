package niskowoda.client.fx;

import net.minecraft.client.Minecraft;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.world.World;
import niskowoda.match.Arena;
import niskowoda.match.ArenaLoader;
import niskowoda.world.ArenaFile;

/** Small life in the air around the camera; what flies there depends on the part of the town. */
final class Ambience {
	private Ambience() {}

	private static Arena arena;

	static void tick() {
		if (!World.arena) return; Minecraft mc = Minecraft.getInstance(); if (mc.level == null || mc.isPaused()) return; if (arena == null) arena = ArenaLoader.extra(ArenaLoader.load(ArenaFile.markers()), ArenaFile.extra());
		Vec3 c = mc.gameRenderer.mainCamera().position(); String zone = zone(c); if (Flood.under(c)) niskowoda.client.world.Vision.limit("flood", 16, 0x2F8584); int wind = World.match.wind;
		for (Arena.Geyser g : arena.geysers) if (g.pos().distanceToSqr(c) < 3600) {
			double high = Math.sin(World.tick * 0.08 + g.pos().x) * 0.08 + 0.36;
			for (int i = 0; i < 2; i++) Fx.p("splash").frames(4).at(g.pos().add(Fx.flat(0.7))).vel(0, high, 0).drag(0.03).gravity(0.02).size(0.9f, 1.4f).color(0xB0E8FFFC, 0x50B8ECEC).life(18, 6).spawn();
			Fx.p("drop").at(g.pos().add(0, 0.3, 0)).vel(0, high * 1.3, 0).jitter(0.1).gravity(0.03).size(0.16f).color(0xD0E8FFFC).life(26, 10).spawn();
		}
		switch (zone) {
			case "krypta" -> {
				if (every(3)) { double turn = Fx.random.nextDouble() * 6; Fx.p("dot").at(near(c, 16, 4)).each(p -> { double t = p.age() * 0.07 + turn; p.speed(new Vec3(Math.cos(t) * 0.03, Math.sin(t * 1.7) * 0.015, Math.sin(t) * 0.03)); }).size(0.11f, 0.07f).glow().color(0xE078F0D8, 0xE040B8C8).fade(0.3f, 0.4f).life(90, 50).spawn(); }
				if (every(9)) Fx.p("drop").at(near(c, 12, 5).add(0, 4, 0)).gravity(0.03).collide().size(0.09f).color(0xB0B8E8F0).life(40).spawn();
			}
			case "kanal", "polka" -> {
				if (every(4)) Fx.p("bubble").at(near(c, 16, 1).add(0, -3, 0)).vel(0, 0.03, 0).jitter(0.008).size(0.14f, 0.2f).color(0x90D8F8FF).fade(0.2f, 0.2f).life(60, 40).spawn();
				if (every(6)) mote(c, 0x90FFE2B0);
				if (every(26)) Fx.p("leaf_kelp").frames(3).at(near(c, 14, 4).add(0, 5, 0)).vel(0.02, -0.03, 0.01).size(0.2f).color(0xD0608C5A).randomRoll().spin(3).collide().life(110, 40).spawn();
			}
			case "falochron" -> {
				if (every(3)) mote(c, 0xB0FFF0D0);
				if (every(40)) Fx.p("feather").at(near(c, 16, 3).add(0, 6, 0)).each(p -> p.speed(new Vec3(Math.sin(p.age() * 0.13) * 0.05, -0.035, Math.cos(p.age() * 0.1) * 0.03))).size(0.26f).color(0xE0FFFFFF).randomRoll().spin(2).life(150, 40).spawn();
				if (wind != 0) gust(c, wind);
			}
			default -> { if (every(4)) mote(c, 0xA0FFE6B8); if (every(30)) Fx.p("salt").at(near(c, 14, 3).add(0, 4, 0)).vel(0.015, -0.03, 0).size(0.08f).color(0xC0FFFFFF).randomRoll().spin(4).life(90).spawn(); }
		}
	}

	private static boolean every(int ticks) { return Fx.random.nextInt(ticks) == 0; }
	private static Vec3 near(Vec3 c, double wide, double high) { return c.add((Fx.random.nextDouble() * 2 - 1) * wide, (Fx.random.nextDouble() * 2 - 1) * high, (Fx.random.nextDouble() * 2 - 1) * wide); }

	/** Dust in the low sun. */
	private static void mote(Vec3 c, int color) { Fx.p("dot").at(near(c, 14, 5)).vel(0.012, -0.004, 0.006).jitter(0.008).size(0.055f).glow().color(color).fade(0.35f, 0.4f).life(80, 60).spawn(); }

	/** Streaks of wind across the breakwater, with everything it carries. */
	private static void gust(Vec3 c, int dir) {
		for (int i = 0; i < 3; i++) Fx.p("streak").at(near(c, 18, 5).add(0, 0, -dir * 8)).vel(0.05, 0, dir * (0.9 + Fx.random.nextDouble() * 0.5)).stretch(2.4f).size(0.05f).glow().color(0x70FFFFFF).fade(0.3f, 0.5f).life(16, 8).spawn();
		if (every(2)) Fx.p("paper").frames(4).at(near(c, 16, 4).add(0, 0, -dir * 10)).vel(0.04, 0.02, dir * 0.5).jitter(0.08).size(0.22f).color(0xE0F4EAD0).randomRoll().spin(17).life(40, 16).spawn(); if (every(2)) Fx.p("sand_spray").at(near(c, 14, 1).add(0, -2, -dir * 6)).vel(0, 0.02, dir * 0.4).size(0.6f, 1.2f).color(0x70F0E0BC, 0x20F0E0BC).life(14, 6).spawn();
	}

	/** Name of the part of the town the camera is in, "" outside. */
	static String here() { return arena == null ? "" : zone(Minecraft.getInstance().gameRenderer.mainCamera().position()); }
	private static String zone(Vec3 c) { for (Arena.Area a : arena.areas) if (a.box().contains(c)) return a.zone(); return ""; }
}
