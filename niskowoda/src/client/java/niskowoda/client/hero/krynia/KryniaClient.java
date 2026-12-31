package niskowoda.client.hero.krynia;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Fx;
import niskowoda.client.fx.Looks;
import niskowoda.client.fx.Mat;
import niskowoda.client.fx.ProjectileLook;
import niskowoda.client.fx.ZoneLook;
import niskowoda.client.hero.HeroClient;
import niskowoda.client.hud.HudPen;
import niskowoda.client.input.AimMarker;
import niskowoda.client.model.Pose;
import niskowoda.client.world.ProjectileView;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import niskowoda.client.world.ZoneView;
import niskowoda.core.Unit;
import niskowoda.hero.krynia.Rock;

public final class KryniaClient extends HeroClient {
	private static final int GOLD = 0xFFFFD98A, AQUA = 0xFF8FDCD2, AQUA_DARK = 0xFF4C9594, HOT = 0xFFFF7A3A, CHERRY = 0xFFA8182A, DANGER = 0xFFFF5A4F, LINEN = 0xFFDFCEA9;

	/** Per hero: smoothed levels and the swing of the yoke between two messages of the server. */
	private static final class State {
		float water = 1, ember = 1, phase = 9, sway, tilt;
		/** -1 = the water side is in front, 1 = the ember side. */
		float pendulum(boolean emberLast) { return (emberLast ? 1 : -1) * Mth.cos(phase * Mth.PI) * Math.clamp(4 - phase, 0, 1); }
	}
	private static State state(UnitView u) { if (!(u.data instanceof State)) u.data = new State(); return (State) u.data; }

	// ---------------------------------------------------------------- body: the yoke keeps swinging between two throws

	@Override public void pose(UnitView u, Pose p, float dt) {
		State s = state(u); float k = Math.min(1, dt * 14); s.water += (u.aux[0] - s.water) * k; s.ember += (u.aux[1] - s.ember) * k;
		s.phase += dt * 20 / (u.mine() && World.gauges[0] > 0 ? World.gauges[0] : 13); float off = u.aux[2] - s.phase; s.phase = Math.abs(off) > 0.35f ? u.aux[2] : s.phase + off * Math.min(1, dt * 6);
		boolean free = !u.dead() && (!u.animator().acting() || u.animator().current().startsWith("primary")); float in = Math.clamp(s.phase * 3.5f - 1.4f, 0, 1);
		s.sway += ((free ? s.pendulum(u.aux[4] > 0.5f) * in : 0) - s.sway) * Math.min(1, dt * 22); s.tilt += ((free ? s.water - s.ember : 0) - s.tilt) * Math.min(1, dt * 8);
		swing(p, 'l', -s.sway); swing(p, 'r', s.sway); p.addRot("yoke", 0, s.sway * 9, s.tilt * 7);
		level(p, "water_l", s.water); level(p, "lava_r", s.ember);
	}

	private static void swing(Pose p, char side, float forward) { p.addRot("chain_" + side + "1", forward * (forward > 0 ? 46 : 26), 0, 0); p.addRot("chain_" + side + "2", forward * 10, 0, 0); }
	private static void level(Pose p, String bone, float level) { p.show(bone, level > 0.02f); p.scale(bone, 1, 0.1f + 0.9f * level, 1); }

	@Override public void tick(UnitView u) {
		if (!u.visible) return; int t = World.tick + u.id * 3; boolean heavy = u.flag(2), more = u.aux[1] > u.aux[0];
		if (u.aux[1] > 0.05f && t % (heavy && more ? 2 : 6) == 0) Fx.p("spark").at(u.socket("muzzle_r")).spread(0.18).vel(0, 0.05, 0).jitter(0.015).size(0.12f, 0).glow().color(0xFFFFC070, 0xFFA8182A).life(12, 8).spawn();
		if (u.aux[0] > 0.05f && t % (heavy && !more ? 2 : 7) == 0 && (heavy || u.velocity().horizontalDistanceSqr() > 0.004)) Fx.p("drop").at(u.socket("muzzle")).spread(0.22).vel(0, 0.04, 0).jitter(0.03).gravity(0.03).size(0.13f, 0.08f).color(0xF0A8E8DE).life(12, 4).spawn();
	}

	@Override public void draw(UnitView u, Draw d, float pt) {
		if (u.dead() || u.animator() == null) return; float t = u.animator().actionTime(); Vec3 l = u.socket("muzzle"), r = u.socket("muzzle_r"), feet = u.at(pt);
		switch (u.animator().current()) {
			case "secondary" -> Liquid.pour(d, false, l, r, 1.5, 0.42f, (t - 0.3f) / 0.13f, (t - 0.17f) / 0.17f, 1);
			case "secondary_2" -> Liquid.pour(d, true, r, l, 1.5, 0.42f, (t - 0.3f) / 0.13f, (t - 0.17f) / 0.17f, 1);
			case "a1" -> Liquid.pour(d, false, l, feet.add(Unit.dir(u.yawAt(pt), 0).scale(1.9)).add(0, 0.05, 0), 0.3, 0.75f, (t - 0.33f) / 0.13f, (t - 0.16f) / 0.1f, 1);
			case "ult" -> { for (ZoneView z : World.zones.values()) if (z.kind.equals("krynia.wylewka.warn") && z.owner == u.id) { Vec3 side = Unit.dir(z.yaw + 90, 0).scale(1.6); Liquid.pour(d, false, l, z.pos.add(side), 3, 1.1f, (t - 1.45f) / 0.3f, (t - 1.1f) / 0.24f, 1); Liquid.pour(d, true, r, z.pos.subtract(side), 3, 1.1f, (t - 1.45f) / 0.3f, (t - 1.1f) / 0.24f, 1); } }
			default -> {}
		}
		State s = state(u); if (u.mine() && inWindow(s)) d.sprite(Mat.GLOW, "glint", u.aux[3] > 0.5f ? r : l, 0.75f, World.tick * 9, GOLD);
	}

	private static boolean inWindow(State s) { float n = World.gauges[0]; int peak = Math.round(s.phase); return World.gauges[2] < 0.5f && n > 0 && peak >= 1 && peak <= 3 && Math.abs(s.phase - peak) * n <= 2.4f; }

	// ---------------------------------------------------------------- looks

	@Override public void register() {
		Looks.onProjectile("krynia.woda", new ProjectileLook() {
			@Override public void draw(ProjectileView p, Draw d, float pt) {
				float t = p.age + pt; Vec3 at = p.at(pt); fly(d, "krynia_woda", p, at, t); d.beam(Mat.SOFT, "streak", at.subtract(p.vel.scale(1.7)), at, 0.05f, 0.42f * p.size, 1, 0, 0x008FDCD2, 0xA08FDCD2);
				if ((p.data & 1) != 0) d.beam(Mat.GLOW, "streak", at.subtract(p.vel.scale(2.2)), at, 0.05f, 0.4f, 1, 0, 0x00FFD98A, 0xC0FFD98A);
			}
			@Override public void tick(ProjectileView p) { Fx.p("drop").at(p.pos).spread(0.15).vel(p.vel.scale(0.25)).jitter(0.04).gravity(0.035).size(0.17f, 0.1f).color(0xF0B8EEE4).life(9, 4).spawn(2); }
			@Override public void end(ProjectileView p, Vec3 at, int how) { if (how != 0) splash(at, p.size, p.vel); }
		});
		Looks.onProjectile("krynia.zar", new ProjectileLook() {
			@Override public void draw(ProjectileView p, Draw d, float pt) {
				float t = p.age + pt; Vec3 at = p.at(pt); d.sprite(Mat.GLOW, "dot", at, 1.3f * p.size, 0, 0x50FF6A30); fly(d, "krynia_zar", p, at, t); d.beam(Mat.GLOW, "streak", at.subtract(p.vel.scale(1.7)), at, 0.05f, 0.42f * p.size, 1, 0, 0x00A8182A, 0xA0FF7A3A);
				if ((p.data & 1) != 0) d.beam(Mat.GLOW, "streak", at.subtract(p.vel.scale(2.2)), at, 0.05f, 0.4f, 1, 0, 0x00FFD98A, 0xC0FFD98A);
			}
			@Override public void tick(ProjectileView p) { Fx.p("flame").frames(4).at(p.pos).spread(0.12).vel(p.vel.scale(0.15)).jitter(0.02).size(0.42f, 0.1f).glow().color(0xFFFFE0B0, 0xFFD8471F).life(7, 3).spawn(2); Fx.p("smoke").frames(4).at(p.pos).vel(0, 0.02, 0).size(0.3f, 0.6f).color(0x80504248, 0x30403840).life(12, 5).spawn(); }
			@Override public void end(ProjectileView p, Vec3 at, int how) { if (how != 0) flare(at, p.size); }
		});
		Looks.onZone("krynia.pas_wody", new Stream(false)); Looks.onZone("krynia.pas_zaru.strip", new Stream(true));
		Looks.onZone("krynia.mur", new Rising() { @Override Stone make(ZoneView z) { return new Stone(Rock.wall(z.pos.subtract(Unit.dir(z.yaw, 0).scale(z.a / 2)), z.yaw, z.a), z.pos.y, 6, 16); } });
		Looks.onZone("krynia.slupy", new Rising() { @Override Stone make(ZoneView z) { return new Stone(footprints(z.pos, z.yaw), z.pos.y, 8, 32); } });
		Looks.onZone("krynia.wylewka.warn", new Pool());
		// rock on somebody's body; a = unit id, b = 1 when it protects
		Looks.onZone("krynia.skorupa", new ZoneLook() {
			@Override public void draw(ZoneView z, Draw d, float pt) {
				UnitView u = World.unit((int) z.a); if (u == null || u.dead() || !u.visible && u.enemy()) return; if (z.state == null && (z.state = Stone.slabs()) == null) return; float t = z.time(pt), left = z.ticks - t; Vec3 at = u.at(pt); if (left < 24 && (int) left / 3 % 2 == 0) at = at.add(0.04, 0, 0.03); // it works loose before it falls off
				if (t < 7) Stone.crust(d, (Pose) z.state, u, at, "spawn", t / 20, z.b > 0.5f); else Stone.crust(d, (Pose) z.state, u, at, "idle", t / 20 % 2, z.b > 0.5f);
			}
			@Override public void tick(ZoneView z) { UnitView u = World.unit((int) z.a); if (u != null && z.b < 0.5f && z.age % 6 == 0) Stone.steam(u.center(1).add(0, 0.4, 0), 1, 0.05); }
			@Override public void end(ZoneView z) { UnitView u = World.unit((int) z.a); if (u != null && z.age >= z.ticks - 2) { Stone.burst(u.center(1), 0.4, 6, 0.08, 0.26f, Stone.ROCK); Stone.dust(u.center(1), 3); } }
		});

		Looks.onFx("krynia.rzut", e -> { boolean hot = e.a() > 0.5f; Fx.p(hot ? "spark" : "drop").at(e.at()).spread(0.25).vel(e.dir().scale(0.34)).jitter(0.12).gravity(0.035).size(hot ? 0.2f : 0.24f, 0.05f).glow().color(hot ? 0xFFFFC070 : 0xFFD3F1E6, hot ? CHERRY : AQUA_DARK).life(9, 5).spawn(9); if (e.b() > 0.5f) { Fx.p("flash").at(e.at()).size(0.4f, 1.3f).glow().color(0xE0FFF0C8).life(3).spawn(); Fx.p("glint").at(e.at()).spread(0.3).size(0.5f, 0).glow().color(GOLD).life(9, 3).spawn(3); } });
		Looks.onFx("krynia.pusto", e -> { Fx.p("drop").at(e.socket("muzzle")).vel(0, 0.05, 0).gravity(0.03).size(0.14f).color(0xE0A8E8DE).life(14).spawn(); Fx.p("smoke").frames(4).at(e.socket("muzzle_r")).vel(0, 0.03, 0).size(0.25f, 0.5f).color(0xA0605058).life(14).spawn(); });
		Looks.onFx("krynia.krzepnie", e -> { Stone.steam(e.at(), 9, 0.07); Fx.p("flash").at(e.at()).size(1.6f, 0.4f).glow().color(0xC0FFD0A0).life(4).spawn(); });
		Looks.onFx("krynia.pek", e -> {
			boolean armour = e.a() > 0.5f; UnitView u = e.on(); Pose slabs = Stone.slabs(); if (u != null && slabs != null) { Vec3 feet = u.at(1); Fx.paint(11, (d, t) -> Stone.crust(d, slabs, u, feet, "death", t * 0.55f, armour)); } Stone.burst(e.at(), 0.35, armour ? 5 : 8, 0.22, 0.26f, Stone.ROCK); if (armour) return; Stone.burst(e.at(), 0.2, 5, 0.26, 0.2f, Stone.EMBER); Fx.p("flash").at(e.at()).size(1.2f, 2.6f).glow().color(0xF0FFE8C0).life(4).spawn(); Fx.p("slash").at(e.at()).size(1.6f, 2.2f).randomRoll().glow().color(GOLD).life(5).spawn(); Fx.p("spark").at(e.at()).jitter(0.3).stretch(2.2f).size(0.12f, 0).glow().color(0xFFFFF0C8, HOT).life(8, 4).spawn(12); Fx.shake(e.at(), 0.25f); });
		Looks.onFx("krynia.lej", e -> {
			UnitView u = e.on(); if (u == null) return; Vec3 to = e.at(); Fx.paint(13, (d, t) -> Liquid.pour(d, true, u.socket("muzzle_r"), to, 1.2 + to.distanceTo(u.pos) * 0.12, 0.95f, (t * 13 - 8.5f) / 4, (t * 13 - 3.5f) / 4, 1));
			Fx.later(8, () -> { flare(to.add(0, 0.2, 0), 1.6f); Stone.burst(to, 0.3, 5, 0.18, 0.2f, Stone.EMBER); });
		});
		Looks.onFx("krynia.syk", e -> { // a wall of a blocks rises along dir after b ticks
			int life = (int) e.b(); Vec3 from = e.at().subtract(e.dir().scale(e.a() / 2)); float yaw = yaw(e.dir()); List<Rock.Column> wall = Rock.wall(from, yaw, e.a()); double[][] floors = new double[1][]; Fx.paint(life + 3, (d, t) -> { if (floors[0] == null) floors[0] = Stone.floors(d, wall, e.at().y); Stone.ghost(d, wall, floors[0], c -> Rock.wallHeight(c, e.a()) * Math.min(1, t * 1.4), Draw.mix(0x50FFE0B0, 0xB0FF9A50, t)); });
			for (int i = 0; i <= e.a() * 2; i++) { Vec3 p = from.add(e.dir().scale(i * 0.5)); Fx.p("puff").frames(4).at(p).spread(0.5).vel(0, 0.13, 0).jitter(0.03).drag(0.05).size(0.6f, 1.9f).color(0xE8F6F3EC, 0x40C8D2D0).fade(0.1f, 0.6f).life(20, 12).delay(i % 5).spawn(2); }
			Fx.p("spark").at(e.at()).spread(1.5).vel(0, 0.16, 0).jitter(0.08).gravity(0.02).size(0.14f, 0).glow().color(0xFFFFD890, CHERRY).life(12, 8).spawn(12);
		});
		Looks.onFx("krynia.odprysk", e -> Stone.burst(e.at(), 0.15, 3, 0.16, 0.2f, Stone.ROCK));
		Looks.onFx("krynia.pada", e -> { Stone.dust(e.at(), 5); Fx.shake(e.at(), 0.25f); });
		Looks.onFx("krynia.zamach", e -> { UnitView u = e.on(); if (u != null) Fx.paint(7, (d, t) -> d.ground(Mat.GLOW, "ring_dashed", u.at(World.partial), e.a() * (0.5f + 0.5f * t), t * 160, Draw.alpha(u.enemy() ? DANGER : LINEN, 0.5f + t * 0.5f))); });
		Looks.onFx("krynia.nosidlo", e -> {
			UnitView u = e.on(); if (u == null) return; float r = e.a(), start = u.yaw; boolean rich = e.b() > 0.5f;
			Fx.paint(9, (d, t) -> { Vec3 c = u.at(World.partial).add(0, 0.95, 0); for (int k = 0; k < 2; k++) { List<Vec3> trail = new ArrayList<>(); float head = start + k * 180 + 60 + t * 330; for (int i = 14; i >= 0; i--) trail.add(c.add(Unit.dir(head - i * 11, 0).scale(r * 0.86)).add(0, Mth.sin((head - i * 11) * 0.03f) * 0.12, 0)); float a = 1 - t * t; d.ribbon(Mat.GLOW, "streak", trail, 0.95f, k == 0 ? 0x4C9594 : 0xA8182A, Draw.alpha(k == 0 ? 0xF0C4F2E8 : 0xF0FFA050, a)); } });
			Fx.ring("ring", u.pos, r * 0.6f, r, 9, rich ? 0xE0FFD98A : 0x90DFCEA9); Fx.shake(u.pos, 0.3f);
			for (int i = 0; i < 10; i++) { Vec3 o = Unit.dir(start + i * 36, 0); boolean hot = i % 2 == 0; Fx.p(hot ? "spark" : "drop").at(u.pos.add(o.scale(r * 0.8)).add(0, 0.9, 0)).vel(o.scale(0.16)).jitter(0.07).gravity(0.03).size(0.2f, 0.05f).glow().color(hot ? 0xFFFFC070 : 0xFFD3F1E6, hot ? CHERRY : AQUA_DARK).life(10, 5).spawn(2); }
			if (rich) for (int i = 0; i < 6; i++) Stone.steam(u.pos.add(Unit.dir(i * 60, 0).scale(r * 0.8)).add(0, 0.5, 0), 1, 0.06);
		});
		Looks.onFx("krynia.wylewka", e -> {
			Fx.shake(e.at(), 0.9f); Fx.ring("ring_double", e.at(), 1, e.a() * 1.25f, 14, 0xE0FFE0B0); Fx.mark("scorch", e.at(), e.a(), e.b(), 190, 0xB0282028);
			for (int i = 0; i < Rock.PILLARS; i++) { Vec3 p = Rock.pillarAt(e.at(), e.b(), i); Fx.later(i * 3 + 1, () -> { Fx.p("flash").at(p.add(0, 0.6, 0)).size(2.6f, 5).glow().color(0xD0FFC890).life(4).spawn(); Stone.steam(p.add(0, 0.4, 0), 7, 0.16); Stone.burst(p.add(0, 0.5, 0), 1.3, 6, 0.3, 0.42f, Stone.ROCK); Stone.burst(p.add(0, 0.5, 0), 1, 3, 0.34, 0.3f, Stone.EMBER); Fx.ring("ring", p, Rock.PILLAR, Rock.PILLAR * 1.8f, 8, 0xC0FFB070); Fx.shake(p, 0.6f); }); }
		});
		Looks.onFx("krynia.pelne", e -> { UnitView u = e.on(); if (u != null) for (String s : new String[]{"muzzle", "muzzle_r"}) Fx.p("glint").at(u.socket(s)).follow(u).spread(0.25).size(0.5f, 0).glow().color(GOLD).life(14, 6).spawn(4); });
	}

	/** A strip of water or embers lying on the ground. */
	private record Stream(boolean ember) implements ZoneLook {
		private Liquid liquid(ZoneView z) { if (z.state == null) z.state = new Liquid(ember, z.pos, z.yaw, z.a, z.b, z.radius); return (Liquid) z.state; }
		@Override public void draw(ZoneView z, Draw d, float pt) {
			float t = z.time(pt), left = Math.clamp((z.ticks - t) / 16, 0, 1); Liquid l = liquid(z); l.draw(d, t, left); if (t > 12) return;
			Vec3 mid = l.at(z.a / 2, 0, z.pos.y); float a = Math.min(1, t / 3) * Math.min(1, (12 - t) / 5); d.ground(Mat.GLOW, "aim_line", mid, z.b / 2, z.a / 2, z.yaw + 180, 0, 1, Draw.alpha(z.enemy() ? DANGER : ember ? HOT : AQUA, a * 0.8f));
		}
		@Override public void tick(ZoneView z) {
			Liquid l = liquid(z); float run = Math.min(z.a, Rock.run(ember, z.age)); if (run <= 0) return; float along = Fx.random.nextFloat() * z.a; if (!Rock.flowed(ember, along, z.radius, z.age)) return; float side = (Fx.random.nextFloat() - 0.5f) * z.b * 0.8f, y = l.floorAt(along, side); if (Float.isNaN(y)) return; Vec3 p = l.at(along, side, y + 0.1);
			if (ember) { if (z.age % 2 == 0) Fx.p("spark").at(p).vel(0, 0.07, 0).jitter(0.03).size(0.15f, 0).glow().color(0xFFFFC070, CHERRY).life(14, 10).spawn(2); if (z.age % 5 == 0) Fx.p("flame").frames(4).at(p.add(0, 0.12, 0)).vel(0, 0.03, 0).size(0.5f, 0.2f).glow().color(0xE0FFD8A0, 0xC0D8471F).life(10, 4).spawn(); if (z.age % 9 == 0) Fx.p("smoke").frames(4).at(p.add(0, 0.3, 0)).vel(0, 0.04, 0).size(0.4f, 0.9f).color(0x70504248, 0x20403840).life(20, 8).spawn(); }
			else { if (z.age % 3 == 0) Fx.p("drop").at(p).vel(0, 0.09, 0).jitter(0.04).gravity(0.02).size(0.14f, 0.08f).color(0xF0C4F2E8).life(10, 4).spawn(2); Vec3 head = l.at(run, side, l.floorAt(run - 0.1f, side) + 0.15); if (run < z.a && !Double.isNaN(head.y)) { Fx.p("splash").frames(4).at(head).vel(Unit.dir(z.yaw, 0).scale(0.2)).jitter(0.03).size(0.8f, 0.6f).color(0xE0D3F1E6).life(6, 2).spawn(2); } }
		}
	}

	/** Rock rising out of the ground. */
	private abstract static class Rising implements ZoneLook {
		abstract Stone make(ZoneView z);
		private Stone stone(ZoneView z) { if (z.state == null) z.state = make(z); return (Stone) z.state; }
		@Override public void tick(ZoneView z) { stone(z).tick(z.age); }
		@Override public void draw(ZoneView z, Draw d, float pt) { stone(z).draw(d, pt); }
		@Override public void end(ZoneView z) { Stone s = stone(z); for (int k : new int[]{2, 40}) Fx.later(k, () -> niskowoda.Niskowoda.LOG.info("[nk-script] DEBUG rock left {} ticks after {}: {}", k, z.kind, s.left())); }
	}

	/** The warning of the ultimate: six footprints from the first tick, then both liquids run in between them. */
	private static final class Pool implements ZoneLook {
		@Override public void draw(ZoneView z, Draw d, float pt) {
			float t = z.time(pt), p = z.progress(pt); Liquid.pool(d, z.pos, z.yaw, z.radius, Math.clamp((t - 15) / 8, 0, 1)); int c = z.enemy() ? DANGER : GOLD; d.ground(Mat.GLOW, "ring", z.pos, z.radius, 0, Draw.alpha(c, Math.min(1, t / 4) * 0.8f));
			for (int i = 0; i < Rock.PILLARS; i++) { float in = Math.clamp(t / 3 - i * 0.7f, 0, 1); Vec3 at = Rock.pillarAt(z.pos, z.yaw, i); d.ground(Mat.GLOW, "circle", at, Rock.PILLAR * in * p, 0, Draw.alpha(c, 0.45f)); d.ground(Mat.GLOW, "ring_dashed", at, Rock.PILLAR * (1.4f - 0.4f * in), t * 3, Draw.alpha(c, in)); }
		}
		@Override public void tick(ZoneView z) { Vec3 f = Unit.dir(z.yaw, 0); if (z.age > 16) for (int i = 0; i < 3; i++) Stone.steam(z.pos.add(f.scale((Fx.random.nextFloat() * 2 - 1) * z.radius * 0.9)).add(0, 0.2, 0), 1, 0.09); else if (z.age % 2 == 0) Fx.p("dust").frames(4).at(z.pos.add(Fx.flat(z.radius * Math.sqrt(Fx.random.nextDouble())))).vel(0, 0.06, 0).size(0.4f, 0.7f).color(0xA0B8B0A8).life(12, 6).spawn(2); }
	}

	private static void fly(Draw d, String model, ProjectileView p, Vec3 at, float t) { Vec3 v = p.dir(); d.mesh(model, "idle", t / 20, at, yaw(v), (float) Math.toDegrees(Math.asin(v.y)), t * 11, 1.15f * p.size, -1, 0); }

	private static List<Rock.Column> footprints(Vec3 at, float yaw) { List<Rock.Column> l = new ArrayList<>(); for (int i = 0; i < Rock.PILLARS; i++) l.addAll(Rock.pillar(Rock.pillarAt(at, yaw, i))); return l; }

	private static void splash(Vec3 at, float size, Vec3 vel) {
		Fx.p("splash").frames(4).at(at.add(0, 0.2, 0)).size(1.1f * size, 1.7f * size).color(0xF0D3F1E6, 0xC074B8B0).life(8).spawn(); Fx.p("drop").at(at).vel(vel.multiply(0.12, 0, 0.12).add(0, 0.14, 0)).jitter(0.13).gravity(0.035).size(0.2f, 0.1f).color(0xF8C4F2E8, 0xD04C9594).life(11, 6).spawn((int) (9 * size)); Fx.ring("ring", at, 0.2f, 1.3f * size, 8, 0xB0A3D6CB); Fx.p("foam").at(at).jitter(0.06).gravity(0.012).size(0.22f, 0.1f).color(0xD0E9FBF2).life(12, 6).spawn(3);
	}

	private static void flare(Vec3 at, float size) {
		Fx.p("flash").at(at).size(0.6f * size, 1.5f * size).glow().color(0xE0FFD8A0).life(3).spawn(); Fx.p("flame_big").frames(4).at(at.add(0, 0.25, 0)).size(1.2f * size, 0.8f * size).glow().color(0xFFFFE8C0, 0xE0D8471F).life(8).spawn(); Fx.p("spark").at(at).vel(0, 0.1, 0).jitter(0.17).gravity(0.025).size(0.17f, 0).glow().color(0xFFFFD890, CHERRY).life(11, 7).spawn((int) (9 * size));
		Fx.mark("scorch", at, 0.7f * size, Fx.random.nextFloat() * 360, 50, 0x90281C22); Fx.p("smoke").frames(4).at(at.add(0, 0.3, 0)).vel(0, 0.05, 0).size(0.5f, 1.1f).color(0x90504248, 0x20403840).life(16, 8).spawn(2);
	}

	private static float yaw(Vec3 v) { return (float) Math.toDegrees(Math.atan2(-v.x, v.z)); }

	// ---------------------------------------------------------------- aiming: shows the wall that would rise

	@Override public boolean aim(int slot, UnitView u, Draw d, float pt) {
		float yaw = u.yawAt(pt); Vec3 feet = u.at(pt); boolean dry = slot == 0 ? u.aux[0] < 0.25f : u.aux[1] < 0.25f;
		if (slot == 0) {
			d.strip(Mat.GLOW, "aim_line", feet, yaw, Rock.WATER_LENGTH, Rock.WIDTH, dry ? 0x60FFFFFF : 0xE0A3E6DB);
			for (ZoneView z : World.zones.values()) if (z.kind.equals("krynia.pas_zaru.strip") && z.ticks - z.age > 25) preview(d, z.pos, z.yaw, z.a, p -> inside(feet, yaw, Rock.WATER_LENGTH, Rock.WIDTH, p));
			return true;
		}
		if (slot == 1) {
			d.ground(Mat.GLOW, "aim_range", feet, 13.4f, 0, 0x40FFFFFF); Vec3 at = AimMarker.ground(13, pt), start = at.subtract(Unit.dir(yaw + 90, 0).scale(Rock.EMBER_HALF)); d.strip(Mat.GLOW, "aim_line", start, yaw + 90, Rock.EMBER_HALF * 2, Rock.WIDTH, dry ? 0x60FFFFFF : 0xE0FF9A60);
			preview(d, start, yaw + 90, Rock.EMBER_HALF * 2, p -> { for (ZoneView z : World.zones.values()) if (z.kind.equals("cofka") && inside(z.pos, z.yaw, z.a, z.b, p) || z.kind.equals("krynia.pas_wody") && z.ticks - z.age > 25 && inside(z.pos, z.yaw, z.a, z.b, p)) return true; return false; });
			return true;
		}
		if (slot != 3) return false;
		Vec3 at = AimMarker.ground(18, pt), back = feet.subtract(at); float turn = back.horizontalDistanceSqr() < 0.5 ? yaw : yaw(back); d.ground(Mat.GLOW, "aim_range", feet, 18.4f, 0, 0x40FFFFFF); d.ground(Mat.GLOW, "aim_circle", at, Rock.TOWER, (World.tick + pt) * 1.5f, 0xD0FFD98A);
		for (int i = 0; i < Rock.PILLARS; i++) { int high = Rock.pillarHeight(i); Stone.ghost(d, Rock.pillar(Rock.pillarAt(at, turn, i)), at.y, c -> high, 0x30FFD98A); }
		return true;
	}

	private static boolean inside(Vec3 start, float yaw, float length, float width, Vec3 p) { Vec3 f = Unit.dir(yaw, 0); double dx = p.x - start.x, dz = p.z - start.z, along = dx * f.x + dz * f.z; return along >= 0 && along <= length && Math.abs(dx * f.z - dz * f.x) <= width / 2 && Math.abs(p.y - start.y) < 3; }

	/** Same rule as on the server: the wall stands on the embers, around the middle of the wet part. */
	private static void preview(Draw d, Vec3 start, float yaw, float length, java.util.function.Predicate<Vec3> wet) {
		Vec3 f = Unit.dir(yaw, 0); double lo = 1e9, hi = -1; for (double a = 0; a <= length; a += 0.5) if (wet.test(start.add(f.scale(a)))) { lo = Math.min(lo, a); hi = a; } if (hi < 0) return;
		double len = Math.min(Rock.WALL_LENGTH, length), from = Rock.wallStart((lo + hi) / 2, length); Vec3 at = start.add(f.scale(from)); Stone.ghost(d, Rock.wall(at, yaw, len), start.y, c -> Rock.wallHeight(c, len), Draw.alpha(0xA0FFE0B0, 0.75f + 0.25f * Mth.sin(World.tick * 0.3f)));
	}

	// ---------------------------------------------------------------- own HUD: a pendulum under the crosshair, the yoke under it

	@Override public boolean hud(HudPen p, UnitView u) {
		State s = state(u); boolean ready = inWindow(s), emberNext = u.aux[3] > 0.5f, calm = u.flag(1), heavy = u.flag(2), spoiled = World.gauges[2] > 0.5f; float hit = Math.max(0, 1 - (World.gauges[1] + p.pt) / 7), swing = s.pendulum(u.aux[4] > 0.5f);
		p.rect(-0.8f, -0.8f, 1.6f, 1.6f, -1); float out = 6 + hit * 5; int tick = hit > 0 ? GOLD : 0xC0FFFFFF; p.rect(-out - 3, -0.5f, 3, 1, tick); p.rect(out, -0.5f, 3, 1, tick);
		p.arc(0, 0, 19, 0.8f, 0.5f - 0.115f, 0.23f, 0x50FFFFFF);
		for (int side = -1; side <= 1; side += 2) { boolean lit = ready && emberNext == side > 0; p.arc(0, 0, 19, lit ? 3 : 2, 0.5f - side * 0.115f - 0.018f, 0.036f, lit ? 0xFFFFF0C0 : side < 0 ? AQUA : HOT); }
		p.push(); p.rotate(180 - 41 * swing); p.rect(-0.35f, -17, 0.7f, 9, 0x40FFFFFF); p.rect(-1.5f, -21, 3, 4, spoiled ? 0x90808890 : ready ? 0xFFFFF0C0 : -1); p.pop();
		p.push(); p.move(0, 30); p.rotate((s.ember - s.water) * 14); p.rect(-15, -0.75f, 30, 1.5f, calm ? GOLD : 0xD0DFCEA9); p.rect(-1, -2, 2, 4, calm ? GOLD : 0xD0DFCEA9); bucket(p, -15, s.water, AQUA, 0xFFD3F1E6, heavy && s.water > s.ember, (s.water - s.ember) * 14); bucket(p, 15, s.ember, HOT, 0xFFFFC890, heavy && s.ember > s.water, (s.water - s.ember) * 14); p.pop();
		return true;
	}

	private static void bucket(HudPen p, float x, float level, int color, int top, boolean heavy, float upright) {
		p.push(); p.move(x, 0); p.rotate(upright); p.rect(-0.4f, 0, 0.8f, 3, 0xA0DFCEA9); if (heavy) p.frame(-5.5f, 2, 11, 11.5f, 0.8f, GOLD); p.rect(-4.5f, 3, 9, 9.5f, 0xA0141820); float h = 8.5f * level; p.rect(-4, 12 - h, 8, h, level < 0.08f ? DANGER : color); if (h > 1) p.rect(-4, 12 - h, 8, 1, top); if (level >= 0.25f) p.rect(-4, 12 - 8.5f * 0.25f, 1.5f, 0.6f, 0xB0FFFFFF); p.pop();
	}
}
