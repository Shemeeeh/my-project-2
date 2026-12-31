package niskowoda.client.fx;

import java.util.ArrayList;
import java.util.List;
import java.util.function.Consumer;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.world.phys.Vec3;

/**
 * Particles, ground marks, beams and other short effects. Everything lives in ticks (20 per second).
 * <pre>
 * Fx.p("spark").at(pos).spread(0.2).vel(dir.scale(0.3)).jitter(0.1).size(0.3f, 0).color(0xFFFFE0A0, 0x00FF8040).life(12).gravity(0.03).glow().spawn(8);
 * Fx.ring("ring", pos, 0.5f, 4, 14, 0xC0FFE8B0);
 * </pre>
 */
public final class Fx {
	private Fx() {}

	private static final int MAX = 1600; private static final List<P> LIVE = new ArrayList<>(); private static final List<Later> LATER = new ArrayList<>(); private static final List<Paint> PAINTS = new ArrayList<>();
	public static final java.util.Random random = new java.util.Random();
	private record Later(int[] ticks, Runnable r) {}
	/** A free-form effect drawn every frame: {@code draw(d, t)} with t from 0 to 1. */
	public interface Painter { void draw(Draw d, float t); }
	private static final class Paint { int age, life; Painter p; }

	/** Starts describing particles that use {@code textures/fx/<texture>.png}. */
	public static P p(String texture) { return new P(texture); }

	public static final class P implements Cloneable {
		final String tex; Vec3 pos = Vec3.ZERO, prev = Vec3.ZERO, vel = Vec3.ZERO; double spread, jitter, gravity, drag; float s0 = 0.25f, s1 = 0.25f, roll, spin, stretch, fadeIn = 0, fadeOut = 0.35f, sizeVar = 0.2f; int c0 = -1, c1 = -1, life = 12, lifeVar = 0, age, frames = 1, delay; Mat mat = Mat.SOFT; boolean collide, flat, rested, randomRoll; String mesh; float yaw, pitch, wantBounce = 0.35f; niskowoda.client.world.UnitView follow; Consumer<P> each;
		P(String t) { tex = t; }

		public P at(Vec3 v) { pos = prev = v; return this; }
		/** Random start offset, blocks. */
		public P spread(double s) { spread = s; return this; }
		/** Blocks per tick. */
		public P vel(Vec3 v) { vel = v; return this; }
		public P vel(double x, double y, double z) { vel = new Vec3(x, y, z); return this; }
		/** Random extra speed in every direction. */
		public P jitter(double s) { jitter = s; return this; }
		public P gravity(double g) { gravity = g; return this; }
		/** Share of speed lost each tick. */
		public P drag(double d) { drag = d; return this; }
		public P size(float from, float to) { s0 = from; s1 = to; return this; }
		public P size(float s) { s0 = s1 = s; return this; }
		public P sizeVar(float v) { sizeVar = v; return this; }
		public P color(int from, int to) { c0 = from; c1 = to; return this; }
		public P color(int c) { c0 = c1 = c; return this; }
		public P life(int ticks) { life = ticks; return this; }
		public P life(int ticks, int plus) { life = ticks; lifeVar = plus; return this; }
		public P roll(float deg) { roll = deg; return this; }
		public P randomRoll() { randomRoll = true; return this; }
		public P spin(float degPerTick) { spin = degPerTick; return this; }
		/** Shares of the life used to appear and to fade. */
		public P fade(float in, float out) { fadeIn = in; fadeOut = out; return this; }
		public P glow() { mat = Mat.GLOW; return this; }
		public P add() { mat = Mat.ADD; return this; }
		public P cutout() { mat = Mat.CUTOUT; return this; }
		/** Texture has this many frames stacked downwards, played once over the life. */
		public P frames(int n) { frames = n; return this; }
		/** Drawn along its flight direction; factor = length per block-per-tick of speed. */
		public P stretch(float k) { stretch = k; return this; }
		/** Lies flat, facing up. */
		public P flat() { flat = true; return this; }
		/** Bounces off blocks and comes to rest. */
		public P collide() { collide = true; return this; }
		public P delay(int ticks) { delay = ticks; return this; }
		/** Draws a model instead of a sprite: {@code nkmodels/<id>}. Size becomes the model scale. */
		public P mesh(String id) { mesh = id; return this; }
		/** Moves together with a unit; positions are then relative to where it was at the start. */
		public P follow(niskowoda.client.world.UnitView u) { follow = u; return this; }
		/** Called every tick for each particle. */
		public P each(Consumer<P> c) { each = c; return this; }
		public Vec3 pos() { return pos; }
		public Vec3 speed() { return vel; }
		public void speed(Vec3 v) { vel = v; }
		public int age() { return age; }

		public void spawn() { spawn(1); }

		public void spawn(int count) {
			int quality = Minecraft.getInstance().options.particles().get().ordinal(); if (count > 3 && quality > 0) count = Math.max(2, count / (quality * 2));
			for (int i = 0; i < count && LIVE.size() < MAX; i++) { P q; try { q = (P) clone(); } catch (CloneNotSupportedException e) { throw new IllegalStateException(e); } if (spread > 0) q.pos = q.prev = pos.add(ball(spread)); if (jitter > 0) q.vel = vel.add(ball(jitter)); float k = 1 + (random.nextFloat() * 2 - 1) * sizeVar; q.s0 *= k; q.s1 *= k; if (lifeVar > 0) q.life += random.nextInt(lifeVar + 1); if (randomRoll) q.roll = random.nextFloat() * 360; if (mesh != null) { q.yaw = random.nextFloat() * 360; } if (spin != 0 && random.nextBoolean()) q.spin = -spin; LIVE.add(q); }
		}

		boolean tick() {
			if (delay > 0) { delay--; return false; } prev = pos; age++; if (follow != null) { Vec3 v = follow.velocity(); pos = pos.add(v); prev = prev.add(0, 0, 0); } if (each != null) each.accept(this); if (rested) return age >= life; vel = vel.add(0, -gravity, 0); if (drag > 0) vel = vel.scale(1 - drag); Vec3 next = pos.add(vel); roll += spin;
			if (collide && solid(next)) { if (!solid(new Vec3(next.x, pos.y, next.z))) { if (Math.abs(vel.y) < 0.09) { rested = true; spin = 0; vel = Vec3.ZERO; } else vel = new Vec3(vel.x * 0.6, -vel.y * wantBounce, vel.z * 0.6); } else vel = new Vec3(-vel.x * wantBounce, vel.y, -vel.z * wantBounce); next = pos; } pos = next; return age >= life;
		}

		void draw(Draw d, float pt) {
			if (delay > 0) return; float t = Math.min(1, (age + pt) / life); Vec3 at = prev.lerp(pos, pt); if (at.subtract(d.cam).dot(d.fwd) < -1) return; float s = s0 + (s1 - s0) * t, a = 1; if (fadeIn > 0 && t < fadeIn) a = t / fadeIn; if (fadeOut > 0 && t > 1 - fadeOut) a = Math.min(a, (1 - t) / fadeOut); int c = Draw.alpha(Draw.mix(c0, c1, t), a); if (s <= 0.004f) return; float r = roll + spin * pt; int f = frames == 1 ? 0 : Math.min(frames - 1, (int) (t * frames));
			if (mesh != null) { d.mesh(mesh, at, yaw, r, r * 0.6f, s * (t > 1 - fadeOut && fadeOut > 0 ? (1 - t) / fadeOut : 1)); return; }
			if (flat) { double q = Math.toRadians(r), cs = Math.cos(q) * s / 2, sn = Math.sin(q) * s / 2; Vec3 x = new Vec3(cs, 0, sn), z = new Vec3(-sn, 0, cs); d.quad(mat, tex, at.subtract(x).subtract(z), at.subtract(x).add(z), at.add(x).add(z), at.add(x).subtract(z), 0, f / (float) frames, 1, (f + 1) / (float) frames, c); return; }
			if (stretch > 0 && vel.lengthSqr() > 1e-6) { Vec3 v = vel.scale(stretch); d.beam(mat, tex, at.subtract(v), at, s, 1, 0, c); return; }
			d.sprite(mat, tex, at, s, s, r, f, frames, c);
		}
	}

	private static boolean solid(Vec3 p) { var l = Minecraft.getInstance().level; if (l == null) return false; BlockPos b = BlockPos.containing(p); var s = l.getBlockState(b); if (s.isAir()) return false; var sh = s.getCollisionShape(l, b); if (sh.isEmpty()) return false; double x = p.x - b.getX(), y = p.y - b.getY(), z = p.z - b.getZ(); for (var bb : sh.toAabbs()) if (bb.contains(x, y, z)) return true; return false; }

	/** Random point in a ball. */
	public static Vec3 ball(double r) { Vec3 v; do v = new Vec3(random.nextDouble() * 2 - 1, random.nextDouble() * 2 - 1, random.nextDouble() * 2 - 1); while (v.lengthSqr() > 1); return v.scale(r); }
	/** Random direction in a flat circle. */
	public static Vec3 flat(double r) { double a = random.nextDouble() * Math.PI * 2; return new Vec3(Math.cos(a) * r, 0, Math.sin(a) * r); }

	/** Draws something every frame for some ticks. */
	public static void paint(int ticks, Painter p) { Paint q = new Paint(); q.life = ticks; q.p = p; PAINTS.add(q); }

	/** Ground mark growing from one radius to another while fading. */
	public static void ring(String tex, Vec3 at, float r0, float r1, int ticks, int color) { paint(ticks, (d, t) -> d.ground(Mat.GLOW, tex, at, r0 + (r1 - r0) * (1 - (1 - t) * (1 - t)), 0, Draw.alpha(color, 1 - t * t))); }

	/** Ground mark that stays and then fades. */
	public static void mark(String tex, Vec3 at, float radius, float turn, int ticks, int color) { paint(ticks, (d, t) -> d.ground(Mat.SOFT, tex, at, radius, turn, Draw.alpha(color, t > 0.7f ? (1 - t) / 0.3f : 1))); }

	public static void beam(String tex, Vec3 a, Vec3 b, float width, int ticks, int color) { paint(ticks, (d, t) -> d.beam(Mat.GLOW, tex, a, b, width * (1 - t * 0.6f), Math.max(1, (float) a.distanceTo(b) / 2), 0, Draw.alpha(color, 1 - t))); }

	public static void later(int ticks, Runnable r) { LATER.add(new Later(new int[]{ticks}, r)); }

	// --- camera shake ---
	private static float shake;
	/** power 1 = heavy; fades with distance from the point. */
	public static void shake(Vec3 at, float power) { double dist = at.distanceTo(Minecraft.getInstance().gameRenderer.mainCamera().position()); shake = Math.min(1.2f, Math.max(shake, power * (float) Math.max(0, 1 - dist / 40))); }
	public static float shakeNow() { return shake * shake; }

	public static void tick() {
		shake = Math.max(0, shake - 0.07f); for (Later l : new ArrayList<>(LATER)) if (--l.ticks[0] <= 0) { LATER.remove(l); Faults.run("a late effect", l.r); } for (int i = LIVE.size() - 1; i >= 0; i--) if (over(LIVE.get(i))) { LIVE.set(i, LIVE.get(LIVE.size() - 1)); LIVE.remove(LIVE.size() - 1); } PAINTS.removeIf(p -> ++p.age >= p.life);
	}

	private static boolean over(P p) { try { return p.tick(); } catch (RuntimeException e) { Faults.note("a particle", e); return true; } }

	public static void draw(Draw d, float pt) { for (int i = 0; i < PAINTS.size(); i++) { Paint p = PAINTS.get(i); try { p.p.draw(d, Math.min(1, (p.age + pt) / p.life)); } catch (RuntimeException e) { Faults.note("a painted effect", e); } } for (P p : LIVE) p.draw(d, pt); }
	public static void clear() { LIVE.clear(); LATER.clear(); PAINTS.clear(); shake = 0; }
	public static int count() { return LIVE.size(); }
}
