package niskowoda.client.hero.bolko;

import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.fx.Draw;
import niskowoda.client.fx.Fx;
import niskowoda.client.fx.Mat;
import niskowoda.client.model.Models;
import niskowoda.client.model.NkModel;
import niskowoda.client.model.Pose;

/** Everything of glass that Bolko's effects share: balls with a wobble, bursts, flat panes. */
final class Glass {
	private Glass() {}

	static final int LIGHT = 0xFFE4FBF0, SEA = 0xFF9ADBC6, DEEP = 0xFF3F8F8A, HOT = 0xFFFFB394, WARM_RIM = 0xFFFFC2A6;

	/** One ball: keeps its pose between frames. */
	static final class Ball {
		private Pose pose; private int generation = -1;

		/** @param stretch height against width, 1 = round; @param alpha 0..1 of rim and reflections; @param tint colour of the panes */
		void draw(Draw d, String model, Vec3 mid, float r, float stretch, float yaw, float tilt, int tint, int rim, float alpha) {
			NkModel m = Models.get(model); float wide = 1 / (float) Math.sqrt(stretch);
			if (m != null) {
				if (pose == null || pose.model != m || generation != Models.generation) { pose = new Pose(m); generation = Models.generation; }
				float s = r / Math.max(0.05f, m.radius), up = (m.height - m.radius) * s; pose.clear();
				for (int i = 0; i < m.bones.length; i++) if (m.bones[i].parent < 0) { pose.scl[i * 3] = pose.scl[i * 3 + 2] = wide; pose.scl[i * 3 + 1] = stretch; }
				Vec3 at = mid.subtract(0, up * stretch, 0); pose.build(at, yaw, tilt, 0, s, 0); d.submit(pose, at, tint, d.light(mid), OverlayTexture.NO_OVERLAY);
			}
			// what makes it glass: a rim that is bright from every side, a window reflection above and its echo below
			float w = r * 2.14f * wide, h = r * 2.14f * stretch; Vec3 near = mid.subtract(d.fwd.scale(r * 0.2));
			d.sprite(Mat.GLOW, "shield", near, w, h, 0, 0, 1, Draw.alpha(rim, 0.55f * alpha));
			d.sprite(Mat.GLOW, "bubble", near, w * 0.97f, h * 0.97f, 0, 0, 1, Draw.alpha(LIGHT, 0.4f * alpha));
			Vec3 front = mid.subtract(d.fwd.scale(r * 0.9));
			d.sprite(Mat.GLOW, "dot", front.add(d.up.scale(h * 0.24)).subtract(d.right.scale(w * 0.22)), r * 0.34f, r * 0.2f, 40, 0, 1, Draw.alpha(0xFFFFFFFF, 0.75f * alpha));
			d.sprite(Mat.GLOW, "dot", front.subtract(d.up.scale(h * 0.25)).add(d.right.scale(w * 0.23)), r * 0.2f, r * 0.11f, 40, 0, 1, Draw.alpha(0xFFFFFFFF, 0.4f * alpha));
		}
	}

	/** Glass breaks: flash, the skin of the bubble, bits of glass, sparks to the edge of the danger, glitter that hangs a while. */
	static void burst(Vec3 at, float reach, float r, int bits) {
		Fx.p("flash").at(at).size(r * 2.4f, r * 4).color(0xF0F2FFF8).glow().life(3).spawn();
		Fx.paint(5, (d, t) -> d.sprite(Mat.GLOW, "bubble_pop", at, r * 2.7f, r * 2.7f, 20, Math.min(2, (int) (t * 3)), 3, Draw.alpha(LIGHT, 1 - t * 0.5f)));
		Fx.paint(9, (d, t) -> { float k = 1 - (1 - t) * (1 - t); d.sprite(Mat.GLOW, "ring", at, 2 * (r + (reach - r) * k), 0, Draw.alpha(0xC0C8F4E4, (1 - t) * (1 - t))); });
		Fx.p("dot").mesh("bolko_odlamek").at(at).spread(r * 0.7).vel(0, 0.1, 0).jitter(0.1 + reach * 0.075).gravity(0.045).collide().size(0.9f).sizeVar(0.45f).spin(24).life(24, 16).spawn(bits);
		for (int i = 0; i < bits; i++) { Vec3 v = Fx.ball(1); if (v.lengthSqr() < 0.05) continue; v = v.normalize(); Fx.p("spark").at(at.add(v.scale(r * 0.8))).vel(v.scale(reach * 0.2)).drag(0.2).stretch(1.7f).size(0.26f, 0.05f).glow().color(0xFFFFFFFF, SEA).life(7, 4).spawn(); }
		Fx.p("glint").at(at).spread(reach * 0.6).vel(0, -0.015, 0).size(0.26f, 0.02f).glow().color(0xD0FFFFFF, 0x80A8E8D4).fade(0.25f, 0.5f).randomRoll().life(18, 18).spawn(8);
	}

	/** Flat coloured patch, seen from both sides. */
	static void pane(Draw d, Mat m, Vec3 a, Vec3 b, Vec3 c, Vec3 e, int color) { d.quad(m, "dot", a, b, c, e, 0.45f, 0.45f, 0.55f, 0.55f, color); }

	static float ease(float t) { return 1 - (1 - t) * (1 - t); }
	/** 0 to 1 with one overshoot. */
	static float pop(float t) { if (t >= 1) return 1; double s = 1 - Math.pow(2, -9 * t) * Math.cos(t * 9); return (float) s; }
}
