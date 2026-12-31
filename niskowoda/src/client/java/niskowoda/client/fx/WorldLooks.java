package niskowoda.client.fx;

import java.util.List;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.world.ProjectileView;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import niskowoda.client.world.ZoneView;

/** Looks of lane buildings, creatures, the tide and items. */
final class WorldLooks {
	private WorldLooks() {}

	private static final int LAMP = 0xFFFFD27A, LAMP_DEEP = 0xFFFF8A3C, RUST = 0xFFC8743C, STONE = 0xFFB9AE98, SEA = 0xFF7FD6D0, AMBER = 0xFFFFB23E, AMBER_DEEP = 0xFFE0701C, PALE = 0xFFF4F0DC;

	static void register() {
		buildings(); creatures(); tide(); items();
		Looks.onFx("way.geyser", e -> { Fx.p("splash").frames(4).at(e.at().add(0, 0.4, 0)).vel(0, 0.4, 0).jitter(0.12).size(1.4f, 2.4f).color(0xE0F0FFFC, 0x60B8ECEC).life(14, 8).spawn(12); Fx.ring("ring_double", e.at(), 0.5f, 3, 12, 0xD0C8FFFA); if (e.on() != null) Fx.p("drop").at(e.at()).follow(e.on()).spread(0.6).jitter(0.05).gravity(0.02).size(0.2f, 0.1f).color(0xE0E8FFFC).life(24, 10).spawn(16); });
	}

	// ================================================================ lane buildings

	private static void buildings() {
		// the lamp turns its light on somebody: a cone of light that tightens until it burns
		Looks.onZone("lamp.mark", new ZoneLook() {
			@Override public void draw(ZoneView z, Draw d, float pt) {
				float t = z.progress(pt); Vec3 at = z.at(pt); UnitView lamp = World.unit(z.owner);
				d.ground(Mat.GLOW, "circle", at, z.radius * (1.7f - 0.7f * t), z.time(pt) * 3, Draw.alpha(LAMP, 0.35f + t * 0.5f));
				d.ground(Mat.GLOW, "target", at, z.radius, -z.time(pt) * 2, Draw.alpha(LAMP_DEEP, 0.9f));
				if (lamp != null) { Vec3 from = lamp.at(pt).add(0, lamp.height + 0.3, 0); d.beam(Mat.GLOW, "beam_soft", from, at, 0.25f, z.radius * 1.5f * (1.4f - 0.6f * t), 1, 0, Draw.alpha(LAMP, 0.12f + t * 0.4f), Draw.alpha(LAMP, 0.05f + t * 0.2f)); }
			}
		});
		Looks.onFx("lamp.burst", e -> {
			UnitView lamp = e.on(); if (lamp != null) Fx.beam("beam_core", lamp.at(1).add(0, lamp.height + 0.3, 0), e.at(), 0.9f, 6, LAMP);
			Fx.p("flash").at(e.at().add(0, 0.6, 0)).size(1.6f, 3.4f).glow().color(0xFFFFF2CC).life(4).spawn(); Fx.ring("ring_double", e.at(), 0.4f, e.a() * 1.2f, 9, LAMP); Fx.mark("scorch", e.at(), e.a() * 0.9f, Fx.random.nextFloat() * 360, 70, 0x90402010);
			Fx.p("spark").at(e.at().add(0, 0.3, 0)).vel(0, 0.22, 0).jitter(0.24).gravity(0.03).stretch(2).size(0.2f, 0).glow().color(0xFFFFF0B0, LAMP_DEEP).life(12, 6).spawn(14); Fx.shake(e.at(), 0.3f);
		});
		// the crane swings its anchor: the shadow grows, the anchor falls
		Looks.onZone("crane.mark", new ZoneLook() {
			@Override public void draw(ZoneView z, Draw d, float pt) {
				float t = z.progress(pt); Vec3 at = z.at(pt); d.ground(Mat.SOFT, "shadow", at, z.radius * (0.5f + 0.8f * t), 0, Draw.alpha(0xFF10141C, 0.2f + 0.6f * t)); d.ground(Mat.GLOW, "target", at, z.radius, z.time(pt) * 1.5f, z.enemy() ? 0xE0FF9A5A : 0xA0FFE0B0);
				if (t < 0.55f) return; float f = (t - 0.55f) / 0.45f; Vec3 a = at.add(0, 16 * (1 - f * f), 0); d.mesh("kotwica", "fall", z.time(pt) / 20, a, 0, 0, 0, 1, -1, 0); d.beam(Mat.CUTOUT, "chalk_line", a.add(0, 2, 0), a.add(0, 18, 0), 0.14f, 12, 0, 0xFF7A5A40);
			}
		});
		Looks.onFx("crane.drop", e -> { Fx.shake(e.at(), 0.7f); dust(e.at(), 22, 0.3f, STONE); debris(e.at(), 14, 0.32f, STONE, 0xFF7A705E); Fx.ring("ring", e.at(), 0.5f, e.a() * 1.4f, 11, 0xE0FFE8C8); Fx.mark("crack", e.at(), e.a() * 1.1f, Fx.random.nextFloat() * 360, 160, 0xD0181410); });
		Looks.onZone("crane.anchor", new ZoneLook() {
			@Override public void draw(ZoneView z, Draw d, float pt) { float left = z.ticks - z.time(pt); Vec3 at = z.at(pt).add(0, Math.max(0, 8 - left) * 1.2, 0); d.mesh("kotwica", z.time(pt) < 18 ? "land" : "idle", z.time(pt) / 20, at, 0, 0, 0, 1, -1, 0); }
		});
		// the hit does nothing: a cold blink instead of a wound
		Looks.onFx("hit.immune", e -> { Fx.p("ring").at(e.at()).size(0.3f, 0.9f).glow().color(0xC0D8E8F0, 0x0090A8B8).life(6).spawn(); Fx.p("spark").at(e.at()).jitter(0.1).stretch(1.5f).size(0.14f, 0).glow().color(0xFFE8F4FF).life(6, 3).spawn(4); });
		Looks.onFx("structure.break", e -> {
			Vec3 foot = e.at().add(0, -e.b() / 2, 0); Fx.shake(e.at(), 1.1f); Fx.ring("ring_double", foot, 1, 11, 22, 0xE0FFE8C8); dust(foot, 40, 0.42f, STONE);
			for (int k = 0; k < 5; k++) { Vec3 at = foot.add(0, e.b() * (0.15 + k * 0.18), 0); int wait = (4 - k) * 5; Fx.p("smoke").frames(4).at(at).spread(e.a() * 0.7).jitter(0.07).size(1.6f, 3.2f).color(0xD0CFC4AE, 0x50A89C86).randomRoll().life(28, 14).delay(wait).spawn(9); Fx.p("shell").at(at).spread(e.a() * 0.6).jitter(0.3).gravity(0.05).collide().size(0.42f).color(STONE, 0xFF6E6454).randomRoll().spin(16).life(46, 20).delay(wait).spawn(9); }
		});
		Looks.onFx("bell.crack", e -> {
			Fx.shake(e.at(), 1.1f); Fx.ring("bell_wave", e.at().add(0, -2.4, 0), 1, 16, 26, 0xF0FFE0A0); Fx.later(5, () -> Fx.ring("bell_wave", e.at().add(0, -2.4, 0), 1, 12, 24, 0xA0FFE0A0)); Fx.p("flash").at(e.at()).size(4, 9).glow().color(0xF0FFF4D0).life(6).spawn();
			Fx.p("glint").at(e.at()).spread(1.8).jitter(0.36).gravity(0.03).size(0.5f, 0).glow().color(0xFFFFF2C0, 0xFFD08A3C).life(26, 14).spawn(36); debris(e.at(), 20, 0.4f, 0xFFD0924A, 0xFF7A4A22);
		});
		Looks.onFx("gate.push", e -> { Vec3 x = new Vec3(-e.dir().z, 0, e.dir().x), at = e.at(); Fx.paint(7, (d, t) -> d.quad(Mat.GLOW, "rune_wave", at.subtract(x.scale(1.3)).add(0, -1.3, 0), at.subtract(x.scale(1.3)).add(0, 1.3, 0), at.add(x.scale(1.3)).add(0, 1.3, 0), at.add(x.scale(1.3)).add(0, -1.3, 0), 0, 0, 1, 1, Draw.alpha(0xD0FFE0A0, 1 - t))); });
		Looks.onZone("altar", new ZoneLook() {
			@Override public void draw(ZoneView z, Draw d, float pt) { float k = 0.75f + 0.25f * (float) Math.sin(z.time(pt) * 0.12); d.ground(Mat.GLOW, "bell_wave", z.at(pt), z.radius, z.time(pt) * 0.6f, Draw.alpha(0xD0FFE0A0, k)); d.beam(Mat.GLOW, "beam_soft", z.at(pt), z.at(pt).add(0, 26, 0), 1.5f, 1, 0, Draw.alpha(0x70FFE0A0, k)); }
		});
		Looks.onZone("warn.circle", new ZoneLook() {
			@Override public void draw(ZoneView z, Draw d, float pt) { float t = z.progress(pt); if (z.time(pt) > z.ticks) return; d.ground(Mat.GLOW, "circle", z.at(pt), z.radius, 0, 0x90FF9A5A); d.ground(Mat.GLOW, "ring", z.at(pt), Math.max(0.1f, z.radius * t), 0, 0xE0FFC890); }
		});
	}

	// ================================================================ creatures

	private static void creatures() {
		Looks.onFx("tarczak.hit", e -> { Fx.p("slash").at(e.at()).size(1.1f, 1.5f).glow().color(0xD0F4F0DC).randomRoll().life(4).spawn(); Fx.p("spark").at(e.at()).jitter(0.12).stretch(2).size(0.14f, 0).glow().color(PALE, RUST).life(6, 3).spawn(4); });
		Looks.onFx("taran.hit", e -> { Fx.ring("ring", e.at().add(0, -0.7, 0), 0.4f, 2, 8, 0xC0FFE8C8); dust(e.at().add(0, -0.7, 0), 8, 0.18f, STONE); debris(e.at(), 6, 0.2f, STONE, 0xFF7A705E); Fx.shake(e.at(), 0.15f); });
		Looks.onProjectile("procarz.kamyk", stone(0.9f));
		Looks.onProjectile("meduza.kula", new ProjectileLook() {
			@Override public void draw(ProjectileView p, Draw d, float pt) { float t = p.age + pt; Vec3 at = p.at(pt); d.mesh("meduza_kula", at, t * 6, t * 4, 0, 1); d.sprite(Mat.GLOW, "dot", at, 1.1f + (float) Math.sin(t * 0.6) * 0.12f, 0, 0x70E8A0F0); }
			@Override public void tick(ProjectileView p) { if (p.age % 2 == 0) Fx.p("bubble").at(p.pos).spread(0.15).vel(0, 0.03, 0).size(0.16f, 0.05f).glow().color(0xD0F0C8FF, 0x60A080E0).life(14, 5).spawn(); }
			@Override public void end(ProjectileView p, Vec3 at, int how) { Fx.p("bubble_pop").frames(3).at(at).size(0.9f, 1.4f).glow().color(0xFFF0C8FF).life(6).spawn(); Fx.p("drop").at(at).jitter(0.16).gravity(0.03).size(0.18f, 0.08f).glow().color(0xFFF0C8FF, 0xFF9070D0).life(12, 5).spawn(8); }
		});
		Looks.onFx("dzwoniak.slam", e -> { Fx.ring("bell_wave", e.at(), 0.5f, e.a() * 1.15f, 13, 0xE0FFDC9A); dust(e.at(), 16, 0.24f, STONE); Fx.shake(e.at(), 0.35f); });
		Looks.onFx("boss.slam", e -> { Fx.shake(e.at(), 0.9f); dust(e.at(), 26, 0.34f, STONE); debris(e.at(), 16, 0.36f, STONE, 0xFF6E6454); Fx.ring("ring_double", e.at(), 0.6f, e.a() * 1.3f, 13, 0xE0FFE8C8); Fx.mark("crack", e.at(), e.a(), Fx.random.nextFloat() * 360, 140, 0xD0181410); });
		Looks.onFx("boss.spin", e -> { Fx.shake(e.at(), 0.8f); Fx.ring("ring", e.at(), 1, e.a() * 1.1f, 12, 0xE0FFE8C8); dust(e.at(), 34, 0.55f, STONE); for (int i = 0; i < 3; i++) { int k = i; Fx.paint(10, (d, t) -> d.ground(Mat.GLOW, "slash_heavy", e.at().add(0, 0.5 + k * 0.6, 0), e.a() * (0.7f + 0.3f * t), t * 320 + k * 120, Draw.alpha(0xC0FFF0D8, 1 - t))); } });
		Looks.onFx("boss.throw", e -> { dust(e.at(), 12, 0.3f, STONE); debris(e.at(), 10, 0.3f, STONE, 0xFF6E6454); });
		Looks.onFx("boss.roar", e -> { Fx.shake(e.at(), 0.9f); for (int i = 0; i < 3; i++) { int k = i; Fx.later(i * 7, () -> Fx.ring("bell_wave", e.at().add(0, 0.2, 0), 1, e.a() * (1.2f + k * 0.25f), 16, 0xD0FFE8C8)); } dust(e.at(), 30, 0.5f, STONE); });
		// a rock flying in a high arc from the crab to the marked place
		Looks.onZone("boss.rock", new ZoneLook() {
			private Vec3 rock(ZoneView z, float t) { UnitView u = World.unit(z.owner); if (z.state == null) z.state = u == null ? z.pos.add(0, 12, 0) : u.socket("muzzle"); return ((Vec3) z.state).lerp(z.pos, t).add(0, 4 * 7 * t * (1 - t), 0); }
			@Override public void draw(ZoneView z, Draw d, float pt) { float t = z.progress(pt); if (z.time(pt) > z.ticks) return; d.ground(Mat.SOFT, "shadow", z.at(pt), z.radius * (0.4f + 0.7f * t), 0, 0x90101418); d.ground(Mat.GLOW, "target", z.at(pt), z.radius, z.time(pt) * 2, 0xE0FFB070); d.mesh("pustelnik_kamien", rock(z, t), z.time(pt) * 9, z.time(pt) * 13, 0, 1); }
			@Override public void tick(ZoneView z) { if (z.age < z.ticks) Fx.p("dust").frames(4).at(rock(z, z.age / (float) z.ticks)).spread(0.4).size(0.7f, 1.1f).color(0xA0CFC4AE, 0x30A89C86).life(12, 5).spawn(); }
		});
		Looks.onFx("boss.rock", e -> { Fx.shake(e.at(), 0.7f); dust(e.at(), 20, 0.3f, STONE); debris(e.at(), 18, 0.36f, STONE, 0xFF6E6454); Fx.ring("ring", e.at(), 0.5f, e.a() * 1.3f, 11, 0xE0FFE8C8); Fx.mark("crack", e.at(), e.a(), Fx.random.nextFloat() * 360, 120, 0xD0181410); });

		Looks.onFx("amber.take", e -> {
			UnitView u = e.on(); Vec3 at = e.at().add(0, 0.6, 0); Fx.p("flash").at(at).size(0.5f, 1.1f).glow().color(0xFFFFE0A0).life(4).spawn(); Fx.p("glint").at(at).jitter(0.12).size(0.3f, 0).glow().color(0xFFFFE8A8, AMBER_DEEP).life(12, 6).spawn(6);
			if (u != null) for (int i = 0; i < 5; i++) Fx.p("dot").at(at).spread(0.4).each(p -> p.speed(u.center(1).subtract(p.pos()).scale(0.08 + p.age() * 0.02))).size(0.22f, 0.05f).glow().color(AMBER, AMBER_DEEP).life(12, 4).spawn();
		});
		// amber shared by the team (buildings, snail, boss): a shower that flows to the hero
		Looks.onFx("ui.amber", e -> {
			UnitView u = World.self(); if (u == null) return; CommonLooks.ui("ui.buy", 1.25f, 0.5f);
			for (int i = 0; i < Math.min(22, 6 + e.a() / 40); i++) Fx.p("dot").at(u.center(1)).spread(2.2).each(p -> p.speed(u.center(1).subtract(p.pos()).scale(0.05 + p.age() * 0.02))).size(0.24f, 0.05f).glow().color(AMBER, AMBER_DEEP).life(16, 8).spawn();
			Fx.p("glint").at(u.center(1)).jitter(0.14).size(0.34f, 0).glow().color(0xFFFFE8A8, AMBER_DEEP).life(16, 8).spawn(8);
		});
		Looks.onFx("amber.steal", e -> { Vec3 at = e.at().add(0, 0.6, 0); Fx.p("star").at(at).jitter(0.16).size(0.34f, 0).glow().color(0xFFFF9A8A, 0xFFB03A3A).randomRoll().spin(14).life(14, 5).spawn(9); Fx.ring("ring", e.at(), 0.3f, 1.4f, 8, 0xD0FF9A8A); });
		Looks.onFx("amber.rain", e -> { Fx.p("glint").at(e.at().add(0, 3, 0)).spread(3).vel(0, -0.12, 0).size(0.5f, 0.1f).glow().color(0xFFFFE8A8, AMBER_DEEP).life(26, 14).spawn(30); Fx.ring("rune_wave", e.at(), 1, 7, 24, 0xB0FFC860); });
	}

	private static ProjectileLook stone(float size) {
		return new ProjectileLook() {
			@Override public void draw(ProjectileView p, Draw d, float pt) { float t = p.age + pt; Vec3 at = p.at(pt); d.mesh("procarz_kamien", at, t * 20, t * 26, 0, size); d.beam(Mat.SOFT, "streak", at.subtract(p.vel.scale(0.8)), at, 0.03f, 0.16f, 1, 0, 0x00F4F0DC, 0x80F4F0DC); }
			@Override public void end(ProjectileView p, Vec3 at, int how) { Fx.p("salt").at(at).jitter(0.12).gravity(0.04).size(0.12f, 0.06f).color(PALE, STONE).randomRoll().life(10, 5).spawn(4); }
		};
	}

	// ================================================================ the tide in the canal

	private static void tide() {
		Looks.onZone("cofka", new ZoneLook() {
			@Override public void tick(ZoneView z) {
				if (z.age > z.ticks) return; for (int i = 0; i < 3; i++) { Vec3 at = point(z, Fx.random.nextFloat(), (Fx.random.nextFloat() - 0.5f) * z.b); Fx.p("foam").at(at.add(0, level(z, 1) + 0.05, 0)).vel(flow(z).scale(0.1)).flat().size(0.7f, 0.3f).color(0xC0F0FFFC, 0x40C8F0EC).fade(0.2f, 0.5f).life(24, 10).spawn(); }
				if (z.age < 40) { float front = z.age / 40f; for (int i = 0; i < 4; i++) Fx.p("splash").frames(4).at(point(z, front, (Fx.random.nextFloat() - 0.5f) * z.b).add(0, 0.4, 0)).vel(flow(z).scale(0.2)).size(1.3f, 1.6f).color(0xE0E8FFFC).life(9, 4).spawn(); }
			}
			@Override public void draw(ZoneView z, Draw d, float pt) {
				float t = z.time(pt), h = level(z, pt); if (h <= 0.02f) return; float reach = Math.min(1, t / 40); int n = 14; Vec3 f = flow(z), s = new Vec3(-f.z, 0, f.x).scale(z.b / 2);
				for (int i = 0; i < n; i++) {
					float a = i / (float) n, b = Math.min(reach, (i + 1) / (float) n); if (a >= reach) break; Vec3 p = point(z, a, 0).add(0, h + Math.sin(t * 0.15 + i) * 0.05, 0), q = point(z, b, 0).add(0, h + Math.sin(t * 0.15 + i + 1) * 0.05, 0); float v = -t * 0.05f;
					d.quad(Mat.SOFT, "beam_soft", p.subtract(s), q.subtract(s), q.add(s), p.add(s), a * 3 + v, 0, b * 3 + v, 1, 0xA05FC4C8); d.quad(Mat.GLOW, "chalk_line", p.subtract(s.scale(0.5)), q.subtract(s.scale(0.5)), q.add(s.scale(0.9)), p.add(s.scale(0.9)), a * 2 + v * 1.4f, 0, b * 2 + v * 1.4f, 1, 0x38E8FFFC);
				}
			}
		});
	}

	private static Vec3 flow(ZoneView z) { double a = Math.toRadians(z.yaw); return new Vec3(-Math.sin(a), 0, Math.cos(a)); }
	private static Vec3 point(ZoneView z, float along, float side) { Vec3 f = flow(z); return z.pos.add(f.scale(along * z.a)).add(-f.z * side, 0, f.x * side); }
	/** Height of the water over the floor of the canal. */
	private static float level(ZoneView z, float pt) { float t = z.time(pt); return 0.42f * Math.min(1, t / 26) * Math.max(0, Math.min(1, (z.ticks - t) / 40)); }

	// ================================================================ items

	private static void items() {
		Looks.onFx("item.alarm", e -> { if (e.on() == null) return; Fx.ring("bell_wave", e.on().at(1), 0.4f, 3.2f, 14, 0xE0FFE0A0); Fx.p("note").at(e.at().add(0, 0.8, 0)).spread(0.4).vel(0, 0.08, 0).jitter(0.05).size(0.36f, 0.1f).glow().color(0xFFFFF0B0, 0xFFFFB040).life(18, 6).spawn(6); });
		Looks.onFx("item.drink", e -> { Fx.p("heart").at(e.at()).spread(0.6).vel(0, 0.07, 0).size(0.32f, 0.12f).glow().color(0xFFFFB0A8, 0xFFE05A5A).life(20, 8).spawn(8); Fx.p("drop").at(e.at().add(0, 0.6, 0)).jitter(0.12).gravity(0.03).size(0.2f, 0.1f).color(0xFFB8E8F0).life(14, 5).spawn(8); });
		Looks.onFx("item.rope", e -> { UnitView u = e.on(); if (u == null) return; Vec3 to = e.at(); Fx.paint(Math.max(4, (int) e.a()), (d, t) -> { Vec3 from = u.center(World.partial); d.beam(Mat.CUTOUT, "chalk_line", from, from.lerp(to, Math.min(1, t * 6)), 0.1f, (float) from.distanceTo(to), 0, 0xFFD8B888); }); Fx.later(2, () -> debris(to, 5, 0.12f, 0xFFD8B888, 0xFF8A6A48)); });
		Looks.onFx("item.shell", e -> { UnitView u = e.on(); if (u == null) return; dust(e.at(), 14, 0.2f, STONE); Fx.paint((int) e.a(), (d, t) -> { float s = Math.min(1, t * 10) * Math.min(1, (1 - t) * 12); d.mesh("krynia_skorupa", u.at(World.partial), u.yaw, 0, 0, s); d.ground(Mat.GLOW, "status_root", u.at(World.partial), 1.3f * s, 0, 0xC0E8D8B0); }); });
		Looks.onFx("item.anchor", e -> { Fx.shake(e.at(), 0.6f); Fx.ring("ring_double", e.at(), 0.6f, e.a() * 1.05f, 13, 0xE0A8E0E8); dust(e.at(), 20, 0.36f, STONE); Fx.paint(16, (d, t) -> d.mesh("kotwica", e.at().add(0, t < 0.2f ? (0.2f - t) * 14 : 0, 0), 0, 0, 0, t > 0.8f ? (1 - t) * 4 : 0.8f)); });
		Looks.onFx("item.toll", e -> { Fx.ring("bell_wave", e.at().add(0, -0.7, 0), 0.4f, e.a() * 1.1f, 12, 0xF0FFE0A0); Fx.p("flash").at(e.at()).size(0.8f, 1.7f).glow().color(0xE0FFF0C0).life(4).spawn(); });
		Looks.onFx("item.lightning", e -> {
			int frame = Fx.random.nextInt(3); Vec3 at = e.at(); Fx.ring("ring_dashed", at, 1.2f, 0.4f, 6, 0xE0C8E0FF);
			Fx.later(6, () -> { Fx.paint(6, (d, t) -> { if (t > 0.35f && t < 0.55f) return; d.sprite(Mat.GLOW, "lightning", at.add(0, 4, 0), 4, 8, 0, frame, 3, Draw.alpha(0xFFE8F0FF, 1 - t * 0.7f)); }); Fx.p("flash").at(at.add(0, 0.5, 0)).size(1.4f, 2.6f).glow().color(0xF0E8F0FF).life(4).spawn(); Fx.p("spark").at(at.add(0, 0.2, 0)).vel(0, 0.16, 0).jitter(0.22).gravity(0.04).stretch(2).size(0.16f, 0).glow().color(0xFFFFFFFF, 0xFF88A8F0).life(10, 5).spawn(12); Fx.mark("scorch", at, 1, Fx.random.nextFloat() * 360, 50, 0x90202430); Fx.shake(at, 0.3f); });
		});
	}

	// ================================================================ building blocks

	static void dust(Vec3 at, int n, float speed, int color) { for (int i = 0; i < n; i++) { Vec3 f = Fx.flat(speed * (0.5 + Fx.random.nextDouble() * 0.5)); Fx.p("dust").frames(4).at(at.add(f.scale(1.2)).add(0, 0.2, 0)).vel(f.x, 0.02 + Fx.random.nextDouble() * 0.05, f.z).drag(0.13).size(0.7f, 1.3f).color(Draw.alpha(color, 0.8f), Draw.alpha(color, 0.3f)).life(14, 8).spawn(); } }

	static void debris(Vec3 at, int n, float speed, int a, int b) { Fx.p("salt").at(at.add(0, 0.2, 0)).vel(0, speed * 0.8, 0).jitter(speed).gravity(0.05).collide().size(0.3f, 0.2f).color(a, b).randomRoll().spin(18).life(30, 16).spawn(n); }

	static List<Vec3> line(Vec3 a, Vec3 b, int n, double sag) { java.util.ArrayList<Vec3> l = new java.util.ArrayList<>(n + 1); for (int i = 0; i <= n; i++) { double t = i / (double) n; l.add(a.lerp(b, t).add(0, -sag * 4 * t * (1 - t), 0)); } return l; }
}
