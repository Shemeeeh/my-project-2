package niskowoda.item;

import java.util.function.Consumer;
import java.util.function.Function;
import niskowoda.hero.Hero;
import niskowoda.hero.Stats;

/** One shop item. Texts: {@code item.niskowoda.<id>} and {@code .desc}, icon {@code textures/gui/item/<id>.png}. */
public final class ItemDef {
	public enum Cat { WEAPON, ABILITY, BODY, MOVE }

	public final String id; public final int tier; public final Cat cat;
	public Consumer<Stats> stats = s -> {};
	/** Creates the behaviour for one owner; null for plain number items. */
	public Function<Hero, ItemEffect> effect;
	/** Seconds; above zero means the item is used with a key. */
	public float activeCooldown;

	public ItemDef(String id, int tier, Cat cat) { this.id = id; this.tier = tier; this.cat = cat; }

	public int price() { return tier == 1 ? 600 : tier == 2 ? 1500 : 3300; }
	public ItemDef stats(Consumer<Stats> s) { stats = s; return this; }
	public ItemDef effect(Function<Hero, ItemEffect> f) { effect = f; return this; }
	public ItemDef active(float cooldown, Function<Hero, ItemEffect> f) { activeCooldown = cooldown; effect = f; return this; }
}
