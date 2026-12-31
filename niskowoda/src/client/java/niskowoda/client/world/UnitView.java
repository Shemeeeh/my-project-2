package niskowoda.client.world;

import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import niskowoda.client.hero.HeroClient;
import niskowoda.client.hero.HeroClients;
import niskowoda.client.model.Animator;
import niskowoda.client.model.Models;
import niskowoda.client.model.NkModel;
import niskowoda.core.Status;
import niskowoda.core.Team;
import niskowoda.core.UnitKind;

/** What the client knows about one unit, plus its animation. */
public final class UnitView {
	public static final int S_HUMAN = 1 << 26, S_FORCED = 1 << 27, S_SEEN = 1 << 28, S_GROUND = 1 << 29, S_DEAD = 1 << 30;

	public final int id;
	public UnitKind kind = UnitKind.MINION; public Team team = Team.NEUTRAL; public String model = "", name = ""; public float scale = 1, width = 1, height = 1; public int level, variant;
	public Vec3 target = Vec3.ZERO, pos = Vec3.ZERO, prev = Vec3.ZERO; public float yaw, yawPrev, yawTarget, pitch, pitchPrev, pitchTarget;
	public float hp, maxHp = 1, shield, hpShown = -1; public int state, flags; public final float[] aux = new float[6];
	/** Seconds of white flash left after being hit. */
	public float flash; public int bornTick, deadTick = -1; public boolean fresh = true;
	/** Ticks since the client could see it (line of sight from the camera), refreshed by the HUD. */
	public boolean visible = true; public int visibleCheck;

	private Animator anim; private int generation = -1; private boolean noModel; private float bodyYaw; private long lastFrame; private boolean wasGround = true; private float speedF, speedR; private String queued; private float queuedSpeed; private boolean queuedJoin;
	/** How fat the unit should look, 1 = normal; the body follows with a wobble. */
	public float girth = 1; private float wide = 1, wideSpeed;
	/** Free storage for the hero's client class. */
	public Object data;
	/** Smoothed turn of a lamp or a crane in degrees, or how far a gate is open. */
	float turned;
	/** Quarters missing from a great bell and the tick when the last one broke. */
	int broken = -1, brokenAt;

	public UnitView(int id) { this.id = id; }

	public boolean has(Status.Type t) { return (state >> t.ordinal() & 1) != 0; }
	public boolean is(int bit) { return (state & bit) != 0; }
	public boolean dead() { return is(S_DEAD); }
	public boolean onGround() { return is(S_GROUND); }
	public boolean flag(int bit) { return (flags >> bit & 1) != 0; }
	public boolean hero() { return kind == UnitKind.HERO; }
	public boolean isBig() { return height > 3; }
	public boolean mine() { return World.selfId == id; }
	public boolean ally() { return team == World.team; }
	public boolean enemy() { return team != World.team; }
	/** Also for a deployable that wears a hero's model with a variant above 0: a second body of that hero. */
	public HeroClient client() { return hero() || kind == UnitKind.DEPLOYABLE && variant > 0 ? HeroClients.get(model) : null; }
	/** Highest visible point above the feet. */
	public float top() { HeroClient c = client(); return c == null ? height : c.top(this); }

	void tick() {
		if (flash > 0) flash -= 0.05f; prev = pos; yawPrev = yaw; pitchPrev = pitch; LocalPlayer p = Minecraft.getInstance().player;
		if (mine() && p != null && !dead()) { prev = new Vec3(p.xo, p.yo, p.zo); pos = p.position(); yaw = p.getYRot(); pitch = p.getXRot(); yawPrev = p.yRotO; pitchPrev = p.xRotO; return; }
		if (fresh || pos.distanceToSqr(target) > 64) { pos = prev = target; yaw = yawPrev = yawTarget; pitch = pitchPrev = pitchTarget; bodyYaw = yaw; fresh = false; return; }
		pos = pos.lerp(target, 0.55); yaw = yaw + Mth.wrapDegrees(yawTarget - yaw) * 0.6f; pitch += (pitchTarget - pitch) * 0.6f;
	}

	/** Position this frame. */
	public Vec3 at(float pt) { return mine() && !dead() ? prev.lerp(pos, pt) : prev.lerp(pos, pt); }
	public Vec3 center(float pt) { return at(pt).add(0, height * 0.55, 0); }
	public float yawAt(float pt) { return yawPrev + Mth.wrapDegrees(yaw - yawPrev) * pt; }
	public float pitchAt(float pt) { return pitchPrev + (pitch - pitchPrev) * pt; }
	/** Blocks per tick. */
	public Vec3 velocity() { return pos.subtract(prev); }

	/** Socket in the world as drawn last frame; falls back to a point in the middle of the body. */
	public Vec3 socket(String s) { Vec3 o = anim != null ? anim.pose.socket(s) : null; Vec3 base = at(World.partial); if (o != null) return base.add(o); return switch (s) { case "feet" -> base; case "overhead" -> base.add(0, height + 0.35, 0); case "head" -> base.add(0, height * 0.88, 0); default -> base.add(0, height * 0.6, 0); }; }

	public Animator animator() {
		if (anim == null || generation != Models.generation) { if (noModel && generation == Models.generation) return null; NkModel m = Models.get(model); generation = Models.generation; if (m == null) { noModel = true; anim = null; return null; } noModel = false; anim = new Animator(m); anim.onEvent = e -> { HeroClient c = client(); if (c != null) c.event(this, e); }; }
		if (queued != null) { String q = queued; queued = null; if (!queuedJoin || q.equals("death")) { anim.play(q, queuedSpeed); if (queuedJoin) anim.update(5); } }
		return anim;
	}

	void setModel(String m) { if (!m.equals(model)) { model = m; anim = null; noModel = false; generation = -1; } }
	void action(String clip, float speed, boolean join) { queued = clip; queuedSpeed = speed; queuedJoin = join; }

	/** Plays a clip seen only by this client. */
	public void playLocal(String clip, float speed) { queued = clip; queuedSpeed = speed; queuedJoin = false; }

	/** Moves the animation forward to this frame. Returns null when the unit has no model. */
	public Animator frame(float pt, boolean detailed) {
		Animator a = animator(); if (a == null) return null; long now = System.nanoTime(); var level = Minecraft.getInstance().level; float slow = level == null ? 1 : Math.min(1, level.tickRateManager().tickrate() / 20), dt = lastFrame == 0 ? 0.016f : Math.min(0.1f, (now - lastFrame) / 1e9f * slow); lastFrame = now; if (World.freezeTime) dt = World.freezeDt;
		Vec3 v = velocity().scale(20); float want = yawAt(pt), k = 1 - (float) Math.exp(-dt * 10); double r = Math.toRadians(bodyYaw), c = Math.cos(r), s = Math.sin(r); boolean ground = mine() && Minecraft.getInstance().player != null ? Minecraft.getInstance().player.onGround() : onGround();
		float f = (float) (-s * v.x + c * v.z), rt = (float) (-c * v.x - s * v.z); speedF += (f - speedF) * k; speedR += (rt - speedR) * k; float sp = (float) Math.hypot(speedF, speedR);
		if (kind == UnitKind.STRUCTURE) bodyYaw = want; else { float d = Mth.wrapDegrees(want - bodyYaw); if (!hero() || sp > 0.5f || a.acting() || !ground) bodyYaw += d * (1 - (float) Math.exp(-dt * 18)); else if (Math.abs(d) > 38) bodyYaw += (d - Math.signum(d) * 38) * Math.min(1, dt * 14); bodyYaw = Mth.wrapDegrees(bodyYaw); }
		boolean forced = is(S_FORCED); a.locomotion(forced ? 0 : speedF, forced ? 0 : speedR, ground || kind != UnitKind.HERO || forced, dt); if (ground && !wasGround && hero() && !a.acting()) a.play("land", 1); wasGround = ground;
		a.loop("stun", has(Status.Type.STUN) || has(Status.Type.FROZEN) || has(Status.Type.SLEEP) ? 1 : 0); a.idleSpeed = has(Status.Type.FROZEN) ? 0.05f : 1; a.lookYaw = Math.clamp(Mth.wrapDegrees(want - bodyYaw), -70, 70); a.lookPitch = pitchAt(pt); if (dead()) a.lookYaw = a.lookPitch = 0;
		HeroClient hc = client(); if (hc != null) hc.animate(this, a, dt); else Bodies.layers(this, a, dt); a.update(dt); if (hc != null) hc.pose(this, a.pose, dt); else Bodies.pose(this, a.pose, dt); a.pose.wide = wobble(Math.min(dt, 0.04f)); a.pose.build(at(pt), bodyYaw, 0, 0, scale, detailed ? dt : 0); return a;
	}

	private float wobble(float dt) { if (girth == 1 && Math.abs(wide - 1) < 0.002f && Math.abs(wideSpeed) < 0.01f) return wide = 1; wideSpeed += ((girth - wide) * 260 - wideSpeed * 11) * dt; return wide = Math.clamp(wide + wideSpeed * dt, 0.8f, 2f); }

	public float bodyYaw() { return bodyYaw; }
	public void faceBody(float y) { bodyYaw = y; }
}
