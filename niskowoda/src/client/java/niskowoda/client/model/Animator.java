package niskowoda.client.model;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.function.Consumer;

/**
 * Decides which clips play on one model and mixes them.
 * Order: idle, walking mix, air, named loops, actions, look. An upper layer replaces only the bones its clip keys.
 */
public final class Animator {
	public final Pose pose; private final NkModel m; private final float[] acc, wsum, out = new float[3];
	private float walk, fwd, back, left, right, air, phase, idleTime;
	private final List<Action> actions = new ArrayList<>(); private final Map<String, Loop> loops = new HashMap<>();
	/** Receives event names keyed on the clip's timeline, for example "step" or "clack". */
	public Consumer<String> onEvent;
	/** Look angles relative to the body, set before update. */
	public float lookYaw, lookPitch;
	public float idleSpeed = 1;

	private static final class Action { NkModel.Clip c; float t, w, speed, fadeIn = 0.08f; boolean ending; }
	private static final class Loop { NkModel.Clip c; float t, w, target, speed = 1, fade = 0.12f; }

	public Animator(NkModel m) { this.m = m; pose = new Pose(m); acc = new float[m.bones.length * 9]; wsum = new float[m.bones.length * 3]; idleTime = (System.identityHashCode(this) % 1000) / 100f; }

	/** Starts an action. A looping clip stays until the next action or {@link #stop}. */
	public boolean play(String clip, float speed) {
		if (clip == null || clip.isEmpty() || clip.equals("stop")) { stop(); return true; } NkModel.Clip c = m.clips.get(clip); if (c == null) return false;
		if (c.loop) for (Action a : actions) if (a.c == c && !a.ending) { a.speed = speed; return true; }
		for (Action a : actions) a.ending = true; Action a = new Action(); a.c = c; a.speed = speed <= 0 ? 1 : speed; actions.add(a); if (actions.size() > 4) actions.remove(0); return true;
	}

	public void stop() { for (Action a : actions) a.ending = true; }
	public void clear() { actions.clear(); loops.clear(); pose.resetSprings(); }
	public boolean acting() { for (Action a : actions) if (!a.ending) return true; return false; }
	public String current() { for (Action a : actions) if (!a.ending) return a.c.name; return ""; }
	/** Seconds into the current action, -1 when none. */
	public float actionTime() { for (Action a : actions) if (!a.ending) return a.t; return -1; }

	/** Keeps a named loop at a weight 0..1, blended over about 0.1 s. Call it every frame or once per change. */
	public void loop(String clip, float weight) { loop(clip, weight, 1); }
	public void loop(String clip, float weight, float speed) { Loop l = loops.get(clip); if (l == null) { if (weight <= 0) return; NkModel.Clip c = m.clips.get(clip); if (c == null) return; l = new Loop(); l.c = c; loops.put(clip, l); } l.target = weight; l.speed = speed; }

	/** Walking input in blocks per second in the body's own frame. */
	public void locomotion(float forward, float rightward, boolean onGround, float dt) {
		float sp = (float) Math.sqrt(forward * forward + rightward * rightward), k = 1 - (float) Math.exp(-dt * 12); boolean moving = sp > 0.35f && onGround; walk += ((moving ? Math.min(1, sp / 1.6f) : 0) - walk) * k; air += ((onGround ? 0 : 1) - air) * (1 - (float) Math.exp(-dt * 14));
		if (sp > 0.2f) { float a = Math.abs(forward) + Math.abs(rightward); fwd += (Math.max(0, forward) / a - fwd) * k; back += (Math.max(0, -forward) / a - back) * k; right += (Math.max(0, rightward) / a - right) * k; left += (Math.max(0, -rightward) / a - left) * k; }
		if (onGround) phase += sp * dt / Math.max(0.2f, m.stride);
	}

	public float phase() { return phase; }

	public void update(float dt) {
		idleTime += dt * idleSpeed; pose.clear(); apply(m.clips.get("idle"), idleTime, 1);
		if (walk > 0.01f) { java.util.Arrays.fill(acc, 0); java.util.Arrays.fill(wsum, 0); mix("run", fwd); mix(m.clips.containsKey("run_back") ? "run_back" : "run", back); mix(m.clips.containsKey("strafe_l") ? "strafe_l" : "run", left); mix(m.clips.containsKey("strafe_r") ? "strafe_r" : "run", right); flush(walk); }
		if (air > 0.01f) apply(m.clips.get("air"), idleTime, air);
		for (Loop l : loops.values()) { float s = dt / l.fade; l.w = l.w < l.target ? Math.min(l.target, l.w + s) : Math.max(l.target, l.w - s); if (l.w <= 0) l.t = 0; else { l.t += dt * l.speed; apply(l.c, l.t, l.w); } }
		for (int i = 0; i < actions.size(); i++) {
			Action a = actions.get(i); float before = a.t; a.t += dt * a.speed; if (!a.c.loop && !a.c.hold && a.t >= a.c.length - 0.10f * a.speed) a.ending = true;
			a.w = a.ending ? a.w - dt / 0.12f : Math.min(1, a.w + dt / a.fadeIn); if (a.w <= 0 && a.ending) { actions.remove(i--); continue; } apply(a.c, a.t, smooth(a.w));
			if (onEvent != null) for (var e : a.c.events) { float x = e.getKey(); if (before <= x && a.t > x) onEvent.accept(e.getValue()); }
		}
		for (NkModel.Look l : m.looks) { pose.rot[l.bone * 3 + 1] += -lookYaw * l.yaw; pose.rot[l.bone * 3] += -lookPitch * l.pitch; }
	}

	private static float smooth(float x) { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); }
	private float[] channel(int c) { return c == 0 ? pose.rot : c == 1 ? pose.pos : pose.scl; }

	private void apply(NkModel.Clip c, float t, float w) {
		if (c == null || w <= 0) return; t = c.wrap(t);
		for (NkModel.Clip.Track k : c.tracks) { NkModel.Clip.sample(k, t, out); float[] d = channel(k.channel); int b = k.bone * 3; for (int i = 0; i < 3; i++) d[b + i] += (out[i] - d[b + i]) * w; }
	}

	/** Writes one clip into a pose, nothing else. */
	public static void sampleClip(Pose p, NkModel.Clip c, float t) { t = c.wrap(t); float[] o = new float[3]; for (NkModel.Clip.Track k : c.tracks) { NkModel.Clip.sample(k, t, o); float[] d = k.channel == 0 ? p.rot : k.channel == 1 ? p.pos : p.scl; System.arraycopy(o, 0, d, k.bone * 3, 3); } }

	private void mix(String clip, float w) {
		if (w <= 0.01f) return; NkModel.Clip c = m.clips.get(clip); if (c == null) return; float t = (phase - (float) Math.floor(phase)) * c.length;
		for (NkModel.Clip.Track k : c.tracks) { NkModel.Clip.sample(k, t, out); int b = (k.bone * 3 + k.channel) * 3; acc[b] += out[0] * w; acc[b + 1] += out[1] * w; acc[b + 2] += out[2] * w; wsum[k.bone * 3 + k.channel] += w; }
	}

	private void flush(float w) { for (int i = 0; i < wsum.length; i++) { float s = wsum[i]; if (s <= 0) continue; float k = w * Math.min(1, s); float[] d = channel(i % 3); int b = i / 3 * 3; for (int j = 0; j < 3; j++) d[b + j] += (acc[i * 3 + j] / s - d[b + j]) * k; } }
}
