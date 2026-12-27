package niskowoda.core;

import java.util.List;
import java.util.function.Consumer;
import net.minecraft.world.phys.Vec3;
import niskowoda.hero.Hero;
import niskowoda.match.Match;

/** Something a hero puts into the world: a mirror, a table, a bubble. Has health, a model and optional physics. */
public class Deployable extends Unit {
	public final Hero owner;
	public int life; private boolean gravity, solidTarget = true;
	/** Bots of the other team go and break it. */
	public boolean bait;
	private Consumer<Deployable> onTick, onEnd; private Consumer<Dmg> onKilled, onHurt; private Consumer<Unit> onFriendlyShot;

	/** @param life ticks, 0 = until removed */
	public Deployable(Hero owner, String model, Vec3 pos, float hp, int life) {
		super(owner.match, UnitKind.DEPLOYABLE, owner.team, model, pos);
		this.owner = owner; this.hp = this.maxHp = hp; this.life = life; this.yaw = owner.yaw;
	}

	public Deployable size(double w, double h) { width = (float) w; height = (float) h; shapes = List.of(HitShape.body(0, h, w / 2)); return this; }
	public Deployable shapes(HitShape... s) { shapes = List.of(s); return this; }
	/** Falls and keeps its speed. */
	public Deployable gravity() { gravity = true; return this; }
	public Deployable bait() { bait = true; return this; }
	/** Cannot be shot. */
	public Deployable ghost() { solidTarget = false; return this; }
	public Deployable onTick(Consumer<Deployable> c) { onTick = c; return this; }
	/** Any end: time, death or removal. */
	public Deployable onEnd(Consumer<Deployable> c) { onEnd = c; return this; }
	/** Destroyed by damage. */
	public Deployable onKilled(Consumer<Dmg> c) { onKilled = c; return this; }
	public Deployable onHurt(Consumer<Dmg> c) { onHurt = c; return this; }
	/** Glass: shots and projectiles of heroes of its own team fly through it and call this. */
	public Deployable onFriendlyShot(Consumer<Unit> c) { onFriendlyShot = c; return this; }
	boolean breaksForFriends() { return onFriendlyShot != null; }
	void friendlyShot(Unit by) { onFriendlyShot.accept(by); }
	public Deployable spawn() { match.add(this); return this; }

	@Override public void tick() {
		prevPos = pos;
		if (gravity) { vel = vel.add(0, -0.05, 0).scale(0.98); Body.move(this, vel, 0); if (onGround) vel = vel.scale(0.6); }
		if (onTick != null) onTick.accept(this);
		if (life > 0 && match.tick - bornTick >= life) finish();
	}

	public void finish() { if (removed) return; removed = true; if (onEnd != null) onEnd.accept(this); }

	@Override public boolean targetable() { return solidTarget; }
	@Override protected void afterHurt(Dmg d) { if (onHurt != null) onHurt.accept(d); }
	@Override protected void onDeath(Dmg d) { dead = true; if (onKilled != null) onKilled.accept(d); finish(); }
	@Override public void push(Vec3 v) { if (gravity) vel = vel.add(v); }
}
