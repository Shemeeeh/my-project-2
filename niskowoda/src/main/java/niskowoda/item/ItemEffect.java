package niskowoda.item;

import niskowoda.core.Dmg;
import niskowoda.core.Unit;
import niskowoda.hero.Hero;

/** Behaviour of an item on its owner. Override what you need. */
public abstract class ItemEffect {
	public final Hero h;
	/** Free timer for internal cooldowns, in match ticks. */
	protected int readyAt;
	protected ItemEffect(Hero h) { this.h = h; }
	public void tick() {}
	/** Key pressed; return true when used. */
	public boolean use() { return false; }
	public void onCast(int slot) {}
	public void beforeHurt(Dmg d) {}
	public void afterHurt(Dmg d) {}
	public void beforeDeal(Dmg d) {}
	public void afterDeal(Dmg d) {}
	public void onKill(Unit victim) {}
	public void onDeath() {}
	protected boolean ready(float cooldownSeconds) { if (h.match.tick < readyAt) return false; readyAt = h.match.tick + Math.round(cooldownSeconds * 20); return true; }
}
