package niskowoda.hero;

/** Numbers from level and items. Recomputed on change; every multiplier starts at 1, every share at 0. */
public final class Stats {
	public float maxHp, speed, weapon, attackSpeed, power, cdr, resist, lifesteal, abilityLifesteal, regen, healTaken, healDone, ammo, reload, dodgeCd, tenacity, structure, weak, minion, range, projectile, shield;

	void base(HeroDef d, int level) {
		float l = level - 1;
		maxHp = d.hp * (1 + 0.06f * l); speed = 1; weapon = 1 + 0.045f * l; attackSpeed = 1; power = 1 + 0.05f * l; cdr = 0; resist = 0; lifesteal = 0; abilityLifesteal = 0;
		regen = 1.5f + 0.25f * l; healTaken = 1; healDone = 1 + 0.03f * l; ammo = 1; reload = 1; dodgeCd = 1; tenacity = 0; structure = 1; weak = 1; minion = 1; range = 1; projectile = 1; shield = 1 + 0.04f * l;
	}
}
