package niskowoda.client.hero.bolko;

import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Fx;
import niskowoda.client.fx.Mat;
import niskowoda.client.model.Animator;
import niskowoda.client.model.Models;
import niskowoda.client.model.NkModel;
import niskowoda.client.model.Pose;

/** Everything of glass that Bolko's effects share: blown things with a wobble, the light on them, bursts, flat panes. */
final class Glass {
	private Glass() {}

	static final int LIGHT = 0xFFE4FBF0, SEA = 0xFF9ADBC6, DEEP = 0xFF3F8F8A, HOT = 0xFFFFB394, WARM_RIM = 0xFFFFC2A6;

	/** One blown thing. Keeps its pose between frames; the model's sockets "mid" and "rim" say where its middle and its wall are. */
	static final class Blown {
		private Pose pose; private int generation = -1;

		/** The pose in a clip at a time in seconds (null = at rest), free to be changed; null while there is no such model. */
		Pose pose(String model, String clip, float time) {
			NkModel m = Models.get(model); if (m == null) return null; if (pose == null || pose.model != m || generation != Models.generation) { pose = new Pose(m); generation = Models.generation; }
			pose.clear(); if (clip != null && m.clips.containsKey(clip)) Animator.sampleClip(pose, m.clips.get(clip), time); return pose;
		}

		/** Draws the pose so that its middle is at a point and its wall r away. */
		void submit(Draw d, Vec3 mid, float r, float wide, float high, float yaw, float tilt, int tint, int light) {
			NkModel m = pose.model; NkModel.Socket c = m.sockets.get("mid"), w = m.sockets.get("rim"); float s = r * 16 / w.x; for (int i = 0; i < m.bones.length; i++) if (m.bones[i].parent < 0) { pose.scl[i * 3] = pose.scl[i * 3 + 2] = wide; pose.scl[i * 3 + 1] = high; }
			Vec3 at = mid.subtract(0, c.y / 16 * s * high, 0); pose.build(at, yaw, tilt, 0, s, 0); d.submit(pose, at, tint, light, OverlayTexture.NO_OVERLAY);
		}

		/** A ball. @param stretch height against width, 1 = round */
		void ball(Draw d, Vec3 mid, float r, float stretch, float yaw, float tilt, int tint, int rim, float alpha, float t) {
			float wide = 1 / (float) Math.sqrt(stretch); if (pose("bolko_banka", "idle", t / 20) != null) submit(d, mid, r, wide, stretch, yaw, tilt, tint, d.light(mid)); shine(d, mid, r * 1.05f, wide, stretch, rim, alpha);
		}
	}

	/** The light on a ball: turned to the eye (not to the screen, or it would slide off at the edge of the picture) and in front of the wall. */
	static void shine(Draw d, Vec3 mid, float r, float wide, float high, int rim, float alpha) {
		double far = mid.distanceTo(d.cam); if (far < r * 1.25) return; float size = 2 * r / (float) Math.sqrt(1 - r * r / (far * far)); // the outline of a ball is a little wider than the ball
		disc(d, "bolko_szklo", mid, r * 1.03, size * wide, size * high, 0, Draw.alpha(rim, alpha * near(far, r)));
	}

	/** A ball right in front of the camera must not blind the player. */
	private static float near(double far, float r) { return (float) Math.clamp((far - r * 1.25) / (r * 2.5), 0.25, 1); }

	/** Something flat on the near side of a round thing, for cracks. */
	static void onFront(Draw d, String tex, Vec3 mid, float r, float size, float roll, int color) { if (mid.distanceTo(d.cam) > r * 1.25) disc(d, tex, mid, r * 1.06, size, size, roll, color); }

	/** Square across the line of sight to a point, moved towards the eye without changing its size in the picture. */
	private static void disc(Draw d, String tex, Vec3 mid, double closer, float w, float h, float roll, int color) {
		Vec3 to = mid.subtract(d.cam); double far = to.length(), k = (far - closer) / far; Vec3 r = to.cross(d.up); if (r.lengthSqr() < 1e-6) return; r = r.normalize(); Vec3 u = r.cross(to).normalize();
		double a = Math.toRadians(roll), c = Math.cos(a), s = Math.sin(a); Vec3 x = r.scale(c).add(u.scale(s)).scale(w * k / 2), y = u.scale(c).subtract(r.scale(s)).scale(h * k / 2), at = d.cam.add(to.scale(k));
		d.quad(Mat.GLOW, tex, at.subtract(x).add(y), at.subtract(x).subtract(y), at.add(x).subtract(y), at.add(x).add(y), 0, 0, 1, 1, color);
	}

	/** Glass breaks: flash, the wall that falls apart, bits of glass, sparks to the edge of the danger, glitter that hangs a while. */
	static void burst(Vec3 at, float reach, float r, int bits) {
		float turn = Fx.random.nextInt(8) * 45;
		Fx.p("flash").at(at).size(r * 2.6f, r * 4.2f).color(0xF0F2FFF8).glow().life(3).spawn();
		Fx.paint(9, (d, t) -> { int f = Math.min(3, (int) (t * 4)); float s = r * 3.5f * (1 + 0.35f * t * reach / 2.5f); d.sprite(Mat.GLOW, "bolko_pek", at.subtract(0, t * t * 0.5, 0), s, s, turn, f, 4, Draw.alpha(0xFFFFFFFF, t < 0.7f ? 1 : (1 - t) / 0.3f)); });
		Fx.paint(9, (d, t) -> { float k = ease(t); d.sprite(Mat.GLOW, "ring", at, 2 * (r + (reach - r) * k), 0, Draw.alpha(0xB0C8F4E4, (1 - t) * (1 - t))); });
		Fx.p("dot").mesh("bolko_odlamek").at(at).spread(r * 0.7).vel(0, 0.1, 0).jitter(0.1 + reach * 0.075).gravity(0.045).collide().size(1).sizeVar(0.45f).spin(24).life(26, 18).spawn(bits);
		for (int i = 0; i < bits; i++) { Vec3 v = Fx.ball(1); if (v.lengthSqr() < 0.05) continue; v = v.normalize(); Fx.p("spark").at(at.add(v.scale(r * 0.8))).vel(v.scale(reach * 0.2)).drag(0.2).stretch(1.7f).size(0.24f, 0.05f).glow().color(0xFFFFFFFF, SEA).life(7, 4).spawn(); }
		Fx.p("glint").at(at).spread(reach * 0.6).vel(0, -0.015, 0).size(0.26f, 0.02f).glow().color(0xD0FFFFFF, 0x80A8E8D4).fade(0.25f, 0.5f).randomRoll().life(18, 18).spawn(8);
	}

	/** Flat coloured patch, seen from both sides. */
	static void pane(Draw d, Mat m, Vec3 a, Vec3 b, Vec3 c, Vec3 e, int color) { d.quad(m, "dot", a, b, c, e, 0.45f, 0.45f, 0.55f, 0.55f, color); }

	static float ease(float t) { return 1 - (1 - t) * (1 - t); }
	/** 0 to 1 with one overshoot. */
	static float pop(float t) { if (t >= 1) return 1; double s = 1 - Math.pow(2, -9 * t) * Math.cos(t * 9); return (float) s; }
}
