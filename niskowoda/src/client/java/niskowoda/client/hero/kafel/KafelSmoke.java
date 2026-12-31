package niskowoda.client.hero.kafel;

import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Fx;
import niskowoda.client.fx.Looks;
import niskowoda.client.fx.Mat;
import niskowoda.client.fx.ProjectileLook;
import niskowoda.client.fx.ZoneLook;
import niskowoda.client.world.ProjectileView;
import niskowoda.client.world.UnitView;
import niskowoda.client.world.Vision;
import niskowoda.client.world.World;
import niskowoda.client.world.ZoneView;

/** The smokehouse: one thick heap of bread-scented smoke built from big slow puffs. */
final class KafelSmoke implements ZoneLook {
	private static final int LIGHT = 0xFFFFF6E4, SHADE = 0xFFB49AA6;
	/** Rings of puffs from the ground up: count, share of the radius, height, size. */
	private static final float[][] RINGS = {{13, 0.86f, 0.35f, 3.1f}, {10, 0.74f, 1.9f, 3.7f}, {7, 0.46f, 3.3f, 3.7f}, {4, 0.25f, 1.2f, 4}, {1, 0, 4.3f, 3.4f}};

	static void register() {
		Looks.onZone("kafel.dym", new KafelSmoke());
		Looks.onProjectile("kafel.klab", new ProjectileLook() {
			@Override public void draw(ProjectileView p, Draw d, float pt) { float t = p.age + pt; Vec3 at = p.at(pt); for (int i = 0; i < 4; i++) d.sprite(Mat.SOFT, "kafel_dym", at.add(Math.sin(t * 0.5 + i * 1.6) * 0.26, Math.cos(t * 0.4 + i * 2.1) * 0.24, Math.sin(i * 2.6) * 0.26), 1.4f, 1.4f, 14 * Mth.sin(t * 0.6f + i * 2), i % 3, 5, i % 2 == 0 ? LIGHT : 0xFFE8D8D0); }
			@Override public void tick(ProjectileView p) { Fx.p("smoke").frames(4).at(p.pos).spread(0.15).jitter(0.02).size(0.8f, 1.2f).color(0xE0F8EEDC, 0x509A8494).randomRoll().life(14, 6).spawn(2); }
		});
		Looks.onFx("kafel.komin", e -> { Fx.p("smoke").frames(4).at(e.at()).vel(0, 0.14, 0).jitter(0.08).drag(0.08).size(0.6f, 1.3f).color(0xF0F8EEDC, 0x509A8494).randomRoll().spin(4).life(20, 8).spawn(9); Fx.p("dot").at(e.at()).vel(0, 0.16, 0).jitter(0.09).gravity(0.012).size(0.13f, 0.02f).glow().color(KafelClient.FIRE, KafelClient.FIRE_DARK).life(14, 8).spawn(7); });
	}

	@Override public boolean opaque() { return true; }

	private static boolean within(ZoneView z) { UnitView me = World.self(); return me != null && !me.dead() && me.center(1).distanceTo(z.pos) < z.radius; }

	@Override public void start(ZoneView z) {
		z.state = new float[]{1}; Vec3 floor = z.pos.add(0, -1, 0); Fx.ring("ring_double", floor, 1, z.radius * 1.15f, 14, 0xC0F8EEDC); Fx.shake(z.pos, 0.2f);
		Fx.p("smoke").frames(4).at(z.pos).jitter(0.4).drag(0.1).size(1.6f, 2.8f).color(LIGHT, 0x60C8B4B8).randomRoll().spin(3).life(16, 6).spawn(14);
	}

	@Override public void tick(ZoneView z) {
		// friends see through it much better than enemies; both still see their own hero in front of the camera
		if (within(z)) Vision.limit("kafel.dym", z.enemy() ? 7.5 : 15, z.enemy() ? 0xC9B9B4 : 0xE4D8C8);
		if (z.age % 5 == 0) Fx.p("dot").at(z.pos.add(Fx.ball(z.radius * 0.8))).vel(0, 0.04, 0).jitter(0.01).size(0.16f, 0.04f).glow().color(0xE0FFE0B0, 0x60FF9C6A).fade(0.2f, 0.4f).life(26, 10).spawn();
	}

	@Override public void draw(ZoneView z, Draw d, float pt) {
		float t = z.time(pt), left = z.ticks - t, in = Math.min(1, t / 11), grow = 1 - (1 - in) * (1 - in) * (1 - in), out = Math.clamp(left / 18, 0f, 1f); Vec3 c = z.at(pt).add(0, -1, 0); float[] clear = (float[]) z.state;
		clear[0] += ((within(z) || d.cam.distanceTo(z.pos) < z.radius ? z.enemy() ? 0.5f : 0.22f : 1) - clear[0]) * 0.08f;
		int k = 0; for (float[] r : RINGS) for (int i = 0; i < r[0]; i++) {
			k++; double a = i / r[0] * Math.PI * 2 + k * 0.37 + t * (k % 2 == 0 ? 0.006 : -0.005), far = r[1] * (z.radius - 0.7) * grow * (1 + (1 - out) * 0.2); float bob = Mth.sin(t * 0.05f + k * 1.3f);
			Vec3 at = c.add(Math.cos(a) * far, 0.7 + r[2] * grow + bob * 0.16 + (1 - out) * 1.2, Math.sin(a) * far); float size = r[3] * (0.35f + 0.65f * grow) * (0.92f + 0.1f * Mth.sin(k * 2.1f)) * (1 + (1 - out) * 0.25f);
			double near = at.distanceTo(d.cam); float alpha = clear[0] * (float) Math.clamp((near - 1.2) / 2.2, 0.0, 1.0) * Math.min(1, t / 3); int frame = out > 0.6f ? k % 3 : out > 0.25f ? 3 : 4;
			d.sprite(Mat.SOFT, "kafel_dym", at, k % 2 == 0 ? size : -size, size, bob * 4, frame, 5, Draw.alpha(Draw.mix(SHADE, LIGHT, Math.min(1, 0.25f + r[2] * 0.2f + (k % 3) * 0.05f)), alpha));
		}
		d.ground(Mat.GLOW, "ring", c, z.radius, t, Draw.alpha(z.enemy() ? 0x90FFB088 : 0x7093ECC9, out));
	}
}
