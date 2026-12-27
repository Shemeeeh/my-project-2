package niskowoda.core;

import java.util.ArrayList;
import java.util.List;
import java.util.function.IntConsumer;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import niskowoda.match.Match;

/**
 * Anything that lives in a match: heroes, minions, buildings, bosses, placed objects. Units are not Minecraft entities;
 * the server simulates them and the client draws them with our own renderer. Only human players keep their vanilla body,
 * and a Hero copies its position every tick.
 */
public abstract class Unit {
	public final Match match;
	public final int id;
	public final UnitKind kind;
	/** Animated model id, see docs/DEV.md. */
	public String model;
	public Team team;
	public Vec3 pos, prevPos;
	public Vec3 vel = Vec3.ZERO;
	public float yaw, pitch;
	public float width = 0.8f, height = 1.8f;
	public boolean onGround;
	public float hp = 1, maxHp = 1;
	public boolean dead, removed;
	public final Status status = new Status(this);
	public int bornTick;
	/** Free numbers for the model and HUD, up to 6. Meaning belongs to the model, documented in its kit. */
	public final float[] aux = new float[6];
	/** Free bits for the model, for example "table is open". */
	public int flags;
	public float scale = 1;
	/** Free small number for looks, for example which texture variant. Fixed after spawning. */
	public int variant;
	public List<HitShape> shapes = List.of(HitShape.body(0, 1.8, 0.4));
	public Unit lastAttacker;
	public int lastHurtTick = -9999, lastDealtTick = -9999;

	// --- animation, replicated ---
	public String action = "";
	public int actionSeq;
	public float actionSpeed = 1;

	// --- shields ---
	private static final class Shield { float amount; int until; String tag; }
	private final List<Shield> shields = new ArrayList<>();

	// --- timers ---
	private static final class Task { int at, every, left; IntConsumer run; int n; boolean stopOnStun; }
	private final List<Task> tasks = new ArrayList<>();

	// --- history for lag compensation ---
	private static final int HIST = 20;
	private final Vec3[] histPos = new Vec3[HIST];
	private final float[] histYaw = new float[HIST];
	@SuppressWarnings("unchecked") private final List<HitShape>[] histShapes = new List[HIST];
	/** Exact point and tick of the last shot that touched this unit, for bodies that are not equally soft everywhere. */
	public Vec3 touchAt = Vec3.ZERO; public int touchTick = -1;

	protected Unit(Match match, UnitKind kind, Team team, String model, Vec3 pos) {
		this.match = match; this.kind = kind; this.team = team; this.model = model; this.pos = pos; this.prevPos = pos;
		this.id = match.nextId(); this.bornTick = match.tick;
	}

	public abstract void tick();

	/** Called by Match before {@link #tick()}. */
	public final void baseTick() {
		status.tick();
		int now = match.tick;
		shields.removeIf(s -> s.until <= now || s.amount <= 0);
		for (int i = 0; i < tasks.size(); i++) {
			Task t = tasks.get(i);
			if (t.at > now) continue;
			tasks.remove(i--);
			if (t.stopOnStun && (status.stunned() || dead)) continue;
			t.run.accept(t.n++);
			if (--t.left > 0) { t.at = now + t.every; tasks.add(t); }
		}
	}

	public final void recordHistory() {
		int i = Math.floorMod(match.tick, HIST);
		histPos[i] = pos; histYaw[i] = yaw; histShapes[i] = shapes;
	}

	/** Hit shapes some ticks ago; they may change every tick (replace the list, never edit it). */
	public List<HitShape> shapesAt(int ticksAgo) { List<HitShape> s = ticksAgo <= 0 ? null : histShapes[Math.floorMod(match.tick - Math.min(ticksAgo, HIST - 1), HIST)]; return s == null ? shapes : s; }

	public void touched(Vec3 at) { touchAt = at; touchTick = match.tick; }

	public Vec3 posAt(int ticksAgo) {
		if (ticksAgo <= 0) return pos;
		Vec3 p = histPos[Math.floorMod(match.tick - Math.min(ticksAgo, HIST - 1), HIST)];
		return p == null || p.distanceToSqr(pos) > 100 ? pos : p;
	}

	public float yawAt(int ticksAgo) { return ticksAgo <= 0 || histPos[Math.floorMod(match.tick - Math.min(ticksAgo, HIST - 1), HIST)] == null ? yaw : histYaw[Math.floorMod(match.tick - Math.min(ticksAgo, HIST - 1), HIST)]; }

	/** Runs once after some ticks. Survives stuns; use {@link #afterUnlessStunned} for wind-ups. */
	public void after(int ticks, Runnable r) { schedule(ticks, 0, 1, i -> r.run(), false); }

	/** A wind-up: dropped when the unit is stunned or dead at that moment. */
	public void afterUnlessStunned(int ticks, Runnable r) { schedule(ticks, 0, 1, i -> r.run(), true); }

	/** Runs {@code times} times, {@code every} ticks apart, starting after {@code first}. The argument counts from 0. */
	public void repeat(int first, int every, int times, IntConsumer r) { schedule(first, every, times, r, false); }

	private void schedule(int first, int every, int times, IntConsumer r, boolean stop) {
		Task t = new Task(); t.at = match.tick + Math.max(1, first); t.every = Math.max(1, every); t.left = times; t.run = r; t.stopOnStun = stop; tasks.add(t);
	}

	public void clearTasks() { tasks.clear(); }

	/** Plays an animation clip of the model for everyone. An empty name stops the current action. */
	public void play(String clip) { play(clip, 1); }

	public void play(String clip, float speed) { action = clip; actionSpeed = speed; actionSeq++; }

	public void sound(String id) { match.sound(id, center(), 1, 1); }

	public void sound(String id, float volume, float pitch) { match.sound(id, center(), volume, pitch); }

	public Vec3 center() { return pos.add(0, height * 0.55, 0); }

	public Vec3 eye() { return pos.add(0, height * 0.9, 0); }

	public Vec3 look() { return dir(yaw, pitch); }

	public Vec3 lookFlat() { return dir(yaw, 0); }

	public static Vec3 dir(float yaw, float pitch) {
		float p = pitch * Mth.DEG_TO_RAD, y = -yaw * Mth.DEG_TO_RAD;
		float c = Mth.cos(p);
		return new Vec3(Mth.sin(y) * c, -Mth.sin(p), Mth.cos(y) * c);
	}

	public void face(Vec3 at) {
		Vec3 d = at.subtract(eye());
		yaw = (float) (Mth.atan2(d.z, d.x) * Mth.RAD_TO_DEG) - 90;
		pitch = (float) -(Mth.atan2(d.y, Math.sqrt(d.x * d.x + d.z * d.z)) * Mth.RAD_TO_DEG);
	}

	public AABB box() { return box(pos); }

	public AABB box(Vec3 p) { double w = width / 2; return new AABB(p.x - w, p.y, p.z - w, p.x + w, p.y + height, p.z + w); }

	public double dist(Unit o) { return pos.distanceTo(o.pos); }

	public BlockPos blockPos() { return BlockPos.containing(pos); }

	public boolean alive() { return !dead && !removed; }

	/** Enemy that can be hurt right now. */
	public boolean hostile(Unit o) { return o != this && o.alive() && team.enemyOf(o.team) && o.targetable(); }

	public boolean ally(Unit o) { return o.alive() && o.team == team && team != Team.NEUTRAL; }

	public boolean targetable() { return true; }

	public boolean isBoss() { return false; }

	// --- shields ---
	public void shield(String tag, float amount, int ticks) {
		for (Shield s : shields) if (s.tag.equals(tag)) { s.amount = Math.max(s.amount, amount); s.until = match.tick + ticks; return; }
		Shield s = new Shield(); s.tag = tag; s.amount = amount; s.until = match.tick + ticks; shields.add(s);
	}

	public void addShield(String tag, float amount, float cap, int ticks) { shield(tag, Math.min(cap, shieldOf(tag) + amount), ticks); }

	public float shieldOf(String tag) { for (Shield s : shields) if (s.tag.equals(tag)) return s.amount; return 0; }

	public float shieldTotal() { float t = 0; for (Shield s : shields) t += s.amount; return t; }

	public void clearShield(String tag) { shields.removeIf(s -> s.tag.equals(tag)); }

	/** Takes damage out of the shields first and returns what is left. */
	float absorb(float dmg) {
		for (Shield s : new ArrayList<>(shields)) {
			float a = Math.min(s.amount, dmg); s.amount -= a; dmg -= a;
			if (s.amount <= 0) { shields.remove(s); onShieldBroken(s.tag); }
			if (dmg <= 0) return 0;
		}
		return dmg;
	}

	// --- hooks ---
	protected void onShieldBroken(String tag) {}

	/** Before damage is taken: lower or raise {@link Dmg#amount}. */
	protected void beforeHurt(Dmg d) {}

	protected void afterHurt(Dmg d) {}

	/** Before this unit's damage reaches somebody. */
	protected void beforeDeal(Dmg d) {}

	protected void afterDeal(Dmg d) {}

	protected void onStunned() {}

	/** Health reached zero. */
	protected void onDeath(Dmg d) { dead = true; removed = true; }

	/** Pushes the unit; overridden by everything that can move. */
	public void push(Vec3 v) {}

	public void remove() { removed = true; }
}
