package niskowoda.hero;

import niskowoda.bot.Brain;
import niskowoda.core.Combat;
import niskowoda.core.Dmg;
import niskowoda.core.Unit;
import niskowoda.match.Match;

/**
 * Everything one hero can do. One instance per hero in a match, server side only.
 * Lives in {@code niskowoda.hero.<id>.<Id>Kit}, with {@code public static final HeroDef DEF} and a constructor taking {@link Hero}.
 *
 * Order inside a tick: status effects and timers, then {@link #tick()}, then ability casts, then {@link #weapon()} if the hero is free to shoot.
 */
public abstract class Kit {
	public final Hero h;
	public final Match m;
	public final Combat combat;
	/** Free values shown on the hero's own HUD (0..1 or real numbers; HeroDef.gauges names them). Sent to the owner only. */
	public final float[] hud = new float[8];

	protected Kit(Hero h) { this.h = h; this.m = h.match; this.combat = h.match.combat; }

	/** Runs every tick while alive, even when stunned. */
	protected void tick() {}

	/** Runs every tick while the hero may shoot (alive, not stunned, not busy). Read h.in for the buttons. */
	protected abstract void weapon();

	/** Ability in slot 0..3 was triggered and is ready. Do it and return true, or return false to keep the cooldown. */
	protected abstract boolean cast(int slot);

	/** Slots that may be cast while the hero is busy with something else. */
	protected boolean castWhileBusy(int slot) { return false; }

	/** Universal dodge; return true if the kit did its own. */
	protected boolean dodge() { return false; }

	protected float speedMul() { return 1; }
	protected float jumpMul() { return 1; }
	protected float gravityMul() { return 1; }
	/** Steering in the air: 1 = normal walking speed kept in the air. */
	protected float airControl() { return 1; }
	protected float cooldownMul(int slot) { return 1; }
	public final float airControlPublic() { return airControl(); }
	/** Eyes above the feet: from here the hero sees, is seen and aims. */
	public double eyeHeight() { return h.height * 0.9; }
	/** True when the jump key means something else for this hero (the client then does not jump). */
	public boolean freezeJump() { return false; }

	/** Magazine for the HUD; -1 = no ammo counter. */
	public int ammo() { return -1; }
	public int ammoMax() { return 0; }
	/** Charge or reload progress 0..1 for the crosshair. */
	public float charge() { return 0; }

	// --- events ---
	protected void onJump() {}
	protected void onLand(double fallSpeed) {}
	protected void beforeHurt(Dmg d) {}
	protected void afterHurt(Dmg d) {}
	protected void beforeDeal(Dmg d) {}
	protected void afterDeal(Dmg d) {}
	protected void onStunned() {}
	protected void onShieldBroken(String tag) {}
	protected void onDeath() {}
	/** Also called once at the start of the match. Reset everything here. */
	protected void onSpawn() {}
	protected void onKill(Unit victim) {}

	/**
	 * Bot control in a fight: look at {@code b.target}, press buttons through {@code b.press/hold/aimAt}, set {@code b.wantRange}.
	 * Walking, retreating, shopping and dodging are done by the Brain unless the kit changes them.
	 */
	public abstract void think(Brain b);
}
