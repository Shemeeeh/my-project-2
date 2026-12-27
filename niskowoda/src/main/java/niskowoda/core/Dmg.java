package niskowoda.core;

import net.minecraft.world.phys.Vec3;

/** One instance of damage on its way to a unit. Kits and items may change {@link #amount} in their hooks. */
public final class Dmg {
	public enum Type { WEAPON, ABILITY, DOT, STRUCTURE, TRUE }

	public final Unit src;
	public final Unit dst;
	public final Type type;
	/** What caused it, for example "hopsa.pestka". Used for hooks, hit effects and the death screen. */
	public final String tag;
	public float amount;
	public boolean weak;
	public Vec3 at;
	/** Damage really taken from health, filled in after the hit. */
	public float dealt;

	public Dmg(Unit src, Unit dst, Type type, String tag, float amount, Vec3 at, boolean weak) {
		this.src = src; this.dst = dst; this.type = type; this.tag = tag; this.amount = amount; this.at = at; this.weak = weak;
	}
}
