package niskowoda.hero;

/** Cooldown and charges of one ability on one hero. All times are match ticks. */
public final class Ability {
	public final AbilityDef def;
	public final int slot;
	private final Hero h;
	public int charges;
	/** When the next charge is ready. */
	public int nextAt;
	private int fullTime = 1;
	/** The kit sets this while the ability is running (HUD highlights it). */
	public boolean active;

	Ability(Hero h, int slot, AbilityDef def) { this.h = h; this.slot = slot; this.def = def; this.charges = def.charges(); }

	public boolean ready() { return charges > 0 && h.level >= unlockLevel(); }

	public int unlockLevel() { return slot == 3 ? 5 : 1; }

	private int cooldownTicks() { return Math.max(4, Math.round(def.cooldown() * 20 * (1 - Math.min(0.4f, h.stats.cdr)) * h.kit.cooldownMul(slot))); }

	/** Uses a charge and starts the cooldown. Called for you when a cast returns true. */
	public void start() {
		if (charges == def.charges()) { fullTime = cooldownTicks(); nextAt = h.match.tick + fullTime; }
		charges = Math.max(0, charges - 1);
	}

	/** Shortens the running cooldown. */
	public void reduce(int ticks) { if (charges < def.charges()) nextAt -= ticks; }

	/** Gives back a share of the cooldown, 1 = ready at once. */
	public void refund(float share) { if (charges < def.charges()) nextAt -= Math.round(share * fullTime); }

	public void reset() { charges = def.charges(); }

	void tick() {
		if (charges < def.charges() && h.match.tick >= nextAt) {
			charges++;
			if (charges < def.charges()) { fullTime = cooldownTicks(); nextAt = h.match.tick + fullTime; }
			if (charges == 1) h.match.fxTo(h, "ui.ready", h, h.center(), net.minecraft.world.phys.Vec3.ZERO, slot, 0);
		}
	}

	/** 0..1 how much of the cooldown is left. */
	public float left() { return charges >= def.charges() ? 0 : Math.max(0, Math.min(1, (nextAt - h.match.tick) / (float) fullTime)); }

	public int leftTicks() { return charges >= def.charges() ? 0 : Math.max(0, nextAt - h.match.tick); }
}
