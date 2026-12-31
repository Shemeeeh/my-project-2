package niskowoda.client.hero.kafel;

import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Fx;
import niskowoda.client.fx.Looks;
import niskowoda.client.fx.Mat;
import niskowoda.client.fx.ZoneLook;
import niskowoda.client.model.Animator;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.World;
import niskowoda.client.world.ZoneView;

/** The long table: drops from above, steams for eight seconds, and its empty chair glows for whoever is missing. */
final class KafelTable implements ZoneLook {
	static final float RADIUS = 6.5f;

	static void register() {
		Looks.onZone("kafel.stol.warn", new ZoneLook() {
			@Override public void draw(ZoneView z, Draw d, float pt) {
				float t = z.progress(pt), fall = t * t; Vec3 at = z.at(pt);
				d.ground(Mat.SOFT, "shadow", at, 5 * (0.4f + t * 0.6f), 1.6f * (0.4f + t * 0.6f), z.yaw, 0, 1, Draw.alpha(0xC0101020, 0.3f + t * 0.7f));
				d.ground(Mat.GLOW, "aim_line", at, 0.75f, 4, z.yaw + 90, 0, 1, Draw.alpha(z.enemy() ? 0xF0FF8A5C : 0xF0FFE0B0, 0.4f + t * 0.6f)); d.ground(Mat.GLOW, "ring_dashed", at, RADIUS, z.time(pt) * 2, z.enemy() ? 0xA0FF9A6A : 0xA093ECC9);
				d.mesh("kafel_stol", at.add(0, (1 - fall) * 11, 0), z.yaw, (1 - fall) * 14, (1 - fall) * -9, 1);
			}
		});
		Looks.onFx("kafel.stol", e -> {
			Vec3 at = e.at(), r = new Vec3(-e.dir().z, 0, e.dir().x); Fx.shake(at, 0.9f); Fx.ring("ring_double", at, 1, RADIUS * 1.1f, 14, 0xE0FFE8C0);
			for (int i = -3; i <= 3; i++) { Vec3 q = at.add(r.scale(i * 1.2)); KafelClient.dust(q, 4, 0.22f); Fx.p("salt").at(q.add(0, 1.1, 0)).vel(0, 0.16, 0).jitter(0.07).gravity(0.035).collide().size(0.16f, 0.1f).color(KafelClient.CREAM, 0xFFD8C4B0).randomRoll().spin(20).life(22, 10).spawn(3); }
			Fx.p("flash").at(at.add(0, 1, 0)).size(3, 7).glow().color(0xB0FFF4D8).life(4).spawn();
		});
		// a helping for everybody around: the loaves hop off the table
		Looks.onFx("kafel.danie", e -> {
			Vec3 at = e.at(); Fx.ring("ring", at.add(0, -0.7, 0), 1.2f, e.a(), 13, 0xC0FFC080); Fx.p("dot").mesh("kafel_bochenek").at(at.add(0, 0.7, 0)).each(p -> { if (p.age() == 1) { Vec3 f = Fx.flat(0.2 + Fx.random.nextDouble() * 0.14); p.speed(new Vec3(f.x, 0.3, f.z)); } }).gravity(0.035).collide().size(0.5f).spin(16).life(22, 6).spawn(6);
			KafelClient.steam(at.add(0, 0.5, 0), 6, 0.5f);
		});
		Looks.onFx("kafel.wraca", e -> {
			Vec3 at = e.at(); Fx.ring("ring_double", at, 0.4f, 3.4f, 16, 0xF093ECC9); Fx.beam("beam_soft", at, at.add(0, 14, 0), 2.2f, 18, 0xD0C8FFE8); Fx.p("flash").at(at.add(0, 1, 0)).size(1.5f, 4).glow().color(0xE0F0FFF4).life(5).spawn();
			Fx.p("heart").at(at.add(0, 1, 0)).spread(0.7).vel(0, 0.07, 0).jitter(0.03).size(0.32f, 0.14f).glow().color(0xFFFFB8A8, 0xFFE8788A).life(26, 12).spawn(12); Fx.p("dot").at(at.add(0, 0.3, 0)).spread(0.6).vel(0, 0.12, 0).size(0.18f, 0).glow().color(KafelClient.FIRE, KafelClient.FIRE_DARK).life(20, 10).spawn(16);
		});
		// a = 1: smashed by the enemy, 0: dinner is over
		Looks.onFx("kafel.stol_koniec", e -> {
			boolean smashed = e.a() > 0; Vec3 at = e.at(), r = new Vec3(-e.dir().z, 0, e.dir().x); float yaw = KafelClient.yaw(e.dir()); if (smashed) Fx.shake(at, 0.7f);
			// the unit is gone at once, so its last clip is played here
			if (smashed) Fx.paint(30, (d, t) -> d.mesh("kafel_stol", "death", Math.min(0.999f, t * 1.5f), at.add(0, -Math.max(0, t - 0.75f) * 1.6, 0), yaw, 0, 0, 1, Draw.alpha(-1, Math.min(1, (1 - t) * 4)), 0));
			else Fx.paint(12, (d, t) -> d.mesh("kafel_stol", "leave", t * 0.599f, at, yaw, 0, 0, 1, -1, 0));
			for (int i = -3; i <= 3; i++) {
				Vec3 q = at.add(r.scale(i * 1.15)).add(0, 0.7, 0); KafelClient.dust(q.add(0, -0.7, 0), smashed ? 4 : 2, 0.14f); if (!smashed) { KafelClient.steam(q, 2, 0.6f); continue; }
				Fx.p("salt").at(q).vel(0, 0.18, 0).jitter(0.16).gravity(0.04).collide().size(0.42f, 0.24f).color(0xFFA87F56, 0xFF6E4A38).randomRoll().spin(24).life(26, 14).spawn(4); Fx.p("paper").frames(4).at(q).vel(0, 0.14, 0).jitter(0.1).gravity(0.01).drag(0.05).size(0.36f).color(KafelClient.CREAM).randomRoll().spin(8).life(26, 12).spawn(1);
			}
		});
		Looks.onZone("kafel.uczta", new KafelTable());
	}

	/** a = tick at which the chair is ready, -1 once somebody has come back. */
	private static Vec3 chair(ZoneView z, float pt) { double y = Math.toRadians(z.yaw); return z.at(pt).add(Math.sin(y) * 1.5, 0, -Math.cos(y) * 1.5); }

	@Override public void tick(ZoneView z) {
		double y = Math.toRadians(z.yaw); Vec3 r = new Vec3(Math.cos(y), 0, Math.sin(y));
		if (z.age % 3 == 0) Fx.p("puff").frames(4).at(z.pos.add(r.scale((Fx.random.nextDouble() - 0.5) * 7)).add(0, 1.15, 0)).vel(0, 0.045, 0).jitter(0.006).size(0.25f, 0.6f).color(0xB0FFF6E8, 0x10F0E4D8).randomRoll().life(24, 8).spawn();
		if (z.a >= 0 && z.age % 4 == 0) Fx.p("dot").at(chair(z, 1).add(Fx.flat(0.45))).vel(0, 0.06, 0).size(0.14f, 0.02f).glow().color(KafelClient.FIRE, KafelClient.FIRE_DARK).life(18, 6).spawn();
	}

	@Override public void draw(ZoneView z, Draw d, float pt) {
		float t = z.time(pt), out = Math.clamp((z.ticks - t) / 12, 0f, 1f), in = Math.min(1, t / 8); Vec3 at = z.at(pt), c = chair(z, pt);
		d.ground(Mat.GLOW, "ring", at, z.radius * in, 0, Draw.alpha(z.enemy() ? 0x90FF9A6A : 0x9093ECC9, out)); d.ground(Mat.GLOW, "rune_wave", at, z.radius * in, t * 0.5f, Draw.alpha(z.enemy() ? 0x40FFB088 : 0x40FFE0B0, out));
		UnitView table = World.unit((int) z.b); Animator body = table == null ? null : table.animator(); if (body != null) body.pose.show("chair_glow", z.a >= 0 && t >= z.a);
		if (z.a < 0) return;
		boolean ready = t >= z.a; float share = Math.min(1, t / z.a); int glow = ready ? 0xF0C8FFE8 : 0xD0FFE0A0;
		d.ground(Mat.GLOW, ready ? "ring_double" : "ring_dashed", c, 0.85f, t * 3, Draw.alpha(glow, out)); d.beam(Mat.GLOW, "beam_soft", c, c.add(0, ready ? 9 : 2 + share * 3, 0), 1.1f, 1, 0, Draw.alpha(glow & 0xFFFFFF | 0x70000000, out * (ready ? 1 : 0.4f + share * 0.6f)));
		// ten sparks around the chair light up one after another
		for (int i = 0; i < 10; i++) { double a = i / 10.0 * Math.PI * 2 - Math.PI / 2; boolean on = i < share * 10; d.sprite(Mat.GLOW, on ? "star" : "dot", c.add(d.right.scale(Math.cos(a) * 0.62)).add(d.up.scale(-Math.sin(a) * 0.62)).add(0, 2.5, 0), on ? 0.28f : 0.12f, on ? t * 4 : 0, Draw.alpha(on ? 0xFFFFF0B0 : 0x90FFF0D0, out)); }
		d.sprite(Mat.GLOW, "heart", c.add(0, 2.5, 0), 0.42f + (ready ? 0.1f * Mth.sin(t * 0.6f) : 0), 0, Draw.alpha(ready ? 0xFFFFA8A0 : 0x90FFD0C0, out));
	}
}
